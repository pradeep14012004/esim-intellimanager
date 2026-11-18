from esim_intellimanager.backends.discovery import find_executable, homebrew_bin_dirs


def _make_executable(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    path.chmod(0o755)
    return path


def test_homebrew_bin_dirs_prefers_configured_prefix(monkeypatch, tmp_path):
    monkeypatch.setenv("HOMEBREW_PREFIX", str(tmp_path))
    directories = homebrew_bin_dirs()
    assert directories[0] == tmp_path / "bin"


def test_find_executable_uses_configured_homebrew_prefix_when_not_on_path(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(
        "esim_intellimanager.backends.discovery.shutil.which",
        lambda name: None,
    )
    executable = _make_executable(tmp_path / "bin" / "ngspice")
    monkeypatch.setenv("HOMEBREW_PREFIX", str(tmp_path))

    assert find_executable(("ngspice",)) == str(executable.resolve())


def test_find_executable_returns_none_when_not_found(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "esim_intellimanager.backends.discovery.shutil.which",
        lambda name: None,
    )
    monkeypatch.setenv("HOMEBREW_PREFIX", str(tmp_path))

    assert find_executable(("not-a-real-tool",)) is None



def test_find_executable_uses_standard_homebrew_prefix_without_path(
    monkeypatch, tmp_path
):
    monkeypatch.delenv("HOMEBREW_PREFIX", raising=False)
    monkeypatch.setattr(
        "esim_intellimanager.backends.discovery.shutil.which",
        lambda name: None,
    )
    monkeypatch.setattr(
        "esim_intellimanager.backends.discovery._DEFAULT_HOMEBREW_PREFIXES",
        (str(tmp_path),),
    )
    executable = _make_executable(tmp_path / "bin" / "verilator")

    assert find_executable(("verilator",)) == str(executable.resolve())
