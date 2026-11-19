from esim_intellimanager.backends import factory


def test_detect_apple_silicon(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(factory.platform, "machine", lambda: "arm64")
    result = factory.detect_platform()
    assert result["system"] == "macOS"
    assert result["architecture"] == "Apple Silicon"
    assert result["support"] == "supported"
    assert result["package_manager"] == "Homebrew"


def test_detect_intel_mac(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(factory.platform, "machine", lambda: "x86_64")
    result = factory.detect_platform()
    assert result["architecture"] == "Intel"
    assert result["support"] == "supported"


def test_linux_is_reported_unsupported(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Linux")
    monkeypatch.setattr(factory.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(factory.platform, "freedesktop_os_release", lambda: {"ID": "fedora", "ID_LIKE": "rhel"})
    result = factory.detect_platform()
    assert result["system"] == "Linux"
    assert result["support"] == "unsupported"


def test_linux_selects_apt_backend(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Linux")
    monkeypatch.setattr(factory.platform, "freedesktop_os_release", lambda: {"ID": "ubuntu", "ID_LIKE": "debian"})
    backend = factory.create_backend()
    assert backend.name == "apt"
    details = factory.detect_platform()
    assert details["support"] == "supported"
    assert details["package_manager"] == "APT (Debian/Ubuntu)"


def test_windows_selects_chocolatey_fallback(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Windows")
    monkeypatch.setattr(factory, "_msys2_available", lambda: False)
    backend = factory.create_backend()
    assert backend.name == "chocolatey"
    details = factory.detect_platform()
    assert details["support"] == "partial"
    assert "Chocolatey" in details["package_manager"]


def test_windows_selects_msys2_when_pacman_available(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Windows")
    monkeypatch.setattr(factory, "_msys2_available", lambda: True)
    backend = factory.create_backend()
    assert backend.name == "msys2-ucrt64"
    details = factory.detect_platform()
    assert details["support"] == "supported"
    assert details["package_manager"] == "MSYS2 UCRT64"


def test_non_debian_linux_does_not_select_apt(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Linux")
    monkeypatch.setattr(factory.platform, "freedesktop_os_release", lambda: {"ID": "fedora", "ID_LIKE": "rhel"})
    result = factory.detect_platform()
    assert result["support"] == "unsupported"
    try:
        factory.create_backend()
    except RuntimeError as exc:
        assert "Debian/Ubuntu" in str(exc)
    else:
        raise AssertionError("APT backend must not be selected for Fedora")



def test_msys2_backend_requires_ucrt64_shell_and_pacman(monkeypatch):
    monkeypatch.setenv("MSYSTEM", "MINGW64")
    monkeypatch.setattr(factory.shutil, "which", lambda name: "/usr/bin/pacman")
    assert factory._msys2_available() is False

    monkeypatch.setenv("MSYSTEM", "UCRT64")
    assert factory._msys2_available() is True
