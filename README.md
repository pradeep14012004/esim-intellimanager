# eSim IntelliManager

A modular Python CLI prototype for managing external EDA tools used alongside eSim. It includes macOS/Homebrew, Debian/Ubuntu APT, and a partial Windows/Chocolatey package backend.

> **Scope:** IntelliManager detects and manages registered external tool packages. It does not certify that the complete eSim application, all simulator plugins, or every project flow is compatible with a particular OS or toolchain version.

## Task 5 requirement coverage

| Requirement | Implementation |
|---|---|
| Tool installation | Homebrew, APT and Chocolatey package commands, followed by executable verification |
| Update/upgrade | Package-manager installed/latest metadata and upgrade commands where mappings exist |
| Configuration | User JSON settings and custom executable paths |
| Dependency checker | Executable discovery, version probing, warnings and readiness report |
| UI/logging | CLI commands, console/file logs and log-tail view |
| Cross-platform | macOS/Homebrew; Debian/Ubuntu APT; partial Windows/Chocolatey (Ngspice and KiCad only) |

## Registered tools and platform package coverage

| Tool | Homebrew | Debian/Ubuntu APT | Windows Chocolatey |
|---|---|---|---|
| Ngspice | ngspice | ngspice | ngspice |
| KiCad | cask: kicad | kicad | kicad |
| GHDL | custom Docker wrapper in demonstrated setup; Homebrew cask unavailable | ghdl | No verified package mapping |
| Verilator | verilator | verilator | No verified package mapping |

APT package names are based on Ubuntu package listings. Chocolatey package mappings are limited to packages found in the community repository. Windows is therefore **partial**, not full parity. The Linux backend targets Debian/Ubuntu systems with APT; it is not a generic Linux package backend.

## GHDL Docker lifecycle

The demonstrated Mac uses a custom executable path pointing to `~/.local/bin/ghdl-docker`, which invokes GHDL 6.0.0 in Docker. IntelliManager detects the wrapper and checks its version, but the wrapper/image is externally managed and the current package lifecycle commands do not install or upgrade that image. Update the pinned image tag in the wrapper, pull that exact image with Docker, then rerun the version check and VHDL smoke test. The AMD64 image runs under emulation on Apple Silicon. This is a documented integration boundary, not native macOS GHDL support.

## Requirements

- Python 3.10+
- macOS + Homebrew, Debian/Ubuntu + APT, or Windows + Chocolatey
- Appropriate privileges for package installation (APT uses sudo; Chocolatey may require an elevated terminal)
- Docker Desktop only for the optional Docker-backed GHDL wrapper

## Setup

```bash
git clone <private-repository-url>
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` and use `py -m pip install -e ".[test]"`.

## Usage

```bash
esim-manager --version
esim-manager system-info
esim-manager list
esim-manager doctor
esim-manager health
esim-manager logs --lines 30

esim-manager install ngspice
esim-manager check-update ngspice
esim-manager upgrade ngspice
esim-manager uninstall ngspice

esim-manager config show
esim-manager config set auto-update true
esim-manager config set custom-path ghdl "$HOME/.local/bin/ghdl-docker"
```

The selected OS determines the package backend. If a tool has no verified package mapping for that backend, install/update/upgrade/uninstall is refused with a clear message. Custom executable paths are externally managed and are never modified by package-manager operations.

The health readiness percentage is the share of registered tools whose executable is found and whose version command is successfully parsed. It is a detection metric, not a measure of eSim compatibility or simulation correctness.

## Tests and CI

```bash
pytest -v
python -m pip check
```

GitHub Actions runs the unit suite on macOS, Ubuntu and Windows with Python 3.10–3.12. Tests use fake package-manager runners and do not install/remove host software. CI validates command construction and platform selection, not live installation of every package.

Latest user-provided local macOS result: **50 passed**, no broken requirements, all four executables version-detected. The newer APT/Chocolatey backend code and tests have been added after that run; do not quote 50 as the final count until rerunning on the latest commit and checking CI.

## Configuration and logs

- Configuration: `$XDG_CONFIG_HOME/esim-intellimanager/config.json`, or `~/.config/esim-intellimanager/config.json`.
- Logs: `~/.local/state/esim-intellimanager/manager.log`.
- View recent entries: `esim-manager logs --lines 30`.

## Architecture

```text
CLI
 └── ToolManager
      ├── Tool registry (per-platform package identifiers)
      ├── ConfigManager (settings/custom paths)
      ├── Logger (console + persistent file)
      └── PackageManagerBackend interface
           ├── HomebrewBackend (macOS)
           ├── AptBackend (Debian/Ubuntu)
           └── ChocolateyBackend (partial Windows mappings)
```

Subprocesses use argument arrays rather than shell command strings and have timeouts. APT installation invokes sudo and may prompt for authorization. Chocolatey installation may require an elevated PowerShell session.

## eSim compatibility boundary

Executable/version checks cannot prove that eSim-specific Ngspice code models, `ivlng`, `ghdl.cm`, Icarus Verilog integration, or a particular eSim release's version constraints are satisfied. A compatibility profile must be built from the target eSim release's actual dependency manifest/build instructions and tested against that release. Do not interpret 100% readiness as an eSim compatibility score.
