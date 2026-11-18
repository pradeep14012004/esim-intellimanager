# Known Limitations and Validation Checklist

## Package backends

- macOS/Homebrew: implemented, including KiCad cask handling.
- Debian/Ubuntu APT: implemented for Ngspice, KiCad, GHDL and Verilator. Package versions depend on the configured distribution repositories.
- Windows/Chocolatey: partial; package identifiers are mapped for Ngspice and KiCad. GHDL and Verilator have no verified Chocolatey mapping and package operations are deliberately rejected.
- Other Linux distributions and package managers are not supported by the APT adapter.
- Unit tests use fake runners. Live installation, upgrade and removal need disposable VM integration tests on each platform.
- APT package actions invoke sudo; Chocolatey may require an elevated terminal.

## GHDL Docker wrapper

- The demonstrated Mac uses `ghdl/ghdl:6.0.0-llvm-ubuntu-24.04` through a custom wrapper.
- IntelliManager detects and version-checks the wrapper, but does not manage the Docker image lifecycle.
- Updating requires changing the image tag, pulling that tag and rerunning the version and VHDL smoke tests.
- On Apple Silicon, the AMD64 image may run under emulation.
- This validates a smoke-test design, not full eSim integration.

## eSim-specific compatibility

- Readiness means executable found and version parsed; it is not an eSim compatibility score.
- The project does not currently inspect an eSim installation or verify its plugin/code-model directories.
- Ngspice code models such as `d_cosim` and `ivlng`, GHDL integration such as `ghdl.cm`, and other simulator bridges need release-specific validation.
- A compatibility matrix must be based on the exact eSim release's official dependency manifest/build documentation and successful project-level integration tests. Do not invent minimum versions.

## Future work

- Add a first-class Docker image backend for GHDL lifecycle management.
- Verify additional Chocolatey package IDs for GHDL and Verilator before adding them.
- Add live install/update/uninstall tests in disposable macOS, Ubuntu and Windows VMs.
- Add eSim release profiles, plugin/code-model path checks and actual sample-design integration tests.
- Add other Linux package backends only with maintained package mappings and CI coverage.
