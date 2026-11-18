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
esim-manager install ngspice
esim-manager check-update ngspice
```

To install the other registered tools, replace `ngspice` with `kicad`, `ghdl`, or `verilator`. The install/upgrade/uninstall commands change the local machine and require user review and consent before execution. A Homebrew install is not proof that eSim-specific simulator plugins/code models are available.

## 4. Run automated tests

```bash
pytest -v
```

Tests use injected fake commands and do not install or remove software.

## 5. Inspect logs and configuration

```bash
esim-manager config
cat ~/.local/state/esim-intellimanager/manager.log
```

Configuration is stored at the path printed by `esim-manager config`.
