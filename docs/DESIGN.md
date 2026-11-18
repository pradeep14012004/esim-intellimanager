# eSim IntelliManager — Design Document

## 1. Objective

Provide a Python command-line prototype for managing external EDA tools used with eSim. The prototype demonstrates package installation, version/update checks, upgrade and uninstall operations, custom executable configuration, dependency reporting and audit logs.

## 2. Scope and platform assumptions

The implemented package backend is macOS with Homebrew. Linux/APT and Windows/Chocolatey are not implemented. The manager's architecture isolates package-manager commands behind a backend interface so additional adapters can be added later.

The demonstrated developer Mac uses Homebrew for Ngspice, KiCad and Verilator. GHDL is registered through a custom executable path pointing to a Docker wrapper. That wrapper is externally managed: the application detects and version-checks it but does not own its install/update/uninstall lifecycle.

## 3. Requirements mapping

| Task 5 requirement | Module | Evidence |
|---|---|---|
| Installation management | manager.py, backends/homebrew.py | Homebrew install and post-install executable verification |
| Update/upgrade | manager.py, backends/homebrew.py | Installed/latest package metadata, check-update and upgrade for package-managed tools |
| Configuration | config.py | User JSON settings and custom executable paths |
| Dependency checker | manager.py, cli.py | Executable/version probing, doctor and health report |
| UI/logging | cli.py, logging_config.py | CLI commands, persistent log file and log-tail view |
| Cross-platform extension | backends/factory.py | Platform identification only; Linux/Windows backends are not implemented |

## 4. Module breakdown

- **Registry:** tool identifiers, package names, version arguments and metadata.
- **Backend interface:** package-manager contract and safe command-result abstraction.
- **Homebrew backend:** formula and cask command handling, JSON version metadata and Homebrew executable discovery.
- **Executable discovery:** resolves configured custom paths, PATH and standard Homebrew locations.
- **Tool manager:** coordinates inventory, installation, version/update checks, upgrades, uninstall and dependency status.
- **Configuration manager:** loads and atomically saves settings and custom paths.
- **Logging:** console and persistent file logs.
- **CLI:** user-facing subcommands, health summary and configuration actions.

## 5. Control flows

### Package-managed installation

1. User invokes `esim-manager install <tool>`.
2. CLI validates the tool against the registry.
3. Manager checks whether its executable is already available.
4. If a custom path is configured but the executable is missing, the manager refuses to run a package install against that externally managed tool.
5. Otherwise, Homebrew installs the registered formula or cask.
6. The manager probes the executable and version again and logs the result.

### Custom executable handling

Custom paths represent executables installed or provided outside the package backend. They are eligible for dependency discovery and version checks. The manager deliberately blocks install, upgrade and uninstall package operations for a configured custom path. Update checks return an explicit externally managed message rather than misleading Homebrew metadata. This prevents a custom Docker wrapper or manually installed binary from being treated as a Homebrew package.

### Dependency health report

1. User invokes `esim-manager doctor` or `esim-manager health`.
2. Manager resolves each executable using custom paths, PATH and known Homebrew directories.
3. It runs the configured version command with a timeout.
4. CLI distinguishes missing executables from version-probe failures.
5. Readiness = fully version-verified registered tools / total registered tools × 100.
6. A missing executable or version warning returns ACTION REQUIRED and exit code 1.

Readiness measures executable/version detection only; it is not an eSim compatibility score.

### Version and update check

For Homebrew-managed tools, backend reads installed and latest formula/cask metadata. If a custom executable path is configured, update status is reported as externally managed and no package-manager metadata is used for that tool.

## 6. Error handling and safety

- Subprocess calls use argument arrays and do not invoke a shell.
- Package-manager and version commands have bounded timeouts.
- Unsupported platforms produce clear errors.
- Installations are verified after package-manager success.
- Version parsing failures are warnings, not successful verification.
- Custom paths are excluded from package-manager install/upgrade/uninstall operations.
- Tests use fake package-manager runners; ordinary unit tests do not modify the host.
- No Gatekeeper bypass or quarantine removal is performed.

## 7. Testing strategy

Unit tests cover package command composition, Homebrew metadata parsing, version checks, configuration persistence, executable discovery, manager operations, custom-path safeguards and CLI health output. The latest user-provided local run reported 50 passing tests after the custom-path safety and deep-configuration-isolation tests were added. This is recorded evidence, not a substitute for rerunning CI on future commits.

## 8. Limitations and future work

- Add Linux/APT and Windows/Chocolatey backends and CI coverage.
- GHDL lifecycle management is external in the demonstrated setup; the Docker image update is not automated by IntelliManager.
- Add semantic version constraints and eSim-release compatibility policy.
- Validate eSim-specific Ngspice code models, GHDL integration, Icarus Verilog and Verilator integration.
- Expand dependency checks to required runtime libraries and code models.
- Add opt-in real package integration tests on clean macOS systems.
