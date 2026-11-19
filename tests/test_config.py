 
import argparse
import json
from pathlib import Path

from esim_intellimanager.config import ConfigManager, DEFAULT_CONFIG
from esim_intellimanager.cli import handle_config


def test_config_is_created_and_reloaded(tmp_path: Path):
    path = tmp_path / "config.json"

    config = ConfigManager(path)
    config.data["auto_update"] = True
    config.save()

    loaded = ConfigManager(path)

    assert loaded.data["auto_update"] is True
    assert loaded.data["schema_version"] == 1


def test_invalid_config_is_reported(tmp_path: Path):
    path = tmp_path / "bad.json"
    path.write_text("{bad", encoding="utf-8")

    try:
        ConfigManager(path)
    except ValueError as exc:
        assert "Cannot read configuration" in str(exc)
    else:
        raise AssertionError("Invalid config must be rejected")


def test_config_show(tmp_path: Path, capsys):
    config = ConfigManager(tmp_path / "config.json")

    args = argparse.Namespace(config_action="show")
    result = handle_config(args, config)

    output = capsys.readouterr().out

    assert result == 0
    assert "Current configuration" in output
    assert "auto_update" in output


def test_config_set_auto_update(tmp_path: Path):
    config = ConfigManager(tmp_path / "config.json")

    args = argparse.Namespace(
        config_action="set",
        key="auto-update",
        values=["true"],
    )

    assert handle_config(args, config) == 0
    assert config.data["auto_update"] is True

    reloaded = ConfigManager(config.path)
    assert reloaded.data["auto_update"] is True


def test_config_set_package_manager(tmp_path: Path):
    config = ConfigManager(tmp_path / "config.json")

    args = argparse.Namespace(
        config_action="set",
        key="package-manager",
        values=["homebrew"],
    )

    assert handle_config(args, config) == 0
    assert config.data["package_manager"] == "homebrew"


def test_config_set_custom_path(tmp_path: Path):
    config = ConfigManager(tmp_path / "config.json")

    args = argparse.Namespace(
        config_action="set",
        key="custom-path",
        values=["ngspice", "/opt/homebrew/bin/ngspice"],
    )

    assert handle_config(args, config) == 0
    assert config.data["custom_paths"]["ngspice"] == str(
        Path("/opt/homebrew/bin/ngspice").expanduser()
    )


def test_config_reset(tmp_path: Path):
    config = ConfigManager(tmp_path / "config.json")
    config.data["auto_update"] = True
    config.data["package_manager"] = "homebrew"
    config.save()

    args = argparse.Namespace(config_action="reset")

    assert handle_config(args, config) == 0
    assert config.data == DEFAULT_CONFIG

    reloaded = ConfigManager(config.path)
    assert reloaded.data == DEFAULT_CONFIG


def test_invalid_auto_update_value(tmp_path: Path):
    config = ConfigManager(tmp_path / "config.json")

    args = argparse.Namespace(
        config_action="set",
        key="auto-update",
        values=["maybe"],
    )

    assert handle_config(args, config) == 2


def test_invalid_custom_tool(tmp_path: Path):
    config = ConfigManager(tmp_path / "config.json")

    args = argparse.Namespace(
        config_action="set",
        key="custom-path",
        values=["unknown-tool", "/some/path"],
    )

    assert handle_config(args, config) == 2


def test_nested_default_values_are_not_shared_between_instances(tmp_path):
    first = ConfigManager(tmp_path / "first.json")
    second = ConfigManager(tmp_path / "second.json")

    first.data["custom_paths"]["ngspice"] = "/tmp/custom-ngspice"
    first.data["preferred_tools"].append("custom-tool")

    assert second.data["custom_paths"] == {}
    assert "custom-tool" not in second.data["preferred_tools"]
    assert DEFAULT_CONFIG["custom_paths"] == {}
    assert "custom-tool" not in DEFAULT_CONFIG["preferred_tools"]




def test_config_set_eSim_root_and_environment_variable(tmp_path, capsys):
    config = ConfigManager(tmp_path / "config.json")
    root = tmp_path / "eSim"
    root.mkdir()
    assert handle_config(argparse.Namespace(
        config_action="set", key="esim-root", values=[str(root)]
    ), config) == 0
    assert handle_config(argparse.Namespace(
        config_action="set", key="env", values=["NGHDL_MODE", "enabled"]
    ), config) == 0
    reloaded = ConfigManager(config.path)
    assert reloaded.data["esim_root"] == str(root.resolve())
    assert reloaded.data["environment"]["NGHDL_MODE"] == "enabled"


def test_config_rejects_invalid_environment_names(tmp_path):
    config = ConfigManager(tmp_path / "config.json")
    assert handle_config(argparse.Namespace(
        config_action="set", key="env", values=["PATH", "/tmp/override"]
    ), config) == 2
    assert "PATH" not in config.data["environment"]


def test_config_rejects_nonexistent_esim_root(tmp_path):
    config = ConfigManager(tmp_path / "config.json")
    assert handle_config(argparse.Namespace(
        config_action="set", key="esim-root", values=[str(tmp_path / "missing")]
    ), config) == 2
    assert config.data["esim_root"] is None
