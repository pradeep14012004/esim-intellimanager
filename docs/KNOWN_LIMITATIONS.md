# Known Limitations and Validation Checklist

## Package backends

- macOS/Homebrew: implemented, including KiCad cask handling.
- Debian/Ubuntu APT: implemented for Ngspice, KiCad, GHDL and Verilator. Package versions depend on the configured distribution repositories.
- Windows/MSYS2 UCRT64: implemented for Ngspice, KiCad, GHDL mcode and Verilator. Requires running IntelliManager from the MSYS2 UCRT64 terminal with pacman and UCRT64 binaries on PATH.
- Windows/Chocolatey fallback: limited to Ngspice and KiCad. It is selected when MSYS2 pacman is unavailable.
- Other Linux distributions and package managers are not supported by the APT adapter.
- The general unit suite uses fake runners. GitHub Actions now has a separate real Windows/MSYS2 UCRT64 integration job; live package operations on developer-owned macOS/Linux machines still require disposable-host validation.
- APT package actions invoke sudo; MSYS2 package upgrade uses full system synchronization; Chocolatey may require an elevated terminal.

## Windows MSYS2 notes

- Install MSYS2 and use its UCRT64 terminal, not a generic PowerShell or MSYS shell.
- The backend invokes `pacman -Syu` for install/upgrade operations to avoid unsupported partial upgrades. This may update the entire MSYS2 environment.
- Package availability and versions follow the MSYS2 rolling repository.
- The Chocolatey fallback is deliberately partial if pacman is absent.
- The dedicated Windows Actions job passed on the disposable runner in workflow run [44463413373](https://github.com/pradeep14012004/esim-intellimanager/actions/runs/44463413373): it set up MSYS2 UCRT64, installed all four real EDA packages, removed and reinstalled Verilator through IntelliManager, checked inventory/update metadata, ran executable smoke checks, and passed 130 tests. This does not replace developer-owned Windows host validation.

## GHDL Docker wrapper

- The demonstrated Mac uses `ghdl/ghdl:6.0.0-llvm-ubuntu-24.04` through a custom wrapper.
- IntelliManager detects and version-checks the wrapper, but does not manage the Docker image lifecycle.
- Updating requires changing the image tag, pulling that tag and rerunning the version and VHDL smoke tests.
- On Apple Silicon, the AMD64 image may run under emulation.
- This validates a smoke-test design, not full eSim integration.

## Compatibility preflight and dependency checks

- The `compat` command checks required tools and optional user-supplied numeric dotted-version bounds from a JSON profile.
- Profiles may also check files, directories, commands, environment variables, Python modules and shared libraries. Relative plugin/code-model paths are resolved from the configured eSim root unless `base: cwd` is specified.
- The bundled baseline profile has no release-specific version bounds because no verified target-release dependency matrix is asserted for the prototype baseline.
- A COMPATIBLE result means only that the declared checks passed; omitted dependencies are not inferred, and it is not end-to-end eSim certification.
- Version ordering for pre-release/vendor-specific formats is not implemented.

## eSim-specific compatibility

- Readiness means executable found and version parsed; it is not an eSim compatibility score.
- The project can inspect user-declared eSim plugin/code-model paths and related dependencies when a custom profile is provided; `binary_dependencies` can parse linked-library tables for selected binaries with `otool`, `readelf` or `objdump`. It does not infer every plugin requirement automatically.
- Ngspice code models such as `d_cosim` and `ivlng`, GHDL integration such as `ghdl.cm`, and other simulator bridges need release-specific validation.
- A compatibility matrix must be based on the exact eSim release's official dependency manifest/build documentation and successful project-level integration tests. Do not invent minimum versions.

## Future work

- Add a first-class Docker image backend for GHDL lifecycle management.
- Extend live install/update/uninstall coverage on disposable macOS and Ubuntu environments; the Windows MSYS2 UCRT64 install/reinstall path is already exercised by CI.
- Add eSim release profiles sourced from official manifests, plugin/code-model path checks and actual sample-design integration tests.
- Add smoke-test adapters and distinguish tool-version preflight from verified workflow compatibility.
- Add other Linux package backends only with maintained package mappings and CI coverage.


## Exact-version installs

- APT and Chocolatey expose native exact package-version selectors and are supported by the pinned install command.
- MSYS2 exact pins require the matching local package archive and verify the installed package-manager version after pacman -U.
- Homebrew formula exact pins require a reviewed local `.rb` Formula file matching the package/version. Homebrew casks (including KiCad) remain unsupported for generic exact-version installation and are explicitly refused.
- `binary_dependencies` requires a native inspector (`otool`, `readelf`, or `objdump`) and reads declared dynamic-library dependencies; it does not verify ABI compatibility or dynamically loaded plugins.
- Custom executable paths are externally managed and cannot be pinned through a package-manager backend.
- Package-manager version strings may differ from executable version banners (for example, distribution release suffixes). The manager verifies the package-manager pin exactly and separately confirms executable launch/version parsing.

## Environment export

- IntelliManager stores a user-selected eSim root and explicit environment-variable mappings.
- The shell exporter generates ESIM_HOME, configured variables, and existing eSim/tool directories for PATH in Bash/zsh or PowerShell.
- It prints commands for the parent shell to evaluate; a child process cannot mutate its parent environment.
- Variable names are validated, reserved PATH/ESIM_HOME overrides are rejected, and values are shell-quoted. Release-specific variables must be configured from official eSim documentation or the local integration requirements; they are not guessed.
