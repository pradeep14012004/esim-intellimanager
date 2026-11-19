"""Profile-driven EDA tool compatibility preflight.

This module checks only declared tool-presence and version constraints. It does
not claim that eSim plugins or complete simulation workflows are compatible.
"""
from __future__ import annotations

import ctypes.util
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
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
    dependency_items: tuple[CompatibilityItem, ...] = ()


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

    dependency_checks = profile.get("dependency_checks", [])
    if not isinstance(dependency_checks, list):
        raise ValueError("dependency_checks must be a list")
    normalized_checks: list[dict[str, Any]] = []
    allowed_kinds = {"file", "directory", "command", "environment", "python_module", "shared_library", "binary_dependencies"}
    for index, raw_check in enumerate(dependency_checks):
        if not isinstance(raw_check, dict):
            raise ValueError(f"dependency_checks[{index}] must be an object")
        kind = raw_check.get("kind")
        label = raw_check.get("name")
        if kind not in allowed_kinds:
            raise ValueError(f"dependency_checks[{index}].kind must be one of {sorted(allowed_kinds)}")
        if not isinstance(label, str) or not label.strip():
            raise ValueError(f"dependency_checks[{index}].name must be non-empty")
        check = {"kind": kind, "name": label.strip()}
        if kind in {"file", "directory"}:
            path_value = raw_check.get("path")
            if not isinstance(path_value, str) or not path_value.strip():
                raise ValueError(f"dependency_checks[{index}].path must be non-empty")
            check["path"] = path_value
            base = raw_check.get("base", "esim_root")
            if base not in {"esim_root", "cwd"}:
                raise ValueError(f"dependency_checks[{index}].base must be 'esim_root' or 'cwd'")
            check["base"] = base
        elif kind == "binary_dependencies":
            path_value = raw_check.get("path")
            if not isinstance(path_value, str) or not path_value.strip():
                raise ValueError(f"dependency_checks[{index}].path must be non-empty")
            check["path"] = path_value
            base = raw_check.get("base", "esim_root")
            if base not in {"esim_root", "cwd"}:
                raise ValueError(f"dependency_checks[{index}].base must be 'esim_root' or 'cwd'")
            check["base"] = base
            ignored = raw_check.get("ignore", [])
            if not isinstance(ignored, list) or any(not isinstance(item, str) for item in ignored):
                raise ValueError(f"dependency_checks[{index}].ignore must be a list of library names")
            check["ignore"] = ignored
        elif kind == "command":
            command = raw_check.get("command")
            if not isinstance(command, str) or not command.strip():
                raise ValueError(f"dependency_checks[{index}].command must be non-empty")
            check["command"] = command.strip()
        elif kind == "environment":
            variable = raw_check.get("variable")
            if not isinstance(variable, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", variable):
                raise ValueError(f"dependency_checks[{index}].variable must be an environment variable name")
            check["variable"] = variable
            if "expected" in raw_check:
                if not isinstance(raw_check["expected"], str):
                    raise ValueError(f"dependency_checks[{index}].expected must be a string")
                check["expected"] = raw_check["expected"]
            check["path"] = bool(raw_check.get("path", False))
        elif kind == "python_module":
            module = raw_check.get("module")
            if not isinstance(module, str) or not re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", module):
                raise ValueError(f"dependency_checks[{index}].module must be a dotted Python module name")
            check["module"] = module
        elif kind == "shared_library":
            library = raw_check.get("library")
            if not isinstance(library, str) or not library.strip():
                raise ValueError(f"dependency_checks[{index}].library must be non-empty")
            check["library"] = library.strip()
        normalized_checks.append(check)

    return {
        "profile_name": name.strip(),
        "description": str(profile.get("description", "")),
        "required_tools": normalized,
        "version_constraints": normalized_constraints,
        "dependency_checks": normalized_checks,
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


def _linked_library_resolves(name: str, binary: Path) -> bool:
    """Resolve a dependency name without executing the inspected binary."""
    candidate = Path(name)
    if candidate.is_absolute() and candidate.exists():
        return True

    if name.startswith(("@loader_path/", "@executable_path/")):
        relative = name.split("/", 1)[1]
        if (binary.parent / relative).exists():
            return True
    if name.startswith("$ORIGIN/"):
        if (binary.parent / name.partition("/")[2]).exists():
            return True

    search_names = [candidate.name]
    basename = candidate.name
    if basename.lower().endswith(".dll"):
        search_names.append(basename[:-4])
    elif basename.startswith("lib"):
        stem = basename[3:]
        if ".so" in stem:
            search_names.append(stem.split(".so", 1)[0])
        elif stem.endswith(".dylib"):
            search_names.append(stem[:-6])
    search_names.append(name)

    search_dirs = [binary.parent]
    for variable in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH", "PATH"):
        search_dirs.extend(Path(part) for part in os.environ.get(variable, "").split(os.pathsep) if part)
    for directory in search_dirs:
        for item in {candidate.name, Path(name).name}:
            if (directory / item).exists():
                return True

    for lookup_name in dict.fromkeys(search_names):
        if shutil.which(lookup_name) or ctypes.util.find_library(lookup_name):
            return True
    return False


def _evaluate_dependency_check(manager, check: dict[str, Any], index: int) -> CompatibilityItem:
    """Evaluate one declarative eSim integration dependency without modifying the host."""
    kind = check["kind"]
    label = check["name"]
    key = f"dependency:{index}:{kind}"
    if kind in {"file", "directory"}:
        raw_path = Path(check["path"]).expanduser()
        if raw_path.is_absolute():
            target = raw_path
        elif check.get("base") == "cwd":
            target = Path.cwd() / raw_path
        else:
            config = getattr(manager, "config", None)
            root_value = config.data.get("esim_root") if config else None
            if not root_value:
                return CompatibilityItem(key, label, "UNKNOWN", None,
                    "No eSim root is configured; set it with 'esim-manager config set esim-root DIRECTORY'.")
            target = Path(root_value).expanduser() / raw_path
        target = target.resolve()
        exists = target.is_file() if kind == "file" else target.is_dir()
        return CompatibilityItem(key, label, "COMPATIBLE" if exists else "INCOMPATIBLE",
            str(target) if exists else None,
            f"Found {kind}: {target}" if exists else f"Required {kind} is missing: {target}")

    if kind == "command":
        resolved = shutil.which(check["command"])
        return CompatibilityItem(key, label, "COMPATIBLE" if resolved else "INCOMPATIBLE",
            resolved, f"Command found: {resolved}" if resolved else f"Command not found on PATH: {check['command']}")

    if kind == "binary_dependencies":
        raw_path = Path(check["path"]).expanduser()
        if raw_path.is_absolute():
            binary = raw_path
        elif check.get("base") == "cwd":
            binary = Path.cwd() / raw_path
        else:
            config = getattr(manager, "config", None)
            root_value = config.data.get("esim_root") if config else None
            if not root_value:
                return CompatibilityItem(key, label, "UNKNOWN", None,
                    "No eSim root is configured for the relative binary dependency check.")
            binary = Path(root_value).expanduser() / raw_path
        binary = binary.resolve()
        if not binary.is_file():
            return CompatibilityItem(key, label, "INCOMPATIBLE", None,
                f"Binary to inspect does not exist: {binary}")

        if sys.platform == "darwin":
            inspector = shutil.which("otool")
            args = [inspector, "-L", str(binary)] if inspector else None
        elif sys.platform == "win32":
            inspector = shutil.which("objdump")
            args = [inspector, "-p", str(binary)] if inspector else None
        else:
            inspector = shutil.which("readelf")
            args = [inspector, "-d", str(binary)] if inspector else None
        if not args:
            return CompatibilityItem(key, label, "UNKNOWN", None,
                "No safe binary dependency inspector found (otool on macOS, readelf on Linux, objdump on Windows).")
        try:
            result = subprocess.run(args, capture_output=True, text=True, timeout=15,
                check=False, encoding="utf-8", errors="replace")
        except (OSError, subprocess.TimeoutExpired) as exc:
            return CompatibilityItem(key, label, "UNKNOWN", None,
                f"Could not inspect binary dependencies: {exc}")
        if result.returncode != 0:
            return CompatibilityItem(key, label, "UNKNOWN", None,
                f"Binary dependency inspector failed: {(result.stderr or result.stdout).strip()}")
        if sys.platform == "darwin":
            dependencies = [
                line.strip().split(" (compatibility version", 1)[0]
                for line in result.stdout.splitlines()[1:] if line.strip()
            ]
        elif sys.platform == "win32":
            dependencies = re.findall(r"(?im)^\s*DLL Name:\s*([^\s]+)", result.stdout)
        else:
            dependencies = re.findall(r"Shared library:\s*\[([^]]+)\]", result.stdout)
        ignored = set(check.get("ignore", []))
        dependencies = sorted({name for name in dependencies if name not in ignored})
        unresolved = []
        for name in dependencies:
            if _linked_library_resolves(name, binary):
                continue
            unresolved.append(name)
        if unresolved:
            return CompatibilityItem(key, label, "INCOMPATIBLE", str(len(dependencies)),
                "Unresolved linked libraries: " + ", ".join(unresolved))
        return CompatibilityItem(key, label, "COMPATIBLE", str(len(dependencies)),
            f"All {len(dependencies)} discovered linked libraries are resolvable.")
    if kind == "environment":
        value = os.environ.get(check["variable"])
        if value is None:
            return CompatibilityItem(key, label, "INCOMPATIBLE", None,
                f"Environment variable {check['variable']} is not set; apply 'esim-manager env shell' in the current shell.")
        expected = check.get("expected")
        if expected is not None and value != expected:
            return CompatibilityItem(key, label, "INCOMPATIBLE", value,
                f"{check['variable']} does not match the configured expected value.")
        if check.get("path") and not Path(value).exists():
            return CompatibilityItem(key, label, "INCOMPATIBLE", value,
                f"{check['variable']} is set but its path does not exist: {value}")
        return CompatibilityItem(key, label, "COMPATIBLE", value,
            f"Environment variable {check['variable']} is set and valid.")

    if kind == "python_module":
        try:
            found = importlib.util.find_spec(check["module"]) is not None
        except (ImportError, ModuleNotFoundError, ValueError):
            found = False
        return CompatibilityItem(key, label, "COMPATIBLE" if found else "INCOMPATIBLE",
            check["module"] if found else None,
            f"Python module is available: {check['module']}" if found else f"Python module is unavailable: {check['module']}")

    library_path = ctypes.util.find_library(check["library"])
    return CompatibilityItem(key, label, "COMPATIBLE" if library_path else "INCOMPATIBLE",
        library_path, f"Shared library found: {library_path}" if library_path else f"Shared library not found: {check['library']}")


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

    dependency_items = tuple(
        _evaluate_dependency_check(manager, check, index)
        for index, check in enumerate(profile["dependency_checks"])
    )
    states = {item.status for item in (*items, *dependency_items)}
    overall = "INCOMPATIBLE" if "INCOMPATIBLE" in states else (
        "UNKNOWN" if "UNKNOWN" in states else "COMPATIBLE"
    )
    return CompatibilityReport(
        profile_name=profile["profile_name"],
        status=overall,
        items=tuple(items),
        dependency_items=dependency_items,
        scope_note=(
            "This preflight evaluates declared executable/version constraints and integration checks. "
            "Only checks explicitly listed in the selected profile are covered; passing them does not "
            "certify every eSim plugin, code model, co-simulation or complete project workflow."
        ),
    )
