"""Run the local wake-word loop as a standalone Windows background process."""

from __future__ import annotations

import signal
import sys
import time
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtCore import QCoreApplication
from PySide6.QtCore import QTimer

from ved_ai.application.session_manager import SessionManager
from ved_ai.infrastructure.hermes_runtime import HermesRuntime
from ved_ai.infrastructure.voice import LocalSpeechRecognizer, VoiceAssistant, VoiceConfig
from ved_ai.infrastructure.wake_word import OfflineWakeWordDetector
from ved_ai.infrastructure.wake_word import WakeWordService


def main() -> int:
    app = QCoreApplication.instance() or QCoreApplication(sys.argv)
    # Voice commands must use the approved Hermes runtime directly. Do not
    # route them through the experimental model router or an automatic local
    # fallback, which would bypass Hermes/Desktop MCP integration.
    sessions = SessionManager(HermesRuntime())
    language = os.environ.get("VED_AI_VOICE_LANGUAGE", "auto").strip() or "auto"
    assistant = VoiceAssistant(
        sessions,
        recognizer=LocalSpeechRecognizer(VoiceConfig(language=language)),
    )
    model_path = Path(
        os.environ.get("VED_AI_WAKE_MODEL", str(ROOT / "models" / "wakeword" / "hey_ved.onnx"))
    )
    detector = OfflineWakeWordDetector(model_path, threshold=0.27)
    service = WakeWordService(assistant, detector=detector)
    stop_file = Path(__file__).resolve().parents[1] / "logs" / "ved-ai-wake.stop"

    def stop(*_):
        service.stop()
        assistant.shutdown()
        sessions.shutdown()
        app.quit()

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    service.start()
    timer = QTimer()
    timer.timeout.connect(lambda: stop() if stop_file.is_file() else None)
    timer.start(500)
    try:
        return app.exec()
    finally:
        stop_file.unlink(missing_ok=True)
        service.stop()
        assistant.shutdown()
        sessions.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
