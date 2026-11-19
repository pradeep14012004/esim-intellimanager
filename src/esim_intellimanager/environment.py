"""Safe shell environment export generation from user configuration."""
from __future__ import annotations

import re
from pathlib import Path

_ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_RESERVED = {"PATH", "ESIM_HOME"}


def validate_environment_name(name: str) -> bool:
    """Only allow portable environment identifiers; protect managed variables."""
    return bool(_ENV_NAME.fullmatch(name)) and name not in _RESERVED


def _bash_quote(value: str) -> str:
    return "'" + value.replace("'", "'\\''") + "'"


def _powershell_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _path_entries(config: dict) -> list[str]:
    entries: list[str] = []
    root_value = config.get("esim_root")
    if root_value:
        root = Path(str(root_value)).expanduser()
        for candidate in (root / "bin", root / "scripts", root / "nghdl" / "src"):
            if candidate.is_dir():
                entries.append(str(candidate))
    custom = config.get("custom_paths", {})
    if isinstance(custom, dict):
        for executable in custom.values():
            if executable:
                parent = str(Path(str(executable)).expanduser().parent)
                if Path(parent).is_dir() and parent not in entries:
                    entries.append(parent)
    return entries


def render_environment(config: dict, shell: str = "bash") -> str:
    """Render exports to be evaluated by the current shell.

    The child CLI cannot mutate its parent process. Users must evaluate the
    generated output in their shell, for example:
    eval "$(esim-manager env shell --shell bash)".
    """
    normalized = shell.lower()
    if normalized == "zsh":
        normalized = "bash"
    if normalized not in {"bash", "powershell"}:
        raise ValueError("Supported shells: bash, zsh, powershell")

    lines: list[str] = []
    root = config.get("esim_root")
    if root:
        value = str(Path(str(root)).expanduser())
        if any(ch in value for ch in ("\n", "\r", "\0")):
            raise ValueError("eSim root contains an invalid control character")
        if normalized == "bash":
            lines.append(f"export ESIM_HOME={_bash_quote(value)}")
        else:
            lines.append(f"$env:ESIM_HOME = {_powershell_quote(value)}")

    variables = config.get("environment", {})
    if not isinstance(variables, dict):
        raise ValueError("Configured environment must be a JSON object")
    for name, raw_value in sorted(variables.items()):
        if not validate_environment_name(str(name)):
            raise ValueError(f"Invalid or reserved environment variable name: {name!r}")
        value = str(raw_value)
        if any(ch in value for ch in ("\n", "\r", "\0")):
            raise ValueError(f"Environment variable {name} contains an invalid control character")
        if normalized == "bash":
            lines.append(f"export {name}={_bash_quote(value)}")
        else:
            lines.append(f"$env:{name} = {_powershell_quote(value)}")

    entries = _path_entries(config)
    if entries:
        separator = ";" if normalized == "powershell" else ":"
        if normalized == "bash":
            prefix = separator.join(_bash_quote(path) for path in entries)
            lines.append(f"export PATH={prefix}:\"$PATH\"")
        else:
            prefix = separator.join(entries)
            lines.append(f"$env:PATH = {_powershell_quote(prefix + separator)} + $env:PATH")

    return "\n".join(lines) if lines else "# No eSim environment settings configured."
