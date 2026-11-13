"""Single-loop offline wake-word service built on the existing local recognizer."""

from __future__ import annotations

import json
import threading
import time
from collections import deque
from enum import Enum
from pathlib import Path


class OfflineWakeWordDetector:
    """Adapter for an actual local openWakeWord model.

    A model path is mandatory; no generic model is silently treated as
    ``Hey Ved``. The model must be trained/exported for that exact phrase.
    """

    def __init__(self, model_path, threshold=0.8, *, expected_phrase="hey ved"):
        self.model_path = Path(model_path)
        self.threshold = threshold
        self.expected_phrase = " ".join(expected_phrase.casefold().split())
        if not self.model_path.is_file():
            raise FileNotFoundError(f"Wake-word model not found: {self.model_path}")
        metadata_path = self.model_path.with_suffix(".json")
        if not metadata_path.is_file():
            raise ValueError(
                f"Wake-word model metadata is required beside the model: {metadata_path}"
            )
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Invalid wake-word model metadata: {metadata_path}") from exc
        phrase = " ".join(str(metadata.get("wake_phrase", "")).casefold().split())
        if phrase != self.expected_phrase:
            raise ValueError(
                f"Wake-word model is for {phrase!r}, expected {self.expected_phrase!r}."
            )
        try:
            from openwakeword.model import Model
        except ImportError as exc:
            raise RuntimeError("Install openwakeword to use a genuine offline detector.") from exc
        self._model = Model(wakeword_models=[str(self.model_path)], inference_framework="onnx")
        self._audio = deque(maxlen=25_600)
        self.last_score = 0.0

    def detect(self, audio) -> bool:
        import numpy as np

        samples = np.asarray(audio).reshape(-1)
        if samples.dtype.kind == "f":
            samples = np.clip(samples * 32767, -32768, 32767).astype(np.int16)
        else:
            samples = samples.astype(np.int16, copy=False)
        detected = False
        chunk_max_score = 0.0
        # openWakeWord maintains streaming state and expects approximately
        # 80 ms frames. Accept longer microphone chunks and process each
        # subframe so capture does not reopen the device once per frame.
        for start in range(0, len(samples), 1_280):
            frame = samples[start : start + 1_280]
            if len(frame) < 1_280:
                frame = np.pad(frame, (0, 1_280 - len(frame)))
            self._audio.extend(frame.tolist())
            scores = self._model.predict(frame)
            score = max((float(value) for value in scores.values()), default=0.0)
            chunk_max_score = max(chunk_max_score, score)
            if len(self._audio) >= self._audio.maxlen:
                detected = detected or score >= self.threshold
        self.last_score = chunk_max_score
        return detected

    def reset(self) -> None:
        """Forget pre-activation audio and reset streaming model state."""
        self._audio.clear()
        self.last_score = 0.0
        reset = getattr(self._model, "reset", None)
        if callable(reset):
            reset()


class InteractionState(str, Enum):
    IDLE_LISTENING = "IDLE_LISTENING"
    WAKE_DETECTED = "WAKE_DETECTED"
    RECORDING_COMMAND = "RECORDING_COMMAND"
    TRANSCRIBING = "TRANSCRIBING"
    SUBMITTING_TO_HERMES = "SUBMITTING_TO_HERMES"
    EXECUTING = "EXECUTING"
    SPEAKING_RESPONSE = "SPEAKING_RESPONSE"


class WakeWordService:
    def __init__(
        self,
        assistant,
        recognizer=None,
        *,
        wake_phrase="hey ved",
        detector=None,
        poll_delay=0.05,
        rearm_delay=1.5,
        wake_frame_samples=12_800,
    ):
        self.assistant = assistant
        self.recognizer = recognizer or assistant.recognizer
        self.wake_phrase = " ".join(wake_phrase.casefold().split())
        self.detector = detector
        self.poll_delay = poll_delay
        self.rearm_delay = rearm_delay
        self.wake_frame_samples = wake_frame_samples
        self._stop = threading.Event()
        self._paused = threading.Event()
        self._thread = None
        self._state = InteractionState.IDLE_LISTENING
        self._state_lock = threading.Lock()
        self._last_activation = 0.0
        self._capture_error_count = 0
        self._recent_audio_active_until = 0.0
        self.last_error = None

    @property
    def state(self) -> str:
        with self._state_lock:
            return self._state.value

    def _set_state(self, state: InteractionState):
        with self._state_lock:
            self._state = state

    def _tts_active(self) -> bool:
        return bool(getattr(self.assistant, "is_speaking", False))

    def _session_active(self) -> bool:
        sessions = getattr(self.assistant, "session_manager", None)
        runner = getattr(sessions, "_runner", None)
        return bool(runner is not None and runner.isRunning())

    def _audio_is_active(self, recording) -> bool:
        """Reject detector activations from a silent/near-silent endpoint."""
        threshold = getattr(getattr(self.recognizer, "config", None), "silence_threshold", 0.0)
        if not threshold:
            return True
        try:
            import numpy as np

            samples = np.asarray(recording, dtype="float32").reshape(-1)
            if not samples.size or not np.isfinite(samples).all():
                return False
            return float(np.sqrt(np.mean(samples * samples))) >= float(threshold)
        except (TypeError, ValueError):
            # Text/dummy adapters used by tests do not expose PCM energy.
            return True

    @property
    def running(self):
        return self._thread is not None and self._thread.is_alive()

    @property
    def paused(self):
        return self._paused.is_set()

    def start(self):
        if self.running:
            return False
        self._stop.clear()
        self._paused.clear()
        self._set_state(InteractionState.IDLE_LISTENING)
        self._thread = threading.Thread(target=self._run, name="ved-ai-wake-word", daemon=True)
        self._thread.start()
        return True

    def stop(self, timeout=5.0):
        self._stop.set()
        if self._thread is not None and self._thread is not threading.current_thread():
            self._thread.join(timeout)
        close = getattr(self.recognizer, "close", None)
        if callable(close):
            close()
        self._set_state(InteractionState.IDLE_LISTENING)

    def pause(self):
        self._paused.set()

    def resume(self):
        self._paused.clear()

    def _run(self):
        last_status = 0.0
        while not self._stop.is_set():
            if self._paused.is_set():
                self._stop.wait(self.poll_delay)
                continue
            # The microphone must not be used as a wake source while the
            # assistant is speaking, and no new interaction is admitted while
            # the previous task is in any other active state.
            if self.state != InteractionState.IDLE_LISTENING or self._tts_active():
                if self._tts_active():
                    self._set_state(InteractionState.SPEAKING_RESPONSE)
                elif (
                    self.state == InteractionState.SPEAKING_RESPONSE and not self._session_active()
                ):
                    self._stop.wait(self.rearm_delay)
                    self._set_state(InteractionState.IDLE_LISTENING)
                    self._recent_audio_active_until = 0.0
                    reset = getattr(self.detector, "reset", None)
                    if callable(reset):
                        reset()
                self._stop.wait(self.poll_delay)
                continue
            try:
                if self.detector is not None and hasattr(self.recognizer, "listen_audio_frame"):
                    try:
                        recording = self.recognizer.listen_audio_frame(
                            frame_samples=self.wake_frame_samples
                        )
                    except TypeError:
                        # Keep compatibility with simple test/dummy recognizers.
                        recording = self.recognizer.listen_audio_frame()
                else:
                    recording = self.recognizer.listen_once()
                direct_active = self._audio_is_active(recording)
                now = time.monotonic()
                if direct_active:
                    self._recent_audio_active_until = now + 1.6
                audio_active = direct_active or (now < self._recent_audio_active_until)
                detected = audio_active and (
                    self.detector.detect(recording)
                    if self.detector
                    else (
                        self.wake_phrase
                        and self.wake_phrase in " ".join(recording.casefold().split())
                    )
                )
                self._capture_error_count = 0
                if now - last_status >= 2.0:
                    try:
                        import numpy as np

                        audio_level = float(
                            np.sqrt(np.mean(np.asarray(recording, dtype=np.float32) ** 2))
                        )
                    except (TypeError, ValueError):
                        # Text and test/detector adapters need not expose PCM.
                        audio_level = "n/a"
                    score = getattr(self.detector, "last_score", None)
                    formatted_level = (
                        f"{audio_level:.6f}" if isinstance(audio_level, float) else audio_level
                    )
                    print(
                        f"[Ved-AI] Listening | mic_rms={formatted_level} | "
                        f"wake_score={score} | "
                        f"threshold={getattr(self.detector, 'threshold', 'n/a')}",
                        flush=True,
                    )
                    last_status = now

                if detected and now - self._last_activation >= self.rearm_delay:
                    self._last_activation = now
                    self._recent_audio_active_until = 0.0
                    self._set_state(InteractionState.WAKE_DETECTED)
                    reset = getattr(self.detector, "reset", None)
                    if callable(reset):
                        reset()
                    print("[Ved-AI] Hey Ved detected. Capturing instruction...", flush=True)
                    self._set_state(InteractionState.RECORDING_COMMAND)
                    self._set_state(InteractionState.TRANSCRIBING)
                    print("[Ved-AI] Recording command audio...", flush=True)
                    response_generation = getattr(self.assistant, "response_generation", 0)
                    text = self.assistant.submit_recording()
                    self._set_state(InteractionState.SUBMITTING_TO_HERMES)
                    if getattr(self.assistant, "last_submission_accepted", True):
                        print("[Ved-AI] Instruction submitted to session.", flush=True)
                    else:
                        print("[Ved-AI] Instruction was not accepted by the session.", flush=True)
                    # Empty/failed transcription does not create a task.  A
                    # real task remains active until its runner and TTS end.
                    if text and self._session_active():
                        self._set_state(InteractionState.EXECUTING)
                        self._wait_for_interaction(response_generation)
                    else:
                        self._set_state(InteractionState.IDLE_LISTENING)
                self.last_error = None
            except Exception as error:
                self._set_state(InteractionState.IDLE_LISTENING)
                self.last_error = str(error)
                transcription_error = getattr(self.assistant, "last_transcription_error", None)
                detail = (
                    f"; transcription_error={transcription_error}" if transcription_error else ""
                )
                print(f"[Ved-AI] Wake service error: {error!r}{detail}", flush=True)
                self._capture_error_count += 1
                # Audio devices can disappear or be claimed by another host
                # API. Back off boundedly so recovery remains automatic without
                # hot-looping PortAudio and repeatedly contending for the device.
                delay = min(2.0, 0.1 * (2 ** min(self._capture_error_count - 1, 4)))
                self._stop.wait(max(self.poll_delay, delay))

    def _wait_for_interaction(self, response_generation=0):
        """Hold the detector disarmed through execution and response playback."""
        while not self._stop.is_set():
            speaking = self._tts_active()
            running = self._session_active()
            response_started = (
                getattr(self.assistant, "response_generation", 0) > response_generation
            )
            if response_started and not speaking:
                # Hermes may emit its final response just before its worker
                # thread fully unwinds. The response/TTS lifecycle is the
                # authoritative completion signal for wake re-arming; do not
                # remain stuck on a stale QThread.isRunning() observation.
                self._stop.wait(self.rearm_delay)
                self._set_state(InteractionState.IDLE_LISTENING)
                self._recent_audio_active_until = 0.0
                reset = getattr(self.detector, "reset", None)
                if callable(reset):
                    reset()
                return
            if speaking:
                self._set_state(InteractionState.SPEAKING_RESPONSE)
            elif self.state == InteractionState.SPEAKING_RESPONSE:
                # TTS has finished; the next condition allows re-arm below.
                pass
            elif running:
                self._set_state(InteractionState.EXECUTING)
            else:
                self._stop.wait(self.rearm_delay)
                self._set_state(InteractionState.IDLE_LISTENING)
                self._recent_audio_active_until = 0.0
                reset = getattr(self.detector, "reset", None)
                if callable(reset):
                    reset()
                return
            self._stop.wait(self.poll_delay)
