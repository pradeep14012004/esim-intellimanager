# EDA Compatibility Preflight (Prototype)

## Purpose

The compatibility preflight checks a declared set of external EDA tools against a local JSON profile. It builds on IntelliManager's existing executable discovery and version probes.

This is deliberately a **prototype preflight**, not a certification that a particular eSim release, plugin, code model or complete simulation workflow is compatible.

## Run the built-in profile

After installing the project in editable mode:

```bash
esim-manager compat
```

The default profile is conservative: it requires Ngspice, KiCad, GHDL and Verilator to be discoverable and to return a parseable version. It does not impose release-specific version limits because this repository does not yet contain a verified dependency matrix tied to an exact eSim release.

Use a custom profile:

```bash
esim-manager compat --profile profiles/esim-prototype.json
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

Supported constraint keys are `min_version` and `max_version`. Versions are compared as numeric dotted components (for example, 1.10 is newer than 1.9). Pre-release semantics and vendor-specific version ordering are not implemented.

## Result semantics

- **COMPATIBLE**: all required tools were found, their versions were parsed, and all configured numeric bounds passed. If no bounds are configured, this means presence/version preflight only.
- **INCOMPATIBLE**: a required tool is missing or a configured version bound failed.
- **UNKNOWN**: a tool was found but its version could not be reliably read or compared.

The CLI returns exit code 0 for COMPATIBLE, 1 for INCOMPATIBLE or UNKNOWN, and 2 for invalid/unreadable profiles.

## Current scope and limitations

- Uses the existing local tool discovery and version probe; it does not install, update or modify tools.
- The separate opt-in `smoke-test` command runs small standalone Ngspice, GHDL and Verilator checks, plus a KiCad CLI capability probe. See [SMOKE_TESTS.md](SMOKE_TESTS.md). It does not validate NGHDL co-simulation or complete eSim projects.
- Does not inspect eSim plugin/code-model locations such as `ivlng` or `ghdl.cm`.
- Does not claim a detected tool version is supported by eSim unless the user supplies a verified profile.
- Numeric dotted version comparison does not implement semantic-version pre-release ordering.

## Next research/engineering step

Create a profile for one pinned eSim release using its official dependency manifest and then add isolated smoke tests for each integration boundary. Keep tool-presence/version preflight results separate from workflow smoke-test results so the report cannot overstate compatibility.
