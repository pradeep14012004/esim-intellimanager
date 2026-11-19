"""Application services: inventory, installation, updates and dependencies."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from .backends.discovery import find_executable
from .models import ToolStatus, UpdateStatus
from .registry import TOOLS, get_tool


def classify_package_error(output: str) -> tuple[str, str]:
    """Classify common package-manager installation failures."""
    message = (output or "").lower()
    if "gatekeeper" in message and "disabled" in message:
        return ("BLOCKED BY PACKAGE SOURCE",
                "The package was disabled because it failed macOS Gatekeeper checks.")
    if any(term in message for term in (
        "no available formula", "no formulae or casks found", "no cask with this name",
    )):
        return ("PACKAGE NOT FOUND",
                "The configured package source does not provide this package.")
    if any(term in message for term in (
        "recv failure", "connection reset by peer", "couldn't connect", "curl: (35)",
        "ssl_connect_error", "failed to connect", "could not resolve",
        "network is unreachable", "connection timed out",
    )):
        return ("NETWORK ERROR", "Check your network connection and try again.")
    if any(term in message for term in (
        "unsupported platform", "not supported on this platform",
    )):
        return ("UNSUPPORTED PLATFORM", "This package is not supported on the current platform.")
    return ("INSTALLATION FAILED",
            "The package manager could not complete the installation.")


_VERSION_PATTERNS = {
    "ngspice": re.compile(r"ngspice[- ]?([0-9]+(?:\.[0-9A-Za-z.-]+)*)", re.I),
    "kicad": re.compile(
        r"\bKiCad(?:\s+version)?\s*[:=]?\s*([0-9]+(?:\.[0-9A-Za-z.-]+)*)",
        re.I,
    ),
    "ghdl": re.compile(r"GHDL[^0-9]*([0-9]+(?:\.[0-9A-Za-z.-]+)*)", re.I),
    "verilator": re.compile(r"Verilator[^0-9]*([0-9]+(?:\.[0-9A-Za-z.-]+)*)", re.I),
}
_KICAD_STANDALONE_VERSION = re.compile(
    r"(?m)^\s*([0-9]+(?:\.[0-9A-Za-z.-]+)*)\s*$"
)


class ToolManager:
    def __init__(self, backend, logger, config=None) -> None:
        self.backend = backend
        self.logger = logger
        self.config = config

    def _package_for(self, spec) -> str | None:
        try:
            resolver = getattr(self.backend, "package_for", None)
            return resolver(spec) if resolver else spec.brew_formula
        except ValueError as exc:
            self.logger.error("%s", exc)
            return None

    def _custom_path_configured(self, key: str) -> bool:
        """Whether the user explicitly selected an externally managed executable."""
        paths = self.config.data.get("custom_paths", {}) if self.config else {}
        return bool(paths.get(key))

    @staticmethod
    def _resolve_executable(key: str, custom_paths: dict | None = None) -> str | None:
        if custom_paths and custom_paths.get(key):
            custom = Path(str(custom_paths[key])).expanduser()
            if custom.is_file():
                import os
                if os.access(custom, os.X_OK):
                    return str(custom.resolve())
            located_custom = find_executable((str(custom_paths[key]),))
            if located_custom:
                return located_custom

        windows = sys.platform == "win32"
        binary_names = {
            "ngspice": ("ngspice_con", "ngspice") if windows else ("ngspice",),
            "kicad": ("kicad-cli", "kicad"),
            "ghdl": ("ghdl",),
            "verilator": ("verilator_bin", "verilator") if windows else ("verilator",),
        }
        spec = get_tool(key)
        return find_executable(binary_names.get(key, (spec.brew_formula, key)))

    @staticmethod
    def _parse_version(key: str, text: str) -> str | None:
        output = text or ""
        match = _VERSION_PATTERNS[key].search(output)
        if match:
            return match.group(1)
        if key == "kicad":
            match = _KICAD_STANDALONE_VERSION.search(output)
            if match:
                return match.group(1)
        return None

    def status(self, key: str) -> ToolStatus:
        spec = get_tool(key)
        custom = self.config.data.get("custom_paths", {}) if self.config else {}
        executable = self._resolve_executable(key, custom)
        if not executable:
            return ToolStatus(key, spec.display_name, False)
        try:
            result = subprocess.run(
                [executable, *spec.version_args], capture_output=True, text=True,
                timeout=15, check=False, encoding="utf-8", errors="replace",
            )
            output = (result.stdout or "") + "\n" + (result.stderr or "")
            version = self._parse_version(key, output)
            if result.returncode != 0 and not version:
                return ToolStatus(key, spec.display_name, True, executable=executable,
                                  error=f"Version command exited with {result.returncode}")
            if not version:
                return ToolStatus(key, spec.display_name, True, executable=executable,
                                  error="Executable found, but its version could not be detected")
            return ToolStatus(key, spec.display_name, True, version, executable)
        except subprocess.TimeoutExpired:
            return ToolStatus(
                key, spec.display_name, True, executable=executable,
                error="Version command timed out after 15 seconds",
            )
        except FileNotFoundError:
            return ToolStatus(
                key, spec.display_name, True, executable=executable,
                error="Executable disappeared or could not be found while running the version command",
            )
        except PermissionError:
            return ToolStatus(
                key, spec.display_name, True, executable=executable,
                error="Permission denied while running the version command",
            )
        except OSError as exc:
            return ToolStatus(
                key, spec.display_name, True, executable=executable,
                error=f"Could not execute version command: {exc}",
            )
        except subprocess.SubprocessError as exc:
            return ToolStatus(
                key, spec.display_name, True, executable=executable,
                error=f"Version command failed: {exc}",
            )

    def inventory(self) -> list[ToolStatus]:
        return [self.status(key) for key in TOOLS]

    def install(self, key: str) -> bool:
        """Install a tool and verify its executable."""
        spec = get_tool(key)
        package = self._package_for(spec)
        if package is None:
            return False
        self.logger.info("Installing %s through %s", spec.display_name, self.backend.name)
        if self.status(key).installed:
            self.logger.info("%s is already installed; skipping install", spec.display_name)
            return True
        if self._custom_path_configured(key):
            self.logger.error(
                "Cannot install %s through the package backend while a custom executable "
                "path is configured. Install it using its trusted distribution method, "
                "then configure the executable path.", spec.display_name,
            )
            return False
        result = self.backend.install(package)
        if result.returncode != 0:
            output = result.stderr or result.stdout
            category, explanation = classify_package_error(output)
            self.logger.error("[%s] %s: %s Details: %s", category, spec.display_name,
                              explanation, output.strip())
            return False
        self._log_result(spec.display_name, "install", result)
        if self.status(key).installed:
            self.logger.info("Verified installation of %s", spec.display_name)
            return True
        self.logger.error("Installation of %s could not be verified", spec.display_name)
        return False

    def install_version(self, key: str, version: str, archive: str | None = None) -> bool:
        """Install one exact package version and verify package + executable state."""
        spec = get_tool(key)
        if not version or version.startswith("-") or any(ch.isspace() for ch in version):
            self.logger.error("Invalid version pin: %r", version)
            return False
        package = self._package_for(spec)
        if package is None:
            return False
        if self._custom_path_configured(key):
            self.logger.error(
                "Cannot install a package version for %s while a custom executable path is configured.",
                spec.display_name,
            )
            return False
        installer = getattr(self.backend, "install_version", None)
        if installer is None:
            self.logger.error("%s does not support exact-version installation.", self.backend.name)
            return False
        self.logger.info("Installing %s version %s through %s", spec.display_name, version, self.backend.name)
        result = installer(package, version, archive)
        if result.returncode != 0:
            output = (result.stderr or result.stdout).strip()
            self.logger.error("Exact-version installation failed for %s: %s", spec.display_name, output)
            return False
        self._log_result(spec.display_name, "version-pinned install", result)
        installed_package_version = self.backend.installed_version(package)
        detected = self.status(key)
        if installed_package_version != version:
            self.logger.error(
                "Version pin verification failed for %s: requested %s, package manager reports %s",
                spec.display_name, version, installed_package_version or "unknown",
            )
            return False
        if not detected.installed or detected.error or not detected.version:
            self.logger.error("The pinned package was installed, but %s executable/version verification failed", spec.display_name)
            return False
        self.logger.info(
            "Verified %s package version %s (executable reports %s)",
            spec.display_name, installed_package_version, detected.version,
        )
        return True

    def check_update(self, key: str) -> UpdateStatus:
        spec = get_tool(key)
        package = self._package_for(spec)
        if package is None:
            return UpdateStatus(key, None, None, None, "No package mapping is available for this platform")
        if self._custom_path_configured(key):
            status = self.status(key)
            return UpdateStatus(
                key, status.version if status.installed else None, None, None,
                "Custom executable path is externally managed; update availability is not tracked by this package backend",
            )
        installed = self.backend.installed_version(package)
        latest = self.backend.latest_version(package)
        if not installed:
            return UpdateStatus(key, None, latest, None,
                                "Not installed or package manager has no installed-version data")
        if not latest:
            return UpdateStatus(key, installed, None, None,
                                "Could not retrieve latest package-manager version")
        available = installed != latest
        return UpdateStatus(key, installed, latest, available,
                            "Update available" if available else "Up to date")

    def upgrade(self, key: str) -> bool:
        """Upgrade package-managed tools; never run a package operation on a custom path."""
        spec = get_tool(key)
        package = self._package_for(spec)
        if package is None:
            return False
        if self._custom_path_configured(key):
            self.logger.error(
                "Cannot upgrade %s: its custom executable is externally managed. "
                "Update it using the method that provided the executable.", spec.display_name,
            )
            return False
        self.logger.info("Upgrading %s through %s", spec.display_name, self.backend.name)
        result = self.backend.upgrade(package)
        self._log_result(spec.display_name, "upgrade", result)
        if result.returncode != 0:
            return False
        status = self.status(key)
        installed_version = self.backend.installed_version(package)
        if status.installed and installed_version:
            self.logger.info("Verified upgrade of %s: version %s", spec.display_name, installed_version)
            return True
        self.logger.error("Upgrade command completed but verification failed for %s", spec.display_name)
        return False

    def uninstall(self, key: str) -> bool:
        """Uninstall package-managed tools; never remove a custom executable implicitly."""
        spec = get_tool(key)
        package = self._package_for(spec)
        if package is None:
            return False
        if self._custom_path_configured(key):
            self.logger.error(
                "Cannot uninstall %s: its custom executable is externally managed. "
                "Remove it using the method that provided the executable, then clear the custom path.",
                spec.display_name,
            )
            return False
        self.logger.info("Uninstalling %s through %s", spec.display_name, self.backend.name)
        result = self.backend.uninstall(package)
        self._log_result(spec.display_name, "uninstall", result)
        if result.returncode != 0:
            return False
        remaining_version = self.backend.installed_version(package)
        status = self.status(key)
        if remaining_version is None and not status.installed:
            self.logger.info("Verified removal of %s", spec.display_name)
            return True
        self.logger.error("Uninstall could not be verified for %s. Remaining version: %s",
                          spec.display_name, remaining_version or "unknown")
        return False

    def dependency_report(self) -> list[ToolStatus]:
        """Check each registered dependency's executable and detectable version."""
        return self.inventory()

    def _log_result(self, label: str, action: str, result) -> None:
        if result.returncode == 0:
            self.logger.info("%s completed for %s", action.capitalize(), label)
        else:
            self.logger.error("%s failed for %s (exit=%s): %s", action.capitalize(),
                              label, result.returncode, result.stderr.strip())
