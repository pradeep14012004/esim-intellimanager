"""Executable discovery helpers for Homebrew-managed tools."""
from __future__ import annotations

import os
import shutil
from pathlib import Path


_DEFAULT_HOMEBREW_PREFIXES = (
    "/opt/homebrew",
    "/usr/local",
    "/home/linuxbrew/.linuxbrew",
)


def homebrew_bin_dirs() -> tuple[Path, ...]:
    """Return Homebrew bin directories, preferring the configured prefix."""
    prefixes = []
    configured_prefix = os.environ.get("HOMEBREW_PREFIX")
    if configured_prefix:
        prefixes.append(configured_prefix)
    prefixes.extend(_DEFAULT_HOMEBREW_PREFIXES)

    directories = []
    seen = set()
    for prefix in prefixes:
        directory = Path(prefix).expanduser() / "bin"
        if str(directory) not in seen:
            directories.append(directory)
            seen.add(str(directory))
    return tuple(directories)


def find_executable(names: tuple[str, ...] | list[str]) -> str | None:
    """Find an executable on PATH or in standard Homebrew bin directories."""
    for name in names:
        located = shutil.which(name)
        if located:
            return str(Path(located).expanduser().resolve())

    for directory in homebrew_bin_dirs():
        for name in names:
            candidate = directory / name
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return str(candidate.resolve())
    return None
