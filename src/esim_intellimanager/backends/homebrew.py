"""Homebrew backend for macOS."""
from __future__ import annotations

import json

from .base import CommandResult, PackageManagerBackend
from .discovery import find_executable


class HomebrewBackend(PackageManagerBackend):
    name = "homebrew"

    def __init__(self, runner=None, brew_path: str | None = None) -> None:
        super().__init__(runner=runner)
        # Do not rely only on PATH: shells and virtual environments may omit it.
        self.brew_path = brew_path or find_executable(("brew",)) or "brew"

    def is_available(self) -> bool:
        result = self.runner([self.brew_path, "--version"], timeout=10)
        return result.returncode == 0

    def install(self, formula: str) -> CommandResult:
        return self.runner([self.brew_path, "install", formula], timeout=1800)

    def upgrade(self, formula: str) -> CommandResult:
        # brew upgrade is idempotent and only upgrades when a newer formula exists.
        return self.runner([self.brew_path, "upgrade", formula], timeout=1800)

    def uninstall(self, formula: str) -> CommandResult:
        return self.runner([self.brew_path, "uninstall", formula], timeout=600)

    def _info(self, formula: str) -> dict | None:
        result = self.runner([self.brew_path, "info", "--json=v2", formula], timeout=30)
        if result.returncode != 0:
            return None
        try:
            payload = json.loads(result.stdout)
            formulae = payload.get("formulae", [])
            return formulae[0] if formulae else None
        except (json.JSONDecodeError, TypeError, IndexError):
            return None

    def installed_version(self, formula: str) -> str | None:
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
        version = info.get("versions", {}).get("stable")
        return str(version) if version else None
