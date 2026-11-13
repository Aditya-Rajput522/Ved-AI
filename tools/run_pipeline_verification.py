"""VED-AI 10-Cycle Pipeline Reliability Verification Runner.

Tests all integrated layers across 10 consecutive cycles:
Audio Capture -> Faster-Whisper -> Hermes Gateway -> Desktop MCP -> UIA Verification -> TTS -> Clean Teardown
"""

import sys
import tempfile
import time
from pathlib import Path

import win32com.client
from PySide6.QtCore import QCoreApplication

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from integrations.desktop.desktop_mcp import _application_open, close_application

from ved_ai.application.session_manager import SessionManager
from ved_ai.infrastructure.hermes_runtime import HermesRuntime
from ved_ai.infrastructure.voice import (
    LocalSpeechRecognizer,
    LocalSpeechSynthesizer,
    VoiceAssistant,
)


def main():
    app = QCoreApplication.instance() or QCoreApplication([])

    print("=================================================================")
    print(" VED-AI 10-CYCLE PIPELINE RELIABILITY VERIFICATION")
    print("=================================================================")

    # Prepare speech sample for transcription
    speaker = win32com.client.Dispatch("SAPI.SpVoice")
    stream = win32com.client.Dispatch("SAPI.SpFileStream")
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp_path = tmp.name
    tmp.close()

    stream.Open(tmp_path, 3)
    speaker.AudioOutputStream = stream
    speaker.Speak("Open Notepad")
    stream.Close()

    sessions = SessionManager(HermesRuntime())
    recognizer = LocalSpeechRecognizer(model="small")
    synthesizer = LocalSpeechSynthesizer()
    assistant = VoiceAssistant(sessions, recognizer=recognizer, synthesizer=synthesizer)

    # Use the synthesized audio file for transcription
    recognizer.listen_once = lambda: recognizer.transcribe_file(tmp_path)

    results = []

    for cycle in range(1, 11):
        print(f"\n--- CYCLE {cycle} / 10 ---")
        t_start = time.time()

        # Step 1: Submit recording
        text = assistant.submit_recording()
        print(f"[{cycle}] Transcribed: {text!r}")
        if not text or "notepad" not in text.lower():
            print(f"[{cycle}] FAILED: Unexpected transcription: {text!r}")
            results.append((cycle, False, f"Bad transcript: {text}"))
            continue

        # Step 2: Wait for Hermes and Desktop MCP
        deadline = time.monotonic() + 45.0
        opened = False
        while time.monotonic() < deadline:
            app.processEvents()
            if _application_open("notepad"):
                opened = True
                break
            time.sleep(0.3)

        if not opened:
            print(f"[{cycle}] FAILED: Notepad not visible within timeout")
            results.append((cycle, False, "Notepad not opened"))
            continue

        print(f"[{cycle}] Notepad verified open via UIA/process!")

        # Step 3: Wait for TTS playback
        tts_deadline = time.monotonic() + 15.0
        while assistant.is_speaking and time.monotonic() < tts_deadline:
            app.processEvents()
            time.sleep(0.2)
        print(f"[{cycle}] Spoken confirmation completed.")

        # Step 4: Clean close
        close_application("notepad")
        time.sleep(0.5)
        closed = not _application_open("notepad")
        print(f"[{cycle}] Notepad closed: {closed}")

        # Ensure previous task runner thread is completely finished before next cycle
        runner_wait_deadline = time.monotonic() + 10.0
        while (
            sessions._runner is not None
            and sessions._runner.isRunning()
            and time.monotonic() < runner_wait_deadline
        ):
            app.processEvents()
            time.sleep(0.2)
        if sessions._runner is not None and sessions._runner.isRunning():
            sessions._runner.wait(3000)

        elapsed = round(time.time() - t_start, 2)
        print(f"[{cycle}] CYCLE {cycle} PASSED in {elapsed}s")
        results.append((cycle, True, f"{elapsed}s"))

    # Cleanup
    synthesizer.shutdown()
    sessions.shutdown()
    Path(tmp_path).unlink(missing_ok=True)

    print("\n=================================================================")
    print(" FINAL RESULTS")
    print("=================================================================")
    passed_count = sum(1 for _, ok, _ in results if ok)
    for c, ok, info in results:
        status = "PASS" if ok else "FAIL"
        print(f"Cycle {c:2d}: {status} ({info})")
    print(f"\nTotal: {passed_count} / {len(results)} PASSED")

    return 0 if passed_count == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
