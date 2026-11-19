from pathlib import Path
from types import SimpleNamespace

from esim_intellimanager import cli
from esim_intellimanager.logging_config import default_log_path


def test_logs_command_shows_only_requested_tail(tmp_path, monkeypatch, capsys):
    log_file = tmp_path / "manager.log"
    log_file.write_text("one\ntwo\nthree\nfour\n", encoding="utf-8")
    monkeypatch.setattr(cli, "default_log_path", lambda: log_file)

    assert cli.main(["logs", "--lines", "2"]) == 0
    output = capsys.readouterr().out
    assert "three\nfour" in output
    assert "one" not in output


def test_logs_command_handles_missing_file(tmp_path, monkeypatch, capsys):
    missing = tmp_path / "missing.log"
    monkeypatch.setattr(cli, "default_log_path", lambda: missing)

    assert cli.main(["logs"]) == 0
    assert "No log file found" in capsys.readouterr().out


def test_logs_command_rejects_non_positive_line_count(capsys):
    assert cli.main(["logs", "--lines", "0"]) == 2
    assert "positive integer" in capsys.readouterr().err


def test_default_log_path_is_user_scoped(monkeypatch, tmp_path):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert default_log_path() == tmp_path / ".local/state/esim-intellimanager/manager.log"


def test_doctor_reports_missing_dependency_with_install_hint(monkeypatch, capsys):
    statuses = [
        SimpleNamespace(key="ngspice", display_name="Ngspice", installed=False,
                         version=None, executable=None, error=None),
    ]
    manager = SimpleNamespace(dependency_report=lambda: statuses)
    monkeypatch.setattr(cli, "_manager", lambda: (manager, None))

    assert cli.main(["doctor"]) == 1
    output = capsys.readouterr().out
    assert "[MISSING] Ngspice" in output
    assert "esim-manager install ngspice" in output


def test_doctor_reports_version_verification_warning(monkeypatch, capsys):
    statuses = [
        SimpleNamespace(key="kicad", display_name="KiCad", installed=True,
                         version=None, executable="/Applications/KiCad.app/Contents/MacOS/kicad-cli",
                         error="version command failed"),
    ]
    manager = SimpleNamespace(dependency_report=lambda: statuses)
    monkeypatch.setattr(cli, "_manager", lambda: (manager, None))

    assert cli.main(["doctor"]) == 1
    output = capsys.readouterr().out
    assert "[WARNING] KiCad" in output
    assert "version command failed" in output


def test_dependency_counts_and_readiness():
    statuses = [
        SimpleNamespace(installed=True, version="47", error=None),
        SimpleNamespace(installed=True, version="5.054", error=None),
        SimpleNamespace(installed=False, version=None, error=None),
        SimpleNamespace(installed=True, version=None, error="version unavailable"),
    ]
    counts = cli._dependency_counts(statuses)
    assert counts == {
        "total": 4, "installed": 3, "missing": 1,
        "warnings": 1, "verified": 2, "readiness": 50.0,
    }


def test_health_command_displays_report_and_action_required(monkeypatch, capsys):
    statuses = [
        SimpleNamespace(key="ngspice", display_name="Ngspice", installed=True,
                         version="47", executable="/opt/homebrew/bin/ngspice", error=None),
        SimpleNamespace(key="kicad", display_name="KiCad", installed=False,
                         version=None, executable=None, error=None),
    ]
    manager = SimpleNamespace(dependency_report=lambda: statuses)
    monkeypatch.setattr(cli, "_manager", lambda: (manager, None))

    assert cli.main(["health"]) == 1
    output = capsys.readouterr().out
    assert "Readiness              : 50.0%" in output
    assert "Overall status: ACTION REQUIRED" in output
    assert "esim-manager install kicad" in output


def test_health_command_healthy_when_all_dependencies_verified(monkeypatch, capsys):
    statuses = [
        SimpleNamespace(key="ngspice", display_name="Ngspice", installed=True,
                         version="47", executable="/opt/homebrew/bin/ngspice", error=None),
    ]
    manager = SimpleNamespace(dependency_report=lambda: statuses)
    monkeypatch.setattr(cli, "_manager", lambda: (manager, None))

    assert cli.main(["health"]) == 0
    output = capsys.readouterr().out
    assert "Readiness              : 100.0%" in output
    assert "Overall status: HEALTHY" in output



def test_profiles_command_lists_bundled_profiles(capsys):
    assert cli.main(["profiles"]) == 0
    output = capsys.readouterr().out
    assert "esim-prototype" in output
    assert "esim-2.6-ubuntu-24.04" in output



def test_package_version_matches_distribution_metadata():
    from importlib.metadata import version as distribution_version
    from esim_intellimanager import __version__

    assert __version__ == distribution_version("esim-intellimanager")




def test_cli_env_shell_renders_configured_exports(monkeypatch, tmp_path, capsys):
    from esim_intellimanager.config import ConfigManager
    root = tmp_path / "eSim"
    root.mkdir()
    config = ConfigManager(tmp_path / "config.json")
    config.data["esim_root"] = str(root)
    config.data["environment"] = {"NGHDL_MODE": "enabled"}
    monkeypatch.setattr(cli, "ConfigManager", lambda: config)
    assert cli.main(["env", "shell", "--shell", "bash"]) == 0
    output = capsys.readouterr().out
    assert "export ESIM_HOME=" in output
    assert "export NGHDL_MODE='enabled'" in output


def test_cli_pinned_install_passes_version_and_archive(monkeypatch):
    calls = []
    manager = SimpleNamespace(
        install_version=lambda tool, version, archive=None: calls.append((tool, version, archive)) or True
    )
    monkeypatch.setattr(cli, "_manager", lambda: (manager, None))
    assert cli.main(["install", "ghdl", "--version", "6.0.0-3", "--archive", "ghdl.pkg.tar.zst"]) == 0
    assert calls == [("ghdl", "6.0.0-3", "ghdl.pkg.tar.zst")]


def test_cli_archive_requires_version(monkeypatch, capsys):
    manager = SimpleNamespace(install=lambda tool: True)
    monkeypatch.setattr(cli, "_manager", lambda: (manager, None))
    assert cli.main(["install", "ngspice", "--archive", "ngspice.pkg.tar.zst"]) == 2
    assert "--archive requires --version" in capsys.readouterr().err
