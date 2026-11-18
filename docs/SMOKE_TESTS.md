# EDA Smoke Tests (Prototype)

## Run

Run all registered tool checks:

```bash
esim-manager smoke-test
```

Run selected tools only:

```bash
esim-manager smoke-test ngspice ghdl
esim-manager smoke-test verilator
esim-manager smoke-test kicad
```

Smoke tests are opt-in and do not install, upgrade or remove packages. Each test writes only to a temporary directory and invokes the detected executable with a timeout.

## What is executed

| Tool | Check | What a pass establishes |
|---|---|---|
| Ngspice | Runs a DC operating-point voltage-divider deck | Batch SPICE simulation executed and produced the expected approximately 5 V output |
| GHDL | Analyzes, elaborates and runs a minimal VHDL-2008 testbench | VHDL toolchain completed a small simulation |
| Verilator | Runs SystemVerilog `--lint-only` on a small module | Verilator parsed and linted the design |
| KiCad | Probes `kicad-cli sch export netlist --help` | The schematic netlist-export CLI command is available; **this is not a schematic export test** |

The KiCad check is intentionally described as a CLI capability probe. A version-stable, valid schematic fixture is still needed before this project can claim an actual netlist-export integration test.

## Exit status

- `0`: all selected smoke tests passed.
- `1`: at least one selected tool is missing or its smoke test failed.
- `2`: the CLI could not initialize the manager or arguments were invalid.

## Notes

- GHDL may be a native executable or a user-configured wrapper such as the Docker wrapper. The same analysis/elaboration/run commands are passed through to that executable.
- Docker-backed wrappers require Docker to be running and the configured image to be available.
- These tests validate small standalone tool workflows, not eSim plugins, code models, co-simulation or complete eSim project compatibility.
- Run the smoke tests on each target OS. Passing on macOS does not establish Windows or Linux integration.
