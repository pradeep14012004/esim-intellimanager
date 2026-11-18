"""Select and identify the package backend for the host platform."""
from __future__ import annotations

import platform

from .apt import AptBackend
from .chocolatey import ChocolateyBackend
from .homebrew import HomebrewBackend


def detect_platform() -> dict[str, str]:
    """Return operating system and CPU architecture information."""
    system = platform.system().lower()
    machine = platform.machine().lower()

    if system == "darwin":
        if machine in ("arm64", "aarch64"):
            architecture = "Apple Silicon"
        elif machine in ("x86_64", "amd64"):
            architecture = "Intel"
        else:
            architecture = f"Unknown ({machine})"
        return {"system": "macOS", "machine": machine, "architecture": architecture,
                "support": "supported", "package_manager": "Homebrew"}

    if system == "linux":
        return {"system": "Linux", "machine": machine, "architecture": machine,
                "support": "supported", "package_manager": "APT (Debian/Ubuntu)"}

    if system == "windows":
        return {"system": "Windows", "machine": machine, "architecture": machine,
                "support": "partial", "package_manager": "Chocolatey (mapped packages only)"}

    return {"system": platform.system(), "machine": machine, "architecture": machine,
            "support": "unsupported", "package_manager": "none"}


def create_backend():
    """Create the supported package backend for this operating system."""
    system = platform.system().lower()
    if system == "darwin":
        return HomebrewBackend()
    if system == "linux":
        return AptBackend()
    if system == "windows":
        return ChocolateyBackend()
    raise RuntimeError(
        f"No package-manager backend is implemented for {platform.system()}. "
        "Supported: macOS/Homebrew, Debian/Ubuntu APT, and Windows/Chocolatey "
        "for tools with a verified package mapping."
    )
