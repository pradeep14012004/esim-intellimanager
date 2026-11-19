"""Chocolatey backend for Windows; only registry-mapped packages are supported."""
from __future__ import annotations

from .base import CommandResult, PackageManagerBackend


class ChocolateyBackend(PackageManagerBackend):
    name = "chocolatey"

    def __init__(self, runner=None, choco_path="choco"):
        super().__init__(runner=runner)
        self.choco_path = choco_path

    def package_for(self, spec) -> str:
        if not spec.chocolatey_package:
            raise ValueError(
                f"{spec.display_name} has no verified Chocolatey package mapping"
            )
        return spec.chocolatey_package

    def is_available(self) -> bool:
        return self.runner([self.choco_path, "--version"], timeout=10).returncode == 0

    def install(self, package: str) -> CommandResult:
        return self.runner([self.choco_path, "install", package, "-y", "--no-progress"], timeout=1800)

    def install_version(self, package: str, version: str, archive: str | None = None) -> CommandResult:
        if not version or version.startswith("-") or any(ch.isspace() for ch in version):
            return CommandResult(2, "", "Invalid Chocolatey version pin")
        return self.runner([self.choco_path, "install", package, f"--version={version}", "-y", "--no-progress", "--allow-downgrade"], timeout=1800)


    def upgrade(self, package: str) -> CommandResult:
        return self.runner([self.choco_path, "upgrade", package, "-y", "--no-progress"], timeout=1800)

    def uninstall(self, package: str) -> CommandResult:
        return self.runner([self.choco_path, "uninstall", package, "-y", "--no-progress"], timeout=600)

    def installed_version(self, package: str) -> str | None:
        result = self.runner(
            [self.choco_path, "list", "--local-only", "--exact", "--limit-output", package],
            timeout=30,
        )
        if result.returncode != 0:
            return None
        for line in result.stdout.splitlines():
            name, sep, version = line.strip().partition("|")
            if sep and name.lower() == package.lower():
                return version
        return None

    def latest_version(self, package: str) -> str | None:
        result = self.runner(
            [self.choco_path, "info", package, "--limit-output"], timeout=60
        )
        if result.returncode != 0:
            return None
        for line in result.stdout.splitlines():
            name, sep, version = line.strip().partition("|")
            if sep and name.lower() == package.lower():
                return version
        return None
