# Execution and Testing Instructions

## 1. Install prerequisites

1. Use a supported macOS release and Python 3.10+.
2. Install Homebrew using the official guide at https://brew.sh/.
3. Confirm Homebrew is on `PATH`:

   ```bash
   brew --version
   ```

## 2. Install IntelliManager

```bash
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
```

## 3. Run the prototype

```bash
esim-manager --version
esim-manager list
esim-manager doctor
esim-manager logs --lines 30
esim-manager install ngspice
esim-manager check-update ngspice
```

To install the other registered tools, replace `ngspice` with `kicad`, `ghdl`, or `verilator`. The install/upgrade/uninstall commands change the local machine and require user review and consent before execution. A Homebrew install is not proof that eSim-specific simulator plugins/code models are available.

### Dependency checker

`esim-manager doctor` checks every registered tool by locating its executable and running its configured version command. It reports:
- `[OK]`: executable found and version detected.
- `[MISSING]`: executable not found, with an install command.
- `[WARNING]`: executable found but version could not be verified.

The final summary reports how many tools are fully verified. This prototype checks registered external EDA tools; it is not a transitive dependency resolver.

### Logs and configuration

```bash
esim-manager logs
esim-manager logs --lines 100
esim-manager config show
esim-manager config set auto-update true
```

The log file is stored at `~/.local/state/esim-intellimanager/manager.log`. Configuration is stored at the path printed by `esim-manager config show`.

## 4. Run automated tests

```bash
pytest -v
python -m pip check
```

Tests use injected fake commands and do not install or remove software.
