from types import SimpleNamespace

from esim_intellimanager import cli


def _fake_manager(statuses):
    class Manager:
        def status(self, key):
            return statuses[key]
    return Manager()


def test_compat_command_reports_compatible_profile(monkeypatch, capsys):
    statuses = {
        key: SimpleNamespace(installed=True, version="1.2.0", error=None)
        for key in ("ngspice", "kicad", "ghdl", "verilator")
    }
    monkeypatch.setattr(cli, "_manager", lambda: (_fake_manager(statuses), None))
    assert cli.main(["compat"]) == 0
    output = capsys.readouterr().out
    assert "EDA Compatibility Preflight" in output
    assert "Overall compatibility: COMPATIBLE" in output
    assert "not certification" in output


def test_compat_command_returns_nonzero_for_missing_tool(monkeypatch, capsys):
    statuses = {
        key: SimpleNamespace(installed=True, version="1.2.0", error=None)
        for key in ("ngspice", "kicad", "ghdl", "verilator")
    }
    statuses["ghdl"] = SimpleNamespace(installed=False, version=None, error=None)
    monkeypatch.setattr(cli, "_manager", lambda: (_fake_manager(statuses), None))
    assert cli.main(["compat"]) == 1
    assert "[INCOMPATIBLE] GHDL" in capsys.readouterr().out


def test_compat_command_rejects_invalid_profile(monkeypatch, tmp_path, capsys):
    statuses = {
        key: SimpleNamespace(installed=True, version="1.2.0", error=None)
        for key in ("ngspice", "kicad", "ghdl", "verilator")
    }
    monkeypatch.setattr(cli, "_manager", lambda: (_fake_manager(statuses), None))
    profile = tmp_path / "invalid.json"
    profile.write_text('{"required_tools":["not-a-tool"]}', encoding="utf-8")
    assert cli.main(["compat", "--profile", str(profile)]) == 2
    assert "Unknown tools" in capsys.readouterr().err
