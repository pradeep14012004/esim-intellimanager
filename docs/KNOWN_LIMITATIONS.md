# Known Limitations and Validation Checklist

- [ ] Validate each supported formula and executable naming on a real Apple Silicon Mac and Intel Mac.
- [ ] Confirm KiCad version output for the chosen CLI executable; the prototype currently probes `kicad --version`.
- [ ] Confirm Homebrew JSON metadata represents both formula and cask installations appropriately; only formula records are currently read.
- [ ] Check update comparison behavior for version strings, prereleases and pinned formulae.
- [ ] Add an eSim compatibility table backed by release requirements rather than guessed minimum versions.
- [ ] Add a diagnostic for eSim-specific Ngspice code models, `ivlng`, `ghdl.cm`, Icarus Verilog and Verilator integration. A Homebrew formula can be present while an eSim flow is still unusable.
- [ ] Add dedicated macOS paths and persistent log location conventions.
- [ ] Add Linux and Windows adapters and their CI runners before claiming cross-platform support.
- [ ] Test interactive Homebrew authorization/permission behavior on a clean machine.


## Current package-source caveat (verified 2026-11-18)

- KiCad is a Homebrew cask, not a formula. The Homebrew backend now uses cask-specific install, upgrade, uninstall and metadata commands for KiCad.
- GHDL's Homebrew cask is marked deprecated/disabled with disable date 2026-09-01 because of Gatekeeper checks. The project does not bypass macOS security. GHDL must be installed from an upstream release or another trusted method and then registered using the custom executable path setting.
- The GHDL v6.0.0 release page lists a macOS 15 Apple Silicon LLVM archive with SHA-256 `69beb5913a490b5971980bd045af6a63b6f52e861b444fa990bffac436587478`. Always verify the checksum and stop if macOS blocks execution.
- The KiCad version checker uses the documented `kicad-cli version` subcommand, whose output is a plain version number.
