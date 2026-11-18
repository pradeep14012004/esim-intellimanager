# 5–7 Minute Demonstration Script

## 0:00–0:40 — Introduction

eSim IntelliManager is a Python CLI for external EDA tool management. It supports macOS/Homebrew, Debian/Ubuntu APT, and Windows/MSYS2 UCRT64 for all four registered tools. A limited Chocolatey fallback is available in ordinary Windows terminals.

## 0:40–1:20 — Platform and inventory

```bash
esim-manager --version
esim-manager system-info
esim-manager list
```

On Windows, run this from the MSYS2 UCRT64 terminal. Explain that the backend uses pacman and package mappings for Ngspice, KiCad, GHDL mcode and Verilator.

## 1:20–2:20 — Dependency and health reports

```bash
esim-manager doctor
esim-manager health
```

Show executable discovery and version detection. Clarify that readiness is not full eSim compatibility.

## 2:20–3:10 — Package management

On Windows/MSYS2 UCRT64, demonstrate package lookup and (if appropriate for the demo machine) a package install or update check. Explain that pacman uses full system synchronization with `-Syu`, which can update the MSYS2 environment beyond one tool. On macOS, show Homebrew commands.

## 3:10–4:10 — Backend architecture

Show `backends/homebrew.py`, `apt.py`, `msys2.py` and `chocolatey.py`. Explain platform selection, package identifiers, safe argument-vector subprocess calls, and Chocolatey's limited fallback scope.

## 4:10–5:00 — Configuration and logs

```bash
esim-manager config show
esim-manager logs --lines 30
```

## 5:00–6:00 — Tests and CI

```bash
pytest -v
python -m pip check
```

Show the CI matrix for macOS, Ubuntu and Windows. Clarify that package-manager runners are mocked in CI; live Windows package operations are validated separately on a Windows MSYS2 UCRT64 environment.

## 6:00–6:45 — Limitations

- Live package actions still require disposable-environment integration tests.
- GHDL Docker image lifecycle on the demonstrated Mac remains externally managed.
- Executable/version detection does not verify every eSim code model or project flow.

## Closing

“The prototype provides a shared Python CLI across Homebrew, APT and MSYS2 UCRT64 package ecosystems, with explicit fallback and compatibility boundaries. Future work includes live platform integration testing and eSim-release-specific project validation.”
