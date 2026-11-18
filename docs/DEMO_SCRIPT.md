# 5–7 Minute Demonstration Script

This script reflects the demonstrated Apple Silicon Mac setup. Use live terminal output and distinguish package-managed tools from the custom Docker-backed GHDL executable.

## Before recording

```bash
cd ~/Downloads/esim-intellimanager
source .venv/bin/activate
git pull --ff-only origin main
python -m pip check
pytest -v
```

The latest previously supplied run reported **47 passed** and no broken Python requirements. Re-run after pulling the latest changes and quote the new result, including the custom-path regression tests.

## Demo flow

### 0:00–0:40 — Problem and objective

Explain that eSim depends on external EDA tools. IntelliManager centralizes tool inventory, installation, update checks, configuration, dependency health and logs. State clearly that the implemented package backend is macOS/Homebrew.

### 0:40–1:20 — Platform and registry

```bash
esim-manager --version
esim-manager system-info
esim-manager list
```

Show the four registered tools: Ngspice, KiCad, GHDL and Verilator.

### 1:20–2:20 — Dependency checks

```bash
esim-manager doctor
esim-manager health
```

On the last supplied host run, all four tools were detected:
- Ngspice 47
- KiCad 10.0.8
- GHDL 6.0.0 through `~/.local/bin/ghdl-docker`
- Verilator 5.054

Explain that 100% means all registered executables returned a detectable version. It is not a claim of complete eSim compatibility.

### 2:20–3:15 — Functional GHDL smoke test

```bash
cd ~/ghdl-test
ghdl-docker -a --std=08 hello.vhd
ghdl-docker -e --std=08 hello
ghdl-docker -r --std=08 hello --stop-time=1ns
```

Show the observed report line: `GHDL simulation successful!`. Explain that the wrapper mounts the current directory into a Linux AMD64 container. The test proves this sample compiles, elaborates and simulates; it does not validate the full eSim GHDL integration.

### 3:15–4:15 — Update and package workflow

```bash
esim-manager check-update ngspice
```

Explain Homebrew version metadata and upgrade support for package-managed tools. GHDL is configured as a custom executable and is intentionally reported as externally managed. IntelliManager will not run Homebrew install/upgrade/uninstall against that custom path.

Only demonstrate a real install/upgrade/uninstall if you intend to modify the Mac and have reviewed the package operation.

### 4:15–5:00 — Configuration and logs

```bash
esim-manager config show
esim-manager logs --lines 30
```

Show the custom GHDL path in the configuration.

### 5:00–6:00 — Tests and architecture

```bash
pytest -v
python -m pip check
```

Briefly explain CLI, manager, registry, config, logging, discovery and Homebrew backend. Tests use fake runners and do not install/remove host software.

### 6:00–6:40 — Limitations

- macOS/Homebrew is the only implemented package backend.
- Linux/APT and Windows/Chocolatey backends are not implemented.
- GHDL is externally managed through Docker; its lifecycle is outside IntelliManager.
- Dependency readiness is executable/version detection, not full eSim compatibility.
- eSim-specific simulator plugins and code models need further validation.

## Closing statement

“eSim IntelliManager is a modular Python CLI prototype for managing external EDA tools. It provides Homebrew installation and upgrade workflows, version checks, custom executable configuration, dependency health reporting and persistent logs. I also demonstrated a working Docker-backed GHDL VHDL smoke test. The current package backend targets macOS; Linux and Windows adapters and deeper eSim integration checks remain future work.”
