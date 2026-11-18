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
