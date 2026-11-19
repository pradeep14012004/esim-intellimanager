"""MSYS2 UCRT64 package backend for Windows."""
from __future__ import annotations

from .base import CommandResult, PackageManagerBackend


class Msys2Backend(PackageManagerBackend):
    """Manage native Windows EDA binaries from the MSYS2 UCRT64 repository.

    Run IntelliManager from the MSYS2 UCRT64 terminal so pacman and the
    installed UCRT64 executables share the expected environment.
    """

    name = "msys2-ucrt64"

    def __init__(self, runner=None, pacman_path="pacman"):
        super().__init__(runner=runner)
        self.pacman_path = pacman_path

    def package_for(self, spec) -> str:
        if not spec.msys2_package:
            raise ValueError(f"{spec.display_name} has no verified MSYS2 package mapping")
        return spec.msys2_package

    def is_available(self) -> bool:
        return self.runner([self.pacman_path, "--version"], timeout=10).returncode == 0

    def install(self, package: str) -> CommandResult:
        # MSYS2 recommends full system upgrades; -Syu avoids unsupported partial upgrades.
        return self.runner(
            [self.pacman_path, "-Syu", "--noconfirm", package], timeout=3600
        )

    def install_version(self, package: str, version: str, archive: str | None = None) -> CommandResult:
        """Install an exact MSYS2 package from a user-provided local package archive."""
        from pathlib import Path
        if not archive:
            return CommandResult(2, "", "MSYS2 exact-version install requires --archive pointing to a matching .pkg.tar.zst archive")
        archive_path = Path(archive).expanduser()
        if not archive_path.is_file():
            return CommandResult(2, "", f"MSYS2 package archive does not exist: {archive_path}")
        expected_prefix = f"{package}-{version}-"
        if not archive_path.name.startswith(expected_prefix):
            return CommandResult(
                2, "",
                f"Archive filename must start with {expected_prefix!r} to match the requested package/version",
            )
        return self.runner([self.pacman_path, "-U", "--noconfirm", str(archive_path)], timeout=1800)


    def upgrade(self, package: str) -> CommandResult:
        return self.runner(
            [self.pacman_path, "-Syu", "--noconfirm", package], timeout=3600
        )

    def uninstall(self, package: str) -> CommandResult:
        return self.runner(
            [self.pacman_path, "-Rns", "--noconfirm", package], timeout=1200
        )

    def installed_version(self, package: str) -> str | None:
        result = self.runner([self.pacman_path, "-Q", package], timeout=30)
        if result.returncode != 0:
            return None
        fields = result.stdout.strip().split()
        return fields[1] if len(fields) >= 2 and fields[0] == package else None

    def latest_version(self, package: str) -> str | None:
        result = self.runner([self.pacman_path, "-Si", package], timeout=60)
        if result.returncode != 0:
            return None
        for line in result.stdout.splitlines():
            key, separator, value = line.partition(":")
            if separator and key.strip().lower() == "version":
                return value.strip() or None
        return None
