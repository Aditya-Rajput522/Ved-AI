from pathlib import Path


def test_wake_service_entrypoint_and_management_script_exist():
    root = Path(__file__).parents[1]
    assert (root / "tools" / "ved_ai_wake_service.py").is_file()
    script = (root / "tools" / "ved_ai_service.ps1").read_text(encoding="utf-8")
    assert "EnableStartup" in script
    assert "DisableStartup" in script
    assert "WindowStyle Hidden" in script


def test_wake_service_uses_hermes_directly_and_supports_language_override():
    root = Path(__file__).parents[1]
    source = (root / "tools" / "ved_ai_wake_service.py").read_text(encoding="utf-8")
    assert "SessionManager(HermesRuntime())" in source
    assert "VED_AI_VOICE_LANGUAGE" in source
    assert "ModelRouter(" not in source
