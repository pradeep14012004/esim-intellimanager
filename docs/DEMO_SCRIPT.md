# 5–7 Minute Demonstration Script

## Demo environment

The verified demo machine is macOS Apple Silicon with Python 3.11.9 and Homebrew. The production PyPI package 0.1.1 was installed successfully in a clean Python 3.11.9 virtual environment; the CLI resolved inside that environment and both `--version` and `--help` passed. Previously smoke-tested host tools were Ngspice 47, KiCad CLI 10.0.8, GHDL 6.0.0 (Docker wrapper), and Verilator 5.054. Re-run inventory before recording and show the actual output.

Start in the project directory with the virtual environment active:

```bash
cd ~/Downloads/esim-intellimanager
source .venv/bin/activate
```

## 0:00–0:35 — Introduction

**Say:** “eSim IntelliManager is a Python command-line tool for discovering and managing external EDA tools used alongside eSim. It provides a consistent interface for inventory, version checks, dependency health, package operations, configuration and logs.”

## 0:35–1:30 — Show the user interface: platform and inventory

Run:

```bash
esim-manager --version
esim-manager system-info
esim-manager list
```

**Say:** “The CLI detects the operating system, architecture and package-manager backend. The list command displays each registered EDA tool, its detected version and executable path. On this Mac, all four tools are detected.”

Expected inventory on the verified Mac:

- Ngspice 47
- KiCad 10.0.8
- GHDL 6.0.0
- Verilator 5.054

## 1:30–2:20 — Dependency checker and health summary

Run:

```bash
esim-manager doctor
esim-manager health
```

**Say:** “The doctor command checks whether each executable can be found and whether its version can be read. The health command summarizes installed, missing and unverified tools. The readiness percentage is a tool-detection metric; it does not claim full eSim compatibility.”

Expected result on the verified Mac: **4/4 fully verified**.

## 2:20–3:20 — Updates and package actions

Run:

```bash
esim-manager check-update ngspice
esim-manager install ngspice
```

**Say:** “The update check compares the installed version with package-manager metadata. The install command uses the selected backend and verifies the executable after installation. Since Ngspice is already installed on this demo machine, the manager reports that and skips a redundant installation.”

Do not run an upgrade or uninstall during a presentation unless you have a disposable test environment and have reviewed the package-manager transaction.

For Windows, explain that the primary backend is MSYS2 UCRT64. Its package operations use pacman; `pacman -Syu` can update the whole MSYS2 environment, not only one package. The live Windows CI job has successfully installed all four real EDA packages, removed and reinstalled Verilator through IntelliManager, run executable smoke checks, and passed 130 tests on a disposable GitHub Actions runner. This is not a claim of validation on a developer-owned Windows host.

## 3:20–4:05 — Configuration

Run:

```bash
esim-manager config show
```

**Say:** “Configuration is stored per user. Custom executable paths allow externally managed tools, such as the GHDL Docker wrapper on this Mac, to be discovered without pretending the package manager owns them.”

Optional, non-destructive inspection:

```bash
cat ~/.config/esim-intellimanager/config.json
```

## 4:05–4:50 — Compatibility preflight

Run:

```bash
esim-manager profiles
esim-manager compat --profile bundled:esim-prototype
```

**Say:** “The compatibility preflight checks the required tool inventory and optional version or dependency conditions declared in a JSON profile. The bundled prototype profile checks tool presence and version readability only; it does not certify eSim plugins, code models or full simulation workflows.”

## 4:50–5:25 — Action and error logs

Run:

```bash
esim-manager logs --lines 30
```

**Say:** “Actions and errors are written with timestamps and severity levels to a persistent log file. The CLI can display the latest entries, making package operations and failures easier to troubleshoot.”

Default log location:

```text
~/.local/state/esim-intellimanager/manager.log
```

If the log is empty, perform the safe already-installed Ngspice install command above, then show the log again.

## 5:25–6:15 — Automated tests and cross-platform CI

Run:

```bash
pytest -v
python -m pip check
```

**Say:** “The project’s GitHub Actions workflow passed all 11 jobs: nine OS/Python matrix jobs, package build and distribution validation, and the live Windows MSYS2 UCRT64 integration job.”

Show the successful main-branch workflow:
https://github.com/pradeep14012004/esim-intellimanager/actions/runs/44463413373

The live Windows job installed all four EDA packages, removed and reinstalled Verilator through IntelliManager, checked inventory and update metadata, ran executable smoke checks, and passed 130 tests in the UCRT64 environment. The general unit matrix uses fake package-manager runners; this separate integration job covers live Windows package operations on a disposable CI runner.

## 6:15–7:00 — Architecture and limitations

Briefly show:

- `src/esim_intellimanager/cli.py` — CLI commands.
- `src/esim_intellimanager/manager.py` — inventory, installation, update and dependency logic.\n- `src/esim_intellimanager/compatibility.py` — profile validation and version-bound preflight.
- `src/esim_intellimanager/logging_config.py` — console and persistent file logging.
- `src/esim_intellimanager/backends/` — Homebrew, APT, MSYS2 and Chocolatey backends.

Mention these limitations accurately:

- The demonstrated Mac's GHDL Docker image lifecycle is externally managed; IntelliManager detects the configured wrapper but does not update its image.
- Windows MSYS2 UCRT64 package installation/reinstallation is verified in disposable CI; developer-owned Windows host validation remains separate.
- Executable and version detection does not validate every eSim plugin, code model or complete simulation flow.

## Closing statement

“The prototype provides a single CLI for EDA tool inventory, version checks, dependency health, package management, configuration and persistent logs. It supports Homebrew on macOS, APT on Debian/Ubuntu, and MSYS2 UCRT64 on Windows, with a limited Chocolatey fallback. Cross-platform CI and live Windows UCRT64 integration pass; full eSim workflow compatibility remains outside the current certification scope.”
