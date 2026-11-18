# eSim IntelliManager — Design Document

## 1. Objective

Automate the management of external EDA tools used with eSim. The initial proof of concept demonstrates installation and version checking while also providing status inspection, update/upgrade commands, basic configuration, dependency reporting, a dependency health summary and audit logs.

## 2. Scope and platform assumptions

The first backend targets macOS with Homebrew because that is the developer's environment. Linux and Windows support are extension points, not claims of completed support. Managing an external package is distinct from validating the custom simulator build and code models bundled or built by eSim.

## 3. Requirements mapping

| Task 5 requirement | Module | Evidence |
|---|---|---|
| Installation management | manager.py, backends/homebrew.py | esim-manager install <tool> and post-install executable verification |
| Update/upgrade | manager.py, backends/homebrew.py | check-update, upgrade |
| Configuration | config.py | JSON settings and custom paths |
| Dependency checker | manager.py, cli.py | doctor executable/version verification and health readiness summary |
| User interface/logs | cli.py, logging_config.py | CLI commands, persistent log file and logs tail viewer |

## 4. Module breakdown

- **Registry:** single source of truth for tool identifiers, Homebrew formula names, executable version commands and descriptive metadata.
- **Backend interface:** defines package-manager operations and a common command result type.
- **Homebrew backend:** isolates Homebrew command syntax and reads machine-readable formula metadata via brew info --json=v2. Homebrew executable discovery checks PATH, HOMEBREW_PREFIX, and standard installation prefixes.
- **Executable discovery:** resolves registered tool binaries from configured custom paths, PATH, and standard Homebrew bin directories. This avoids false missing-dependency reports when a shell or virtual environment omits Homebrew from PATH.
- **Tool manager service:** coordinates installation, post-install verification, inventory, update checks, upgrades and dependency status.
- **Dependency checker:** inspects each registered executable, invokes its version command with a timeout, and distinguishes missing tools from tools whose version cannot be verified.
- **Health report:** aggregates inventory into installed, missing, warning and fully verified counts. Readiness percentage equals fully verified tools divided by total registered tools, multiplied by 100.
- **Configuration manager:** loads and atomically saves user settings and custom executable paths.
- **Logging:** records operations, outcomes and errors to console and a persistent file. The CLI can display the most recent log lines.
- **CLI:** exposes user-facing subcommands without embedding package-manager logic in argument handling.

## 5. Control flow

### Installation

1. User invokes esim-manager install ngspice.
2. CLI resolves the tool in the registry.
3. Manager checks whether the executable is already present using custom paths, PATH, and standard Homebrew locations.
4. If not present, Homebrew backend runs brew install <formula> without a shell.
5. The manager checks local executable availability again.
6. Result is logged and returned as a success/failure exit code.

### Dependency health report

1. User invokes esim-manager health.
2. Manager checks the registered tool inventory using the shared executable-discovery helper.
3. CLI counts installed, missing, version-warning and fully verified tools.
4. Readiness is calculated as fully verified tools divided by all registered tools.
5. The report lists each tool and its executable path when available.
6. Missing tools or warnings produce ACTION REQUIRED; a fully verified inventory produces HEALTHY.

### Version and update check

1. Backend calls brew info --json=v2 <formula>.
2. Installed version is read from the installed array.
3. Stable version is read from the versions.stable field.
4. Manager reports whether versions differ; absent metadata is reported as unknown rather than guessed.

### Log inspection

1. User invokes esim-manager logs --lines 30.
2. CLI reads the last requested number of lines from the application log.
3. Missing or unreadable log files are reported without a traceback.

## 6. Error handling and safety

- All subprocess calls use argument arrays with shell=False behavior.
- Commands have timeouts.
- Missing Homebrew and unsupported platforms produce clear errors.
- Installation is verified after package-manager success.
- Version detection failures are surfaced as warnings instead of being treated as a verified version.
- Readiness is a package/tool detection metric and does not claim complete eSim compatibility.
- Tests inject a fake runner; tests never invoke the real package manager.
- Uninstall is explicit and separate from installation/update operations.

## 7. Testing strategy

Unit tests cover Homebrew executable discovery with and without PATH, standard-prefix tool discovery, Homebrew command composition, JSON version parsing, malformed metadata, configuration persistence, update comparison, manager operations, dependency status reporting, readiness calculation and health CLI output. Additional macOS integration tests should be run on a real Mac with Homebrew before release. Package installation in integration tests must be opt-in.

## 8. Limitations and future work

- Add Linux and Windows backends with platform-specific integration tests.
- Add semantic version constraints and compatibility policy per eSim version.
- Expand dependency checks to cover transitive system libraries and eSim-specific code models.
- Model non-Homebrew installations and custom paths more comprehensively.
- Implement transactional rollback and environment manifest export after reviewing eSim packaging invariants.
- Add GUI only if CLI usability proves insufficient.
