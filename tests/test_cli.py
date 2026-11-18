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
