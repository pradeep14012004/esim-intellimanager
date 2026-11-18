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
