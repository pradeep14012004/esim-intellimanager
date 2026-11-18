# eSim IntelliManager

A modular Python prototype for managing external EDA tools used alongside eSim. The first implementation targets macOS through Homebrew and is structured so additional operating-system backends can be added without changing the CLI or manager services.

> **Scope note:** this repository manages external tool packages. It does not claim that the complete eSim desktop application is officially supported on macOS. Ngspice installations from Homebrew may not include eSim's custom d_cosim, ivlng, or other code models; those must be validated against the eSim build requirements before using mixed-signal flows.

## Implemented Task 5 requirements

- **Tool installation:** installs registered tools through the operating-system package backend and verifies the executable afterwards.
- **Update checking/upgrading:** checks installed and stable Homebrew formula versions and performs upgrades.
- **Configuration:** stores user preferences and optional custom executable paths in a user-writable JSON file.
- **Dependency checks:** doctor checks each registered tool's executable and version. health provides installed/missing/warning counts and a readiness percentage.
- **User interface and logs:** CLI commands plus console/file logs; logs displays the most recent log entries.

## Supported tools (initial registry)

| Tool | Homebrew package | Purpose |
|---|---|---|
| Ngspice | ngspice | SPICE simulation |
| KiCad | cask: kicad | Schematic and PCB design |
| GHDL | ghdl | VHDL simulation |
| Verilator | verilator | Verilog/SystemVerilog |

The initial platform backend is macOS/Homebrew. KiCad is installed as a cask; Ngspice and Verilator are formulae. GHDL is currently unavailable as a Homebrew cask because its cask was disabled by Homebrew security policy, so install it from an upstream release and configure its executable path. Linux/APT and Windows/Chocolatey backends are follow-on adapters, not claimed as implemented in this prototype.

## Requirements

- macOS
- Python 3.10 or newer
- Homebrew installed

The manager searches for Homebrew on PATH and also checks standard installation prefixes, including /opt/homebrew/bin (Apple Silicon) and /usr/local/bin (Intel macOS). This allows tool detection and package-manager commands to work in shells or virtual environments whose PATH omits Homebrew. A custom HOMEBREW_PREFIX is also respected.

Install Homebrew using its official instructions: https://brew.sh/.

## Setup

~~~bash
git clone <your-private-repository-url>
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
~~~

## Usage

~~~bash
esim-manager list
esim-manager doctor
esim-manager health
esim-manager logs
esim-manager logs --lines 100
esim-manager install ngspice
esim-manager check-update ngspice
esim-manager upgrade ngspice
esim-manager config show
esim-manager config set auto-update true
~~~

The health command reports the total registered tools, installed tools, missing tools, version warnings, fully verified tools and a readiness percentage. Readiness is the percentage of registered tools that are both installed and have a detectable version. A missing tool or version warning produces ACTION REQUIRED and exit code 1; all verified tools produce HEALTHY and exit code 0.

To uninstall a tool, run esim-manager uninstall <tool>. The install, upgrade, and uninstall commands invoke Homebrew and modify the host system. Review the command and confirm the target machine before running them. Tests use fakes and do not install packages.

## Testing

~~~bash
pytest -v
python -m pip check
~~~

## Configuration and logs

- Configuration: $XDG_CONFIG_HOME/esim-intellimanager/config.json, or ~/.config/esim-intellimanager/config.json when XDG_CONFIG_HOME is not set.
- Logs: ~/.local/state/esim-intellimanager/manager.log.
- View recent log entries with esim-manager logs --lines 30.

No root privileges are requested by the Python program; Homebrew handles its own permission model.

## Architecture

~~~text
CLI
 └── ToolManager service
      ├── Registry (tool metadata)
      ├── ConfigManager (user config / custom paths)
      ├── Logger (console + file)
      └── PackageManagerBackend interface
           └── HomebrewBackend (macOS)
~~~

The backend receives argument vectors (never shell command strings), has execution timeouts, and exposes install, upgrade, uninstall and version metadata operations. It handles KiCad using Homebrew cask-specific commands and formula tools using standard formula commands. The manager verifies installation after a package-manager command. The dependency checker verifies executable discovery and version-command output; discovery checks configured custom paths, PATH, and standard Homebrew bin directories. The health report summarizes this information without guessing unknown versions.

## Safety and limitations

- Package installation requires network access and Homebrew.
- Dependency checking covers the four tools in the registry; it is not a transitive Python/system-library resolver and does not validate eSim-specific plugins or code models.
- Readiness measures tool presence and version detection, not complete eSim compatibility or simulation correctness.
- Version comparison currently compares Homebrew's stable version strings. It does not yet model semantic compatibility ranges required by specific eSim releases.
- KiCad's GUI executable and version-banner format vary; version parsing is best-effort and should be validated on the target Mac.
- A successful Homebrew package install does not prove all eSim simulation flows work. Use eSim's own toolchain checks for project-level dependencies.
