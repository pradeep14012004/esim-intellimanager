# Execution and Testing Instructions

## 1. Install prerequisites

1. Use a supported macOS release and Python 3.10+.
2. Install Homebrew using the official guide at https://brew.sh/.
3. Confirm Homebrew is installed. IntelliManager searches PATH and standard prefixes (/opt/homebrew/bin for Apple Silicon and /usr/local/bin for Intel macOS), and respects HOMEBREW_PREFIX. A shell PATH entry is therefore not required for dependency discovery.

   ~~~bash
   brew --version
   ~~~

## 2. Install IntelliManager

~~~bash
cd esim-intellimanager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[test]'
~~~

## 3. Run the prototype

~~~bash
esim-manager --version
esim-manager list
esim-manager doctor
esim-manager health
esim-manager logs --lines 30
esim-manager install ngspice
esim-manager check-update ngspice
~~~

To install the other registered tools, replace ngspice with kicad, ghdl, or verilator. The install/upgrade/uninstall commands change the local machine and require user review and consent before execution. A Homebrew install is not proof that eSim-specific simulator plugins/code models are available.

### Executable discovery

The dependency checker searches in this order:
1. A configured custom executable path for the tool.
2. The current process PATH.
3. The bin directory under HOMEBREW_PREFIX, when set.
4. Standard Homebrew locations: /opt/homebrew/bin (Apple Silicon), /usr/local/bin (Intel macOS), and /home/linuxbrew/.linuxbrew/bin (Linuxbrew).

The Homebrew backend uses the same discovery strategy to locate the brew executable. This protects detection from shell or virtual-environment PATH omissions; it does not install Homebrew or change the user's shell configuration.

### Dependency checker

esim-manager doctor checks every registered tool by locating its executable and running its configured version command. It reports:
- [OK]: executable found and version detected.
- [MISSING]: executable not found, with an install command.
- [WARNING]: executable found but its version could not be verified.

### Dependency health report

Run:

~~~bash
esim-manager health
~~~

The report displays total registered, installed, missing, warning and fully verified tool counts. Readiness is calculated as:

fully verified tools / total registered tools × 100

A missing tool or version warning results in ACTION REQUIRED and exit code 1. A fully verified inventory results in HEALTHY and exit code 0. This is a tool-presence health indicator, not a guarantee of eSim compatibility.

### Logs and configuration

~~~bash
esim-manager logs
esim-manager logs --lines 100
esim-manager config show
esim-manager config set auto-update true
~~~

The log file is stored at ~/.local/state/esim-intellimanager/manager.log. Configuration is stored at the path printed by esim-manager config show.

## 4. Run automated tests

~~~bash
pytest -v
python -m pip check
~~~

Tests use injected fake commands and temporary directories; they do not install or remove software.
