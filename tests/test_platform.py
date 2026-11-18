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

    result = factory.detect_platform()

    assert result["system"] == "Linux"
    assert result["support"] == "unsupported"


def test_linux_selects_apt_backend(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Linux")
    backend = factory.create_backend()
    assert backend.name == "apt"
    details = factory.detect_platform()
    assert details["support"] == "supported"
    assert details["package_manager"] == "APT (Debian/Ubuntu)"


def test_windows_selects_chocolatey_backend(monkeypatch):
    monkeypatch.setattr(factory.platform, "system", lambda: "Windows")
    backend = factory.create_backend()
    assert backend.name == "chocolatey"
    details = factory.detect_platform()
    assert details["support"] == "partial"
