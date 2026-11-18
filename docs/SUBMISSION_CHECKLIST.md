# Submission Checklist — eSim Winter/Autumn 2026 Internship Task 5

## Prototype and evidence

- [x] Python CLI prototype created.
- [x] Tool registry includes Ngspice, KiCad, GHDL and Verilator.
- [x] macOS/Homebrew backend implemented.
- [x] Installation, update check, upgrade and uninstall workflows implemented.
- [x] Configuration and custom executable paths implemented.
- [x] Dependency doctor and health report implemented.
- [x] Console/file logging implemented.
- [x] Automated tests use fake runners rather than changing the host machine.
- [x] PATH-independent Homebrew/tool discovery regression tests added.
- [ ] Re-run `pytest -v` immediately before submission and save the terminal output.
- [ ] Re-run `python -m pip check` and save the terminal output.
- [ ] Record a 5–10 minute demonstration using `docs/DEMO_SCRIPT.md`.
- [ ] Capture screenshots of `system-info`, `list`, `doctor`, `health`, PATH-independent discovery, configuration and tests.

## Repository access

- [ ] Change repository visibility from Public to **Private** in GitHub Settings → General → Danger Zone → Change repository visibility.
- [x] The GitHub collaborator lookup currently reports `Eyantra698Sumanto` has **read** permission on this repository.
- [ ] After making the repository private, verify that `Eyantra698Sumanto` still has access. Re-invite them if necessary.
- [ ] Confirm the default branch is `main` and all intended files are pushed.
- [ ] Open the repository in a signed-out/private browser window only to confirm that it is no longer publicly accessible; do not expose credentials or tokens.

Repository: https://github.com/pradeep14012004/esim-intellimanager

## Email submission

Send the repository URL and report to **contact-esim@fossee.in**.

Subject:
`eSim Semester Long Internship - Autumn 2026 Submission Task 5`

Attach the final design/report PDF if the internship instructions require a separate report. The repository already contains:
- `README.md`
- `docs/DESIGN.md`
- `docs/EXECUTION.md`
- `docs/KNOWN_LIMITATIONS.md`
- `docs/DEMO_SCRIPT.md`

## Accuracy and scope

- Current confirmed host inventory in the last supplied run: Ngspice 47 and Verilator 5.054 detected; KiCad and GHDL missing.
- The last supplied automated test result: 42 tests passed; `pip check` reported no broken requirements.
- These are historical results. Re-run them before submission and update the evidence if the output changes.
- Do not claim 100% tool readiness until all four registered tools are installed and their versions are successfully detected.
- Do not claim Linux/Windows support, complete eSim compatibility, or eSim-specific code-model validation.

## Readiness completion plan

1. Install KiCad through IntelliManager (the current backend now supports the KiCad cask): `esim-manager install kicad`. If you prefer Homebrew directly, use `brew install --cask kicad`.
2. Verify the CLI exists: `/opt/homebrew/bin/kicad-cli version` (or `kicad-cli version` after Homebrew shell setup).
3. GHDL's Homebrew cask is marked deprecated/disabled by Homebrew (disable date 2026-09-01) because it did not pass Gatekeeper checks. Do not disable Gatekeeper or remove quarantine attributes to force it to run. For this Apple Silicon Mac running macOS 15, the official GHDL v6.0.0 release provides a macOS 15 aarch64 LLVM build. Download it from https://github.com/ghdl/ghdl/releases/tag/v6.0.0 and verify SHA-256 `69beb5913a490b5971980bd045af6a63b6f52e861b444fa990bffac436587478` before extracting. Stop if macOS security blocks execution; do not bypass Gatekeeper.
4. Once installed safely, verify `ghdl --version` and ensure the executable is discoverable by IntelliManager. If it is installed outside PATH, set its exact executable path:
   `esim-manager config set custom-path ghdl /absolute/path/to/ghdl`
5. Run `esim-manager doctor` and `esim-manager health`. A genuine 100% report requires all four tools to be found and version-verified.

Note: KiCad cask installation, upgrade and version metadata handling have been added to the Homebrew backend with unit tests. GHDL remains a manual upstream-release installation because Homebrew disabled its cask. The GHDL archive install is not performed by IntelliManager; after verifying it, register the exact executable with `esim-manager config set custom-path ghdl /absolute/path/to/ghdl`.
