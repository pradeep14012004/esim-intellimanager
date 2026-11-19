"""Homebrew backend for macOS."""
from __future__ import annotations

import json

from .base import CommandResult, PackageManagerBackend
from .discovery import find_executable


# KiCad is distributed as a Homebrew cask (GUI application), not a formula.
_CASKS = {"kicad"}


class HomebrewBackend(PackageManagerBackend):
    name = "homebrew"

    def __init__(self, runner=None, brew_path: str | None = None) -> None:
        super().__init__(runner=runner)
        # Do not rely only on PATH: shells and virtual environments may omit it.
        self.brew_path = brew_path or find_executable(("brew",)) or "brew"

    @staticmethod
    def _is_cask(package: str) -> bool:
        return package in _CASKS

    def is_available(self) -> bool:
        result = self.runner([self.brew_path, "--version"], timeout=10)
        return result.returncode == 0

    def install(self, formula: str) -> CommandResult:
        if self._is_cask(formula):
            return self.runner([self.brew_path, "install", "--cask", formula], timeout=1800)
        return self.runner([self.brew_path, "install", formula], timeout=1800)

    def install_version(self, package: str, version: str, archive: str | None = None) -> CommandResult:
        """Install a formula from a user-supplied versioned Homebrew Formula file.

        Homebrew has no generic exact-version cask mechanism. For formulae, a
        reviewed local .rb Formula is the reproducible version pin: the caller
        must supply a Formula whose name matches the registered package and
        whose version is the requested version.
        """
        from pathlib import Path

        if self._is_cask(package):
            return CommandResult(
                2, "",
                f"Homebrew cask {package!r} does not support a guaranteed generic exact-version install",
            )
        if not archive:
            return CommandResult(
                2, "",
                "Homebrew formula version pin requires --archive pointing to a reviewed local .rb Formula file",
            )
        formula_file = Path(archive).expanduser()
        if not formula_file.is_file() or formula_file.suffix != ".rb":
            return CommandResult(2, "", "Homebrew --archive must be an existing .rb Formula file")
        return self.runner(
            [self.brew_path, "install", str(formula_file.resolve())],
            timeout=1800,
        )


    def upgrade(self, formula: str) -> CommandResult:
        if self._is_cask(formula):
            return self.runner([self.brew_path, "upgrade", "--cask", formula], timeout=1800)
        return self.runner([self.brew_path, "upgrade", formula], timeout=1800)

    def uninstall(self, formula: str) -> CommandResult:
        if self._is_cask(formula):
            return self.runner([self.brew_path, "uninstall", "--cask", formula], timeout=600)
        return self.runner([self.brew_path, "uninstall", formula], timeout=600)

    def _info(self, formula: str) -> dict | None:
        if self._is_cask(formula):
            args = [self.brew_path, "info", "--json=v2", "--cask", formula]
            collection = "casks"
        else:
            args = [self.brew_path, "info", "--json=v2", formula]
            collection = "formulae"
        result = self.runner(args, timeout=30)
        if result.returncode != 0:
            return None
        try:
            payload = json.loads(result.stdout)
            entries = payload.get(collection, [])
            return entries[0] if entries else None
        except (json.JSONDecodeError, TypeError, IndexError):
            return None

    def installed_version(self, formula: str) -> str | None:
        if self._is_cask(formula):
            result = self.runner(
                [self.brew_path, "list", "--cask", "--versions", formula], timeout=30
            )
            if result.returncode != 0:
                return None
            # Homebrew prints: "kicad 10.0.6"
            parts = result.stdout.strip().split()
            return parts[-1] if len(parts) >= 2 else None

        info = self._info(formula)
        if not info:
            return None
        installed = info.get("installed") or []
        if not installed:
            return None
        return str(installed[0].get("version")) if installed[0].get("version") else None

    def latest_version(self, formula: str) -> str | None:
        info = self._info(formula)
        if not info:
            return None
        if self._is_cask(formula):
            version = info.get("version")
        else:
            version = info.get("versions", {}).get("stable")
        return str(version) if version else None
