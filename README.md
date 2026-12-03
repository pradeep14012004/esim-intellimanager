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

**Windows / MSYS2 note:** Install MSYS2 from [msys2.org](https://www.msys2.org/) and run the manager from its **UCRT64** terminal—not the MSYS, MinGW64, or ordinary PowerShell terminal. The backend uses UCRT64 packages and executables.

## Requirements

- Python **3.10, 3.11, or 3.12** (the versions currently covered by the CI test matrix).
- A supported package manager for tool installation: Homebrew, APT, MSYS2 UCRT64, or the limited Chocolatey fallback.

The package metadata restricts installation to Python `>=3.10,<3.13` until newer Python versions are added to the CI matrix and validated.

