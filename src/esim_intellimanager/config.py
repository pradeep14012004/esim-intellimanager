"""User configuration with atomic writes."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any

DEFAULT_CONFIG: dict[str, Any] = {
    "schema_version": 1,
    "package_manager": "auto",
    "preferred_tools": ["ngspice", "kicad", "ghdl", "verilator"],
    "custom_paths": {},
    "auto_update": False,
    "esim_root": None,
    "environment": {},
}


def default_config_path() -> Path:
    """Return a user-writable config location on macOS/Linux/Windows."""
    if os.name == "nt":
        root = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
    else:
        root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return root / "esim-intellimanager" / "config.json"


class ConfigManager:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or default_config_path()
        # Nested defaults (notably custom_paths and preferred_tools) must not be
        # shared between manager instances or tests/users can leak settings.
        self.data = copy.deepcopy(DEFAULT_CONFIG)
        self.load()

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return self.data
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(loaded, dict):
                raise ValueError("Configuration root must be a JSON object")
            self.data.update(loaded)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"Cannot read configuration {self.path}: {exc}") from exc
        return self.data

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            temp.write_text(json.dumps(self.data, indent=2) + "\n", encoding="utf-8")
            temp.replace(self.path)
        finally:
            if temp.exists():
                temp.unlink()
