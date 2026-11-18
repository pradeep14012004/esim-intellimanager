# eSim IntelliManager

A modular Python prototype for managing external EDA tools used alongside eSim. The first implementation targets macOS through Homebrew and is structured so additional operating-system backends can be added without changing the CLI or manager services.

> **Scope note:** this repository manages external tool packages. It does not claim that the complete eSim desktop application is officially supported on macOS. Ngspice installations from Homebrew may not include eSim's custom `d_cosim`, `ivlng`, or other code models; those must be validated against the eSim build requirements before using mixed-signal flows.

## Implemented Task 5 requirements

- **Tool installation:** installs registered tools through the operating-system package backend.
- **Update checking/upgrading:** checks installed and stable Homebrew formula versions and performs upgrades.
- **Configuration:** stores user preferences and optional custom executable paths in a user-writable JSON file.
- **Dependency checks:** reports missing registered tools and detected versions.
- **User interface and logs:** command-line commands plus console/file logs.

## Supported tools (initial registry)

| Tool | Homebrew formula | Purpose |
|---|---|---|
| Ngspice | `ngspice` | SPICE simulation |
| KiCad | `kicad` | Schematic and PCB design |
| GHDL | `ghdl` | VHDL simulation |
| Verilator | `verilator` | Verilog/SystemVerilog |

The initial platform backend is macOS/Homebrew. Linux/APT and Windows/Chocolatey backends are follow-on adapters, not claimed as implemented in this prototype.

## Requirements

- macOS
- Python 3.10 or newer
- Homebrew installed and available in `PATH`

Install Homebrew using its official instructions: <https://brew.sh/>.

## Setup

```bash
git clone <your-private-repository-url>
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
```

## Usage

```bash
esim-manager list
esim-manager doctor
esim-manager install ngspice
esim-manager check-update ngspice
esim-manager upgrade ngspice
esim-manager uninstall ngspice
esim-manager config
```

The `install`, `upgrade`, and `uninstall` commands invoke Homebrew and modify the host system. Review the command and confirm the target machine before running them. Tests use fakes and do not install packages.

## Testing

```bash
pytest
```

## Configuration and logs

- Configuration: `~/Library/Application Support/...` is not used; the default follows `XDG_CONFIG_HOME` or `~/.config/esim-intellimanager/config.json`.
- Logs: `~/.local/state/esim-intellimanager/manager.log`.

Both locations can be refined for native macOS conventions in the next iteration. No root privileges are requested by the Python program; Homebrew handles its own permission model.

## Architecture

```text
CLI
 └── ToolManager service
      ├── Registry (tool metadata)
      ├── ConfigManager (user config / custom paths)
      ├── Logger (console + file)
      └── PackageManagerBackend interface
           └── HomebrewBackend (macOS)
```

The backend receives argument vectors (never shell command strings), has execution timeouts, and exposes install, upgrade, uninstall and version metadata operations. The manager verifies installation after an install command and reports uncertainty explicitly when version metadata is unavailable.

## Safety and limitations

- Package installation requires network access and Homebrew.
- Version comparison currently compares Homebrew's stable version strings. It does not yet model semantic compatibility ranges required by specific eSim releases.
- KiCad's GUI executable and version-banner format vary; version parsing is best-effort and should be validated on the target Mac.
- A successful Homebrew package install does not prove all eSim simulation flows work. Use eSim's own toolchain checks for project-level dependencies.
