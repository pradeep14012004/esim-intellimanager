from pathlib import Path

import pytest

from esim_intellimanager.environment import render_environment, validate_environment_name


def test_bash_exports_esim_home_custom_variables_and_existing_paths(tmp_path):
    root = tmp_path / "eSim"
    (root / "scripts").mkdir(parents=True)
    (root / "nghdl" / "src").mkdir(parents=True)
    tool_dir = tmp_path / "custom tools"
    tool_dir.mkdir()
    config = {
        "esim_root": str(root),
        "environment": {"NGHDL_MODE": "enabled", "MODEL_DIR": str(tmp_path / "models")},
        "custom_paths": {"ghdl": str(tool_dir / "ghdl")},
    }
    result = render_environment(config, "bash")
    assert f"export ESIM_HOME='{root}'" in result
    assert "export NGHDL_MODE='enabled'" in result
    assert str(root / "scripts") in result
    assert str(root / "nghdl" / "src") in result
    assert "custom tools" in result
    assert '\"$PATH\"' in result


def test_powershell_exports_are_quoted_and_use_windows_path_separator(tmp_path):
    root = tmp_path / "eSim's"
    root.mkdir()
    result = render_environment({
        "esim_root": str(root),
        "environment": {"MODEL_DIR": "C:\\models\\it's"},
    }, "powershell")
    assert "$env:ESIM_HOME = '" + str(root).replace("'", "''") + "'" in result
    assert "$env:MODEL_DIR = 'C:\\models\\it''s'" in result


def test_shell_rejects_reserved_or_invalid_environment_names():
    assert validate_environment_name("NGHDL_MODE")
    assert not validate_environment_name("PATH")
    assert not validate_environment_name("ESIM_HOME")
    assert not validate_environment_name("BAD-NAME")


def test_environment_export_rejects_control_characters():
    with pytest.raises(ValueError, match="control character"):
        render_environment({"environment": {"FOO": "bad\nvalue"}}, "bash")


def test_empty_environment_has_clear_output():
    assert render_environment({}) == "# No eSim environment settings configured."
