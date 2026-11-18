# 5–7 Minute Demonstration Script

This script is designed for the current macOS/Homebrew prototype. Use the real output from your machine; do not claim that missing tools are installed.

## Before recording

```bash
cd esim-intellimanager
source .venv/bin/activate
python -m pip check
pytest -v
```

Expected automated test result at the time of the latest developer run: **42 passed**. Re-run the tests before recording and quote the result you actually see.

## Demo flow

### 0:00–0:40 — Introduce the problem

Explain: eSim workflows depend on external EDA tools. IntelliManager provides one CLI to inspect and manage registered tools. The current prototype targets macOS using Homebrew; Linux/APT and Windows/Chocolatey adapters are future work.

### 0:40–1:20 — Show system and tool registry

```bash
esim-manager --version
esim-manager system-info
esim-manager list
```

Explain the four registered tools: Ngspice, KiCad, GHDL and Verilator.

### 1:20–2:20 — Dependency checks and health report

```bash
esim-manager doctor
esim-manager health
```

Explain that the checker locates executables, runs their configured version commands and distinguishes missing tools from version-detection warnings. Readiness is calculated from fully verified registered tools divided by the total registered tools.

If the current machine reports 2/4 tools, say so clearly. Do not present 50% as a software test failure: it is the actual host inventory. Do not edit the registry or health formula merely to inflate the percentage.

### 2:20–3:20 — Demonstrate PATH-independent discovery

```bash
env PATH=/usr/bin:/bin .venv/bin/esim-manager health
```

Explain that the program still finds Homebrew-installed Ngspice and Verilator under standard Homebrew locations even though Homebrew's bin directory is not in PATH.

### 3:20–4:20 — Show installation and update workflow

Use a tool that is already installed to show update inspection:

```bash
esim-manager check-update ngspice
```

If you choose to demonstrate a real install, use a missing tool only after reviewing the package command and confirming you want to modify the machine. Homebrew package installation requires network access and may change the host system.

### 4:20–5:10 — Configuration and logs

```bash
esim-manager config show
esim-manager config set auto-update true
esim-manager config show
esim-manager logs --lines 30
```

If you change a setting for the demo, restore it afterwards if it is not your preferred setting.

### 5:10–6:10 — Automated tests and design

```bash
pytest -v
python -m pip check
```

Briefly show the module layout: CLI, manager, registry, configuration, logging, backend interface, Homebrew backend and executable discovery.

### 6:10–6:40 — Limitations and next steps

State the limitations honestly:
- macOS/Homebrew is the implemented package backend.
- Linux and Windows backends are not implemented.
- Tool presence/version detection does not prove complete eSim compatibility.
- eSim-specific Ngspice code models and simulator integration need separate validation.

## Suggested closing statement

“eSim IntelliManager demonstrates a modular Python CLI for external EDA tool management. It supports installation workflows, version/update checks, configuration, dependency health reporting and logs through a macOS Homebrew backend. Its tests use fake package-manager runners, so the automated test suite does not install or remove software. The next steps are validating additional package types, adding Linux and Windows backends, and checking eSim-specific integration.”
