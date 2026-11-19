"""Profile-driven EDA tool compatibility preflight.

This module checks only declared tool-presence and version constraints. It does
not claim that eSim plugins or complete simulation workflows are compatible.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Any

from .registry import TOOLS

DEFAULT_PROFILE: dict[str, Any] = {
    "profile_name": "eSim prototype baseline",
    "description": (
        "Requires all registered EDA tools. No release-specific version bounds "
        "are asserted because a verified eSim release matrix is not bundled."
    ),
    "required_tools": ["ngspice", "kicad", "ghdl", "verilator"],
    "version_constraints": {},
}

BUNDLED_PROFILES: dict[str, str] = {
    "esim-prototype": "esim-prototype.json",
    "esim-2.6-ubuntu-24.04": "esim-2.6-ubuntu-24.04.json",
}


def list_bundled_profiles() -> tuple[str, ...]:
    """Return the stable identifiers accepted by the bundled profile syntax."""
    return tuple(sorted(BUNDLED_PROFILES))

_VERSION_RE = re.compile(r"^\s*(\d+(?:\.\d+)*)\s*$")


@dataclass(frozen=True)
class CompatibilityItem:
    key: str
    display_name: str
    status: str
    installed_version: str | None
    message: str


@dataclass(frozen=True)
class CompatibilityReport:
    profile_name: str
    status: str
    items: tuple[CompatibilityItem, ...]
    scope_note: str


def _version_tuple(value: str) -> tuple[int, ...] | None:
    """Parse a complete numeric dotted version without external dependencies."""
    match = _VERSION_RE.fullmatch(value)
    if not match:
        return None
    try:
        return tuple(int(part) for part in match.group(1).split("."))
    except ValueError:
        return None


def _compare_versions(left: str, right: str) -> int | None:
    """Return -1/0/1 for left vs right, or None for unsupported version text."""
    a, b = _version_tuple(left), _version_tuple(right)
    if a is None or b is None:
        return None
    width = max(len(a), len(b))
    a += (0,) * (width - len(a))
    b += (0,) * (width - len(b))
    return (a > b) - (a < b)


def validate_profile(profile: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize a compatibility profile."""
    if not isinstance(profile, dict):
        raise ValueError("Compatibility profile must be a JSON object")
    name = profile.get("profile_name", "Unnamed profile")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("profile_name must be a non-empty string")

    required = profile.get("required_tools", [])
    if not isinstance(required, list) or not required:
        raise ValueError("required_tools must be a non-empty list")
    if any(not isinstance(key, str) for key in required):
        raise ValueError("required_tools entries must be tool keys")
    normalized = [key.lower() for key in required]
    if len(set(normalized)) != len(normalized):
        raise ValueError("required_tools must not contain duplicates")
    unknown = sorted(set(normalized) - set(TOOLS))
    if unknown:
        raise ValueError("Unknown tools in profile: " + ", ".join(unknown))

    constraints = profile.get("version_constraints", {})
    if not isinstance(constraints, dict):
        raise ValueError("version_constraints must be an object")
    normalized_constraints: dict[str, dict[str, str]] = {}
    for raw_key, bounds in constraints.items():
        if not isinstance(raw_key, str):
            raise ValueError("version_constraints keys must be tool keys")
        key = raw_key.lower()
        if key not in normalized:
            raise ValueError(f"Version constraints refer to non-required tool: {raw_key}")
        if key in normalized_constraints:
            raise ValueError(f"Duplicate version constraints for tool: {key}")
        if not isinstance(bounds, dict) or not bounds:
            raise ValueError(f"Constraints for {key} must contain min_version and/or max_version")
        if set(bounds) - {"min_version", "max_version"}:
            raise ValueError(f"Unsupported version constraint for {key}")
        for bound_name, bound in bounds.items():
            if not isinstance(bound, str) or _version_tuple(bound) is None:
                raise ValueError(f"{key}.{bound_name} must be a numeric dotted version")
        if "min_version" in bounds and "max_version" in bounds:
            comparison = _compare_versions(bounds["min_version"], bounds["max_version"])
            if comparison is None or comparison > 0:
                raise ValueError(f"Invalid version range for {key}: minimum exceeds maximum")
        normalized_constraints[key] = dict(bounds)

    return {
        "profile_name": name.strip(),
        "description": str(profile.get("description", "")),
        "required_tools": normalized,
        "version_constraints": normalized_constraints,
    }


def load_profile(path: str | Path | None = None) -> dict[str, Any]:
    """Load the default profile, an installed bundled profile, or a JSON file."""
    if path is None:
        return validate_profile(DEFAULT_PROFILE)

    if isinstance(path, str) and path.startswith("bundled:"):
        name = path.partition(":")[2].strip()
        filename = BUNDLED_PROFILES.get(name)
        if filename is None:
            available = ", ".join(list_bundled_profiles())
            raise ValueError(
                f"Unknown bundled compatibility profile {name!r}. "
                f"Available profiles: {available}"
            )
        resource = files("esim_intellimanager").joinpath("profiles", filename)
        try:
            data = json.loads(resource.read_text(encoding="utf-8"))
        except OSError as exc:
            raise ValueError(f"Cannot read bundled compatibility profile {name!r}: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in bundled compatibility profile {name!r}: {exc}") from exc
        return validate_profile(data)

    profile_path = Path(path).expanduser()
    try:
        data = json.loads(profile_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"Cannot read compatibility profile {profile_path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in compatibility profile {profile_path}: {exc}") from exc
    return validate_profile(data)


def evaluate_compatibility(manager, profile: dict[str, Any]) -> CompatibilityReport:
    """Evaluate required tools using the manager's existing executable/version probe."""
    profile = validate_profile(profile)
    items: list[CompatibilityItem] = []
    for key in profile["required_tools"]:
        spec = TOOLS[key]
        tool = manager.status(key)
        if not tool.installed:
            items.append(CompatibilityItem(
                key, spec.display_name, "INCOMPATIBLE", None,
                "Required tool is not installed or could not be discovered.",
            ))
            continue
        if tool.error or not tool.version:
            items.append(CompatibilityItem(
                key, spec.display_name, "UNKNOWN", tool.version,
                tool.error or "Installed executable version could not be verified.",
            ))
            continue

        bounds = profile["version_constraints"].get(key, {})
        min_version = bounds.get("min_version")
        max_version = bounds.get("max_version")
        if min_version:
            comparison = _compare_versions(tool.version, min_version)
            if comparison is None:
                items.append(CompatibilityItem(
                    key, spec.display_name, "UNKNOWN", tool.version,
                    f"Cannot compare detected version with minimum {min_version}.",
                ))
                continue
            if comparison < 0:
                items.append(CompatibilityItem(
                    key, spec.display_name, "INCOMPATIBLE", tool.version,
                    f"Detected version is below configured minimum {min_version}.",
                ))
                continue
        if max_version:
            comparison = _compare_versions(tool.version, max_version)
            if comparison is None:
                items.append(CompatibilityItem(
                    key, spec.display_name, "UNKNOWN", tool.version,
                    f"Cannot compare detected version with maximum {max_version}.",
                ))
                continue
            if comparison > 0:
                items.append(CompatibilityItem(
                    key, spec.display_name, "INCOMPATIBLE", tool.version,
                    f"Detected version exceeds configured maximum {max_version}.",
                ))
                continue
        if min_version or max_version:
            bounds_text = " – ".join((min_version or "no minimum", max_version or "no maximum"))
            message = f"Detected version satisfies configured range ({bounds_text})."
        else:
            message = "Required executable found and version successfully detected; no release-specific bounds configured."
        items.append(CompatibilityItem(
            key, spec.display_name, "COMPATIBLE", tool.version, message,
        ))

    states = {item.status for item in items}
    overall = "INCOMPATIBLE" if "INCOMPATIBLE" in states else (
        "UNKNOWN" if "UNKNOWN" in states else "COMPATIBLE"
    )
    return CompatibilityReport(
        profile_name=profile["profile_name"],
        status=overall,
        items=tuple(items),
        scope_note=(
            "This is a profile-based preflight, not certification of eSim plugins, "
            "code models, co-simulation or complete project workflows."
        ),
    )
