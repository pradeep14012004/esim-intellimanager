import logging
from pathlib import Path

import pytest

from esim_intellimanager.compatibility import (
    DEFAULT_PROFILE,
    evaluate_compatibility,
    list_bundled_profiles,
    load_profile,
    validate_profile,
)
from esim_intellimanager.registry import TOOLS


class FakeManager:
    def __init__(self, states):
        self.states = states
        self.calls = []

    def status(self, key):
        self.calls.append(key)
        return self.states[key]


def state(key, installed=True, version="1.2.0", error=None):
    from types import SimpleNamespace
    return SimpleNamespace(
        installed=installed,
        version=version,
        error=error,
    )


def all_states(version="1.2.0"):
    return {key: state(key, version=version) for key in TOOLS}


def test_default_profile_requires_registered_tools():
    profile = validate_profile(DEFAULT_PROFILE)
    assert set(profile["required_tools"]) == set(TOOLS)


def test_all_required_tools_with_no_bounds_are_compatible():
    manager = FakeManager(all_states())
    report = evaluate_compatibility(manager, DEFAULT_PROFILE)
    assert report.status == "COMPATIBLE"
    assert len(report.items) == 4
    assert all(item.status == "COMPATIBLE" for item in report.items)


def test_missing_required_tool_is_incompatible():
    states = all_states()
    states["ghdl"] = state("ghdl", installed=False, version=None)
    report = evaluate_compatibility(FakeManager(states), DEFAULT_PROFILE)
    assert report.status == "INCOMPATIBLE"
    assert next(item for item in report.items if item.key == "ghdl").status == "INCOMPATIBLE"


def test_unreadable_version_is_unknown():
    states = all_states()
    states["ngspice"] = state("ngspice", version=None, error="version probe failed")
    report = evaluate_compatibility(FakeManager(states), DEFAULT_PROFILE)
    assert report.status == "UNKNOWN"
    assert next(item for item in report.items if item.key == "ngspice").status == "UNKNOWN"


def test_minimum_version_boundary_and_failure():
    profile = {
        "profile_name": "minimum test",
        "required_tools": ["ngspice"],
        "version_constraints": {"ngspice": {"min_version": "1.2.0"}},
    }
    assert evaluate_compatibility(FakeManager({"ngspice": state("ngspice", version="1.2.0")}), profile).status == "COMPATIBLE"
    assert evaluate_compatibility(FakeManager({"ngspice": state("ngspice", version="1.1.9")}), profile).status == "INCOMPATIBLE"


def test_maximum_version_boundary_and_failure():
    profile = {
        "required_tools": ["ngspice"],
        "version_constraints": {"ngspice": {"max_version": "2.0"}},
    }
    assert evaluate_compatibility(FakeManager({"ngspice": state("ngspice", version="2.0.0")}), profile).status == "COMPATIBLE"
    assert evaluate_compatibility(FakeManager({"ngspice": state("ngspice", version="2.0.1")}), profile).status == "INCOMPATIBLE"


@pytest.mark.parametrize("profile", [
    [],
    {"required_tools": []},
    {"required_tools": ["not-a-tool"]},
    {"required_tools": ["ngspice", "ngspice"]},
    {"required_tools": ["ngspice"], "version_constraints": {"kicad": {"min_version": "1"}}},
    {"required_tools": ["ngspice"], "version_constraints": {"ngspice": {"min_version": "v1"}}},
    {"required_tools": ["ngspice"], "version_constraints": {"ngspice": {"min_version": "1.2beta"}}},
    {"required_tools": ["ngspice"], "version_constraints": {"ngspice": {"max_version": "1.2.0-rc1"}}},
    {"required_tools": ["ngspice"], "version_constraints": {"ngspice": {"min_version": "1..2"}}},
    {"required_tools": ["ngspice"], "version_constraints": {"ngspice": {"min_version": "2", "max_version": "1"}}},
])
def test_invalid_profiles_are_rejected(profile):
    with pytest.raises(ValueError):
        validate_profile(profile)


def test_profile_load_from_json(tmp_path):
    path = tmp_path / "compat.json"
    path.write_text(
        '{"profile_name":"local","required_tools":["ngspice"],'
        '"version_constraints":{"ngspice":{"min_version":"1.0"}}}',
        encoding="utf-8",
    )
    profile = load_profile(path)
    assert profile["profile_name"] == "local"
    assert profile["required_tools"] == ["ngspice"]


def test_missing_profile_file_has_clear_error(tmp_path):
    with pytest.raises(ValueError, match="Cannot read compatibility profile"):
        load_profile(tmp_path / "missing.json")


def test_unknown_takes_precedence_over_compatible_but_not_incompatible():
    states = all_states()
    states["ghdl"] = state("ghdl", version=None, error="unavailable")
    assert evaluate_compatibility(FakeManager(states), DEFAULT_PROFILE).status == "UNKNOWN"
    states["ngspice"] = state("ngspice", installed=False, version=None)
    assert evaluate_compatibility(FakeManager(states), DEFAULT_PROFILE).status == "INCOMPATIBLE"
def test_version_constraint_keys_are_normalized():
    profile = validate_profile({
        "required_tools": ["ngspice"],
        "version_constraints": {"NGSPICE": {"min_version": "1.0"}},
    })
    assert profile["version_constraints"] == {"ngspice": {"min_version": "1.0"}}


def test_duplicate_version_constraint_keys_after_normalization_are_rejected():
    with pytest.raises(ValueError, match="Duplicate version constraints"):
        validate_profile({
            "required_tools": ["ngspice"],
            "version_constraints": {
                "ngspice": {"min_version": "1.0"},
                "NGSPICE": {"max_version": "2.0"},
            },
        })



def test_numeric_dotted_versions_compare_with_zero_padded_components():
    profile = {
        "required_tools": ["ngspice"],
        "version_constraints": {
            "ngspice": {"min_version": "1.2", "max_version": "1.2.0"},
        },
    }
    report = evaluate_compatibility(
        FakeManager({"ngspice": state("ngspice", version="1.2.0")}),
        profile,
    )
    assert report.status == "COMPATIBLE"


def test_detected_prerelease_version_is_unknown_when_bounds_are_configured():
    profile = {
        "required_tools": ["ngspice"],
        "version_constraints": {"ngspice": {"min_version": "1.2.0"}},
    }
    report = evaluate_compatibility(
        FakeManager({"ngspice": state("ngspice", version="1.2.0-rc1")}),
        profile,
    )
    item = report.items[0]
    assert report.status == "UNKNOWN"
    assert item.status == "UNKNOWN"
    assert "Cannot compare detected version" in item.message


def test_esim_26_ubuntu_2404_profile_is_loadable_and_scoped():
    profile = load_profile(
        Path(__file__).parents[1] / "profiles" / "esim-2.6-ubuntu-24.04.json"
    )
    assert profile["required_tools"] == ["ngspice", "kicad", "ghdl", "verilator"]
    assert profile["version_constraints"] == {
        "ngspice": {"min_version": "45.2", "max_version": "45.2"},
        "kicad": {"min_version": "9"},
        "verilator": {"min_version": "5"},
    }



def test_bundled_profiles_are_discoverable_and_load_from_package_resources():
    names = list_bundled_profiles()
    assert names == ("esim-2.6-ubuntu-24.04", "esim-prototype")

    prototype = load_profile("bundled:esim-prototype")
    assert prototype["profile_name"] == "eSim prototype baseline"
    assert prototype["required_tools"] == ["ngspice", "kicad", "ghdl", "verilator"]

    ubuntu = load_profile("bundled:esim-2.6-ubuntu-24.04")
    assert ubuntu["profile_name"] == "eSim 2.6 on Ubuntu 24.04"
    assert ubuntu["version_constraints"]["ngspice"] == {
        "min_version": "45.2",
        "max_version": "45.2",
    }


def test_unknown_bundled_profile_lists_available_names():
    with pytest.raises(ValueError, match="Unknown bundled compatibility profile") as exc:
        load_profile("bundled:missing-profile")
    assert "esim-prototype" in str(exc.value)



def test_profile_dependency_checks_find_files_commands_modules_and_env(tmp_path, monkeypatch):
    import os
    from types import SimpleNamespace

    root = tmp_path / "eSim"
    (root / "nghdl" / "src").mkdir(parents=True)
    (root / "nghdl" / "src" / "ghdl.cm").write_text("stub", encoding="utf-8")
    monkeypatch.setenv("ESIM_TEST_MODE", "enabled")
    profile = {
        "profile_name": "integration checks",
        "required_tools": ["ngspice"],
        "dependency_checks": [
            {"kind": "directory", "name": "NGHDL source", "path": "nghdl/src"},
            {"kind": "file", "name": "GHDL code model", "path": "nghdl/src/ghdl.cm"},
            {"kind": "command", "name": "Python command", "command": "python"},
            {"kind": "environment", "name": "Test mode", "variable": "ESIM_TEST_MODE", "expected": "enabled"},
            {"kind": "python_module", "name": "JSON module", "module": "json"}
        ],
    }
    manager = FakeManager({"ngspice": state("ngspice", version="47")})
    manager.config = SimpleNamespace(data={"esim_root": str(root)})
    report = evaluate_compatibility(manager, profile)
    assert report.status == "COMPATIBLE"
    assert len(report.dependency_items) == 5
    assert all(item.status == "COMPATIBLE" for item in report.dependency_items)


def test_esim_relative_dependency_without_root_is_unknown():
    from types import SimpleNamespace
    profile = {
        "profile_name": "root required",
        "required_tools": ["ngspice"],
        "dependency_checks": [{"kind": "directory", "name": "NGHDL", "path": "nghdl"}],
    }
    manager = FakeManager({"ngspice": state("ngspice", version="47")})
    manager.config = SimpleNamespace(data={})
    report = evaluate_compatibility(manager, profile)
    assert report.status == "UNKNOWN"
    assert report.dependency_items[0].status == "UNKNOWN"


def test_dependency_check_fails_when_required_file_is_missing(tmp_path):
    from types import SimpleNamespace
    profile = {
        "profile_name": "missing plugin",
        "required_tools": ["ngspice"],
        "dependency_checks": [{"kind": "file", "name": "NGHDL code model", "path": "missing.cm"}],
    }
    manager = FakeManager({"ngspice": state("ngspice", version="47")})
    manager.config = SimpleNamespace(data={"esim_root": str(tmp_path)})
    report = evaluate_compatibility(manager, profile)
    assert report.status == "INCOMPATIBLE"
    assert report.dependency_items[0].status == "INCOMPATIBLE"


def test_invalid_dependency_check_schema_is_rejected():
    with pytest.raises(ValueError, match="dependency_checks"):
        validate_profile({
            "required_tools": ["ngspice"],
            "dependency_checks": [{"kind": "unknown", "name": "bad"}],
        })



def test_shared_library_dependency_uses_platform_lookup(monkeypatch):
    from types import SimpleNamespace
    monkeypatch.setattr(
        "esim_intellimanager.compatibility.ctypes.util.find_library",
        lambda name: "libngspice.so.0" if name == "ngspice" else None,
    )
    profile = {
        "profile_name": "library check",
        "required_tools": ["ngspice"],
        "dependency_checks": [
            {"kind": "shared_library", "name": "Ngspice shared library", "library": "ngspice"}
        ],
    }
    manager = FakeManager({"ngspice": state("ngspice", version="47")})
    manager.config = SimpleNamespace(data={})
    report = evaluate_compatibility(manager, profile)
    assert report.status == "COMPATIBLE"
    assert report.dependency_items[0].installed_version == "libngspice.so.0"



def test_binary_dependency_check_reports_unresolved_shared_libraries(tmp_path, monkeypatch):
    from types import SimpleNamespace
    import esim_intellimanager.compatibility as compatibility

    binary = tmp_path / "ngspice"
    binary.write_bytes(b"test binary")
    monkeypatch.setattr(compatibility.sys, "platform", "linux")
    monkeypatch.setattr(compatibility.os, "name", "posix")
    monkeypatch.setattr(compatibility.shutil, "which",
        lambda name: "/usr/bin/readelf" if name == "readelf" else None)
    monkeypatch.setattr(compatibility.subprocess, "run", lambda *args, **kwargs:
        SimpleNamespace(returncode=0, stdout=(
            " 0x00000001 (NEEDED) Shared library: [libc.so.6]\\n"
            " 0x00000001 (NEEDED) Shared library: [libmissing-esim.so.1]\\n"
        ), stderr=""))
    monkeypatch.setattr(compatibility.ctypes.util, "find_library",
        lambda name: "libc.so.6" if name == "libc.so.6" else None)
    manager = FakeManager({"ngspice": state("ngspice", version="47")})
    manager.config = SimpleNamespace(data={})
    report = evaluate_compatibility(manager, {
        "profile_name": "binary dependencies",
        "required_tools": ["ngspice"],
        "dependency_checks": [
            {"kind": "binary_dependencies", "name": "Ngspice linked libraries", "path": str(binary)}
        ],
    })
    assert report.status == "INCOMPATIBLE"
    assert "libmissing-esim.so.1" in report.dependency_items[0].message


def test_binary_dependency_check_passes_when_all_libraries_resolve(tmp_path, monkeypatch):
    from types import SimpleNamespace
    import esim_intellimanager.compatibility as compatibility

    binary = tmp_path / "ngspice"
    binary.write_bytes(b"test binary")
    monkeypatch.setattr(compatibility.sys, "platform", "linux")
    monkeypatch.setattr(compatibility.os, "name", "posix")
    monkeypatch.setattr(compatibility.shutil, "which",
        lambda name: "/usr/bin/readelf" if name == "readelf" else None)
    monkeypatch.setattr(compatibility.subprocess, "run", lambda *args, **kwargs:
        SimpleNamespace(returncode=0, stdout="Shared library: [libc.so.6]\\n", stderr=""))
    monkeypatch.setattr(compatibility.ctypes.util, "find_library", lambda name: name)
    manager = FakeManager({"ngspice": state("ngspice", version="47")})
    manager.config = SimpleNamespace(data={})
    report = evaluate_compatibility(manager, {
        "profile_name": "binary dependencies",
        "required_tools": ["ngspice"],
        "dependency_checks": [
            {"kind": "binary_dependencies", "name": "Ngspice linked libraries", "path": str(binary)}
        ],
    })
    assert report.status == "COMPATIBLE"
    assert "All 1 discovered linked libraries are resolvable" in report.dependency_items[0].message
