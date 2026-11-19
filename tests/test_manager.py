import logging
from esim_intellimanager.backends.base import CommandResult
from esim_intellimanager.config import ConfigManager
from esim_intellimanager.manager import ToolManager, classify_package_error


class FakeBackend:
    name = "fake-homebrew"
    def __init__(self):
        self.installed = None
        self.latest = "44.0"
        self.commands = []
    def install(self, formula):
        self.commands.append(("install", formula)); self.installed = "44.0"
        return CommandResult(0, "ok")
    def upgrade(self, formula):
        self.commands.append(("upgrade", formula)); self.installed = self.latest
        return CommandResult(0, "ok")
    def uninstall(self, formula):
        self.commands.append(("uninstall", formula)); self.installed = None
        return CommandResult(0, "ok")
    def installed_version(self, formula): return self.installed
    def latest_version(self, formula): return self.latest


def test_update_available_comparison(tmp_path, monkeypatch):
    backend = FakeBackend(); backend.installed = "42.0"
    manager = ToolManager(backend, logging.getLogger("test"), ConfigManager(tmp_path / "cfg.json"))
    result = manager.check_update("ngspice")
    assert result.update_available is True
    assert result.installed_version == "42.0"
    assert result.latest_version == "44.0"


def test_tool_install_invokes_package_manager(tmp_path, monkeypatch):
    backend = FakeBackend()
    manager = ToolManager(backend, logging.getLogger("test"), ConfigManager(tmp_path / "cfg.json"))
    monkeypatch.setattr(manager, "status", lambda key: type("Status", (), {"installed": backend.installed is not None})())
    assert manager.install("ngspice") is True
    assert backend.commands == [("install", "ngspice")]


def test_unknown_tool_is_rejected(tmp_path):
    backend = FakeBackend()
    manager = ToolManager(backend, logging.getLogger("test"), ConfigManager(tmp_path / "cfg.json"))
    try:
        manager.check_update("definitely-not-a-real-tool")
    except KeyError as exc:
        assert "Supported tools" in str(exc)
    else:
        raise AssertionError("Unknown tools must be rejected")


def test_upgrade_verifies_installation(tmp_path, monkeypatch):
    from types import SimpleNamespace

    backend = FakeBackend()
    backend.installed = "42.0"
    manager = ToolManager(
        backend,
        logging.getLogger("test"),
        ConfigManager(tmp_path / "cfg.json"),
    )
    monkeypatch.setattr(
        manager,
        "status",
        lambda key: SimpleNamespace(installed=backend.installed is not None),
    )

    assert manager.upgrade("ngspice") is True
    assert backend.installed == "44.0"
    assert backend.commands == [("upgrade", "ngspice")]


def test_upgrade_fails_when_verification_fails(tmp_path, monkeypatch):
    from types import SimpleNamespace

    backend = FakeBackend()
    manager = ToolManager(
        backend,
        logging.getLogger("test"),
        ConfigManager(tmp_path / "cfg.json"),
    )
    monkeypatch.setattr(
        manager,
        "status",
        lambda key: SimpleNamespace(installed=False),
    )

    assert manager.upgrade("ngspice") is False


def test_uninstall_verifies_removal(tmp_path, monkeypatch):
    from types import SimpleNamespace

    backend = FakeBackend()
    backend.installed = "44.0"
    manager = ToolManager(
        backend,
        logging.getLogger("test"),
        ConfigManager(tmp_path / "cfg.json"),
    )
    monkeypatch.setattr(
        manager,
        "status",
        lambda key: SimpleNamespace(installed=backend.installed is not None),
    )

    assert manager.uninstall("ngspice") is True
    assert backend.installed is None
    assert backend.commands == [("uninstall", "ngspice")]


def test_uninstall_fails_if_tool_still_detected(tmp_path, monkeypatch):
    from types import SimpleNamespace

    backend = FakeBackend()
    backend.installed = "44.0"
    manager = ToolManager(
        backend,
        logging.getLogger("test"),
        ConfigManager(tmp_path / "cfg.json"),
    )
    monkeypatch.setattr(
        manager,
        "status",
        lambda key: SimpleNamespace(installed=True),
    )

    assert manager.uninstall("ngspice") is False


def test_upgrade_and_uninstall_fail_on_command_errors(tmp_path, monkeypatch):
    backend = FakeBackend()
    backend.installed = "44.0"
    manager = ToolManager(
        backend,
        logging.getLogger("test"),
        ConfigManager(tmp_path / "cfg.json"),
    )
    monkeypatch.setattr(
        backend,
        "upgrade",
        lambda formula: CommandResult(1, "", "upgrade failed"),
    )
    monkeypatch.setattr(
        backend,
        "uninstall",
        lambda formula: CommandResult(1, "", "uninstall failed"),
    )

    assert manager.upgrade("ngspice") is False
    assert manager.uninstall("ngspice") is False


def test_classifies_gatekeeper_block():
    message = (
        "Error: ghdl: Cask 'ghdl' has been disabled "
        "because it does not pass the macOS Gatekeeper check!"
    )
    category, explanation = classify_package_error(message)
    assert category == "BLOCKED BY PACKAGE SOURCE"
    assert "Gatekeeper" in explanation


def test_classifies_network_failure():
    category, explanation = classify_package_error(
        "Failed to connect to server"
    )
    assert category == "NETWORK ERROR"


def test_classifies_unknown_installation_failure():
    category, explanation = classify_package_error(
        "Some unexpected package installation error"
    )
    assert category == "INSTALLATION FAILED"


def test_resolve_executable_uses_homebrew_prefix_without_path(
    monkeypatch, tmp_path
):
    executable = tmp_path / "bin" / "ngspice"
    executable.parent.mkdir(parents=True)
    executable.write_text("#!/bin/sh\necho ngspice-47\n", encoding="utf-8")
    executable.chmod(0o755)
    monkeypatch.setenv("HOMEBREW_PREFIX", str(tmp_path))
    monkeypatch.setattr(
        "esim_intellimanager.backends.discovery.shutil.which",
        lambda name: None,
    )

    resolved = ToolManager._resolve_executable("ngspice")
    assert resolved == str(executable.resolve())


def test_windows_uses_native_ngspice_and_verilator_executables(monkeypatch):
    from esim_intellimanager import manager as manager_module

    calls = []
    monkeypatch.setattr(manager_module.sys, "platform", "win32")
    monkeypatch.setattr(
        manager_module,
        "find_executable",
        lambda names: calls.append(tuple(names)) or names[0],
    )

    assert ToolManager._resolve_executable("ngspice") == "ngspice_con"
    assert calls[-1] == ("ngspice_con", "ngspice")
    assert ToolManager._resolve_executable("verilator") == "verilator_bin"
    assert calls[-1] == ("verilator_bin", "verilator")


def test_custom_executable_path_has_priority(monkeypatch, tmp_path):
    executable = tmp_path / "custom-ngspice"
    executable.write_text("#!/bin/sh\necho ngspice-47\n", encoding="utf-8")
    executable.chmod(0o755)

    resolved = ToolManager._resolve_executable(
        "ngspice", {"ngspice": str(executable)}
    )
    assert resolved == str(executable.resolve())


def test_kicad_version_parser_accepts_plain_cli_version():
    assert ToolManager._parse_version("kicad", "10.0.6\n") == "10.0.6"


def test_classifies_curl_connection_reset_as_network_failure():
    category, explanation = classify_package_error(
        "curl: (35) Recv failure: Connection reset by peer"
    )
    assert category == "NETWORK ERROR"
    assert "network connection" in explanation.lower()



def test_custom_path_update_is_reported_as_externally_managed(tmp_path, monkeypatch):
    from types import SimpleNamespace
    config = ConfigManager(tmp_path / "cfg.json")
    config.data["custom_paths"] = {"ghdl": str(tmp_path / "ghdl-docker")}
    backend = FakeBackend()
    manager = ToolManager(backend, logging.getLogger("test"), config)
    monkeypatch.setattr(manager, "status", lambda key: SimpleNamespace(installed=True, version="6.0.0"))
    result = manager.check_update("ghdl")
    assert result.installed_version == "6.0.0"
    assert result.update_available is None
    assert "externally managed" in result.message
    assert backend.commands == []


def test_custom_path_install_upgrade_uninstall_do_not_call_package_backend(tmp_path, monkeypatch):
    from types import SimpleNamespace

    config = ConfigManager(tmp_path / "cfg.json")
    config.data["custom_paths"] = {"ghdl": str(tmp_path / "ghdl-docker")}
    backend = FakeBackend()
    manager = ToolManager(backend, logging.getLogger("test"), config)
    # The host may already have a package-managed GHDL executable. An explicit
    # custom path must still prevent this manager from modifying that package.
    monkeypatch.setattr(
        manager, "status",
        lambda key: SimpleNamespace(installed=True, version="6.0.0", error=None),
    )
    assert manager.install("ghdl") is False
    assert manager.upgrade("ghdl") is False
    assert manager.uninstall("ghdl") is False
    assert backend.commands == []

def test_kicad_version_parser_accepts_version_banner():
    assert ToolManager._parse_version("kicad", "Application: KiCad\nVersion: 10.0.8\n") == "10.0.8"


def test_kicad_version_parser_does_not_match_unrelated_library_version():
    assert ToolManager._parse_version(
        "kicad", "Qt library 6.8.2\nOpenGL 4.6\n"
    ) is None


def test_version_probe_timeout_has_clear_error(tmp_path, monkeypatch):
    import subprocess
    from types import SimpleNamespace

    executable = tmp_path / "ngspice"
    executable.write_text("#!/bin/sh\n", encoding="utf-8")
    executable.chmod(0o755)
    manager = ToolManager(
        FakeBackend(), logging.getLogger("test"),
        ConfigManager(tmp_path / "cfg.json"),
    )
    monkeypatch.setattr(manager, "_resolve_executable", lambda key, custom=None: str(executable))
    monkeypatch.setattr(
        "esim_intellimanager.manager.subprocess.run",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            subprocess.TimeoutExpired(cmd="ngspice --version", timeout=15)
        ),
    )
    status = manager.status("ngspice")
    assert status.installed is True
    assert status.version is None
    assert status.error == "Version command timed out after 15 seconds"


def test_version_probe_permission_error_has_clear_error(tmp_path, monkeypatch):
    executable = tmp_path / "ngspice"
    executable.write_text("#!/bin/sh\n", encoding="utf-8")
    executable.chmod(0o755)
    manager = ToolManager(
        FakeBackend(), logging.getLogger("test"),
        ConfigManager(tmp_path / "cfg.json"),
    )
    monkeypatch.setattr(manager, "_resolve_executable", lambda key, custom=None: str(executable))
    monkeypatch.setattr(
        "esim_intellimanager.manager.subprocess.run",
        lambda *args, **kwargs: (_ for _ in ()).throw(PermissionError("permission denied")),
    )
    status = manager.status("ngspice")
    assert status.installed is True
    assert status.error == "Permission denied while running the version command"


def test_install_version_verifies_package_pin_and_executable(tmp_path, monkeypatch):
    from types import SimpleNamespace
    backend = FakeBackend()
    config = ConfigManager(tmp_path / "config.json")
    manager = ToolManager(backend, logging.getLogger("test"), config)
    backend.install_version = lambda package, version, archive=None: (
        backend.commands.append(("install-version", package, version)) or
        setattr(backend, "installed", version) or CommandResult(0, "ok")
    )
    monkeypatch.setattr(manager, "status", lambda key: SimpleNamespace(
        installed=True, version="47", error=None
    ))
    assert manager.install_version("ngspice", "47") is True
    assert backend.commands == [("install-version", "ngspice", "47")]


def test_install_version_fails_when_package_manager_reports_different_pin(tmp_path, monkeypatch):
    from types import SimpleNamespace
    backend = FakeBackend()
    backend.install_version = lambda package, version, archive=None: CommandResult(0, "ok")
    manager = ToolManager(backend, logging.getLogger("test"), ConfigManager(tmp_path / "config.json"))
    monkeypatch.setattr(manager, "status", lambda key: SimpleNamespace(
        installed=True, version="46", error=None
    ))
    assert manager.install_version("ngspice", "47") is False


def test_install_version_refuses_custom_paths(tmp_path):
    config = ConfigManager(tmp_path / "config.json")
    config.data["custom_paths"] = {"ngspice": "/tmp/custom-ngspice"}
    backend = FakeBackend()
    backend.install_version = lambda *args, **kwargs: CommandResult(0, "ok")
    manager = ToolManager(backend, logging.getLogger("test"), config)
    assert manager.install_version("ngspice", "47") is False
