
"""Command-line interface for eSim IntelliManager."""
from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

from . import __version__
from .config import ConfigManager, DEFAULT_CONFIG
from .logging_config import configure_logging
from .manager import ToolManager
from .registry import TOOLS, get_tool
from .backends.factory import create_backend, detect_platform


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="esim-manager",
        description="Manage external EDA tools used by eSim (macOS/Homebrew prototype).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"eSim IntelliManager {__version__}",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List installation status and versions")
    sub.add_parser("doctor", help="Check required external tools")
    sub.add_parser("system-info", help="Display operating system and architecture")

    install = sub.add_parser("install", help="Install a supported tool")
    install.add_argument("tool", choices=sorted(TOOLS))

    check = sub.add_parser("check-update", help="Check for available updates")
    check.add_argument("tool", choices=sorted(TOOLS))

    upgrade = sub.add_parser("upgrade", help="Upgrade a supported tool")
    upgrade.add_argument("tool", choices=sorted(TOOLS))

    uninstall = sub.add_parser("uninstall", help="Uninstall a supported tool")
    uninstall.add_argument("tool", choices=sorted(TOOLS))

    # Configuration commands
    config = sub.add_parser("config", help="Manage configuration")
    config_sub = config.add_subparsers(dest="config_action")

    config_sub.add_parser("show", help="Display current configuration")

    set_parser = config_sub.add_parser("set", help="Change a configuration value")
    set_parser.add_argument(
        "key",
        choices=["auto-update", "package-manager", "custom-path"],
    )
    set_parser.add_argument("values", nargs="+")

    config_sub.add_parser("reset", help="Restore default configuration")

    return parser


def _manager():
    config = ConfigManager()
    log_path = Path.home() / ".local" / "state" / "esim-intellimanager" / "manager.log"
    logger = configure_logging(log_path)
    backend = create_backend()
    return ToolManager(backend, logger, config), config


def handle_config(args, config: ConfigManager) -> int:
    action = args.config_action or "show"

    if action == "show":
        print(f"Configuration file: {config.path}")
        print("Current configuration:")
        print(__import__("json").dumps(config.data, indent=2))
        return 0

    if action == "reset":
        config.data = copy.deepcopy(DEFAULT_CONFIG)
        config.save()
        print("Configuration restored to defaults.")
        print(f"Saved to: {config.path}")
        return 0

    if action == "set":
        key = args.key
        values = args.values

        if key == "auto-update":
            if len(values) != 1 or values[0].lower() not in ("true", "false"):
                print("Use: config set auto-update true|false", file=sys.stderr)
                return 2
            config.data["auto_update"] = values[0].lower() == "true"

        elif key == "package-manager":
            if len(values) != 1 or values[0] not in ("auto", "homebrew"):
                print("Supported package managers: auto, homebrew", file=sys.stderr)
                return 2
            config.data["package_manager"] = values[0]

        elif key == "custom-path":
            if len(values) != 2:
                print(
                    "Use: config set custom-path TOOL EXECUTABLE_PATH",
                    file=sys.stderr,
                )
                return 2

            tool, executable_path = values
            if tool not in TOOLS:
                print(f"Unknown tool: {tool}", file=sys.stderr)
                return 2

            config.data.setdefault("custom_paths", {})[tool] = str(
                Path(executable_path).expanduser()
            )

        config.save()
        print(f"Updated configuration: {key}")
        print(f"Saved to: {config.path}")
        return 0

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "system-info":
        details = detect_platform()
        print("eSim IntelliManager - System Information")
        print("----------------------------------------")
        print(f"Operating System : {details['system']}")
        print(f"Architecture     : {details['architecture']}")
        print(f"Machine          : {details['machine']}")
        print(f"Support Status   : {details['support']}")
        print(f"Package Manager  : {details['package_manager']}")
        return 0

    if args.command == "config":
        try:
            config = ConfigManager()
            return handle_config(args, config)
        except (ValueError, OSError) as exc:
            print(f"Configuration error: {exc}", file=sys.stderr)
            return 1

    try:
        manager, config = _manager()
    except RuntimeError as exc:
        print(f"Unsupported environment: {exc}", file=sys.stderr)
        return 2

    if args.command in ("list", "doctor"):
        statuses = manager.inventory()

        for status in statuses:
            if status.installed:
                print(
                    f"[OK]   {status.display_name}: "
                    f"{status.version or 'installed (version unknown)'}"
                )
                if status.executable:
                    print(f"       {status.executable}")
                if status.error:
                    print(f"       Warning: {status.error}")
            else:
                print(f"[MISSING] {status.display_name}")

        if args.command == "doctor" and any(not s.installed for s in statuses):
            return 1
        return 0

    if args.command == "install":
        return 0 if manager.install(args.tool) else 1

    if args.command == "check-update":
        update = manager.check_update(args.tool)
        print(f"{get_tool(args.tool).display_name}: {update.message}")
        print(
            f"Installed: {update.installed_version or 'unknown'} | "
            f"Latest: {update.latest_version or 'unknown'}"
        )
        return 0 if update.update_available is not None else 1

    if args.command == "upgrade":
        return 0 if manager.upgrade(args.tool) else 1

    if args.command == "uninstall":
        return 0 if manager.uninstall(args.tool) else 1

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
