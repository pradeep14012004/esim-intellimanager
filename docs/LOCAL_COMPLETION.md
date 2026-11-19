# Final Host and Submission Verification — eSim IntelliManager 0.1.1

This document separates checks supported by recorded evidence from tasks that still require the developer's own machine or GitHub account.

## Verified package release

- Production PyPI version: [esim-intellimanager 0.1.1](https://pypi.org/project/esim-intellimanager/0.1.1/).
- A clean Python 3.11.9 virtual environment on macOS successfully installed `esim-intellimanager==0.1.1`.
- `pip show` reported version 0.1.1 in that environment.
- After refreshing the zsh command cache, `command -v esim-manager` resolved to `/tmp/esim-release-test/bin/esim-manager`.
- `esim-manager --version` returned `eSim IntelliManager 0.1.1`, and `esim-manager --help` displayed the full command list.

Reproduce the clean-install check:

```bash
python3 -m venv /tmp/esim-release-test
source /tmp/esim-release-test/bin/activate
python -m pip install --no-cache-dir --index-url https://pypi.org/simple esim-intellimanager==0.1.1
python -m pip show esim-intellimanager
rehash
command -v esim-manager
esim-manager --version
esim-manager --help
python -m pip check
```

## Previously recorded host EDA smoke tests

The project validation record reports:

- Ngspice 47 ran a DC voltage-divider operating-point test and returned 5.000 V.
- KiCad CLI 10.0.8 returned its version.
- Verilator 5.054 completed `--lint-only --Wall` on a small SystemVerilog module.
- GHDL 6.0.0 returned its version through a Docker wrapper.

The GHDL wrapper and Docker image lifecycle are externally managed. A full VHDL compile/simulate test and full eSim co-simulation are not claimed here. Re-run host commands before recording the demo and show the actual output.

## Verified GitHub Actions

Successful main-branch run:
https://github.com/pradeep14012004/esim-intellimanager/actions/runs/44463413373

All 11 jobs passed:
- Nine OS/Python matrix jobs: macOS, Ubuntu and Windows with Python 3.10, 3.11 and 3.12.
- Python wheel/source distribution build and validation.
- Live Windows MSYS2 UCRT64 integration: four EDA packages installed, Verilator removed and reinstalled through IntelliManager, executable smoke checks passed, and 130 tests passed in the UCRT64 environment.

This is a disposable GitHub-hosted runner result. It does not replace local package-operation validation on a developer-owned Windows, macOS or Linux host.

## Local regression still to run

After PR #12 is merged, pull the latest main branch and run on the developer Mac:

```bash
cd ~/Downloads/esim-intellimanager
git pull --ff-only origin main
source .venv/bin/activate
python -m pip install -e '.[test]'
pytest -v
python -m pip check
esim-manager --version
esim-manager system-info
esim-manager list
esim-manager doctor
esim-manager health
```

Record the real command outputs. Do not mark local regression complete until these commands have been run successfully on that machine.

## Repository and handoff actions

The GitHub repository is confirmed **Private**:
https://github.com/pradeep14012004/esim-intellimanager

The current collaborator permission lookup for `Eyantra698Sumanto` returned `none`. Add the evaluator with at least Read access, then verify the permission:
https://github.com/pradeep14012004/esim-intellimanager/settings/access

The GitHub release `v0.1.1` exists, but its current metadata still marks it as a pre-release. Edit the release and clear **Set as a pre-release** if it is intended to be the stable production release:
https://github.com/pradeep14012004/esim-intellimanager/releases/edit/450913580

The following are manual handoff tasks and are not represented as complete:
- Record the 5–10 minute demo using `docs/DEMO_SCRIPT.md`.
- Attach the final report PDF.
- Send the repository link and report to `contact-esim@fossee.in`.

Do not send credentials or API tokens by email.