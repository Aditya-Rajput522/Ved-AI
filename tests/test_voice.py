import threading
import time
import types
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

try:
    import numpy as np
except ImportError:
    np = None
from PySide6.QtCore import QCoreApplication

from ved_ai.application.session_manager import SessionManager
from ved_ai.infrastructure.voice import (
    LocalSpeechRecognizer,
    LocalSpeechSynthesizer,
    VoiceConfig,
    VoiceUnavailable,
)


class VoiceAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if np is None:
            raise unittest.SkipTest("numpy is not installed (optional voice dependency)")

    def test_configuration_is_local_and_lazy(self):
        recognizer = LocalSpeechRecognizer(VoiceConfig(language="hi"), model="small")
        self.assertEqual(recognizer.config.language, "hi")
        self.assertIsNone(recognizer._model)

    def test_missing_recognition_dependency_is_reported(self):
        recognizer = LocalSpeechRecognizer()
        with patch.dict("sys.modules", {"faster_whisper": None}):
            with self.assertRaises(VoiceUnavailable):
                recognizer._load_model()

    def test_missing_tts_dependency_is_reported(self):
        synthesizer = LocalSpeechSynthesizer()
        with patch.dict("sys.modules", {"pyttsx3": None}):
            with self.assertRaises(VoiceUnavailable):
                synthesizer._load_engine()

    def test_sapi_fallback_does_not_call_engine_methods(self):
        synthesizer = LocalSpeechSynthesizer()
        fake = type(
            "FakePyttsx",
            (),
            {"init": staticmethod(lambda: (_ for _ in ()).throw(RuntimeError("COM")))},
        )
        with patch.dict("sys.modules", {"pyttsx3": fake}):
            self.assertFalse(synthesizer._load_engine())

    def test_simultaneous_speech_requests_share_one_serial_engine_loop(self):
        class Engine:
            def __init__(self):
                self.active = 0
                self.overlap = False
                self.calls = []
                self.lock = threading.Lock()

            def setProperty(self, *_args):
                pass

            def say(self, text):
                self.calls.append(text)

            def runAndWait(self):
                with self.lock:
                    self.active += 1
                    self.overlap |= self.active > 1
                time.sleep(0.005)
                with self.lock:
                    self.active -= 1

        engine = Engine()
        fake = types.SimpleNamespace(init=lambda: engine)
        synthesizer = LocalSpeechSynthesizer()
        with patch.dict("sys.modules", {"pyttsx3": fake}):
            threads = [
                threading.Thread(target=synthesizer.speak, args=(f"speech-{i}",)) for i in range(12)
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(2)
            synthesizer.shutdown()
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertFalse(engine.overlap)
        self.assertEqual(set(engine.calls), {f"speech-{i}" for i in range(12)})

    def test_tts_engine_failure_is_reported_without_killing_owner(self):
        class Engine:
            def __init__(self):
                self.calls = 0

            def setProperty(self, *_args):
                pass

            def say(self, _text):
                self.calls += 1

            def runAndWait(self):
                if self.calls == 1:
                    raise RuntimeError("synthetic driver failure")

        engine = Engine()
        synthesizer = LocalSpeechSynthesizer()
        with patch.dict("sys.modules", {"pyttsx3": types.SimpleNamespace(init=lambda: engine)}):
            with self.assertRaisesRegex(RuntimeError, "synthetic driver failure"):
                synthesizer.speak("first")
            synthesizer.speak("second")
            synthesizer.shutdown()

    def test_pyav_container_fallback_decodes_when_soundfile_cannot(self):
        recognizer = LocalSpeechRecognizer()
        path = Path("logs") / "test-pyav-fallback.wav"
        try:
            with wave.open(str(path), "wb") as stream:
                stream.setnchannels(1)
                stream.setsampwidth(2)
                stream.setframerate(16_000)
                stream.writeframes(b"\x00\x00" * 160)
            with patch.dict("sys.modules", {"soundfile": None}):
                samples = recognizer._decode_audio_with_pyav(path)
            self.assertGreater(len(samples), 0)
        finally:
            path.unlink(missing_ok=True)

    def test_capture_rejects_corrupt_pcm_and_recovers_to_another_device(self):
        devices = [
            {"name": "Microphone Array", "max_input_channels": 1, "default_samplerate": 16_000},
            {"name": "Headset microphone", "max_input_channels": 1, "default_samplerate": 16_000},
        ]

        class FakeSoundDevice:
            default = types.SimpleNamespace(device=(0, -1))

            @staticmethod
            def query_devices(device=None):
                return devices if device is None else devices[device]

            @staticmethod
            def check_input_settings(**_kwargs):
                return None

            @staticmethod
            def rec(_count, *, device, **_kwargs):
                return np.full((_count, 1), 2.0 if device == 0 else 0.1, dtype="float32")

            @staticmethod
            def wait():
                return None

            @staticmethod
            def stop():
                return None

        recognizer = LocalSpeechRecognizer()
        with patch.dict("sys.modules", {"sounddevice": FakeSoundDevice}):
            samples = recognizer.listen_audio_frame(16)
        self.assertEqual(recognizer.last_capture_device, 1)
        self.assertTrue(np.allclose(samples, 0.1))

    def test_capture_ignores_stale_output_index_and_downmixes_verified_mme(self):
        devices = [
            {
                "name": "Microphone Array (Realtek)",
                "max_input_channels": 2,
                "max_output_channels": 0,
                "default_samplerate": 44_100,
                "hostapi": 0,
            },
            {
                "name": "Speakers (Realtek)",
                "max_input_channels": 0,
                "max_output_channels": 2,
                "default_samplerate": 44_100,
                "hostapi": 0,
            },
            {
                "name": "Speakers 1 (Realtek output)",
                "max_input_channels": 0,
                "max_output_channels": 2,
                "default_samplerate": 48_000,
                "hostapi": 3,
            },
        ]

        class FakeSoundDevice:
            default = types.SimpleNamespace(device=(2, 1))

            @staticmethod
            def query_hostapis():
                return ({"name": "MME"}, {"name": "Windows WASAPI"})

            @staticmethod
            def query_devices(device=None):
                return devices if device is None else devices[device]

            @staticmethod
            def check_input_settings(**kwargs):
                assert kwargs["samplerate"] == 44_100

            @staticmethod
            def rec(count, *, device, channels, **_kwargs):
                assert device == 0
                return np.column_stack(
                    (
                        np.full(count, 0.2, dtype="float32"),
                        np.full(count, 0.4, dtype="float32"),
                    )
                )

            @staticmethod
            def wait():
                pass

            @staticmethod
            def stop():
                pass

        recognizer = LocalSpeechRecognizer(VoiceConfig(input_device=2))
        with patch.dict("sys.modules", {"sounddevice": FakeSoundDevice}):
            samples = recognizer.listen_audio_frame(16)
        self.assertEqual(recognizer.last_capture_device, 0)
        self.assertEqual(len(samples), 16)
        self.assertTrue(np.allclose(samples, 0.3))

    def test_capture_falls_back_to_verified_wdmks_native_rate(self):
        devices = [
            {
                "name": "Microphone Array (Realtek)",
                "max_input_channels": 2,
                "max_output_channels": 0,
                "default_samplerate": 44_100,
                "hostapi": 0,
            },
            {
                "name": "Headset microphone",
                "max_input_channels": 1,
                "max_output_channels": 0,
                "default_samplerate": 16_000,
                "hostapi": 1,
            },
        ]

        class FakeSoundDevice:
            default = types.SimpleNamespace(device=(0, -1))

            @staticmethod
            def query_hostapis():
                return ({"name": "MME"}, {"name": "Windows WDM-KS"})

            @staticmethod
            def query_devices(device=None):
                return devices if device is None else devices[device]

            @staticmethod
            def check_input_settings(*, device, samplerate, **_kwargs):
                if device == 0:
                    raise RuntimeError("MME host error")
                if samplerate != 16_000:
                    raise RuntimeError("Invalid sample rate")

            @staticmethod
            def rec(count, *, device, samplerate, **_kwargs):
                assert device == 1
                assert samplerate == 16_000
                return np.full((count, 1), 0.1, dtype="float32")

            @staticmethod
            def wait():
                pass

            @staticmethod
            def stop():
                pass

        recognizer = LocalSpeechRecognizer()
        with patch.dict("sys.modules", {"sounddevice": FakeSoundDevice}):
            samples = recognizer.listen_audio_frame(16)
        self.assertEqual(recognizer.last_capture_device, 1)
        self.assertEqual(len(samples), 16)
        self.assertTrue(np.allclose(samples, 0.1))

    def test_capture_prefers_realtek_identity_over_default_headset_index(self):
        devices = [
            {
                "name": "Headset (OnePlus Nord Buds 4)",
                "max_input_channels": 1,
                "max_output_channels": 0,
                "default_samplerate": 44_100,
                "hostapi": 0,
            },
            {
                "name": "Microphone Array (Realtek(R) Audio)",
                "max_input_channels": 2,
                "max_output_channels": 0,
                "default_samplerate": 44_100,
                "hostapi": 0,
            },
        ]

        class FakeSoundDevice:
            default = types.SimpleNamespace(device=(0, -1))

            @staticmethod
            def query_hostapis():
                return ({"name": "MME"},)

            @staticmethod
            def query_devices(device=None):
                return devices if device is None else devices[device]

            @staticmethod
            def check_input_settings(**_kwargs):
                pass

            @staticmethod
            def rec(count, *, device, **_kwargs):
                assert device == 1
                return np.full((count, 1), 0.2, dtype="float32")

            @staticmethod
            def wait():
                pass

            @staticmethod
            def stop():
                pass

        recognizer = LocalSpeechRecognizer()
        with patch.dict("sys.modules", {"sounddevice": FakeSoundDevice}):
            samples = recognizer.listen_audio_frame(16)
        self.assertEqual(recognizer.last_capture_device, 1)
        self.assertIn("Realtek", recognizer.last_capture_device_name)
        self.assertTrue(np.allclose(samples, 0.2))

    def test_silent_command_window_does_not_invoke_whisper(self):
        recognizer = LocalSpeechRecognizer()
        recognizer.listen_audio_frame = lambda **_kwargs: np.zeros(16_000, dtype="float32")
        recognizer.transcribe_file = lambda _path: (_ for _ in ()).throw(
            AssertionError("silent audio must not reach Whisper")
        )
        self.assertEqual(recognizer.listen_once(), "")

    def test_submit_recording_transcribes_fresh_command_and_submits_it(self):
        class Recognizer:
            def listen_once(self):
                return "  open Notepad  "

        class Session:
            def __init__(self):
                self.instructions = []
                self.assistant_message = type("Signal", (), {"connect": lambda *_: None})()

            def submit_instruction(self, text):
                self.instructions.append(text)
                return True

        session = Session()
        from ved_ai.infrastructure.voice import VoiceAssistant

        assistant = VoiceAssistant(
            session, recognizer=Recognizer(), synthesizer=types.SimpleNamespace(stop=lambda: None)
        )
        self.assertEqual(assistant.submit_recording(), "open Notepad")
        self.assertEqual(session.instructions, ["open Notepad"])
        self.assertTrue(assistant.last_submission_accepted)

    def test_submit_recording_does_not_submit_empty_transcription(self):
        class Recognizer:
            def listen_once(self):
                return " Hey Ved "

        class Session:
            assistant_message = type("Signal", (), {"connect": lambda *_: None})()

            def submit_instruction(self, _text):
                raise AssertionError("blank command must not reach the session")

        from ved_ai.infrastructure.voice import VoiceAssistant

        assistant = VoiceAssistant(
            Session(), recognizer=Recognizer(), synthesizer=types.SimpleNamespace(stop=lambda: None)
        )
        # A recognizer normally strips the wake phrase before returning a
        # command; this test models an empty transcription explicitly.
        assistant.recognizer.listen_once = lambda: "   "
        self.assertEqual(assistant.submit_recording(), "")
        self.assertFalse(assistant.last_submission_accepted)

    def test_submit_recording_surfaces_transcription_failure(self):
        class Recognizer:
            def listen_once(self):
                raise VoiceUnavailable("microphone unavailable")

        class Session:
            assistant_message = type("Signal", (), {"connect": lambda *_: None})()

        from ved_ai.infrastructure.voice import VoiceAssistant

        assistant = VoiceAssistant(
            Session(), recognizer=Recognizer(), synthesizer=types.SimpleNamespace(stop=lambda: None)
        )
        with self.assertRaisesRegex(VoiceUnavailable, "microphone unavailable"):
            assistant.submit_recording()
        self.assertIn("microphone unavailable", assistant.last_transcription_error)

    def test_session_failure_reaches_tts_as_a_spoken_error(self):
        class Runtime:
            def respond(self, _instruction, _cancelled):
                raise RuntimeError("Hermes unavailable")

        class Synth:
            is_speaking = False

            def __init__(self):
                self.responses = []

            def speak(self, text):
                self.responses.append(text)

            def stop(self):
                pass

            def shutdown(self):
                pass

        app = QCoreApplication.instance() or QCoreApplication([])
        synth = Synth()
        session = SessionManager(Runtime())
        from ved_ai.infrastructure.voice import VoiceAssistant

        assistant = VoiceAssistant(
            session,
            recognizer=type("Recognizer", (), {"listen_once": lambda _self: "hello"})(),
            synthesizer=synth,
        )
        self.assertTrue(assistant.submit_recording())
        self.assertTrue(session._runner.wait(2_000))
        deadline = time.time() + 1
        while not synth.responses and time.time() < deadline:
            app.processEvents()
            time.sleep(0.005)
        self.assertEqual(len(synth.responses), 1)
        self.assertIn("couldn't complete", synth.responses[0])
        self.assertIn("Hermes unavailable", synth.responses[0])

    def test_transcription_preserves_english_hindi_and_hinglish_modes(self):
        class Segment:
            text = " नमस्ते Ved "

        class Model:
            def __init__(self):
                self.languages = []

            def transcribe(self, _source, **kwargs):
                self.languages.append(kwargs["language"])
                return [Segment()], None

        path = Path("logs") / "test-language-modes.wav"
        try:
            with wave.open(str(path), "wb") as stream:
                stream.setnchannels(1)
                stream.setsampwidth(2)
                stream.setframerate(16_000)
                stream.writeframes(b"\x00\x00" * 160)
            model = Model()
            for language, expected in (("en", "en"), ("hi", "hi"), ("hinglish", None)):
                recognizer = LocalSpeechRecognizer(VoiceConfig(language=language))
                recognizer._model = model
                self.assertEqual(recognizer.transcribe_file(path), "नमस्ते Ved")
                self.assertEqual(model.languages[-1], expected)
        finally:
            path.unlink(missing_ok=True)

    def test_session_manager_result_reaches_serialized_tts(self):
        class Runtime:
            def respond(self, instruction, _cancelled):
                self.instruction = instruction
                return "Notepad action completed."

        class Recognizer:
            def listen_once(self):
                return "open Notepad"

        class Synth:
            is_speaking = False

            def __init__(self):
                self.responses = []

            def speak(self, text):
                self.responses.append(text)

            def stop(self):
                pass

            def shutdown(self):
                pass

        app = QCoreApplication.instance() or QCoreApplication([])
        runtime = Runtime()
        session = SessionManager(runtime)
        synth = Synth()
        from ved_ai.infrastructure.voice import VoiceAssistant

        assistant = VoiceAssistant(session, recognizer=Recognizer(), synthesizer=synth)
        self.assertEqual(assistant.submit_recording(), "open Notepad")
        self.assertTrue(session._runner.wait(2_000))
        deadline = time.time() + 1
        while not synth.responses and time.time() < deadline:
            app.processEvents()
            time.sleep(0.005)
        self.assertEqual(runtime.instruction, "open Notepad")
        self.assertEqual(synth.responses, ["Notepad action completed."])


if __name__ == "__main__":
    unittest.main()
