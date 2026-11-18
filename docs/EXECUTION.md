# Execution and Testing Instructions

## Supported package backends

- macOS: Homebrew.
- Debian/Ubuntu: APT.
- Windows primary: MSYS2 UCRT64 for Ngspice, KiCad, GHDL and Verilator.
- Windows fallback: Chocolatey when pacman is unavailable; Ngspice and KiCad only.

## Windows setup (MSYS2 UCRT64 — full package coverage)

1. Install MSYS2 from https://www.msys2.org/.
2. Open the **MSYS2 UCRT64** terminal.
3. Update the MSYS2 environment:
   ```bash
   pacman -Syu
   ```
   Reopen the terminal and repeat if the core update closes it.
4. Install Python if required:
   ```bash
   pacman -S --needed mingw-w64-ucrt-x86_64-python mingw-w64-ucrt-x86_64-python-pip
   ```
5. Clone and install:
   ```bash
   git clone <private-repository-url>
   cd esim-intellimanager
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -e '.[test]'
   ```
6. Check that `esim-manager system-info` reports `MSYS2 UCRT64`, then run `esim-manager list` and `esim-manager doctor`.

Install tools:
```bash
esim-manager install ngspice
esim-manager install kicad
esim-manager install ghdl
esim-manager install verilator
```

Check and upgrade:
```bash
esim-manager check-update ngspice
esim-manager upgrade ngspice
```

**Important:** MSYS2 uses a rolling package repository. Its pacman install/upgrade command uses `-Syu`, which updates the full MSYS2 system, not just one package. Review the transaction before confirming.

## Windows PowerShell fallback

If MSYS2 is not on PATH, the manager selects Chocolatey. That fallback has verified package mappings for Ngspice and KiCad only; GHDL and Verilator package operations are refused. Install Python, clone the repository, create a virtual environment, and install `.[test]` using PowerShell's `.venv\Scripts\Activate.ps1` activation.

## macOS / Linux setup

```bash
git clone <private-repository-url>
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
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

```bash
esim-manager install ngspice
esim-manager check-update ngspice
esim-manager upgrade ngspice
esim-manager uninstall ngspice
```

APT uses sudo. MSYS2 uses pacman and full-system synchronization for upgrades. Chocolatey may require running PowerShell as Administrator. The manager refuses package operations when no verified package mapping exists for the selected backend.

## Docker-backed GHDL on the demonstrated Mac

The demonstrated setup uses GHDL 6.0.0 inside Docker and a custom wrapper at `~/.local/bin/ghdl-docker`. Docker Desktop must be running. The image is externally managed and is not upgraded by IntelliManager.

## Tests

```bash
pytest -v
python -m pip check
```

GitHub Actions runs unit tests on macOS, Ubuntu and Windows with Python 3.10, 3.11 and 3.12. The unit suite uses fake package-manager runners; it does not prove live package installation on every platform. The Windows workflow validates manager/backend logic, while live MSYS2 integration should be tested from a Windows MSYS2 UCRT64 terminal.

## eSim compatibility

The dependency health report verifies executable presence and version output only. It does not validate eSim plugins, Ngspice code models, `ivlng`, `ghdl.cm`, or a full project simulation. Use the target eSim release's own dependency/build instructions and run its integration tests before declaring compatibility.
