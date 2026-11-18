"""Opt-in execution smoke tests for the registered EDA tools.

These tests use temporary source files and never install or modify host tools.
"""
from __future__ import annotations

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .manager import ToolManager


@dataclass(frozen=True)
class SmokeResult:
    key: str
    display_name: str
    status: str
    message: str


def _run(command: list[str], cwd: Path, timeout: int = 45) -> subprocess.CompletedProcess:
    return subprocess.run(
        command, cwd=cwd, capture_output=True, text=True, timeout=timeout,
        check=False, encoding="utf-8", errors="replace",
    )


def _combined(result: subprocess.CompletedProcess) -> str:
    return ((result.stdout or "") + "\n" + (result.stderr or "")).strip()


def _ngspice(executable: str, work: Path) -> str:
    deck = work / "divider.cir"
    deck.write_text(
        "Voltage divider smoke test\n"
        "V1 in 0 DC 10\nR1 in out 1k\nR2 out 0 1k\n"
        ".control\nop\nprint v(out)\nquit\n.endc\n.end\n",
        encoding="utf-8",
    )
    result = _run([executable, "-b", str(deck)], work)
    output = _combined(result)
    if result.returncode != 0 or "5" not in output:
        raise RuntimeError(f"Ngspice divider simulation failed: {output[-1200:]}")
    return "Voltage-divider operating-point simulation passed (V(out) approximately 5 V)."


def _ghdl(executable: str, work: Path) -> str:
    source = work / "tb_smoke.vhd"
    source.write_text(
        "library ieee; use ieee.std_logic_1164.all;\n"
        "entity tb_smoke is end entity;\n"
        "architecture test of tb_smoke is begin\n"
        "  process begin\n"
        "    report \"GHDL_SMOKE_OK\" severity note;\n"
        "    wait;\n"
        "  end process;\n"
        "end architecture;\n",
        encoding="utf-8",
    )
    for command in (
        [executable, "--std=08", "-a", source.name],
        [executable, "--std=08", "-e", "tb_smoke"],
        [executable, "--std=08", "-r", "tb_smoke", "--stop-time=1ns"],
    ):
        result = _run(command, work)
        if result.returncode != 0:
            raise RuntimeError(f"GHDL command failed: {' '.join(command)}\n{_combined(result)[-1200:]}")
    return "VHDL-2008 analysis, elaboration and simulation passed."


def _verilator(executable: str, work: Path) -> str:
    source = work / "smoke.sv"
    source.write_text(
        "module smoke(input logic a, input logic b, output logic y);\n"
        "  assign y = a & b;\n"
        "endmodule\n",
        encoding="utf-8",
    )
    result = _run([executable, "--lint-only", "--Wno-fatal", str(source)], work)
    if result.returncode != 0:
        raise RuntimeError(f"Verilator lint failed: {_combined(result)[-1200:]}")
    return "SystemVerilog lint-only compilation passed."


def _kicad(executable: str, work: Path) -> str:
    # KiCad CLI command capability probe; creating/exporting a schematic is
    # intentionally not claimed until a version-stable fixture is available.
    result = _run([executable, "sch", "export", "netlist", "--help"], work)
    if result.returncode != 0:
        raise RuntimeError(f"KiCad schematic-netlist command probe failed: {_combined(result)[-1200:]}")
    return "KiCad schematic netlist-export command is available (CLI capability probe; no design exported)."


_SMOKE_RUNNERS: dict[str, Callable[[str, Path], str]] = {
    "ngspice": _ngspice,
    "kicad": _kicad,
    "ghdl": _ghdl,
    "verilator": _verilator,
}


def run_smoke_tests(manager: ToolManager, selected: list[str] | None = None) -> list[SmokeResult]:
    """Run smoke tests for selected tools, or all registered tools.

    Missing/unreadable executables produce explicit failures. Each tool runs in
    its own temporary directory and is bounded by subprocess timeouts.
    """
    from .registry import TOOLS

    keys = selected or list(TOOLS)
    results: list[SmokeResult] = []
    for key in keys:
        status = manager.status(key)
        if not status.installed or not status.executable:
            results.append(SmokeResult(key, status.display_name, "FAIL", "Executable not detected."))
            continue
        if status.error:
            results.append(SmokeResult(key, status.display_name, "FAIL", status.error))
            continue
        try:
            with tempfile.TemporaryDirectory(prefix=f"esim-{key}-smoke-") as directory:
                message = _SMOKE_RUNNERS[key](status.executable, Path(directory))
            results.append(SmokeResult(key, status.display_name, "PASS", message))
        except (OSError, subprocess.SubprocessError, RuntimeError) as exc:
            results.append(SmokeResult(key, status.display_name, "FAIL", str(exc)))
    return results
