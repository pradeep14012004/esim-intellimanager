# eSim IntelliManager

[![Tests](https://github.com/pradeep14012004/esim-intellimanager/actions/workflows/tests.yml/badge.svg)](https://github.com/pradeep14012004/esim-intellimanager/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/python-3.10--3.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![PyPI](https://img.shields.io/pypi/v/esim-intellimanager)](https://pypi.org/project/esim-intellimanager/)
[![TestPyPI](https://img.shields.io/badge/TestPyPI-0.1.1-blue)](https://test.pypi.org/project/esim-intellimanager/0.1.1/)

**eSim IntelliManager** is a modular Python command-line application for discovering, installing, updating, upgrading, and removing the external Electronic Design Automation (EDA) tools commonly used alongside eSim. It provides platform-specific package-manager backends, executable/version diagnostics, persistent configuration and logs, and profile-based compatibility preflight checks.

> **Project status:** Alpha / prototype. Install the latest production release from [PyPI](https://pypi.org/project/esim-intellimanager/) with `python -m pip install esim-intellimanager`. Version `0.1.1` was independently installed from production PyPI in a clean Python 3.11.9 virtual environment on macOS Apple Silicon. See [release verification](#production-release-verification) for the checks performed.

> **Important scope boundary:** IntelliManager manages and checks registered external tools. A successful tool detection, a 100% health/readiness result, or a `COMPATIBLE` preflight result does **not** certify the complete eSim application, plugins, code models, co-simulation, or any particular project workflow.

## Contents

- [Features](#features)
- [Registered tools and platform support](#registered-tools-and-platform-support)
- [Requirements](#requirements)
- [Installation](#installation)
- [Quick start](#quick-start)
- [CLI reference](#cli-reference)
- [Configuration and custom executable paths](#configuration-and-custom-executable-paths)
- [Compatibility profiles](#compatibility-profiles)
- [Logging and diagnostics](#logging-and-diagnostics)
- [Architecture](#architecture)
- [Tests and continuous integration](#tests-and-continuous-integration)
- [Packaging and releases](#packaging-and-releases)
- [Known limitations and safety notes](#known-limitations-and-safety-notes)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Tool inventory:** discovers registered executables and reports detected versions and executable paths.
- **Package lifecycle:** install, check for updates, upgrade, and uninstall supported packages through the selected package manager.
- **Version-pinned installation:** install an exact package version through APT or Chocolatey; install an exact MSYS2 version from a matching local package archive; install Homebrew formulae from a reviewed versioned `.rb` Formula file. Homebrew casks (including KiCad) explicitly refuse arbitrary exact pins.
- **Post-operation verification:** checks whether an executable can be discovered after installation, upgrade, or removal.
- **Dependency diagnostics:** `doctor` identifies missing tools and version-probe failures; `health` reports a detection/readiness summary.
- **Compatibility preflight:** evaluates required tools, numeric version bounds, and declared integration dependencies (files, directories, commands, environment variables, Python modules, shared libraries, and linked-library tables of binaries) from JSON profiles.
- **Bundled profiles:** ships with a conservative prototype profile and an evidence-based eSim 2.6 / Ubuntu 24.04 profile.
- **Custom executable paths:** supports externally managed executables, including wrappers such as a Docker-backed GHDL command.
- **Configuration and environment setup:** stores package-manager preferences, custom executable paths, eSim root, and user-defined environment variables; generates shell exports for Bash/zsh and PowerShell.
- **Logging:** emits console messages and writes persistent logs that can be viewed through the CLI.
- **Cross-platform package backends:** Homebrew on macOS, APT on Debian/Ubuntu, MSYS2 UCRT64 on Windows, and a limited Chocolatey fallback.
- **Python distributions:** builds a wheel and source distribution; package data includes the bundled JSON profiles.

## Task 5 requirement coverage

The implementation addresses the eSim Automated Tool Manager requirements as follows:

| Requirement | Implementation and scope |
|---|---|
| External tool installation management | Installs registered tools through Homebrew, APT, MSYS2 UCRT64, or the limited Chocolatey fallback; verifies executable discovery after installation. Exact pins are supported by APT/Chocolatey and MSYS2 local archives; Homebrew refuses unsupported exact pins. |
| Update and upgrade management | Checks installed/latest package-manager version metadata where available and runs the selected backend's upgrade operation. |
| Compatibility checks | Runs profile-based required-tool and optional numeric version-bound preflight checks. This is not full eSim workflow certification. |
| Configuration management | Maintains per-user JSON settings, package-manager preference values, and custom executable paths; supports show, set, and reset commands. |
| Dependency checker / diagnostics | Discovers registered tools and probes versions; compatibility profiles can additionally check plugin files/directories, commands, environment variables, Python modules, shared libraries, and unresolved linked libraries of a selected binary. |
| CLI and logging interface | Provides command-line operations for inventory, diagnostics, package lifecycle, compatibility profiles, configuration, system details, and recent logs; writes console and persistent file logs. |
| Cross-platform operation | Provides macOS/Homebrew, Debian/Ubuntu APT, Windows/MSYS2 UCRT64, and limited Windows/Chocolatey backends with the platform coverage described below. |

The backends share a package-manager interface, while tool package identifiers are maintained in the central registry. The Windows UCRT64 backend covers all four tools; the Chocolatey fallback has verified mappings only for Ngspice and KiCad.

## Registered tools and platform support

The application currently registers four tools:

| Tool | Purpose | Homebrew (macOS) | APT (Debian/Ubuntu) | MSYS2 UCRT64 (Windows) | Chocolatey fallback (Windows) |
|---|---|---|---|---|---|
| **Ngspice** | SPICE / analog circuit simulation | `ngspice` | `ngspice` | `mingw-w64-ucrt-x86_64-ngspice` | `ngspice` |
| **KiCad** | Schematic and PCB design | `kicad` cask | `kicad` | `mingw-w64-ucrt-x86_64-kicad` | `kicad` |
| **GHDL** | VHDL simulation | `ghdl` mapping; availability depends on the configured Homebrew source | `ghdl` | `mingw-w64-ucrt-x86_64-ghdl-mcode` | No verified mapping |
| **Verilator** | Verilog / SystemVerilog compilation and simulation | `verilator` | `verilator` | `mingw-w64-ucrt-x86_64-verilator` | No verified mapping |

### Supported environments

| Operating system | Backend | Support notes |
|---|---|---|
| macOS (Apple Silicon and Intel) | Homebrew | Supported. KiCad is installed as a cask. Custom executable paths can be used for tools installed outside Homebrew. |
| Debian / Ubuntu Linux | APT | Supported. This is not a generic Linux package backend; other distributions are not currently supported. |
| Windows | MSYS2 UCRT64 | Primary Windows backend. Supports all four registered tools. Run IntelliManager from the **MSYS2 UCRT64 terminal**. |
| Windows without MSYS2 | Chocolatey | Limited fallback. Only Ngspice and KiCad have configured package mappings. |

**Windows / MSYS2 note:** Install MSYS2 from [msys2.org](https://www.msys2.org/) and run the manager from its **UCRT64** terminal—not the MSYS, MinGW64, or ordinary PowerShell terminal. The backend uses UCRT64 packages and executables. MSYS2 is a rolling distribution, so package versions follow its repository.

**Windows / Chocolatey note:** If `pacman` is not available, IntelliManager selects the Chocolatey fallback. The fallback supports Ngspice and KiCad only; GHDL and Verilator have no verified Chocolatey package mappings.

**Linux note:** Only Debian/Ubuntu-family distributions with APT are supported. The APT backend uses `sudo` for package installation, upgrade, and removal.

## Requirements

- Python **3.10, 3.11, or 3.12** (the versions currently covered by the CI test matrix).
- A supported operating system/package manager as described above.
- A terminal with access to the relevant package-manager commands.
- Administrative privileges may be required for system package operations.
- For source development and tests, install the optional `test` dependency group.

The project declares **no runtime Python package dependencies**. The package metadata restricts installation to Python `>=3.10,<3.13`, matching the CI matrix currently testing Python 3.10, 3.11, and 3.12. The range can be widened when newer Python versions are added to CI and validated.

## Installation

### Install from production PyPI

Install the latest published version:

```bash
python -m pip install --upgrade esim-intellimanager
esim-manager --version
esim-manager profiles
```

For reproducible environments, pin an exact version listed on the [production PyPI release history](https://pypi.org/project/esim-intellimanager/#history).

### Install the TestPyPI build (version 0.1.1)

TestPyPI is a separate package index for testing distribution workflows. Use a clean virtual environment and the TestPyPI index explicitly:

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install \
  --index-url https://test.pypi.org/simple/ \
  --no-deps --only-binary=:all: \
  esim-intellimanager==0.1.1
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install --index-url https://test.pypi.org/simple/ --no-deps --only-binary=:all: esim-intellimanager==0.1.1
```

The `--no-deps` option is appropriate because the package currently has no runtime dependencies. Do not combine TestPyPI and production PyPI using `--extra-index-url`. TestPyPI has a separate account and token system; publishing credentials must be kept private.

- [View eSim IntelliManager 0.1.1 on TestPyPI](https://test.pypi.org/project/esim-intellimanager/0.1.1/)
- [TestPyPI account registration](https://test.pypi.org/account/register/)
- [TestPyPI API token management](https://test.pypi.org/manage/account/#api-tokens)

**Production PyPI:** The production project is published. For a fresh installation, use `python -m pip install esim-intellimanager`. To reproduce a specific environment, pin a version shown in the PyPI release history.

### Install from the GitHub source repository

Clone the private repository (your GitHub account must have collaborator access):

```bash
git clone https://github.com/pradeep14012004/esim-intellimanager.git
cd esim-intellimanager
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
```

**Windows PowerShell (Chocolatey fallback)**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

**Windows MSYS2 UCRT64**

1. Install [MSYS2](https://www.msys2.org/), then open the **MSYS2 UCRT64** terminal.
2. Update MSYS2. If the terminal closes during the core update, reopen UCRT64 and repeat until the update completes:

   ```bash
   pacman -Syu
   ```

3. Install Python and pip if needed:

   ```bash
   pacman -S --needed mingw-w64-ucrt-x86_64-python mingw-w64-ucrt-x86_64-python-pip
   ```

4. Clone the repository and install:

   ```bash
   git clone https://github.com/pradeep14012004/esim-intellimanager.git
   cd esim-intellimanager
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   python -m pip install -e '.[test]'
   ```

## Quick start

After installation, run:

```bash
esim-manager --version
esim-manager system-info
esim-manager list
esim-manager doctor
esim-manager health
esim-manager profiles
esim-manager compat --profile bundled:esim-prototype
```

`doctor` checks whether each registered executable can be found and its version can be read. A machine without all four tools installed may show missing-tool warnings; this does not mean the Python package installation failed.

## CLI reference

Run `esim-manager --help` for the command summary and `esim-manager COMMAND --help` for command-specific options.

| Command | Description |
|---|---|
| `esim-manager --version` | Print the installed IntelliManager version. |
| `esim-manager system-info` | Show OS, architecture, support status, and selected package-manager backend. |
| `esim-manager list` | List registered tools, installation status, and detected versions. |
| `esim-manager doctor` | Check all registered tools and report missing executables or version-probe warnings. Returns a non-zero status when checks need attention. |
| `esim-manager health` | Display the dependency health/readiness report. |
| `esim-manager install TOOL` | Install one registered tool using the selected backend. |
| `esim-manager install TOOL --version VERSION` | Install a package-manager version pin where supported. |
| `esim-manager install ghdl --version 6.0.0-3 --archive ./mingw-w64-ucrt-x86_64-ghdl-mcode-6.0.0-3-any.pkg.tar.zst` | Install a matching local MSYS2 package archive and verify the installed package version. |
| `esim-manager env shell --shell bash` | Print environment exports to evaluate in Bash/zsh. PowerShell is also supported. |
| `esim-manager check-update TOOL` | Compare installed/latest package-manager version metadata when available. |
| `esim-manager upgrade TOOL` | Upgrade one package-managed tool. |
| `esim-manager uninstall TOOL` | Remove one package-managed tool. |
| `esim-manager profiles` | List compatibility profiles bundled with the installed package. |
| `esim-manager compat [--profile PROFILE]` | Run a compatibility preflight using the default, bundled, or user-supplied JSON profile. |
| `esim-manager logs [--lines N]` | Show recent manager log entries (default: 30). |
| `esim-manager config show` | Display the current configuration and its file path. |
| `esim-manager config set auto-update true` | Set the stored auto-update preference to true or false. |
| `esim-manager config set package-manager auto` | Set the accepted package-manager preference (`auto` or `homebrew`). |
| `esim-manager config set custom-path TOOL PATH` | Register an externally managed executable path for one tool. |
| `esim-manager config set esim-root DIRECTORY` | Set the actual eSim installation/source root. |
| `esim-manager config set env NAME VALUE` | Add a user-defined eSim integration environment variable. |
| `esim-manager config reset` | Restore default configuration values. |

The registered tool keys are `ngspice`, `kicad`, `ghdl`, and `verilator`.

### Common examples

```bash
# Inspect the host and installed tools
esim-manager system-info
esim-manager list
esim-manager doctor

# Install, check, update, and remove tools
esim-manager install ngspice
esim-manager check-update ngspice
esim-manager upgrade ngspice
esim-manager uninstall ngspice

# View recent log records
esim-manager logs --lines 50

# Show and edit configuration
esim-manager config show
esim-manager config set auto-update false
esim-manager config set custom-path ghdl "$HOME/.local/bin/ghdl-docker"

# List and run bundled compatibility profiles
esim-manager profiles
esim-manager compat --profile bundled:esim-prototype
esim-manager compat --profile bundled:esim-2.6-ubuntu-24.04
```

Package operations can change system software. Review package-manager prompts and package names before confirming an operation. Exact-version installation is intentionally not emulated when a package source cannot provide it: Homebrew formulae require a reviewed local `.rb` Formula file and casks return an explicit unsupported result; MSYS2 requires a local archive whose filename matches the requested package and version.

## Configuration and custom executable paths

The default configuration file is:

- **macOS / Linux:** `$XDG_CONFIG_HOME/esim-intellimanager/config.json`, or `~/.config/esim-intellimanager/config.json` when `XDG_CONFIG_HOME` is not set.
- **Windows:** `%APPDATA%\esim-intellimanager\config.json`.

The configuration stores the schema version, package-manager preference, preferred tool list, custom executable paths, and auto-update preference. Use `esim-manager config show` to inspect the active configuration and `esim-manager config reset` to restore defaults.

### Custom paths

A custom path is useful when a tool is installed outside the package manager or exposed through a wrapper. Example:

```bash
esim-manager config set custom-path ghdl "$HOME/.local/bin/ghdl-docker"
esim-manager doctor
```

Custom executable paths are **externally managed**. IntelliManager can discover the executable and query its version, but package-manager install/upgrade/uninstall operations do not manage the external executable or its container/image. When a custom path is configured, the manager refuses package lifecycle operations for that tool rather than modifying an unrelated installation.

For a Docker-backed wrapper such as `ghdl-docker`, Docker Desktop/the Docker daemon and the wrapper image must be maintained separately. The wrapper's version check will fail if the Docker daemon is not running.

## Compatibility profiles

Compatibility preflight is a profile-based check layered on top of executable discovery and version probing. It does not install, update, or alter tools.

List profiles included in the installed package:

```bash
esim-manager profiles
```

The following profiles are bundled:

| Profile identifier | Scope | Checks |
|---|---|---|
| `bundled:esim-prototype` | General prototype baseline | Requires Ngspice, KiCad, GHDL, and Verilator to be found and return parseable versions. No release-specific version limits are asserted. |
| `bundled:esim-2.6-ubuntu-24.04` | FOSSEE/eSim 2.6 installer on Ubuntu 24.04 only | Checks the specific version constraints documented in [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md). It must not be generalized to other operating systems or Ubuntu releases. |

Run a bundled profile:

```bash
esim-manager compat --profile bundled:esim-prototype
esim-manager compat --profile bundled:esim-2.6-ubuntu-24.04
```

Run a custom JSON profile:

```bash
esim-manager compat --profile ./my-compatibility-profile.json
```

### Custom profile format

```json
{
  "profile_name": "My local EDA environment",
  "description": "Locally verified version expectations",
  "required_tools": ["ngspice", "kicad", "ghdl", "verilator"],
  "version_constraints": {
    "ngspice": {
      "min_version": "45.2",
      "max_version": "47.0"
    },
    "kicad": {
      "min_version": "9"
    }
  }
}
```

The bounds above illustrate the JSON format only; they are not universal eSim requirements. Add bounds only after verifying them against the exact eSim release and target OS dependency manifest.

Supported constraints are `min_version` and `max_version`, expressed as complete numeric dotted versions (for example, `1.2` or `1.2.0`). Numeric components are compared numerically, and missing trailing components are treated as zero. Prefixes, suffixes, pre-release labels, and vendor-specific version ordering are not implemented. If a detected version cannot be compared safely, the result is `UNKNOWN` rather than an assumed pass.

### Compatibility result meanings

- **COMPATIBLE:** every required tool was found and its version was parsed; every configured bound passed. With no bounds configured, this means presence/version preflight only.
- **INCOMPATIBLE:** at least one required tool is missing or a configured version bound failed.
- **UNKNOWN:** a tool was found but its version could not be read or compared reliably.

The compatibility command returns exit code **0** for `COMPATIBLE`, **1** for `INCOMPATIBLE` or `UNKNOWN`, and **2** for an invalid or unreadable profile.

### eSim 2.6 / Ubuntu 24.04 profile: what it does and does not prove

The bundled profile is based on the FOSSEE/eSim v2.6 Ubuntu 24.04 installer evidence documented in [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md). Its version checks encode:

- **Ngspice 45.2:** exact version pin associated with the installer's custom NGHDL simulator source; this is not a general compatibility range for arbitrary system Ngspice builds.
- **KiCad 9 or newer:** the installer sets a minimum major version of 9.
- **Verilator 5 or newer:** the installer states that the supported APT toolchain requires Verilator 5 or newer.
- **GHDL:** required for discovery/version reporting, but no numeric version bound is asserted. The installer expects an LLVM or GCC backend (not mcode) and performs a compile check; IntelliManager's current preflight does not test the backend or compile capability.

The checker cannot distinguish the custom NGHDL Ngspice source from a system build with the same version, validate the GHDL backend, inspect NGHDL code models, or run a full eSim co-simulation. Use this profile only on Ubuntu 24.04 and treat it as a version preflight—not eSim certification.

For the complete profile evidence, result semantics, and limitations, see [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## Logging and diagnostics

- **Log file:** `~/.local/state/esim-intellimanager/manager.log`.
- **View the last 30 lines:** `esim-manager logs`.
- **View a different number of lines:** `esim-manager logs --lines 100`.
- **Executable/version diagnostics:** `esim-manager doctor`.
- **Health summary:** `esim-manager health`.

The health readiness percentage is the proportion of registered tools whose executable is found and whose version command is successfully parsed. It is a discovery/diagnostic metric—not a measure of eSim compatibility, simulator correctness, or successful project execution.

Version output is read from standard output and standard error. When a version command cannot be run or parsed, the diagnostic reports a warning/unknown state rather than treating a discovered executable as fully verified.

## Architecture

The application separates command-line handling, tool lifecycle services, compatibility checks, configuration, logging, and platform package-manager adapters.

```text
esim-manager CLI
      |
      v
  ToolManager -------------------- Compatibility preflight
      |                                  |
      |                                  +-- JSON profile validation
      |                                  +-- numeric dotted-version checks
      |
      +-- Tool registry
      |     +-- Ngspice
      |     +-- KiCad
      |     +-- GHDL
      |     +-- Verilator
      |
      +-- PackageManagerBackend interface
      |     +-- HomebrewBackend (macOS)
      |     +-- AptBackend (Debian/Ubuntu)
      |     +-- Msys2Backend (Windows UCRT64)
      |     +-- ChocolateyBackend (limited fallback)
      |
      +-- ConfigManager (per-user JSON settings)
      +-- Logger (console + persistent file)
      +-- Executable discovery and version probing
```

Subprocess calls use argument arrays rather than shell command strings and apply operation-specific timeouts. The APT backend invokes `sudo`. MSYS2 and Chocolatey operations may require an appropriately privileged terminal.

## Tests and continuous integration

Run the test suite locally from the repository root:

```bash
python -m pip install -e '.[test]'
pytest -v
python -m pip check
```

The GitHub Actions workflow runs a matrix of **macOS, Ubuntu, and Windows** against Python **3.10, 3.11, and 3.12**, followed by a package build/validation job.

The CI package job:

1. Builds a wheel and source distribution.
2. Runs `python -m twine check dist/*`.
3. Installs the built wheel.
4. Verifies the installed CLI entry point and bundled compatibility profile resources.
5. Runs `python -m pip check`.
6. Uploads the wheel and source distribution as workflow artifacts.

**CI scope:** Unit tests use fake package-manager command runners and do not install, upgrade, or remove host EDA software. CI validates backend command construction, platform selection, and package installation/resource loading. It does not prove that every package can be installed live on every supported operating system. The macOS CI jobs use the repository's configured self-hosted macOS ARM64 runner; Linux and Windows jobs use GitHub-hosted runners.

For a live environment check, run the commands below on the target machine and retain the output when reporting a platform-specific issue:

```bash
esim-manager system-info
esim-manager list
esim-manager doctor
esim-manager compat
python -m pip check
```

## Packaging and releases

The package metadata is defined in `pyproject.toml`:

- Distribution name: `esim-intellimanager`
- Import package: `esim_intellimanager`
- CLI executable: `esim-manager`
- Current project version: `0.1.1`
- Python requirement: `>=3.10,<3.13`
- Runtime dependencies: none
- Optional test dependency: `pytest>=8.0`
- License: MIT

The wheel includes the bundled JSON profile data. The project builds both a wheel (`.whl`) and source distribution (`.tar.gz`).

### Production release verification

- [Production PyPI distribution 0.1.1](https://pypi.org/project/esim-intellimanager/0.1.1/) — the wheel and source distribution were accepted by PyPI; the wheel was independently installed in a clean Python 3.11.9 virtual environment on macOS Apple Silicon.
- Version 0.1.1 clean-install smoke test: PyPI listed 0.1.1 as the latest version; installation and `pip show` succeeded; `esim-manager` resolved inside the virtual environment; `--version` and `--help` both worked.
- [TestPyPI distribution 0.1.0](https://test.pypi.org/project/esim-intellimanager/0.1.0/) — the wheel and source distribution were uploaded and the wheel was installed in a separate clean environment.
- Version 0.1.0 baseline package checks passed: CLI version and profile listing, system information, all four tool detections, `doctor`, `health`, the `esim-prototype` compatibility preflight, configuration persistence, and `python -m pip check`.
- Live host-tool checks: Ngspice 47 ran a DC voltage-divider operating-point test and returned 5.000 V; Verilator 5.054 completed `--lint-only --Wall` on a small SystemVerilog module; KiCad CLI 10.0.8 returned its version.
- GHDL 6.0.0 is exposed through a Docker wrapper (`ghdl/ghdl:6.0.0-llvm-ubuntu-24.04`). The wrapper's version query passed. A VHDL compile-and-simulate test remains separate and is not claimed as complete.
- The `esim-prototype` profile verifies executable discovery and version parsing only; it is not full eSim integration certification.

### Build distributions locally

From the repository root:

```bash
python -m pip install --upgrade build twine
python -m build
python -m twine check dist/*
```

For the full TestPyPI upload, clean-install test, and production publishing checklist, see [docs/PYPI_RELEASE.md](docs/PYPI_RELEASE.md). Never put a PyPI/TestPyPI API token in source control, issue comments, CI logs, or chat.

## Known limitations and safety notes

- IntelliManager manages the four tools in its registry; it is not a complete eSim installer or project orchestrator.
- A detected executable/version does not prove that eSim can load the tool, its plugins, code models, or simulator integrations.
- The current checks do not validate eSim-specific components such as `ivlng`, `ghdl.cm`, Icarus Verilog integration, NGHDL custom code models, or complete SPICE/VHDL/Verilog co-simulation workflows.
- The eSim 2.6 profile is scoped only to Ubuntu 24.04 and checks version strings; it does not execute the installer or integration tests.
- Custom paths are externally managed; IntelliManager does not update the underlying wrapper, Docker image, or external installation.
- Windows MSYS2 operations use `pacman -Syu`, which performs a full MSYS2 system synchronization/upgrade rather than an isolated package-only upgrade. Review the package manager's changes.
- The Chocolatey fallback supports only Ngspice and KiCad.
- APT operations use `sudo`; package installation and removal can modify system software.
- Version parsing and numeric dotted-version comparison do not implement semantic-version pre-release ordering or vendor-specific version semantics.
- A successful `doctor` or `health` result is not a compatibility or simulation-correctness guarantee.

## Troubleshooting

| Symptom | What to check |
|---|---|
| `Unsupported environment` on Linux | The current APT backend supports Debian/Ubuntu-family distributions only. |
| Windows reports Chocolatey / partial support | Run the manager from the MSYS2 **UCRT64** terminal if you intend to use the all-tools MSYS2 backend. |
| GHDL wrapper reports Docker daemon unavailable | Start Docker Desktop and wait for the engine to be running, then retry the wrapper's `--version` command and `esim-manager doctor`. |
| A tool is found but its version is unknown | Run the configured executable's version command directly; inspect permissions, wrapper dependencies, and stdout/stderr output. |
| Install/upgrade/uninstall is refused for one tool | Check whether a custom executable path is configured. Custom paths are deliberately excluded from package-manager lifecycle operations. |
| Compatibility returns `UNKNOWN` | The version command may have failed, or its output may not be safely comparable to the configured numeric bounds. |
| MSYS2 update closes the terminal | Reopen MSYS2 UCRT64 and rerun `pacman -Syu` until the system update completes. |

## Contributing

Issues and pull requests are welcome. Before submitting a change:

1. Create a focused branch.
2. Install the project and test dependencies with `python -m pip install -e '.[test]'`.
3. Run `pytest -v` and `python -m pip check`.
4. For packaging changes, run `python -m build` and `python -m twine check dist/*`.
5. Update the README or the relevant documentation when behavior, platform mappings, compatibility evidence, or release steps change.

Please do not add eSim version bounds unless they are backed by the exact target release's dependency documentation or installer and clearly scoped to the platform/release that the evidence covers.

## License

This project is distributed under the [MIT License](LICENSE).
