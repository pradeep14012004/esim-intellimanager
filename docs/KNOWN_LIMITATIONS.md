# Known Limitations and Validation Checklist

## Implemented scope

- macOS/Homebrew is the only implemented package-manager backend.
- Linux/APT and Windows/Chocolatey backends are not implemented.
- The registry contains Ngspice, KiCad, GHDL and Verilator.
- KiCad uses Homebrew cask-specific install, upgrade, uninstall and version metadata commands.
- Ngspice and Verilator use Homebrew formula operations.
- The demonstrated GHDL setup uses a custom Docker wrapper. It is discovered and version-checked, but its installation, image update, upgrade and removal are externally managed and are not performed by IntelliManager.
- Custom executable paths are deliberately protected from package-manager install/upgrade/uninstall operations. This prevents an unrelated Homebrew package action from being applied to a manually managed tool.

## GHDL Docker setup caveats

- The tested wrapper mounts the current working directory at `/work` inside the container, so source files in the current directory are available to GHDL.
- The tested image is `ghdl/ghdl:6.0.0-llvm-ubuntu-24.04` with `--platform linux/amd64`.
- On Apple Silicon this may use emulation and is not native macOS GHDL.
- Docker Desktop must be running.
- The smoke test validates one VHDL analysis/elaboration/simulation flow only; it does not prove full eSim integration.
- Do not disable Gatekeeper or remove quarantine attributes to force an unsigned native binary to run.

## Further validation / future work

- Add and test Linux/APT and Windows/Chocolatey backends before claiming cross-platform package management.
- Add explicit semantic version constraints and eSim-release compatibility rules.
- Validate package install/update behavior on clean Apple Silicon and Intel Macs, including Homebrew casks.
- Add diagnostics for eSim-specific Ngspice code models, `ivlng`, `ghdl.cm`, Icarus Verilog and Verilator integration.
- Extend dependency checks to relevant system libraries and runtime dependencies.
- Validate Homebrew metadata and update comparison behavior for prereleases and pinned versions.
- Add integration tests for real package operations as opt-in tests; ordinary unit tests must continue to use fake runners.
