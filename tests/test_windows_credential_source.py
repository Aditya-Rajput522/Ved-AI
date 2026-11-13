from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

try:
    import pytest
except ImportError:
    pytest = None

HERMES_ROOT = Path(r"D:\Ved-AI\hermes-agent")
if str(HERMES_ROOT) not in sys.path:
    sys.path.insert(0, str(HERMES_ROOT))

try:
    from agent.secret_sources import windows_credential as wc  # noqa: E402
except ImportError:
    wc = None


def test_windows_source_resolves_mapping_without_logging_secret(monkeypatch):
    if wc is None:
        if pytest:
            pytest.skip("hermes-agent not available")
        return
    secret = "nvapi-test-secret"
    monkeypatch.setattr(wc, "_is_windows", lambda: True)
    monkeypatch.setattr(
        wc, "read_generic_credential", lambda target: secret if target == "target" else None
    )
    result = wc.WindowsCredentialSource().fetch(
        {"enabled": True, "mappings": {"NVIDIA_API_KEY": "target"}}, Path(".")
    )
    assert result.secrets == {"NVIDIA_API_KEY": secret}
    assert secret not in repr(result.warnings)


def test_windows_source_missing_credential_is_nonfatal(monkeypatch):
    if wc is None:
        if pytest:
            pytest.skip("hermes-agent not available")
        return
    monkeypatch.setattr(wc, "_is_windows", lambda: True)
    monkeypatch.setattr(wc, "read_generic_credential", lambda target: None)
    result = wc.WindowsCredentialSource().fetch(
        {"enabled": True, "mappings": {"NVIDIA_API_KEY": "missing"}}, Path(".")
    )
    assert result.ok
    assert result.secrets == {}


def test_migration_status_does_not_echo_secret(monkeypatch, capsys):
    if wc is None:
        if pytest:
            pytest.skip("hermes-agent not available")
        return
    path = Path(__file__).parents[1] / "tools" / "store_windows_nvidia_credential.py"
    spec = importlib.util.spec_from_file_location("ved_ai_migrate_credential", path)
    migrate = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(migrate)

    secret = "nvapi-never-print-this"
    monkeypatch.setenv("NVIDIA_API_KEY", secret)
    monkeypatch.setattr(migrate, "write_generic_credential", lambda target, value: value == secret)
    monkeypatch.setattr(migrate, "read_generic_credential", lambda target: secret)
    assert migrate.main() == 0
    assert secret not in capsys.readouterr().out
