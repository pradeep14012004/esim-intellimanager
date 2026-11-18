"""Shared data structures for the tool manager."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ToolSpec:
    """Metadata required to detect and manage an external EDA tool."""

    key: str
    display_name: str
    brew_formula: str
    version_args: tuple[str, ...] = ("--version",)
    version_pattern: Optional[str] = None
    category: str = "EDA"
    description: str = ""
    apt_package: Optional[str] = None
    chocolatey_package: Optional[str] = None
    msys2_package: Optional[str] = None


@dataclass(frozen=True)
class ToolStatus:
    """Snapshot of a tool's local installation state."""

    key: str
    display_name: str
    installed: bool
    version: Optional[str] = None
    executable: Optional[str] = None
    error: Optional[str] = None


@dataclass(frozen=True)
class UpdateStatus:
    """Result of checking package-manager update metadata."""

    key: str
    installed_version: Optional[str]
    latest_version: Optional[str]
    update_available: Optional[bool]
    message: str
