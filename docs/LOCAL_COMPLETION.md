# Local Completion — macOS Apple Silicon

This document records the exact host-side steps required to move the current observed inventory from 2/4 to 4/4. These commands must be run on the target Mac; GitHub edits cannot install software on the user's computer.

## 1. Pull the latest changes and run regression tests

```bash
cd ~/Downloads/esim-intellimanager
git pull --ff-only origin main
source .venv/bin/activate
python -m pip install -e '.[test]'
pytest -v
python -m pip check
```

The expected result is no failing tests and no broken requirements. If any test fails, stop and share the complete output before continuing.

## 2. Install KiCad (Homebrew cask)

The manager's Homebrew backend now uses cask-specific commands for KiCad.

```bash
esim-manager install kicad
```

Verify the executable and version using KiCad's documented CLI subcommand:

```bash
/opt/homebrew/bin/kicad-cli version
```

If the command is not found, inspect the standard application path:

```bash
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli version
```

If it works only at the application path, register that exact executable:

```bash
esim-manager config set custom-path kicad /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
```

The CLI version command prints a plain version number, which the updated manager parses.

## 3. Install GHDL from the official upstream release

Homebrew currently marks its GHDL cask deprecated/disabled (disable date 2026-09-01) because of Gatekeeper checks. Do not disable Gatekeeper, remove quarantine attributes, or force an installation through the disabled cask.

The official GHDL v6.0.0 release lists a macOS 15 Apple Silicon archive:
- Asset: `ghdl-llvm-6.0.0-macos15-aarch64.tar.gz`
- Release: https://github.com/ghdl/ghdl/releases/tag/v6.0.0
- SHA-256: `69beb5913a490b5971980bd045af6a63b6f52e861b444fa990bffac436587478`

Download and verify it:

```bash
mkdir -p "$HOME/opt/ghdl-6.0.0"
curl -L \
  -o "$HOME/Downloads/ghdl-llvm-6.0.0-macos15-aarch64.tar.gz" \
  "https://github.com/ghdl/ghdl/releases/download/v6.0.0/ghdl-llvm-6.0.0-macos15-aarch64.tar.gz"

echo "69beb5913a490b5971980bd045af6a63b6f52e861b444fa990bffac436587478  $HOME/Downloads/ghdl-llvm-6.0.0-macos15-aarch64.tar.gz" | shasum -a 256 -c -

tar -xzf "$HOME/Downloads/ghdl-llvm-6.0.0-macos15-aarch64.tar.gz" -C "$HOME/opt/ghdl-6.0.0"
find "$HOME/opt/ghdl-6.0.0" -type f -name ghdl -perm -111
```

Use the exact path returned by `find` to test the executable:

```bash
"/absolute/path/returned/by/find" --version
```

If macOS reports that it cannot verify or open the executable, stop. Do not bypass Gatekeeper. Use another trusted upstream-supported method or leave GHDL as missing.

If the executable runs, register it:

```bash
esim-manager config set custom-path ghdl /absolute/path/returned/by/find
```

## 4. Final verification

```bash
esim-manager doctor
esim-manager health
env PATH=/usr/bin:/bin .venv/bin/esim-manager health
pytest -v
python -m pip check
```

A genuine 100% readiness report requires all four tools to be found and to return a parseable version. It does not prove complete eSim compatibility or validate eSim-specific Ngspice code models.

## 5. Private repository and evaluator access

The repository was observed as Public during the GitHub check. Change it manually:

1. Open https://github.com/pradeep14012004/esim-intellimanager/settings.
2. In General, scroll to Danger Zone.
3. Choose Change repository visibility and select Private.
4. Verify that `Eyantra698Sumanto` still has at least Read access after the visibility change. The collaborator permission lookup previously returned `read`.
5. Verify the repository is inaccessible when signed out.

Do not send credentials or personal access tokens by email.
