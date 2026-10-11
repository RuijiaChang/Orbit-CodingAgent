"""Contract checks for the public Orbit installers."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name", ["install.sh", "install.ps1"])
def test_installer_uses_public_github_checkout_and_explicit_wheel_url(name: str) -> None:
    source = (ROOT / name).read_text(encoding="utf-8")

    assert "https://github.com/RuijiaChang/Orbit-CodingAgent" in source
    assert "ORBIT_WHEEL_URL" in source
    assert "ORBIT_NPM_REGISTRY" in source
    assert "ORBIT_NODE_CHECKSUM_BASE" in source
    assert "ORBIT_PYPI_INDEX" in source
    assert "gitee" not in source.lower()
    assert "myna" not in source.lower()
    assert "--with-executables-from" not in source
    assert "orbit onboard --skip-memory" in source


def test_posix_installer_requires_explicit_trusted_wheel_outside_checkout() -> None:
    source = (ROOT / "install.sh").read_text(encoding="utf-8")

    assert 'wheel_url="${ORBIT_WHEEL_URL:-}"' in source
    assert "Remote install requires ORBIT_WHEEL_URL" in source
    assert 'uv tool install --force "orbit-harness[channels] @ $wheel_source"' in source


def test_powershell_installer_requires_explicit_trusted_wheel_outside_checkout() -> None:
    source = (ROOT / "install.ps1").read_text(encoding="utf-8")

    assert "Remote install requires ORBIT_WHEEL_URL" in source
    assert "$env:ORBIT_WHEEL_URL" in source
    assert '"orbit-harness[channels] @ $wheelSource"' in source


@pytest.mark.parametrize("name", ["install.sh", "install.ps1"])
def test_installer_fails_closed_when_node_checksum_is_unavailable(name: str) -> None:
    source = (ROOT / name).read_text(encoding="utf-8")

    assert "skipping checksum verification" not in source.lower()
    assert "could not fetch node shasums256.txt" in source.lower()
    assert "https://nodejs.org/dist" in source
