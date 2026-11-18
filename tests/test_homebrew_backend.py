from esim_intellimanager.backends.base import CommandResult
from esim_intellimanager.backends.homebrew import HomebrewBackend


def test_install_builds_safe_argument_vector():
    calls = []
    def runner(args, timeout=60):
        calls.append((args, timeout))
        return CommandResult(0, "installed")
    backend = HomebrewBackend(runner=runner, brew_path="/opt/homebrew/bin/brew")
    result = backend.install("ngspice")
    assert result.returncode == 0
    assert calls[0][0] == ["/opt/homebrew/bin/brew", "install", "ngspice"]
    assert calls[0][1] == 1800


def test_reads_installed_and_latest_versions_from_brew_json():
    payload = '{"formulae":[{"installed":[{"version":"42.3"}],"versions":{"stable":"44.0"}}]}'
    backend = HomebrewBackend(runner=lambda args, timeout=60: CommandResult(0, payload))
    assert backend.installed_version("ngspice") == "42.3"
    assert backend.latest_version("ngspice") == "44.0"


def test_invalid_brew_json_returns_none():
    backend = HomebrewBackend(runner=lambda args, timeout=60: CommandResult(0, "not json"))
    assert backend.installed_version("ngspice") is None


def test_backend_discovers_brew_from_configured_prefix_without_path(
    monkeypatch, tmp_path
):
    brew = tmp_path / "bin" / "brew"
    brew.parent.mkdir(parents=True)
    brew.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    brew.chmod(0o755)
    monkeypatch.setenv("HOMEBREW_PREFIX", str(tmp_path))
    monkeypatch.setattr(
        "esim_intellimanager.backends.discovery.shutil.which",
        lambda name: None,
    )

    backend = HomebrewBackend(runner=lambda args, timeout=60: CommandResult(0, ""))
    assert backend.brew_path == str(brew.resolve())



def test_kicad_install_uses_homebrew_cask():
    calls = []

    def runner(args, timeout=60):
        calls.append(args)
        return CommandResult(0, "installed")

    backend = HomebrewBackend(runner=runner, brew_path="/opt/homebrew/bin/brew")
    assert backend.install("kicad").returncode == 0
    assert calls == [["/opt/homebrew/bin/brew", "install", "--cask", "kicad"]]


def test_kicad_installed_version_uses_cask_listing():
    calls = []

    def runner(args, timeout=60):
        calls.append(args)
        if "list" in args:
            return CommandResult(0, "kicad 10.0.6")
        return CommandResult(0, '{"casks":[{"version":"10.0.6"}]}')

    backend = HomebrewBackend(runner=runner, brew_path="/opt/homebrew/bin/brew")
    assert backend.installed_version("kicad") == "10.0.6"
    assert backend.latest_version("kicad") == "10.0.6"
    assert calls[0] == ["/opt/homebrew/bin/brew", "list", "--cask", "--versions", "kicad"]


def test_kicad_cask_upgrade_and_uninstall_use_cask_flags():
    calls = []

    def runner(args, timeout=60):
        calls.append(args)
        return CommandResult(0, "ok")

    backend = HomebrewBackend(runner=runner, brew_path="/opt/homebrew/bin/brew")
    assert backend.upgrade("kicad").returncode == 0
    assert backend.uninstall("kicad").returncode == 0
    assert calls == [
        ["/opt/homebrew/bin/brew", "upgrade", "--cask", "kicad"],
        ["/opt/homebrew/bin/brew", "uninstall", "--cask", "kicad"],
    ]
