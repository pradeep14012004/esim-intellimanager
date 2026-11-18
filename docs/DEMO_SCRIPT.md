# 5–7 Minute Demonstration Script

## 0:00–0:40 — Introduction

eSim IntelliManager is a Python CLI prototype for external EDA tool management. It supports macOS/Homebrew, Debian/Ubuntu APT and partial Windows/Chocolatey package management.

## 0:40–1:20 — Platform and inventory

```bash
esim-manager --version
esim-manager system-info
esim-manager list
```

Explain that Windows currently has verified Chocolatey mappings for Ngspice and KiCad only. GHDL and Verilator package actions are refused where no mapping exists.

## 1:20–2:20 — Dependency and health reports

```bash
esim-manager doctor
esim-manager health
```

On the user's last tested Mac, Ngspice 47, KiCad 10.0.8, GHDL 6.0.0 and Verilator 5.054 were version-detected. That run reported 100% detection readiness. It is not a full eSim compatibility result.

## 2:20–3:10 — GHDL smoke test

Show the Docker wrapper and the VHDL analysis, elaboration and simulation command sequence. Explain that the image is externally managed; IntelliManager does not currently pull or upgrade it.

## 3:10–4:10 — Platform backend design

Show `backends/homebrew.py`, `apt.py` and `chocolatey.py`. Explain per-platform package IDs, safe argument-vector subprocess calls, and explicit refusal for unmapped packages.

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

Show the CI matrix for macOS, Ubuntu and Windows. The latest previously supplied local result was 50 passed before the new platform backend code; rerun the suite and report the actual new result.

## 6:00–6:45 — Limitations

- Windows package mapping is partial.
- GHDL Docker image lifecycle remains externally managed.
- Executable/version detection does not verify all eSim code models or project integration.
- Live package operations require testing on disposable OS environments.

## Closing

“The prototype provides one CLI and a shared manager service across three package ecosystems, with explicit support boundaries where package mappings are unavailable. Future work includes GHDL container lifecycle automation and eSim-release-specific integration checks.”
