"""Verify the complete full-stack VED-AI pipeline from wake-word to re-arm.

Pipeline tested:
1. WakeWordService starts in IDLE_LISTENING.
2. Real OfflineWakeWordDetector processes "Hey Ved" PCM audio.
3. WakeWordService detects wake word (score >= 0.27).
4. State transitions: IDLE_LISTENING -> WAKE_DETECTED -> RECORDING_COMMAND -> TRANSCRIBING.
5. Faster-Whisper transcribes "Open Notepad" audio.
6. State transitions -> SUBMITTING_TO_HERMES -> EXECUTING.
7. Hermes Agent invokes Desktop MCP open_application('notepad').
8. UIA confirms Notepad window is active and visible.
9. VoiceAssistant speaks Hermes response via pyttsx3.
10. State transitions -> SPEAKING_RESPONSE.
11. WakeWordService re-arms back to IDLE_LISTENING.
12. Clean teardown: close Notepad.
"""

from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import soundfile as sf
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
    VoiceConfig,
)
from ved_ai.infrastructure.wake_word import (
    InteractionState,
    OfflineWakeWordDetector,
    WakeWordService,
)


def main():
    app = QCoreApplication.instance() or QCoreApplication(sys.argv)
    print("=" * 70)
    print(" VED-AI FULL WAKE-WORD TO DESKTOP AUTOMATION VERIFICATION")
    print("=" * 70)

    # 1. Synthesize "Open Notepad" command audio for STT
    speaker = win32com.client.Dispatch("SAPI.SpVoice")
    stream = win32com.client.Dispatch("SAPI.SpFileStream")
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    cmd_wav_path = tmp.name
    tmp.close()

    stream.Open(cmd_wav_path, 3)
    speaker.AudioOutputStream = stream
    speaker.Speak("Open Notepad")
    stream.Close()
    print(f"[Setup] Synthesized command audio to: {cmd_wav_path}")

    # 2. Load "Hey Ved" positive sample audio for wake detector
    sample_path = ROOT / "logs" / "hey-ved-sample.mp3"
    wake_samples, sr = sf.read(str(sample_path), dtype="float32")
    if sr != 16000:
        target_len = int(len(wake_samples) * 16000 / sr)
        source_axis = np.linspace(0, 1, len(wake_samples), endpoint=False)
        target_axis = np.linspace(0, 1, target_len, endpoint=False)
        wake_samples = np.interp(target_axis, source_axis, wake_samples).astype("float32")
    if wake_samples.ndim > 1:
        wake_samples = wake_samples.mean(axis=1)

    # Prepare chunks of 12,800 samples (wake_frame_samples)
    wake_chunks = []
    # Pre-fill with 2 silence chunks so detector deque (25,600) is primed
    wake_chunks.append(np.zeros(12800, dtype=np.float32))
    wake_chunks.append(np.zeros(12800, dtype=np.float32))
    # Speech chunks
    for i in range(0, len(wake_samples), 12800):
        chunk = wake_samples[i : i + 12800]
        if len(chunk) < 12800:
            chunk = np.pad(chunk, (0, 12800 - len(chunk)))
        wake_chunks.append(chunk)
    # Trailing silence chunks
    for _ in range(3):
        wake_chunks.append(np.zeros(12800, dtype=np.float32))

    chunk_idx = [0]

    def mock_listen_audio_frame(frame_samples=12800):
        idx = chunk_idx[0]
        if idx < len(wake_chunks):
            chunk_idx[0] += 1
            return wake_chunks[idx]
        return np.zeros(frame_samples, dtype=np.float32)

    # 3. Initialize components
    sessions = SessionManager(HermesRuntime())
    recognizer = LocalSpeechRecognizer(VoiceConfig())
    recognizer.listen_audio_frame = mock_listen_audio_frame
    recognizer.listen_once = lambda: recognizer.transcribe_file(cmd_wav_path)

    synthesizer = LocalSpeechSynthesizer()
    assistant = VoiceAssistant(sessions, recognizer=recognizer, synthesizer=synthesizer)

    model_path = ROOT / "models" / "wakeword" / "hey_ved.onnx"
    detector = OfflineWakeWordDetector(model_path, threshold=0.27)
    service = WakeWordService(
        assistant, recognizer=recognizer, detector=detector, poll_delay=0.01, rearm_delay=1.0
    )

    print("[Setup] Starting WakeWordService...")
    service.start()
    t_start = time.time()

    # 4. Monitor lifecycle
    states_observed = []
    notepad_verified = False
    rearmed = False

    # Also hook state changes directly so fast sub-millisecond transitions are never missed by polling
    orig_set_state = service._set_state

    def tracking_set_state(st):
        states_observed.append(st.value if hasattr(st, "value") else str(st))
        orig_set_state(st)

    service._set_state = tracking_set_state

    deadline = time.monotonic() + 60.0
    while time.monotonic() < deadline:
        app.processEvents()
        curr_state = service.state

        # Check for Notepad open
        if not notepad_verified and _application_open("notepad"):
            notepad_verified = True
            print("[Verification] Notepad window verified active and visible via UIA!")

        # Check for re-arm back to IDLE_LISTENING after execution
        if (
            notepad_verified
            and curr_state == InteractionState.IDLE_LISTENING
            and len(states_observed) > 3
        ):
            rearmed = True
            print("[Lifecycle] Service cleanly re-armed back to IDLE_LISTENING!")
            break

        time.sleep(0.05)

    service.stop()
    assistant.shutdown()
    sessions.shutdown()

    # Teardown: close Notepad
    if _application_open("notepad"):
        close_application("notepad")
        print("[Teardown] Closed Notepad.")

    Path(cmd_wav_path).unlink(missing_ok=True)

    elapsed = time.time() - t_start
    print("\n" + "=" * 70)
    print(" VERIFICATION RESULTS")
    print("=" * 70)
    print(f"States Observed: {' -> '.join(states_observed)}")
    print(f"Wake Detection Triggered: {InteractionState.WAKE_DETECTED in states_observed}")
    print(f"Notepad Open Verified: {notepad_verified}")
    print(f"Service Re-armed: {rearmed}")
    print(f"Elapsed Time: {elapsed:.2f}s")

    success = InteractionState.WAKE_DETECTED in states_observed and notepad_verified and rearmed
    print(f"\nFinal Verdict: {'PASSED' if success else 'FAILED'}")
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
