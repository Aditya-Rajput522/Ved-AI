import time

from ved_ai.infrastructure.voice import VoiceUnavailable
from ved_ai.infrastructure.wake_word import WakeWordService


class Recognizer:
    def __init__(self):
        self.values = iter(["background noise", "Hey Ved", "unused"])

    def listen_once(self):
        return next(self.values)


class Assistant:
    recognizer = Recognizer()

    def __init__(self):
        self.calls = 0

    def submit_recording(self):
        self.calls += 1


class RawRecognizer:
    def listen_audio_frame(self):
        return b"frame"


class RawDetector:
    def __init__(self):
        self.frames = []

    def detect(self, audio):
        self.frames.append(audio)
        return len(self.frames) == 1


class AlwaysDetector(RawDetector):
    def detect(self, audio):
        self.frames.append(audio)
        return True


class SlowAssistant(Assistant):
    def __init__(self):
        super().__init__()
        self.recognizer = RawRecognizer()

    def submit_recording(self):
        self.calls += 1
        time.sleep(0.03)
        return "command"


def test_detector_path_uses_raw_microphone_frames_and_rearms():
    assistant = Assistant()
    recognizer = RawRecognizer()
    detector = RawDetector()
    service = WakeWordService(
        assistant, recognizer=recognizer, detector=detector, poll_delay=0.001, rearm_delay=0
    )
    assert service.start()
    deadline = time.time() + 1
    while assistant.calls == 0 and time.time() < deadline:
        time.sleep(0.005)
    service.stop()
    assert assistant.calls == 1
    assert detector.frames and detector.frames[0] == b"frame"


def test_wake_word_activates_existing_assistant_once():
    assistant = Assistant()
    service = WakeWordService(assistant, poll_delay=0.001)
    assert service.start()
    deadline = time.time() + 1
    while assistant.calls == 0 and time.time() < deadline:
        time.sleep(0.005)
    service.stop()
    assert assistant.calls == 1


def test_pause_and_resume_control_background_loop():
    assistant = Assistant()
    service = WakeWordService(assistant)
    service.pause()
    assert service.paused
    service.resume()
    assert not service.paused


def test_continuous_wake_scores_cannot_start_second_interaction():
    assistant = SlowAssistant()
    detector = AlwaysDetector()
    service = WakeWordService(
        assistant,
        recognizer=assistant.recognizer,
        detector=detector,
        poll_delay=0.001,
        rearm_delay=0.02,
    )
    assert service.start()
    time.sleep(0.015)
    assert assistant.calls == 1
    service.stop()
    assert assistant.calls == 1


def test_wake_listener_waits_for_playback_before_rearming():
    class PlaybackAssistant(SlowAssistant):
        def __init__(self):
            super().__init__()
            self.is_speaking = False

        def submit_recording(self):
            self.calls += 1
            self.is_speaking = True
            return "command"

    assistant = PlaybackAssistant()
    detector = AlwaysDetector()
    service = WakeWordService(
        assistant,
        recognizer=assistant.recognizer,
        detector=detector,
        poll_delay=0.001,
        rearm_delay=0.01,
    )
    assert service.start()
    deadline = time.time() + 1
    while assistant.calls == 0 and time.time() < deadline:
        time.sleep(0.005)
    time.sleep(0.03)
    assert assistant.calls == 1
    assistant.is_speaking = False
    deadline = time.time() + 1
    while assistant.calls < 2 and time.time() < deadline:
        time.sleep(0.005)
    service.stop()
    assert assistant.calls == 2


def test_wake_listener_rearms_after_response_even_if_runner_cleanup_lags():
    class LaggingRunner:
        def isRunning(self):
            return True

    class ResponseAssistant(SlowAssistant):
        def __init__(self):
            super().__init__()
            self.is_speaking = False
            self.response_generation = 0
            self.session_manager = type("Session", (), {"_runner": LaggingRunner()})()

        def submit_recording(self):
            self.calls += 1
            self.response_generation += 1
            return "command"

    assistant = ResponseAssistant()
    detector = AlwaysDetector()
    service = WakeWordService(
        assistant,
        recognizer=assistant.recognizer,
        detector=detector,
        poll_delay=0.001,
        rearm_delay=0.001,
    )
    assert service.start()
    deadline = time.time() + 1
    while assistant.calls < 2 and time.time() < deadline:
        time.sleep(0.005)
    service.stop()
    assert assistant.calls >= 2


def test_microphone_errors_back_off_instead_of_hot_looping():
    class FailingRecognizer:
        def __init__(self):
            self.calls = 0

        def listen_audio_frame(self, **_kwargs):
            self.calls += 1
            raise VoiceUnavailable("device unavailable")

        def close(self):
            pass

    recognizer = FailingRecognizer()
    assistant = Assistant()
    service = WakeWordService(
        assistant, recognizer=recognizer, detector=RawDetector(), poll_delay=0.001
    )
    service.start()
    time.sleep(0.35)
    service.stop()
    assert recognizer.calls <= 3


def test_silent_pcm_cannot_activate_high_scoring_detector():
    import numpy as np

    class Config:
        silence_threshold = 0.012

    class SilentRecognizer:
        config = Config()

        def listen_audio_frame(self, **_kwargs):
            return np.zeros(1280, dtype="float32")

    assistant = Assistant()
    detector = AlwaysDetector()
    service = WakeWordService(
        assistant,
        recognizer=SilentRecognizer(),
        detector=detector,
        poll_delay=0.001,
        rearm_delay=0,
    )
    assert service.start()
    time.sleep(0.05)
    service.stop()
    assert assistant.calls == 0
    assert detector.frames == []


def test_wake_service_processes_trailing_audio_after_speech_energy():
    """Verify trailing silence frames after speech are not starved by short-circuit gating."""
    import numpy as np

    class Config:
        silence_threshold = 0.0010

    class SpeechThenSilenceRecognizer:
        config = Config()

        def __init__(self):
            # Frame 0: active speech (RMS ~ 0.02)
            # Frame 1+: trailing silence (RMS ~ 0.0)
            self._speech = np.full(1280, 0.02, dtype="float32")
            self._silence = np.zeros(1280, dtype="float32")
            self._count = 0

        def listen_audio_frame(self, **_kwargs):
            self._count += 1
            if self._count == 1:
                return self._speech
            return self._silence

    class DelayedTriggerDetector:
        def __init__(self):
            self.frames = []
            self.last_score = 0.0

        def detect(self, audio):
            self.frames.append(audio)
            # Simulate openWakeWord causal lag: peak emerges on frame 2 (trailing silence)
            if len(self.frames) >= 2:
                self.last_score = 0.95
                return True
            self.last_score = 0.0003
            return False

    assistant = Assistant()
    recognizer = SpeechThenSilenceRecognizer()
    detector = DelayedTriggerDetector()
    service = WakeWordService(
        assistant,
        recognizer=recognizer,
        detector=detector,
        poll_delay=0.001,
        rearm_delay=0.1,
    )
    assert service.start()
    deadline = time.time() + 1.0
    while assistant.calls == 0 and time.time() < deadline:
        time.sleep(0.005)
    service.stop()

    assert assistant.calls == 1
    assert len(detector.frames) >= 2
    assert detector.last_score == 0.95


def test_wake_detector_preserves_chunk_peak_score():
    """Verify that detect() retains the peak score of any subframe within a chunk."""
    import json
    import sys
    import types
    from pathlib import Path

    import numpy as np

    from ved_ai.infrastructure.wake_word import OfflineWakeWordDetector

    fixture_dir = Path("logs") / "wake-word-test-fixtures"
    fixture_dir.mkdir(parents=True, exist_ok=True)
    model_path = fixture_dir / "hey_ved.onnx"
    model_path.write_bytes(b"placeholder")
    model_path.with_suffix(".json").write_text(
        json.dumps({"wake_phrase": "Hey Ved", "engine": "openwakeword"}), encoding="utf-8"
    )

    class SubframePeakModel:
        def __init__(self, **_kwargs):
            self._call_count = 0

        def predict(self, _audio):
            self._call_count += 1
            # Subframe 23 scores 0.92, subsequent subframes drop back to 0.0001
            if self._call_count == 23:
                return {"hey_ved": 0.92}
            return {"hey_ved": 0.0001}

    package = types.ModuleType("openwakeword")
    module = types.ModuleType("openwakeword.model")
    module.Model = SubframePeakModel
    package.model = module
    old_pkg = sys.modules.get("openwakeword")
    old_mod = sys.modules.get("openwakeword.model")
    sys.modules["openwakeword"] = package
    sys.modules["openwakeword.model"] = module

    try:
        detector = OfflineWakeWordDetector(model_path, threshold=0.8)
        # Pre-fill deque to maxlen (25600 samples = 20 subframes)
        detector.detect(np.zeros(25600, dtype=np.int16))
        # Now pass a chunk of 5 subframes (6400 samples)
        detected = detector.detect(np.zeros(6400, dtype=np.int16))
        assert detected is True
        # last_score must reflect the chunk peak (0.92), not the trailing subframe (0.0001)
        assert detector.last_score == 0.92
    finally:
        if old_pkg is not None:
            sys.modules["openwakeword"] = old_pkg
        else:
            sys.modules.pop("openwakeword", None)
        if old_mod is not None:
            sys.modules["openwakeword.model"] = old_mod
        else:
            sys.modules.pop("openwakeword.model", None)
        model_path.unlink(missing_ok=True)
        model_path.with_suffix(".json").unlink(missing_ok=True)
