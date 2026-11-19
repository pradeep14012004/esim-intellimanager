# EDA Compatibility Preflight (Prototype)

## Purpose

The compatibility preflight checks a declared set of external EDA tools against a local JSON profile. It builds on IntelliManager's existing executable discovery and version probes.

This is deliberately a **prototype preflight**, not a certification that a particular eSim release, plugin, code model or complete simulation workflow is compatible.

## Run the built-in profile

After installing the package or the repository in editable mode:

```bash
esim-manager compat
```

The default profile is conservative: it requires Ngspice, KiCad, GHDL and Verilator to be discoverable and to return a parseable version. It does not impose release-specific version limits because this repository does not yet contain a verified dependency matrix tied to an exact eSim release.

List the profiles bundled in the installed package:

```bash
esim-manager profiles
```

Use an installed bundled profile without a repository checkout:

```bash
esim-manager compat --profile bundled:esim-prototype
```

The eSim 2.6 / Ubuntu 24.04 profile is also bundled, but must only be used on Ubuntu 24.04:

```bash
esim-manager compat --profile bundled:esim-2.6-ubuntu-24.04
```

A custom JSON profile can still be loaded by path:

```bash
esim-manager compat --profile ./my-compatibility-profile.json
```

## Profile format

```json
{
  "profile_name": "Local eSim environment",
  "description": "Locally maintained compatibility expectations",
  "required_tools": ["ngspice", "kicad", "ghdl", "verilator"],
  "version_constraints": {
    "ngspice": {
      "min_version": "1.0",
      "max_version": "99.0"
    }
  }
}
```

The version numbers above are **illustrative syntax only**, not official eSim requirements. Replace them only with version bounds verified from the exact eSim release documentation/build manifest being targeted.

Supported constraint keys are `min_version` and `max_version`. Each configured bound must be a complete numeric dotted version (for example, `1.2` or `1.2.0`); prefixes, suffixes, and pre-release labels are rejected. Versions are compared as numeric dotted components (for example, 1.10 is newer than 1.9), with missing trailing components treated as zero (`1.2` equals `1.2.0`). Pre-release semantics and vendor-specific version ordering are not implemented. If a detected version includes a suffix that cannot be compared safely, a constrained check returns **UNKNOWN** rather than guessing.

## Evidence-based release profile: eSim 2.6 / Ubuntu 24.04

A starter profile is provided at `profiles/esim-2.6-ubuntu-24.04.json`. It is scoped to Ubuntu 24.04 and the FOSSEE/eSim `v2.6` installer source. It encodes only constraints directly supported by that installer:

- **Ngspice 45.2**: the NGHDL installer identifies its bundled custom `nghdl-simulator` source as ngspice 45.2. This exact source-build pin is not a general compatibility range for arbitrary system Ngspice installations.
- **KiCad 9 or newer**: the Ubuntu 24.04 installer sets `KICAD_MIN_MAJOR=9`.
- **Verilator 5 or newer**: the NGHDL installer states that the supported apt toolchain requires Verilator 5 or newer.
- **GHDL**: required for discovery/version reporting, but no numeric version bound is asserted. The installer requires an LLVM or GCC backend (not mcode) and performs a compile check. IntelliManager's current version-only profile cannot validate the backend or compile capability.

This profile is an evidence-based version preflight, **not proof of complete eSim 2.6 compatibility**. The current checker cannot distinguish the custom NGHDL Ngspice build from a system Ngspice with the same version, verify the GHDL backend, inspect NGHDL code models, or validate the full co-simulation workflow. Do not apply this Ubuntu 24.04 profile to Windows or other Ubuntu releases.

Run it with:

```bash
esim-manager compat --profile profiles/esim-2.6-ubuntu-24.04.json
```

## Result semantics

- **COMPATIBLE**: all required tools were found, their versions were parsed, and all configured numeric bounds passed. If no bounds are configured, this means presence/version preflight only.
- **INCOMPATIBLE**: a required tool is missing or a configured version bound failed.
- **UNKNOWN**: a tool was found but its version could not be reliably read or compared.

The CLI returns exit code 0 for COMPATIBLE, 1 for INCOMPATIBLE or UNKNOWN, and 2 for invalid/unreadable profiles.

## Version-probe diagnostics

The manager reads version text from both standard output and standard error. A tool that is found but cannot be queried is reported as installed with an **UNKNOWN** version state in the compatibility preflight, rather than being treated as missing. Common launch failures are reported distinctly (timeout, permission denied, executable disappearing, or another operating-system execution error).

KiCad parsing accepts a KiCad-labelled version banner and a standalone version line. It intentionally avoids treating arbitrary numeric versions from unrelated library/build output as the KiCad application version. If a future KiCad release changes its version output format, the result remains unknown until the parser is updated and covered by a regression test.

For manual checks on a Debian/Ubuntu or Windows MSYS2 UCRT64 machine, first install IntelliManager in the documented environment, then run:

```bash
esim-manager system-info
esim-manager list
esim-manager doctor
esim-manager compat
python -m pip check
pytest -v
```

These commands inspect the environment; they do not install, upgrade, or remove EDA tools. Run them separately on each target OS and retain the output when reporting platform-specific issues.

## Current scope and limitations

- Uses the existing local tool discovery and version probe; it does not install, update or modify tools.
- Does not execute schematic exports, SPICE simulations, VHDL/Verilog testbenches, NGHDL co-simulation or eSim projects; those require separate workflow smoke tests.
- Does not automatically discover every eSim plugin/code-model requirement. A custom profile can check specific files/directories such as locally installed `ivlng` or `ghdl.cm` paths when those paths are known.
- Does not claim a detected tool version is supported by eSim unless the user supplies a verified profile.
- Numeric dotted version comparison does not implement semantic-version pre-release ordering.

## Next research/engineering step

Create a profile for one pinned eSim release using its official dependency manifest and then add isolated smoke tests for each integration boundary. Keep tool-presence/version preflight results separate from workflow smoke-test results so the report cannot overstate compatibility.

## Integration dependency checks

Profiles may include an optional dependency_checks array in addition to required_tools and version_constraints. The checker evaluates only the checks declared by the selected profile:

| kind | Required field | What is checked |
|---|---|---|
| file | path | A regular file exists. |
| directory | path | A directory exists. |
| command | command | The executable is discoverable on PATH. |
| environment | variable | The variable is set; optional expected checks exact value and path=true checks that its value names an existing path. |
| python_module | module | Python can resolve the dotted module with importlib. |
| shared_library | library | The platform loader can locate a library name via ctypes.util.find_library. |
| binary_dependencies | path | Reads a binary's linked-library table using `otool` (macOS), `readelf` (Linux), or `objdump` (Windows/MSYS2) and reports unresolved libraries. It does not execute the binary. |

For file/directory checks, relative paths default to the configured eSim root. Set base to cwd to resolve relative to the current working directory. Absolute paths are also accepted. If a root-relative check is configured but no eSim root is set, the result is UNKNOWN until the root is configured.

Example profile (change file names to match the exact installed eSim release and NGHDL build):

```json
{
  "profile_name": "Local eSim integration",
  "required_tools": ["ngspice", "kicad", "ghdl", "verilator"],
  "version_constraints": {},
  "dependency_checks": [
    {"kind": "directory", "name": "NGHDL source", "path": "nghdl"},
    {"kind": "file", "name": "NGHDL Python entry point", "path": "nghdl/src/ngspice_ghdl.py"},
    {"kind": "command", "name": "Ngspice command", "command": "ngspice"},
    {"kind": "environment", "name": "eSim root", "variable": "ESIM_HOME", "path": true},
    {"kind": "python_module", "name": "NumPy", "module": "numpy"},
    {"kind": "shared_library", "name": "Ngspice shared library", "library": "ngspice"},
    {"kind": "binary_dependencies", "name": "Ngspice linked libraries", "path": "bin/ngspice"}
  ]
}
```

Configure the root and any environment variables required by your installation, then export them into the current shell:

```bash
esim-manager config set esim-root "$HOME/eSim"
esim-manager config set env NGHDL_HOME "$HOME/eSim/nghdl"
eval "$(esim-manager env shell --shell bash)"
esim-manager compat --profile ./local-esim-integration.json
```

PowerShell users can use Invoke-Expression (esim-manager env shell --shell powershell). The exporter prints safe commands; it cannot directly mutate its parent shell. IntelliManager does not presume undocumented environment variable names—configure the ones documented by the target eSim release or local integration.

A successful profile means only that its listed checks passed. It does not execute a project, verify ABI compatibility, or certify an NGHDL co-simulation. Add explicit file checks for required plugin/code-model artifacts and run actual sample designs for end-to-end evidence.
## Windows MSYS2 UCRT64 executable selection

For the MSYS2 UCRT64 packages, IntelliManager uses the console-capable `ngspice_con` executable for version probes (with Ngspice's documented `-v` option) rather than the GUI `ngspice` executable, which may not exit correctly when standard streams are redirected. The Verilator package provides a Perl `verilator` launcher and the native `verilator_bin.exe`; IntelliManager prefers `verilator_bin` for discovery/version checks on Windows. Both packages are listed in the MSYS2 UCRT64 package manifests. This selection is specific to the Windows runtime; macOS and Linux continue to use their usual `ngspice` and `verilator` commands.

To confirm the package contents and smoke-test the command-line binaries from an MSYS2 UCRT64 terminal:

```bash
pacman -Ql mingw-w64-ucrt-x86_64-ngspice mingw-w64-ucrt-x86_64-verilator
ngspice_con -v
verilator_bin.exe --version
esim-manager doctor
```

The GUI `ngspice.exe` remains installed for interactive use; the manager's console probe does not remove or replace it.
