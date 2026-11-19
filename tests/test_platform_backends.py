from esim_intellimanager.backends.apt import AptBackend
from esim_intellimanager.backends.base import CommandResult
from esim_intellimanager.backends.chocolatey import ChocolateyBackend
from esim_intellimanager.backends.msys2 import Msys2Backend
from esim_intellimanager.registry import get_tool


def test_apt_install_uses_sudo_and_safe_args():
    calls = []
    backend = AptBackend(runner=lambda args, timeout=60: calls.append(args) or CommandResult(0, "ok"))
    assert backend.install("ngspice").returncode == 0
    assert calls == [["sudo", "apt-get", "install", "-y", "ngspice"]]


def test_apt_reads_dpkg_and_candidate_versions():
    def runner(args, timeout=60):
        if args[0] == "dpkg-query":
            assert args == ["dpkg-query", "-W", "-f=${Version}", "ngspice"]
            return CommandResult(0, "42+ds-3build1\n")
        return CommandResult(0, "ngspice:\n  Installed: 42+ds-3build1\n  Candidate: 45.2+ds-1\n")
    backend = AptBackend(runner=runner)
    assert backend.installed_version("ngspice") == "42+ds-3build1"
    assert backend.latest_version("ngspice") == "45.2+ds-1"


def test_chocolatey_install_and_upgrade_commands():
    calls = []
    backend = ChocolateyBackend(runner=lambda args, timeout=60: calls.append(args) or CommandResult(0, "ok"))
    backend.install("ngspice")
    backend.upgrade("ngspice")
    backend.uninstall("ngspice")
    assert calls == [
        ["choco", "install", "ngspice", "-y", "--no-progress"],
        ["choco", "upgrade", "ngspice", "-y", "--no-progress"],
        ["choco", "uninstall", "ngspice", "-y", "--no-progress"],
    ]


def test_chocolatey_version_metadata_parsing():
    def runner(args, timeout=60):
        if "list" in args:
            return CommandResult(0, "ngspice|46.0.0\n")
        return CommandResult(0, "ngspice|47.0.0\n")
    backend = ChocolateyBackend(runner=runner)
    assert backend.installed_version("ngspice") == "46.0.0"
    assert backend.latest_version("ngspice") == "47.0.0"


def test_chocolatey_rejects_unmapped_tool():
    backend = ChocolateyBackend(runner=lambda args, timeout=60: CommandResult(0, ""))
    try:
        backend.package_for(get_tool("ghdl"))
    except ValueError as exc:
        assert "no verified Chocolatey package mapping" in str(exc)
    else:
        raise AssertionError("Unmapped package must not be installed")


def test_apt_maps_all_registered_tools():
    backend = AptBackend(runner=lambda args, timeout=60: CommandResult(0, ""))
    assert [backend.package_for(get_tool(key)) for key in ("ngspice", "kicad", "ghdl", "verilator")] == [
        "ngspice", "kicad", "ghdl", "verilator"
    ]


def test_msys2_install_upgrade_remove_commands():
    calls = []
    backend = Msys2Backend(runner=lambda args, timeout=60: calls.append(args) or CommandResult(0, "ok"))
    backend.install("mingw-w64-ucrt-x86_64-ngspice")
    backend.upgrade("mingw-w64-ucrt-x86_64-ngspice")
    backend.uninstall("mingw-w64-ucrt-x86_64-ngspice")
    assert calls == [
        ["pacman", "-Syu", "--noconfirm", "mingw-w64-ucrt-x86_64-ngspice"],
        ["pacman", "-Syu", "--noconfirm", "mingw-w64-ucrt-x86_64-ngspice"],
        ["pacman", "-Rns", "--noconfirm", "mingw-w64-ucrt-x86_64-ngspice"],
    ]


def test_msys2_installed_and_latest_version_parsing():
    def runner(args, timeout=60):
        if "-Q" in args:
            return CommandResult(0, "mingw-w64-ucrt-x86_64-ghdl-mcode 6.0.0-4\n")
        return CommandResult(0, "Repository : ucrt64\nName : package\nVersion : 6.0.0-5\n")
    backend = Msys2Backend(runner=runner)
    package = "mingw-w64-ucrt-x86_64-ghdl-mcode"
    assert backend.installed_version(package) == "6.0.0-4"
    assert backend.latest_version(package) == "6.0.0-5"


def test_msys2_maps_all_four_tools():
    backend = Msys2Backend(runner=lambda args, timeout=60: CommandResult(0, ""))
    assert [backend.package_for(get_tool(key)) for key in ("ngspice", "kicad", "ghdl", "verilator")] == [
        "mingw-w64-ucrt-x86_64-ngspice",
        "mingw-w64-ucrt-x86_64-kicad",
        "mingw-w64-ucrt-x86_64-ghdl-mcode",
        "mingw-w64-ucrt-x86_64-verilator",
    ]


def test_manager_dispatches_apt_package_identifier(tmp_path):
    import logging
    from esim_intellimanager.config import ConfigManager
    from esim_intellimanager.manager import ToolManager

    class Backend(AptBackend):
        def __init__(self):
            self.calls = []
        def package_for(self, spec):
            return super().package_for(spec)
        def install(self, package):
            self.calls.append(package)
            return CommandResult(0, "ok")

    backend = Backend()
    manager = ToolManager(backend, logging.getLogger("test"), ConfigManager(tmp_path / "cfg.json"))
    observations = iter([False, True])
    manager.status = lambda key: type("Status", (), {"installed": next(observations)})()
    assert manager.install("ngspice") is True
    assert backend.calls == ["ngspice"]


def test_chocolatey_manager_refuses_unmapped_ghdl(tmp_path):
    import logging
    from esim_intellimanager.config import ConfigManager
    from esim_intellimanager.manager import ToolManager

    backend = ChocolateyBackend(runner=lambda args, timeout=60: CommandResult(0, ""))
    manager = ToolManager(backend, logging.getLogger("test"), ConfigManager(tmp_path / "cfg.json"))
    assert manager.check_update("ghdl").update_available is None
    assert manager.install("ghdl") is False


def test_apt_exact_version_install_uses_package_version_selector():
    calls = []
    backend = AptBackend(runner=lambda args, timeout=60: calls.append(args) or CommandResult(0, "ok"))
    assert backend.install_version("ngspice", "45.2+ds-1").returncode == 0
    assert calls == [[
        "sudo", "apt-get", "install", "-y", "--allow-downgrades", "ngspice=45.2+ds-1"
    ]]


def test_chocolatey_exact_version_install_uses_version_argument():
    calls = []
    backend = ChocolateyBackend(runner=lambda args, timeout=60: calls.append(args) or CommandResult(0, "ok"))
    assert backend.install_version("ngspice", "47.0.0").returncode == 0
    assert calls == [[
        "choco", "install", "ngspice", "--version=47.0.0", "-y",
        "--no-progress", "--allow-downgrade"
    ]]


def test_msys2_exact_version_requires_existing_archive(tmp_path):
    calls = []
    backend = Msys2Backend(runner=lambda args, timeout=60: calls.append(args) or CommandResult(0, "ok"))
    missing = backend.install_version("pkg", "1.2.3", str(tmp_path / "missing.pkg.tar.zst"))
    assert missing.returncode == 2
    assert not calls
    archive = tmp_path / "pkg-1.2.3-1-x86_64.pkg.tar.zst"
    archive.write_bytes(b"test archive")
    assert backend.install_version("pkg", "1.2.3", str(archive)).returncode == 0
    assert calls == [["pacman", "-U", "--noconfirm", str(archive)]]


def test_homebrew_refuses_exact_version_instead_of_installing_latest():
    calls = []
    backend = __import__("esim_intellimanager.backends.homebrew", fromlist=["HomebrewBackend"]).HomebrewBackend(
        runner=lambda args, timeout=60: calls.append(args) or CommandResult(0, "ok")
    )
    result = backend.install_version("ngspice", "47")
    assert result.returncode != 0
    assert "requires --archive" in result.stderr.lower()
    assert "reviewed local .rb formula" in result.stderr.lower()
    assert not calls
