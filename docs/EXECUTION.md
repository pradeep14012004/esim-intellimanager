# Execution and Testing Instructions

## 1. Prerequisites

- macOS with Homebrew
- Python 3.10+
- Docker Desktop only if using the optional Docker-backed GHDL wrapper

Install Homebrew using https://brew.sh/.

## 2. Install IntelliManager

```bash
git clone <private-repository-url>
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
```

## 3. Run the CLI

```bash
esim-manager --version
esim-manager system-info
esim-manager list
esim-manager doctor
esim-manager health
esim-manager logs --lines 30
```

## 4. Package installation and updates

```bash
esim-manager install ngspice
esim-manager check-update ngspice
esim-manager upgrade ngspice
```

The package backend currently supports macOS/Homebrew. KiCad is a cask; Ngspice and Verilator are formulae. Package install/upgrade/uninstall commands modify the host. Review each action before executing.

## 5. Optional Docker-backed GHDL configuration

The developer-tested setup used GHDL 6.0.0 in the Docker image `ghdl/ghdl:6.0.0-llvm-ubuntu-24.04`. Create a wrapper that mounts the current working directory:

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

Docker Desktop must be running. On Apple Silicon, this AMD64 image may run under emulation. GHDL is externally managed: IntelliManager can discover and version-check the wrapper, but it will not install, upgrade or uninstall it via Homebrew. To upgrade GHDL, choose a trusted, explicitly versioned image tag, change the image reference in the wrapper, run `docker pull <image:tag>`, then verify `ghdl-docker --version` and rerun the VHDL smoke test. The documented wrapper is pinned to GHDL 6.0.0, so pulling the same tag does not upgrade GHDL.

To smoke-test a VHDL file in the current directory:

```bash
ghdl-docker -a --std=08 hello.vhd
ghdl-docker -e --std=08 hello
ghdl-docker -r --std=08 hello --stop-time=1ns
```

## 6. Configuration and logs

```bash
esim-manager config show
esim-manager config set custom-path ghdl "$HOME/.local/bin/ghdl-docker"
esim-manager logs --lines 100
```

A custom path is treated as externally managed. The manager blocks package-manager install, upgrade and uninstall operations for that tool and reports update availability as externally managed.

Configuration: `$XDG_CONFIG_HOME/esim-intellimanager/config.json`, or `~/.config/esim-intellimanager/config.json`.
Logs: `~/.local/state/esim-intellimanager/manager.log`.

## 7. Tests

```bash
pytest -v
python -m pip check
```

Unit tests use fake package-manager runners and do not install/remove packages. Rerun these commands after pulling the latest commit and quote the actual final test count.

## 8. Scope and limitations

Only macOS/Homebrew package operations are implemented. Linux/APT and Windows/Chocolatey backends are future work. Tool presence/version detection does not validate all eSim code models, simulator integrations or design flows.
