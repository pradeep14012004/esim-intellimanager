# Execution and Testing Instructions

## Supported package backends

- macOS: Homebrew.
- Debian/Ubuntu: APT.
- Windows: Chocolatey for Ngspice and KiCad only. GHDL and Verilator do not currently have verified Chocolatey package mappings.

## Setup

macOS/Linux:
```bash
git clone <private-repository-url>
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
```

Windows PowerShell:
```powershell
git clone <private-repository-url>
cd esim-intellimanager
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -e ".[test]"
```

## CLI

```bash
esim-manager --version
esim-manager system-info
esim-manager list
esim-manager doctor
esim-manager health
esim-manager logs --lines 30
```

## Package operations

The selected operating system determines the package backend:

```bash
esim-manager install ngspice
esim-manager check-update ngspice
esim-manager upgrade ngspice
esim-manager uninstall ngspice
```

APT uses sudo and may prompt for a password. Chocolatey may require running PowerShell as Administrator. The manager refuses package operations when no verified package mapping exists for the selected platform.

## Docker-backed GHDL on macOS

The demonstrated setup uses GHDL 6.0.0 inside Docker and a custom wrapper at `~/.local/bin/ghdl-docker`. Docker Desktop must be running. The wrapper mounts the current directory into the container and uses a Linux AMD64 image, potentially under emulation on Apple Silicon.

GHDL's executable/version detection works, but the image is externally managed and not upgraded by IntelliManager. To change its version, edit the image tag in the wrapper, pull the exact tag using `docker pull <image:tag>`, then run `ghdl-docker --version` and rerun a VHDL compile/elaborate/simulate smoke test. Do not claim that IntelliManager manages this Docker image lifecycle.

## Tests

```bash
pytest -v
python -m pip check
```

GitHub Actions runs these tests on macOS, Ubuntu and Windows with Python 3.10, 3.11 and 3.12. The unit suite uses fake package-manager runners. It does not prove live package installation on every platform.

## eSim compatibility

The dependency health report verifies executable presence and version output only. It does not validate eSim plugins, Ngspice code models, `ivlng`, `ghdl.cm`, or a full project simulation. Use the target eSim release's own dependency/build instructions and run its integration tests before declaring compatibility.
