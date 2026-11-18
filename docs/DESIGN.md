# eSim IntelliManager — Design Document

## 1. Objective

Automate the management of external EDA tools used with eSim. The initial proof of concept demonstrates installation and version checking while also providing status inspection, update/upgrade commands, basic configuration, dependency reporting and audit logs.

## 2. Scope and platform assumptions

The first backend targets macOS with Homebrew because that is the developer's environment. Linux and Windows support are extension points, not claims of completed support. Managing an external package is distinct from validating the custom simulator build and code models bundled or built by eSim.

## 3. Requirements mapping

| Task 5 requirement | Module | Evidence |
|---|---|---|
| Installation management | `manager.py`, `backends/homebrew.py` | `esim-manager install <tool>` |
| Update/upgrade | `manager.py`, `backends/homebrew.py` | `check-update`, `upgrade` |
| Configuration | `config.py` | JSON settings and custom paths |
| Dependency checker | `manager.py` | `doctor` inventory |
| User interface/logs | `cli.py`, `logging_config.py` | CLI output and persistent logs |

## 4. Module breakdown

- **Registry:** single source of truth for tool identifiers, Homebrew formula names, executable version commands and descriptive metadata.
- **Backend interface:** defines package-manager operations and a common command result type.
- **Homebrew backend:** isolates Homebrew command syntax and reads machine-readable formula metadata via `brew info --json=v2`.
- **Tool manager service:** coordinates installation, post-install verification, inventory, update checks, and upgrades.
- **Configuration manager:** loads and atomically saves user settings and custom executable paths.
- **Logging:** records operations, outcomes and errors to console and a persistent file.
- **CLI:** exposes user-facing subcommands without embedding package-manager logic in argument handling.

## 5. Control flow

### Installation

1. User invokes `esim-manager install ngspice`.
2. CLI resolves the tool in the registry.
3. Manager checks whether the executable is already present.
4. If not present, Homebrew backend runs `brew install <formula>` without a shell.
5. The manager checks local executable availability again.
6. Result is logged and returned as a success/failure exit code.

### Version and update check

1. Backend calls `brew info --json=v2 <formula>`.
2. Installed version is read from the `installed` array.
3. Stable version is read from the `versions.stable` field.
4. Manager reports whether versions differ; absent metadata is reported as unknown rather than guessed.

## 6. Error handling and safety

- All subprocess calls use argument arrays with `shell=False` behavior.
- Commands have timeouts.
- Missing Homebrew and unsupported platforms produce clear errors.
- Installation is verified after package-manager success.
- Tests inject a fake runner; tests never invoke the real package manager.
- Uninstall is explicit and separate from installation/update operations.

## 7. Testing strategy

Unit tests cover Homebrew command composition, JSON version parsing, malformed metadata, configuration persistence and update comparison. Additional macOS integration tests should be run on a real Mac with Homebrew before release. Package installation in integration tests must be opt-in.

## 8. Limitations and future work

- Add Linux and Windows backends with platform-specific integration tests.
- Add semantic version constraints and compatibility policy per eSim version.
- Model non-Homebrew installations and custom paths more comprehensively.
- Implement transactional rollback and environment manifest export after reviewing eSim packaging invariants.
- Add GUI only if CLI usability proves insufficient.
