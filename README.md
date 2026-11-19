# eSim IntelliManager

A modular Python CLI for managing external EDA tools used alongside eSim. It includes macOS/Homebrew, Debian/Ubuntu APT, and Windows/MSYS2 UCRT64 package backends, with a limited Chocolatey fallback.

> **Scope:** IntelliManager detects and manages registered external tool packages. It does not certify that the complete eSim application, all simulator plugins, or every project flow is compatible with a particular OS or toolchain version.

## Task 5 requirement coverage

| Requirement | Implementation |
|---|---|
| Tool installation | Homebrew, APT, MSYS2 UCRT64 and limited Chocolatey package commands, followed by executable verification |
| Update/upgrade | Package-manager installed/latest metadata and upgrade commands where mappings exist |
| Configuration | User JSON settings and custom executable paths |
| Dependency checker | Executable discovery, version probing, warnings and readiness report |
| Compatibility preflight (prototype) | Profile-based required-tool and optional numeric version-bound checks; not full eSim workflow certification |
| UI/logging | CLI commands, console/file logs and log-tail view |
| Cross-platform | macOS/Homebrew; Debian/Ubuntu APT; Windows/MSYS2 UCRT64 with all four tools; limited Chocolatey fallback |

## Registered tools and platform package coverage

| Tool | Homebrew | Debian/Ubuntu APT | Windows MSYS2 UCRT64 | Windows Chocolatey fallback |
|---|---|---|---|---|
| Ngspice | ngspice | ngspice | mingw-w64-ucrt-x86_64-ngspice | ngspice |
| KiCad | cask: kicad | kicad | mingw-w64-ucrt-x86_64-kicad | kicad |
| GHDL | custom Docker wrapper in demonstrated setup; Homebrew cask unavailable | ghdl | mingw-w64-ucrt-x86_64-ghdl-mcode | No verified mapping |
| Verilator | verilator | verilator | mingw-w64-ucrt-x86_64-verilator | No verified mapping |

The Windows primary backend is MSYS2 UCRT64 and supports all four registered tools using packages in the MSYS2 UCRT64 repository. Run IntelliManager from the **MSYS2 UCRT64 terminal**, where `pacman`, Python, and the installed `/ucrt64/bin` executables are on PATH. If pacman is not available (for example, ordinary PowerShell), the manager falls back to Chocolatey; that fallback supports Ngspice and KiCad only. MSYS2 package names and availability are maintained by the MSYS2 project; package versions follow its rolling repository.

Linux support targets Debian/Ubuntu systems with APT; it is not a generic Linux package backend.

## Windows setup (MSYS2 UCRT64)

1. Install MSYS2 from [msys2.org](https://www.msys2.org/).
2. Open **MSYS2 UCRT64** from the Start menu (not MSYS, MinGW64, or a regular PowerShell terminal).
3. Update the base environment when prompted:
   ```bash
   pacman -Syu
   ```
   If the terminal closes during the core update, reopen MSYS2 UCRT64 and run `pacman -Syu` again until fully updated.
4. Install Python and pip if needed:
   ```bash
   pacman -S --needed mingw-w64-ucrt-x86_64-python mingw-w64-ucrt-x86_64-python-pip
   ```
5. Clone the repository and install IntelliManager:
   ```bash
   git clone <private-repository-url>
   cd esim-intellimanager
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -e '.[test]'
   ```
6. Verify backend selection and inventory:
   ```bash
   esim-manager system-info
   esim-manager list
   esim-manager doctor
   ```

Package operations from this terminal use MSYS2 UCRT64:
```bash
esim-manager install ngspice
esim-manager install kicad
esim-manager install ghdl
esim-manager install verilator
esim-manager check-update ngspice
esim-manager upgrade ngspice
```
MSYS2's `pacman -Syu` performs a full system synchronization/upgrade, not an isolated package-only upgrade. Review package-manager prompts and system changes before use.

## macOS / Linux setup

```bash
git clone <private-repository-url>
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
```

On Windows PowerShell without MSYS2, activate with `.venv\Scripts\Activate.ps1` and use `py -m pip install -e ".[test]"`. This selects the limited Chocolatey fallback.

## Install from PyPI

After a version is published to PyPI, install the CLI with:

```bash
python -m pip install esim-intellimanager
esim-manager --version
```

The package includes the compatibility profiles. List them with `esim-manager profiles`,
or run a bundled profile without a repository checkout:

```bash
esim-manager compat --profile bundled:esim-prototype
```

The `bundled:esim-2.6-ubuntu-24.04` profile is specifically scoped to Ubuntu 24.04.
It is a version-only preflight, not full eSim workflow certification.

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

Custom executable paths are externally managed and are never modified by package-manager operations. The health readiness percentage is the share of registered tools whose executable is found and whose version command is successfully parsed. It is a detection metric, not a measure of eSim compatibility or simulation correctness.

## Tests and CI

```bash
pytest -v
python -m pip check
```

GitHub Actions runs the unit suite on macOS, Ubuntu and Windows with Python 3.10–3.12. Tests use fake package-manager runners and do not install/remove host software. CI validates command construction and platform selection, not live installation of every package. Windows CI tests the backend logic; run the documented MSYS2 UCRT64 setup for a live Windows package-manager integration test.

## EDA compatibility preflight (prototype)

The `compat` command checks required tools and optional user-supplied minimum/maximum numeric dotted-version bounds. Use `esim-manager profiles` to list the profiles bundled with the installed package. Select one with `esim-manager compat --profile bundled:esim-prototype`, or provide a path to your own JSON profile. The bundled eSim 2.6 profile is specifically scoped to Ubuntu 24.04: `bundled:esim-2.6-ubuntu-24.04`. Add version constraints only after verifying them against the exact eSim release dependency manifest. See [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) for profile syntax, result meanings and limitations. A `COMPATIBLE` result without configured bounds means only that required executables were found and their versions parsed; it does not certify plugins, code models or complete simulation flows.

## Configuration and logs

- Configuration: `$XDG_CONFIG_HOME/esim-intellimanager/config.json`, or `~/.config/esim-intellimanager/config.json`.
- Logs: `~/.local/state/esim-intellimanager/manager.log`.
- View recent entries: `esim-manager logs --lines 30`.

## Architecture

```text
CLI
 └── ToolManager
      ├── Tool registry (per-platform package identifiers)
      ├── Compatibility preflight (JSON profile + version constraints)
      ├── ConfigManager (settings/custom paths)
      ├── Logger (console + persistent file)
      └── PackageManagerBackend interface
           ├── HomebrewBackend (macOS)
           ├── AptBackend (Debian/Ubuntu)
           ├── Msys2Backend (Windows UCRT64; all four tools)
           └── ChocolateyBackend (limited Windows fallback)
```

Subprocesses use argument arrays rather than shell command strings and have timeouts. APT uses sudo; MSYS2 and Chocolatey may require an appropriately privileged terminal.

## GHDL Docker lifecycle on the demonstrated Mac

The demonstrated Mac uses a custom executable path pointing to `~/.local/bin/ghdl-docker`, which invokes GHDL 6.0.0 in Docker. IntelliManager detects the wrapper and checks its version, but the wrapper/image is externally managed and the current package lifecycle commands do not install or upgrade that image.

## eSim compatibility boundary

Executable/version checks cannot prove that eSim-specific Ngspice code models, `ivlng`, `ghdl.cm`, Icarus Verilog integration, or a particular eSim release's version constraints are satisfied. A compatibility profile must be built from the target eSim release's actual dependency manifest/build instructions and tested against that release. Do not interpret 100% readiness as an eSim compatibility score.


## Packaging and TestPyPI

See [docs/PYPI_RELEASE.md](docs/PYPI_RELEASE.md) for building distributions, validating
the wheel and source archive, and testing an upload through TestPyPI before production PyPI.
