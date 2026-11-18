# 5–7 Minute Demonstration Script

## Demo environment

The verified demo machine is macOS Apple Silicon with Python 3.11.9 and Homebrew. The installed tools detected on that machine are Ngspice 47, KiCad 10.0.8, GHDL 6.0.0 (Docker wrapper), and Verilator 5.054.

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

For Windows, explain that the primary backend is MSYS2 UCRT64. Its package operations use pacman; `pacman -Syu` can update the whole MSYS2 environment, not only one package. Windows live package installation has not yet been independently demonstrated on this project machine.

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

## 4:05–4:50 — Compatibility preflight (prototype)\n\nRun:\n\n```bash\nesim-manager compat\nesim-manager compat --profile profiles/esim-prototype.json\n```\n\n**Say:** “The compatibility preflight checks the required tool inventory and optional version bounds from a JSON profile. The bundled profile intentionally does not invent eSim release-specific version requirements. A compatible result means the configured preflight passed; it is not full plugin or simulation-flow certification.”\n\n## 4:50–5:25 — Action and error logs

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

**Say:** “The local Mac test suite passes 61 tests, and the Python environment reports no broken requirements. GitHub Actions has also passed all nine jobs across macOS, Ubuntu and Windows with Python 3.10, 3.11 and 3.12.”

Show the latest successful workflow:
https://github.com/pradeep14012004/esim-intellimanager/actions/runs/44272255541

Clarify that CI uses mocked package-manager runners. It validates platform selection and command construction, not live installation of every EDA package.

## 6:15–7:00 — Architecture and limitations

Briefly show:

- `src/esim_intellimanager/cli.py` — CLI commands.
- `src/esim_intellimanager/manager.py` — inventory, installation, update and dependency logic.\n- `src/esim_intellimanager/compatibility.py` — profile validation and version-bound preflight.
- `src/esim_intellimanager/logging_config.py` — console and persistent file logging.
- `src/esim_intellimanager/backends/` — Homebrew, APT, MSYS2 and Chocolatey backends.

Mention these limitations accurately:

- The demonstrated Mac's GHDL Docker image lifecycle is externally managed; IntelliManager detects the configured wrapper but does not update its image.
- Windows MSYS2 backend logic is covered by CI, but live Windows package installation still needs a real MSYS2 UCRT64 integration test.
- Executable and version detection does not validate every eSim plugin, code model or complete simulation flow.

## Closing statement

“The prototype provides a single CLI for EDA tool inventory, version checks, dependency health, package management, configuration and persistent logs. It supports Homebrew on macOS, APT on Debian/Ubuntu, and MSYS2 UCRT64 on Windows, with a limited Chocolatey fallback. The automated tests pass across the three CI operating systems, while live package integration and eSim-release-specific compatibility remain areas for further validation.”
