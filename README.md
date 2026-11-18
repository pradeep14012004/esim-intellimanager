# eSim IntelliManager

A modular Python CLI prototype for managing external EDA tools used alongside eSim. The implemented package-management backend targets **macOS with Homebrew**. The design separates the CLI, tool registry, manager service, configuration, logging, executable discovery and package-manager backend.

> **Scope:** This project manages external tool packages and checks executable/version availability. It does not claim that the complete eSim desktop application or every eSim simulation flow is validated on macOS. Homebrew Ngspice may not include eSim-specific code models such as `d_cosim` or `ivlng`.

## Task 5 requirement coverage

| Requirement | Implementation |
|---|---|
| Tool installation | Homebrew install workflows for registered formulae/casks, followed by executable verification |
| Update/upgrade | Homebrew installed/latest version checks and package upgrades for Homebrew-managed tools |
| Configuration | User JSON settings and custom executable paths |
| Dependency checker | Executable discovery, version probing, warnings and readiness report |
| UI and logs | CLI commands, console/file logs and log-tail command |
| Cross-platform | Platform identification; Linux/APT and Windows/Chocolatey package backends are not implemented |

## Registered tools

| Tool | Package source | Purpose |
|---|---|---|
| Ngspice | Homebrew formula `ngspice` | SPICE simulation |
| KiCad | Homebrew cask `kicad` | Schematic and PCB design |
| GHDL | External/custom executable in this demonstrated setup | VHDL simulation |
| Verilator | Homebrew formula `verilator` | Verilog/SystemVerilog |

### GHDL management note

The demonstrated Mac uses a custom executable path pointing to `~/.local/bin/ghdl-docker`. This wrapper runs GHDL 6.0.0 in Docker and mounts the current working directory into the container. GHDL version detection and a VHDL analysis/elaboration/simulation smoke test succeeded.

Because this is a custom, externally managed executable, IntelliManager does **not** install, update, upgrade or uninstall it through Homebrew. The manager reports update availability as externally managed and prevents package-manager operations from being applied to that custom path. Update the Docker image/wrapper separately and verify it yourself. To upgrade, select a trusted, explicitly versioned GHDL image tag, update the image tag in the wrapper, pull it with `docker pull <image:tag>`, then rerun `ghdl-docker --version` and the VHDL smoke test. The current wrapper is pinned to GHDL 6.0.0; pulling the same tag is not a GHDL version upgrade. The Docker image used in the test is Linux AMD64 and runs under emulation on Apple Silicon.

## Requirements

- macOS with Homebrew
- Python 3.10+
- Docker Desktop only if using the documented Docker-backed GHDL wrapper

Homebrew discovery checks PATH, `HOMEBREW_PREFIX`, `/opt/homebrew/bin` and `/usr/local/bin`. Tool discovery also checks configured custom paths and standard Homebrew locations.

Install Homebrew from https://brew.sh/.

## Setup

```bash
git clone <private-repository-url>
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
```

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

Install, upgrade and uninstall commands modify the host system through Homebrew. Review the target and ensure you want the change before executing them. Custom executable paths are treated as externally managed: IntelliManager will not apply Homebrew package operations to them.

The health readiness percentage is the share of registered tools whose executable is found and whose version command is successfully parsed. It is a **detection metric**, not a measure of eSim compatibility or simulation correctness.

## GHDL Docker wrapper (optional)

For the tested Docker-backed setup, create the wrapper:

```bash
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/ghdl-docker" <<'EOF'
#!/bin/sh
exec docker run --rm \
  --platform linux/amd64 \
  -v "$PWD:/work" \
  -w /work \
  ghdl/ghdl:6.0.0-llvm-ubuntu-24.04 \
  ghdl "$@"
EOF
chmod +x "$HOME/.local/bin/ghdl-docker"

echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
esim-manager config set custom-path ghdl "$HOME/.local/bin/ghdl-docker"
ghdl-docker --version
```

The wrapper requires Docker Desktop to be running. The `--platform linux/amd64` setting is specific to the tested image and may use emulation on ARM hosts. Do not disable macOS Gatekeeper or remove quarantine attributes to force an unsigned native binary to run.

## Testing

```bash
pytest -v
python -m pip check
```

The latest user-provided run after the configuration-isolation and custom-path safeguards reported **50 tests passed** and **No broken requirements found**. The same run verified all four tools and reported 100% executable/version detection readiness. Re-run both commands after any subsequent code changes.

## Configuration and logs

- Configuration: `$XDG_CONFIG_HOME/esim-intellimanager/config.json`, or `~/.config/esim-intellimanager/config.json`.
- Logs: `~/.local/state/esim-intellimanager/manager.log`.
- View recent entries: `esim-manager logs --lines 30`.

## Architecture

```text
CLI
 └── ToolManager
      ├── Tool registry
      ├── ConfigManager (settings/custom paths)
      ├── Logger (console + persistent file)
      └── PackageManagerBackend interface
           └── HomebrewBackend (macOS)
```

Subprocesses are invoked with argument arrays rather than shell command strings and have timeouts. Homebrew cask handling is implemented for KiCad; formula handling is used for Ngspice and Verilator. Custom paths support externally managed tools such as the Docker-backed GHDL wrapper.

## Known limitations

- Only macOS/Homebrew package operations are implemented. Linux/APT and Windows/Chocolatey are future work.
- GHDL in the demonstrated environment is externally managed through Docker; IntelliManager only discovers and version-checks it.
- Dependency checks cover the four registered tools and their version commands, not all transitive system libraries.
- eSim-specific Ngspice code models, `ivlng`, `ghdl.cm`, Icarus Verilog and other integration points need separate validation.
- Version comparison uses package-manager version strings; eSim-release compatibility constraints and semantic compatibility policy are not implemented.
- Successful installation/version detection does not prove that every eSim design can be simulated.
