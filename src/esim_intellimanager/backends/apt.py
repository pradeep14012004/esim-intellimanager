"""APT backend for Debian/Ubuntu systems."""
from __future__ import annotations

import re
from .base import CommandResult, PackageManagerBackend


class AptBackend(PackageManagerBackend):
    name = "apt"

    def __init__(self, runner=None, apt_get_path="apt-get", apt_cache_path="apt-cache",
                 dpkg_query_path="dpkg-query"):
        super().__init__(runner=runner)
        self.apt_get_path = apt_get_path
        self.apt_cache_path = apt_cache_path
        self.dpkg_query_path = dpkg_query_path

    def package_for(self, spec) -> str:
        if not spec.apt_package:
            raise ValueError(f"{spec.display_name} has no configured APT package")
        return spec.apt_package

    def is_available(self) -> bool:
        result = self.runner([self.apt_get_path, "--version"], timeout=10)
        return result.returncode == 0

    def install(self, package: str) -> CommandResult:
        return self.runner(["sudo", self.apt_get_path, "install", "-y", package], timeout=1800)

    def install_version(self, package: str, version: str, archive: str | None = None) -> CommandResult:
        if not version or version.startswith("-") or any(ch.isspace() for ch in version):
            return CommandResult(2, "", "Invalid APT version pin")
        return self.runner(["sudo", self.apt_get_path, "install", "-y", "--allow-downgrades", f"{package}={version}"], timeout=1800)


    def upgrade(self, package: str) -> CommandResult:
        return self.runner(["sudo", self.apt_get_path, "install", "--only-upgrade", "-y", package], timeout=1800)

    def uninstall(self, package: str) -> CommandResult:
        return self.runner(["sudo", self.apt_get_path, "remove", "-y", package], timeout=600)

    def installed_version(self, package: str) -> str | None:
        result = self.runner(
            [self.dpkg_query_path, "-W", "-f=${Version}", package], timeout=15
        )
        return result.stdout.strip() if result.returncode == 0 and result.stdout.strip() else None

    def latest_version(self, package: str) -> str | None:
        result = self.runner([self.apt_cache_path, "policy", package], timeout=30)
        if result.returncode != 0:
            return None
        match = re.search(r"Candidate:\s*(\S+)", result.stdout)
        return match.group(1) if match and match.group(1) != "(none)" else None
