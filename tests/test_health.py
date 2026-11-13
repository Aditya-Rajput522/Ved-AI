from ved_ai.infrastructure.health import collect_health


def test_health_report_is_redacted_and_reports_ollama_models(tmp_path, monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "do-not-print")
    report = collect_health(hermes_home=tmp_path, service_pid_file=tmp_path / "missing.pid")
    encoded = str(report)
    assert "do-not-print" not in encoded
    assert report["wake_word_service"]["state"] == "ERROR"
    assert "models" in report["ollama"]
