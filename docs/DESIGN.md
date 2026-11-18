# eSim IntelliManager — Design Document

## 1. Objective

A Python CLI for inventory, package installation, version/update checks, upgrades, configuration, dependency reporting and logs for external EDA tools used with eSim.

## 2. Platform support

- macOS: Homebrew backend.
- Debian/Ubuntu Linux: APT backend.
- Windows: partial Chocolatey backend; verified package mappings currently exist for Ngspice and KiCad only.
- GHDL and Verilator have no verified Chocolatey mappings in the registry and package operations are refused for them on Windows.

The APT package identifiers are mapped per tool and package commands use sudo. The Windows backend uses Chocolatey command-line operations; package installation may require an elevated shell. The backends are tested with fake runners in unit tests. Live package installation on each OS remains an integration-test task.

## 3. Requirements mapping

| Task 5 requirement | Module | Evidence |
|---|---|---|
| Installation management | manager.py, backends/* | Package-manager install with executable verification |
| Update/upgrade | manager.py, backends/* | Installed/latest metadata and package upgrade |
| Configuration | config.py | User JSON and custom executable paths |
| Dependency checker | manager.py, cli.py | Executable/version probes and health report |
| UI/logging | cli.py, logging_config.py | CLI and persistent logs |
| Cross-platform | factory.py, apt.py, chocolatey.py, homebrew.py | macOS, Debian/Ubuntu and partial Windows backends |

## 4. Components

- Registry: executable metadata and package identifiers per package ecosystem.
- Backend interface: common package operations and safe subprocess result handling.
- Homebrew backend: formula and cask operations.
- APT backend: dpkg-query/apt-cache metadata and apt-get install/upgrade/remove commands.
- Chocolatey backend: local package listing, package info, install/upgrade/uninstall.
- Discovery: configured paths, PATH and standard Homebrew locations.
- ToolManager: dispatches using the selected backend's package mapping; refuses unmapped packages and custom-path package operations.
- ConfigManager: user settings and custom paths.
- CLI: system information, list, doctor, health, package actions, config and logs.

## 5. GHDL handling

The demonstrated Mac uses an external Docker wrapper. It is discovered and version-checked but its image lifecycle is not currently managed by the package manager. The wrapper's pinned image must be updated separately and verified with a version check plus VHDL smoke test. This is an explicit external-management boundary.

## 6. eSim integration boundary

The current dependency checker probes executable presence and version output. It does not inspect the eSim installation, load simulator plugins, validate Ngspice code models, verify `ghdl.cm`, or test an eSim project. Release-specific compatibility rules cannot safely be inferred from package names or version banners. They must be sourced from the chosen eSim release's build/dependency manifest and validated by integration tests.

## 7. Safety

- Subprocesses use argument arrays and bounded timeouts.
- APT uses sudo for system package changes.
- Chocolatey operations are explicit and may need an elevated terminal.
- Unmapped platform packages and custom executable paths are not passed to package managers.
- Unit tests use fake runners; they do not modify the host.

## 8. Validation and future work

- Run GitHub Actions on macOS, Ubuntu and Windows.
- Add live install/upgrade/uninstall integration tests on disposable VMs.
- Add a first-class Docker image backend for GHDL if automated container lifecycle is required.
- Build eSim release compatibility profiles from official release dependency manifests and test actual sample designs.
- Add missing Chocolatey packages only after verifying maintained package IDs and executable paths.
