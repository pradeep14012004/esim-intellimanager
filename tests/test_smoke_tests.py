from types import SimpleNamespace

from esim_intellimanager import cli
from esim_intellimanager.smoke_tests import SmokeResult, run_smoke_tests


class FakeManager:
    def status(self, key):
        return SimpleNamespace(
            installed=True, executable=f"/fake/{key}", error=None,
            display_name=key.title(),
        )


def test_smoke_test_all_tools_returns_four_results(monkeypatch):
    monkeypatch.setattr(
        "esim_intellimanager.smoke_tests._SMOKE_RUNNERS",
        {key: (lambda executable, work: "ok") for key in ("ngspice", "kicad", "ghdl", "verilator")},
    )
    results = run_smoke_tests(FakeManager())
    assert [item.key for item in results] == ["ngspice", "kicad", "ghdl", "verilator"]
    assert all(item.status == "PASS" for item in results)


def test_smoke_test_reports_missing_tool(monkeypatch):
    manager = FakeManager()
    manager.status = lambda key: SimpleNamespace(
        installed=False, executable=None, error=None, display_name=key.title()
    )
    results = run_smoke_tests(manager, ["ngspice"])
    assert results[0].status == "FAIL"
    assert "not detected" in results[0].message


def test_smoke_test_captures_runner_failure(monkeypatch):
    def fail(executable, work):
        raise RuntimeError("sample simulation failed")
    monkeypatch.setattr(
        "esim_intellimanager.smoke_tests._SMOKE_RUNNERS",
        {"ngspice": fail},
    )
    results = run_smoke_tests(FakeManager(), ["ngspice"])
    assert results[0].status == "FAIL"
    assert "sample simulation failed" in results[0].message


def test_smoke_test_cli_reports_results(monkeypatch, capsys):
    results = [SmokeResult("ngspice", "Ngspice", "PASS", "simulation passed")]
    monkeypatch.setattr(cli, "_manager", lambda: (FakeManager(), None))
    monkeypatch.setattr("esim_intellimanager.smoke_tests.run_smoke_tests", lambda manager, tools: results)
    assert cli.main(["smoke-test", "ngspice"]) == 0
    output = capsys.readouterr().out
    assert "[PASS] Ngspice" in output
    assert "1/1 passed" in output


def test_smoke_test_cli_returns_failure_exit_code(monkeypatch):
    results = [SmokeResult("ghdl", "GHDL", "FAIL", "missing")]
    monkeypatch.setattr(cli, "_manager", lambda: (FakeManager(), None))
    monkeypatch.setattr("esim_intellimanager.smoke_tests.run_smoke_tests", lambda manager, tools: results)
    assert cli.main(["smoke-test", "ghdl"]) == 1
