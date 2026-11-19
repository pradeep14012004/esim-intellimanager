# eSim IntelliManager — Design Document

## 1. Objective

A Python CLI for inventory, package installation, version/update checks, upgrades, configuration, dependency reporting and logs for external EDA tools used with eSim.

## 2. Platform support

- macOS: Homebrew backend.
- Debian/Ubuntu Linux: APT backend.
- Windows primary path: MSYS2 UCRT64 pacman backend with package mappings for Ngspice, KiCad, GHDL (mcode), and Verilator.
- Windows fallback: Chocolatey when pacman is unavailable; verified mappings exist for Ngspice and KiCad only.
- Other Linux distributions and package managers are not supported by the APT adapter.

For complete Windows package management, run IntelliManager from the MSYS2 UCRT64 terminal. The backend invokes pacman and expects the UCRT64 executable directory to be on PATH. MSYS2 is a rolling distribution; package versions follow its repository. Its `pacman -Syu` operation synchronizes/upgrades the MSYS2 system as a whole.

## 3. Requirements mapping

| Task 5 requirement | Module | Evidence |
|---|---|---|
| Installation management | manager.py, backends/* | Package-manager install with executable verification |
| Update/upgrade | manager.py, backends/* | Installed/latest metadata and package upgrade |
| Configuration | config.py | User JSON and custom executable paths |
| Dependency checker | manager.py, cli.py | Executable/version probes and health report |
| UI/logging | cli.py, logging_config.py | CLI and persistent logs |
| Cross-platform | factory.py, apt.py, msys2.py, chocolatey.py, homebrew.py | macOS, Debian/Ubuntu and Windows UCRT64; limited Chocolatey fallback |

## 4. Components

- Registry: executable metadata and package identifiers per package ecosystem.
- Backend interface: common package operations and safe subprocess result handling.
- Homebrew backend: formula and cask operations.
- APT backend: dpkg-query/apt-cache metadata and apt-get install/upgrade/remove commands.
- MSYS2 backend: pacman package queries, install, full system upgrade and removal for the four registered Windows packages.
- Chocolatey backend: local package listing, package info, install/upgrade/uninstall as a limited Windows fallback.
- Discovery: configured paths, PATH and standard Homebrew locations; UCRT64 tools are found through the UCRT64 PATH.
- ToolManager: dispatches using the selected backend's package mapping; refuses unmapped packages and custom-path package operations.
- ConfigManager: user settings, custom paths, eSim root and user-defined environment variables.
- Environment exporter: emits shell-safe ESIM_HOME, configured variables and existing tool/eSim path entries for Bash/zsh or PowerShell. It prints commands for the parent shell to evaluate; it does not claim a child process can mutate its parent.
- CLI: system information, list, doctor, health, compatibility preflight, package actions, config and logs.
- Compatibility preflight: validates JSON profiles, reuses executable/version probes, applies optional numeric dotted-version bounds, and evaluates declared integration checks for files, directories, commands, environment variables, Python modules, shared libraries and linked-library tables for selected binaries. It reports COMPATIBLE/INCOMPATIBLE/UNKNOWN without mutating the host.

## 5. Windows backend selection

On Windows, the factory selects MSYS2 UCRT64 when `pacman` is available on PATH; otherwise it selects Chocolatey. The MSYS2 registry mappings are:
- Ngspice: `mingw-w64-ucrt-x86_64-ngspice`
- KiCad: `mingw-w64-ucrt-x86_64-kicad`
- GHDL mcode: `mingw-w64-ucrt-x86_64-ghdl-mcode`
- Verilator: `mingw-w64-ucrt-x86_64-verilator`

These package identifiers are listed in the MSYS2 UCRT64 repository. The user must launch the manager from the MSYS2 UCRT64 environment so pacman and UCRT64 executables are available. If pacman is not found, Chocolatey fallback remains partial.

## 6. GHDL handling on the demonstrated Mac

The demonstrated Mac uses an external Docker wrapper. It is discovered and version-checked but its image lifecycle is not currently managed by the package manager. The wrapper's pinned image must be updated separately and verified with a version check plus VHDL smoke test.

## 7. eSim integration boundary

The base dependency checker probes executable presence and version output. A user-supplied compatibility profile can additionally verify declared eSim root-relative files/directories, commands, environment variables, Python modules and shared libraries. These checks are explicit rather than assuming every eSim installation has the same paths. They still do not load simulator plugins or prove that code models work; actual sample-project simulation and NGHDL co-simulation tests remain separate.

## 8. Compatibility preflight prototype

The `compat` command reads the built-in baseline profile or a user-supplied JSON profile. Required tools must be registered. Optional `min_version` and `max_version` constraints are numeric dotted versions. The built-in profile asserts tool presence and version readability only; it does not invent eSim release-specific version bounds. The result explicitly excludes plugin, code-model and project-level integration certification. See `docs/COMPATIBILITY.md`.

## 9. Safety

- Subprocesses use argument arrays and bounded timeouts.
- APT uses sudo for system package changes.
- MSYS2 uses pacman non-interactive flags; its full system upgrade can update more than the requested tool.
- Chocolatey operations are explicit and may need an elevated terminal.
- Unmapped platform packages and custom executable paths are not passed to package managers.
- Unit tests use fake runners; they do not modify the host.

## 10. Validation and future work

- Unit tests and CI cover backend command construction and platform selection.
- Run live install/upgrade/uninstall integration tests on disposable VMs for each platform.
- CI now includes a Windows runner that creates an MSYS2 UCRT64 environment, installs the four real EDA packages, removes/reinstalls Verilator through IntelliManager, and runs executable smoke checks. This is a disposable CI-runner integration test; maintain separate reports for any local Windows machine.
- Add a first-class Docker image backend for GHDL on systems where container lifecycle automation is desired.
- Build eSim release compatibility profiles from official release dependency manifests and test actual sample designs.
- Add isolated smoke-test adapters for schematic export, SPICE, VHDL, Verilog and mixed-signal integration; report these separately from version preflight.


## 11. Exact-version install behavior

The CLI accepts an exact pin with `esim-manager install TOOL --version VERSION`. APT and Chocolatey use their native exact-version selectors. MSYS2 requires `--archive` and checks that the local package archive filename matches the requested package and version before invoking pacman -U. After the operation, IntelliManager compares the package-manager installed version to the pin and also confirms that the executable can be launched and reports a version. Homebrew formulae accept a reviewed local `.rb` Formula file with a matching formula name/version; Homebrew casks (including KiCad) are explicitly unsupported for generic exact-version installation. A request is never silently downgraded to "install latest".

## 12. Environment configuration

The user can set an eSim root and explicit integration variables in per-user configuration. The exporter adds existing eSim script/NGHDL directories and configured tool executable parents to PATH, preserves the caller's existing PATH, and emits shell-appropriate quoting. The exporter generates code for the shell to evaluate; it cannot modify the parent shell process itself.

## 13. Integration dependency profiles

A JSON profile may declare checks of kind `file`, `directory`, `command`, `environment`, `python_module`, `shared_library`, or `binary_dependencies`. Relative file and directory paths resolve from the configured eSim root (or optionally the current working directory). Missing eSim root for a root-relative check is UNKNOWN, not a silent pass. Only declared dependencies are checked; the manager does not infer plugin requirements or certify full project execution.
