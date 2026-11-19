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
6. Check that `esim-manager system-info` reports `MSYS2 UCRT64`. The manager requires the `MSYSTEM=UCRT64` environment marker as well as `pacman` on PATH; a generic MSYS/MinGW64 shell or PowerShell does not qualify.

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

GitHub Actions runs unit tests on macOS, Ubuntu and Windows with Python 3.10, 3.11 and 3.12. The general unit suite uses fake package-manager runners. A separate live Windows MSYS2 UCRT64 CI job has passed: it installed all four real EDA packages, removed and reinstalled Verilator through IntelliManager, checked inventory/update metadata, ran executable smoke checks, and passed 130 tests. This result is for a disposable GitHub Actions runner; package operations on a developer-owned host should still be validated separately.

## Exact-version package installation

Use the package-manager package version, which may differ slightly from the version string printed by the executable:

```bash
# Debian/Ubuntu APT: package version must exist in configured repositories
esim-manager install ngspice --version '45.2+ds-1'

# Windows Chocolatey
esim-manager install ngspice --version '47.0.0'

# MSYS2: supply the matching local package archive (.pkg.tar.zst)
esim-manager install ghdl --version '6.0.0-3' --archive ./mingw-w64-ucrt-x86_64-ghdl-mcode-6.0.0-3-any.pkg.tar.zst
```

The manager verifies the package-manager installed version equals the requested pin and checks that the executable can be launched and its version parsed. The MSYS2 archive filename must begin with the registered package name and requested version. For Homebrew formulae, pass a reviewed local Formula `.rb` file with the matching formula name and version. Homebrew casks (including KiCad) do not have a guaranteed generic exact-version install and are refused rather than falling back to latest. Custom executable paths are externally managed and cannot be version-installed through a package backend.

## eSim environment setup

Set the actual path to the installed eSim root and any release-specific environment variables required by your local eSim/NGHDL build:

```bash
esim-manager config set esim-root "$HOME/eSim"
esim-manager config set env NGHDL_HOME "$HOME/eSim/nghdl"
esim-manager config show
```

For Bash or zsh, evaluate the generated exports in the current shell:

```bash
eval "$(esim-manager env shell --shell bash)"
```

For PowerShell:

```powershell
Invoke-Expression (esim-manager env shell --shell powershell)
```

The generated script sets ESIM_HOME, the explicitly configured variables, and prepends existing eSim script/NGHDL folders plus configured executable parent folders to PATH. It preserves the existing PATH. IntelliManager does not invent undocumented variables: set only the environment variables required by the exact eSim release or local plugin installation.

## Integration dependency checks

A profile can check actual local eSim files and integration prerequisites in addition to tool versions. Example custom profile (adjust each path to your installation):

```json
{
  "profile_name": "Local eSim integration",
  "required_tools": ["ngspice", "kicad", "ghdl", "verilator"],
  "version_constraints": {},
  "dependency_checks": [
    {"kind": "directory", "name": "eSim NGHDL tree", "path": "nghdl"},
    {"kind": "file", "name": "NGHDL Python entry point", "path": "nghdl/src/ngspice_ghdl.py"},
    {"kind": "command", "name": "Ngspice command", "command": "ngspice"},
    {"kind": "environment", "name": "eSim root", "variable": "ESIM_HOME", "path": true},
    {"kind": "python_module", "name": "NumPy", "module": "numpy"},
    {"kind": "shared_library", "name": "Ngspice shared library", "library": "ngspice"},
    {"kind": "binary_dependencies", "name": "Ngspice linked libraries", "path": "bin/ngspice"}
  ]
}
```

Run it after applying the shell environment:

```bash
esim-manager compat --profile ./local-esim-integration.json
```

Relative file/directory checks are resolved from the configured eSim root by default. A missing root produces UNKNOWN for those checks. Environment checks use the current process environment; evaluate the generated shell exports before running compatibility checks. Shared-library discovery depends on the operating system's loader metadata.

These checks validate only the items explicitly declared in the profile. They do not execute sample projects, prove plugin ABI compatibility, or certify NGHDL co-simulation. Run actual SPICE/VHDL/Verilog and mixed-signal sample projects before making those claims.

## eSim compatibility

The base dependency health report verifies executable presence and version output. A profile can additionally verify declared plugin/code-model paths, environment variables, commands, Python modules, and shared libraries. A `binary_dependencies` check additionally inspects the executable's declared dynamic libraries with the native platform inspector; it does not execute the binary. The checker still does not validate library ABI compatibility or a full project simulation. Use the target eSim release's own dependency/build instructions and run integration tests before declaring compatibility.
