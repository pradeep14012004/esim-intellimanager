"""Command-line interface for eSim IntelliManager."""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

from . import __version__
from .config import ConfigManager, DEFAULT_CONFIG
from .logging_config import configure_logging, default_log_path
from .manager import ToolManager
from .registry import TOOLS, get_tool
from .backends.factory import create_backend, detect_platform


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="esim-manager",
        description="Manage external EDA tools used by eSim across supported package managers.",
    )
    parser.add_argument("--version", action="version", version=f"eSim IntelliManager {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List installation status and versions")
    sub.add_parser("doctor", help="Check required external tools and versions")
    sub.add_parser("health", help="Display dependency health and readiness report")
    compat = sub.add_parser("compat", help="Check tools against an EDA compatibility profile")
    compat.add_argument("--profile", help="Path to a JSON profile or bundled:<name>")
    sub.add_parser("profiles", help="List compatibility profiles bundled with the package")
    sub.add_parser("system-info", help="Display operating system and architecture")

    logs = sub.add_parser("logs", help="Show recent manager log entries")
    logs.add_argument("--lines", type=int, default=30, help="Number of recent lines to display (default: 30)")

    install = sub.add_parser("install", help="Install a supported tool")
    install.add_argument("tool", choices=sorted(TOOLS))
    install.add_argument("--version", help="Install and verify an exact package-manager version")
    install.add_argument("--archive", help="Local package archive (required for exact-version MSYS2 installs)")
    check = sub.add_parser("check-update", help="Check for available updates")
    check.add_argument("tool", choices=sorted(TOOLS))
    upgrade = sub.add_parser("upgrade", help="Upgrade a supported tool")
    upgrade.add_argument("tool", choices=sorted(TOOLS))
    uninstall = sub.add_parser("uninstall", help="Uninstall a supported tool")
    uninstall.add_argument("tool", choices=sorted(TOOLS))

    config = sub.add_parser("config", help="Manage configuration")
    config_sub = config.add_subparsers(dest="config_action")
    config_sub.add_parser("show", help="Display current configuration")
    set_parser = config_sub.add_parser("set", help="Change a configuration value")
    set_parser.add_argument("key", choices=["auto-update", "package-manager", "custom-path", "esim-root", "env"])
    set_parser.add_argument("values", nargs="+")
    config_sub.add_parser("reset", help="Restore default configuration")

    env = sub.add_parser("env", help="Generate shell exports for the configured eSim environment")
    env_sub = env.add_subparsers(dest="env_action", required=True)
    shell = env_sub.add_parser("shell", help="Print exports to evaluate in the current shell")
    shell.add_argument("--shell", choices=["bash", "zsh", "powershell"], default="bash")
    return parser


def _manager():
    config = ConfigManager()
    logger = configure_logging(default_log_path())
    backend = create_backend()
    return ToolManager(backend, logger, config), config


def handle_config(args, config: ConfigManager) -> int:
    action = args.config_action or "show"
    if action == "show":
        print(f"Configuration file: {config.path}")
        print("Current configuration:")
        print(json.dumps(config.data, indent=2))
        return 0
    if action == "reset":
        config.data = copy.deepcopy(DEFAULT_CONFIG)
        config.save()
        print("Configuration restored to defaults.")
        print(f"Saved to: {config.path}")
        return 0
    if action == "set":
        key, values = args.key, args.values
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
                print("Use: config set custom-path TOOL EXECUTABLE_PATH", file=sys.stderr)
                return 2
            tool, executable_path = values
            if tool not in TOOLS:
                print(f"Unknown tool: {tool}", file=sys.stderr)
                return 2
            config.data.setdefault("custom_paths", {})[tool] = str(Path(executable_path).expanduser())
        elif key == "esim-root":
            if len(values) != 1:
                print("Use: config set esim-root DIRECTORY", file=sys.stderr)
                return 2
            root = Path(values[0]).expanduser()
            if not root.is_dir():
                print(f"eSim root is not an existing directory: {root}", file=sys.stderr)
                return 2
            config.data["esim_root"] = str(root.resolve())
        elif key == "env":
            from .environment import validate_environment_name
            if len(values) != 2:
                print("Use: config set env VARIABLE VALUE", file=sys.stderr)
                return 2
            name, value = values
            if not validate_environment_name(name):
                print(f"Invalid or reserved environment variable name: {name}", file=sys.stderr)
                return 2
            if any(ch in value for ch in ("\\n", "\\r", "\\0")):
                print("Environment variable value contains an invalid control character", file=sys.stderr)
                return 2
            config.data.setdefault("environment", {})[name] = value
        config.save()
        print(f"Updated configuration: {key}")
        print(f"Saved to: {config.path}")
        return 0
    return 0


def _show_logs(lines: int) -> int:
    if lines < 1:
        print("--lines must be a positive integer", file=sys.stderr)
        return 2
    path = default_log_path()
    if not path.exists():
        print(f"No log file found at: {path}")
        return 0
    try:
        content = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        print(f"Could not read log file: {exc}", file=sys.stderr)
        return 1
    print(f"Log file: {path}")
    if not content:
        print("Log file is empty.")
        return 0
    print("\n".join(content[-lines:]))
    return 0


def _dependency_counts(statuses):
    total = len(statuses)
    installed = sum(1 for status in statuses if status.installed)
    missing = sum(1 for status in statuses if not status.installed)
    warnings = sum(
        1 for status in statuses
        if status.installed and (status.error or not status.version)
    )
    verified = total - missing - warnings
    readiness = (verified / total * 100) if total else 0.0
    return {
        "total": total,
        "installed": installed,
        "missing": missing,
        "warnings": warnings,
        "verified": verified,
        "readiness": readiness,
    }


def _show_health_report(statuses) -> int:
    counts = _dependency_counts(statuses)
    print("eSim IntelliManager - Dependency Health Report")
    print("==============================================")
    print(f"Total registered tools : {counts['total']}")
    print(f"Installed tools        : {counts['installed']}")
    print(f"Missing tools          : {counts['missing']}")
    print(f"Version warnings       : {counts['warnings']}")
    print(f"Fully verified         : {counts['verified']}")
    print(f"Readiness              : {counts['readiness']:.1f}%")
    print("\nTool details")
    print("------------")
    for status in statuses:
        if not status.installed:
            print(f"[MISSING] {status.display_name} — install with: esim-manager install {status.key}")
        elif status.error or not status.version:
            detail = status.error or "Version not detected"
            print(f"[WARNING] {status.display_name}: {detail}")
        else:
            print(f"[OK] {status.display_name}: {status.version}")
        if status.executable:
            print(f"       Executable: {status.executable}")
    if counts["missing"] or counts["warnings"]:
        print("\nOverall status: ACTION REQUIRED")
        return 1
    print("\nOverall status: HEALTHY")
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
    if args.command == "logs":
        return _show_logs(args.lines)
    if args.command == "profiles":
        from .compatibility import list_bundled_profiles, load_profile
        print("Bundled EDA compatibility profiles")
        print("===================================")
        for name in list_bundled_profiles():
            profile = load_profile(f"bundled:{name}")
            print(f"{name}: {profile['profile_name']}")
            print(f"    {profile['description']}")
        return 0
    if args.command == "compat":
        from .compatibility import evaluate_compatibility, load_profile
        try:
            manager, _config = _manager()
            profile = load_profile(args.profile)
            report = evaluate_compatibility(manager, profile)
        except ValueError as exc:
            print(f"Compatibility profile error: {exc}", file=sys.stderr)
            return 2
        print("eSim IntelliManager - EDA Compatibility Preflight")
        print("=================================================")
        print(f"Profile: {report.profile_name}")
        for item in report.items:
            print(f"[{item.status}] {item.display_name}: {item.installed_version or 'not detected'}")
            print(f"       {item.message}")
        if report.dependency_items:
            print("\\nIntegration dependency checks")
            print("-----------------------------")
            for item in report.dependency_items:
                print(f"[{item.status}] {item.display_name}")
                print(f"       {item.message}")
        print(f"\nOverall compatibility: {report.status}")
        print(f"Scope: {report.scope_note}")
        return 0 if report.status == "COMPATIBLE" else 1
    if args.command == "config":
        try:
            return handle_config(args, ConfigManager())
        except (ValueError, OSError) as exc:
            print(f"Configuration error: {exc}", file=sys.stderr)
            return 1
    if args.command == "env":
        from .environment import render_environment
        try:
            print(render_environment(ConfigManager().data, args.shell))
            return 0
        except (ValueError, OSError) as exc:
            print(f"Environment configuration error: {exc}", file=sys.stderr)
            return 1

    try:
        manager, _config = _manager()
    except RuntimeError as exc:
        print(f"Unsupported environment: {exc}", file=sys.stderr)
        return 2

    if args.command in ("list", "doctor", "health"):
        statuses = manager.dependency_report() if args.command in ("doctor", "health") else manager.inventory()
        if args.command == "health":
            return _show_health_report(statuses)
        for status in statuses:
            if not status.installed:
                if args.command == "doctor":
                    print(f"[MISSING] {status.display_name} — install with: esim-manager install {status.key}")
                else:
                    print(f"[MISSING] {status.display_name}")
                continue
            if args.command == "doctor" and status.error:
                print(f"[WARNING] {status.display_name}: {status.error}")
            elif args.command == "doctor" and not status.version:
                print(f"[WARNING] {status.display_name}: version not detected")
            else:
                print(f"[OK] {status.display_name}: {status.version or 'installed (version unknown)'}")
            if status.executable:
                print(f"       Executable: {status.executable}")
        if args.command == "doctor":
            counts = _dependency_counts(statuses)
            print(f"\nDependency check: {counts['verified']}/{counts['total']} fully verified")
            if counts["missing"]:
                missing = [s.key for s in statuses if not s.installed]
                print("Missing tools: " + ", ".join(missing))
            if counts["warnings"]:
                warnings = [s.key for s in statuses if s.installed and (s.error or not s.version)]
                print("Version/verification warnings: " + ", ".join(warnings))
            return 1 if counts["missing"] or counts["warnings"] else 0
        return 0

    if args.command == "install":
        if args.archive and not args.version:
            print("--archive requires --version", file=sys.stderr)
            return 2
        if args.version:
            return 0 if manager.install_version(args.tool, args.version, args.archive) else 1
        return 0 if manager.install(args.tool) else 1
    if args.command == "check-update":
        update = manager.check_update(args.tool)
        print(f"{get_tool(args.tool).display_name}: {update.message}")
        print(f"Installed: {update.installed_version or 'unknown'} | Latest: {update.latest_version or 'unknown'}")
        return 0 if update.update_available is not None else 1
    if args.command == "upgrade":
        return 0 if manager.upgrade(args.tool) else 1
    if args.command == "uninstall":
        return 0 if manager.uninstall(args.tool) else 1
    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
