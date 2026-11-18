# Known Limitations and Validation Checklist

## Package backends

- macOS/Homebrew: implemented, including KiCad cask handling.
- Debian/Ubuntu APT: implemented for Ngspice, KiCad, GHDL and Verilator. Package versions depend on the configured distribution repositories.
- Windows/MSYS2 UCRT64: implemented for Ngspice, KiCad, GHDL mcode and Verilator. Requires running IntelliManager from the MSYS2 UCRT64 terminal with pacman and UCRT64 binaries on PATH.
- Windows/Chocolatey fallback: limited to Ngspice and KiCad. It is selected when MSYS2 pacman is unavailable.
- Other Linux distributions and package managers are not supported by the APT adapter.
- Unit tests use fake runners. Live install, upgrade and removal need integration tests on disposable OS environments.
- APT package actions invoke sudo; MSYS2 package upgrade uses full system synchronization; Chocolatey may require an elevated terminal.

## Windows MSYS2 notes

- Install MSYS2 and use its UCRT64 terminal, not a generic PowerShell or MSYS shell.
- The backend invokes `pacman -Syu` for install/upgrade operations to avoid unsupported partial upgrades. This may update the entire MSYS2 environment.
- Package availability and versions follow the MSYS2 rolling repository.
- The Chocolatey fallback is deliberately partial if pacman is absent.
- The project CI tests backend logic with mocked command runners; live Windows package installation has not yet been verified in CI.

## GHDL Docker wrapper

- The demonstrated Mac uses `ghdl/ghdl:6.0.0-llvm-ubuntu-24.04` through a custom wrapper.
- IntelliManager detects and version-checks the wrapper, but does not manage the Docker image lifecycle.
- Updating requires changing the image tag, pulling that tag and rerunning the version and VHDL smoke tests.
- On Apple Silicon, the AMD64 image may run under emulation.
- This validates a smoke-test design, not full eSim integration.

## Compatibility preflight prototype\n\n- The `compat` command checks required tools and optional user-supplied numeric dotted-version bounds from a JSON profile.\n- The bundled baseline profile has no release-specific version bounds because no verified target-release dependency matrix is bundled.\n- A COMPATIBLE result without bounds means only that executables were found and versions parsed; it is not evidence of full eSim compatibility.\n- Version ordering for pre-release/vendor-specific formats is not implemented.\n\n## eSim-specific compatibility

- Readiness means executable found and version parsed; it is not an eSim compatibility score.
- The project does not currently inspect an eSim installation or verify its plugin/code-model directories.
- Ngspice code models such as `d_cosim` and `ivlng`, GHDL integration such as `ghdl.cm`, and other simulator bridges need release-specific validation.
- A compatibility matrix must be based on the exact eSim release's official dependency manifest/build documentation and successful project-level integration tests. Do not invent minimum versions.

## Future work

- Add a first-class Docker image backend for GHDL lifecycle management.
- Add live install/update/uninstall tests in disposable macOS, Ubuntu and Windows MSYS2 environments.
- Add eSim release profiles sourced from official manifests, plugin/code-model path checks and actual sample-design integration tests.\n- Add smoke-test adapters and distinguish tool-version preflight from verified workflow compatibility.
- Add other Linux package backends only with maintained package mappings and CI coverage.
