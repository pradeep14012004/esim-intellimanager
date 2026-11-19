"""Backend interface and safe subprocess utility."""
from __future__ import annotations

import subprocess
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class CommandResult:
    returncode: int
    stdout: str
    stderr: str = ""


class PackageManagerBackend(ABC):
    name: str

    def __init__(self, runner=None) -> None:
        self.runner = runner or self._run

    @staticmethod
    def _run(args: Sequence[str], timeout: int = 60) -> CommandResult:
        """Run an argument vector without a shell; bound execution time."""
        try:
            result = subprocess.run(
                list(args), capture_output=True, text=True, check=False,
                timeout=timeout, encoding="utf-8", errors="replace",
            )
            return CommandResult(result.returncode, result.stdout or "", result.stderr or "")
        except FileNotFoundError as exc:
            return CommandResult(127, "", str(exc))
        except subprocess.TimeoutExpired as exc:
            return CommandResult(124, exc.stdout or "", f"Command timed out after {timeout}s")

    def package_for(self, spec) -> str:
        """Resolve a tool registry entry to this backend package identifier."""
        return spec.brew_formula

    def install_version(
        self, package: str, version: str, archive: str | None = None
    ) -> CommandResult:
        """Install an exact package version when this backend can guarantee it.

        Backends must override this method rather than silently installing the
        latest version when an exact pin was requested.
        """
        return CommandResult(
            2, "",
            f"{self.name} does not support exact-version installation for {package!r}",
        )

    def verify_installed_version(self, package: str, version: str) -> bool:
        """Return True only when package-manager metadata matches the exact pin."""
        return self.installed_version(package) == version

    @abstractmethod
    def is_available(self) -> bool: ...

    @abstractmethod
    def install(self, formula: str) -> CommandResult: ...

    @abstractmethod
    def upgrade(self, formula: str) -> CommandResult: ...

    @abstractmethod
    def installed_version(self, formula: str) -> str | None: ...

    @abstractmethod
    def latest_version(self, formula: str) -> str | None: ...

    @abstractmethod
    def uninstall(self, formula: str) -> CommandResult: ...
