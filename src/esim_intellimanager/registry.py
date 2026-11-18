"""Single source of truth for supported external EDA tools."""
from .models import ToolSpec

TOOLS: dict[str, ToolSpec] = {
    "ngspice": ToolSpec(
        key="ngspice", display_name="Ngspice", brew_formula="ngspice",
        apt_package="ngspice", chocolatey_package="ngspice",
        msys2_package="mingw-w64-ucrt-x86_64-ngspice",
        version_args=("--version",), category="Analog simulation",
        description="SPICE circuit simulator. Verify eSim-specific code models separately.",
    ),
    "kicad": ToolSpec(
        key="kicad", display_name="KiCad", brew_formula="kicad",
        apt_package="kicad", chocolatey_package="kicad",
        msys2_package="mingw-w64-ucrt-x86_64-kicad",
        version_args=("version",), category="Schematic and PCB",
        description="Electronic design automation suite.",
    ),
    "ghdl": ToolSpec(
        key="ghdl", display_name="GHDL", brew_formula="ghdl", apt_package="ghdl",
        msys2_package="mingw-w64-ucrt-x86_64-ghdl-mcode",
        version_args=("--version",), category="Digital simulation",
        description="VHDL simulator (MSYS2 mcode backend on Windows).",
    ),
    "verilator": ToolSpec(
        key="verilator", display_name="Verilator", brew_formula="verilator",
        apt_package="verilator",
        msys2_package="mingw-w64-ucrt-x86_64-verilator",
        version_args=("--version",), category="Digital simulation",
        description="Verilog/SystemVerilog compiler and simulator.",
    ),
}


def get_tool(key: str) -> ToolSpec:
    """Return tool metadata or raise a useful KeyError."""
    try:
        return TOOLS[key.lower()]
    except KeyError as exc:
        supported = ", ".join(sorted(TOOLS))
        raise KeyError(f"Unknown tool '{key}'. Supported tools: {supported}") from exc
