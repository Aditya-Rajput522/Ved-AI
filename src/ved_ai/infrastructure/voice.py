"""Optional local voice adapters.

Voice is deliberately separate from agent orchestration: recognized text is submitted to
the existing SessionManager/HermesRuntime, and speech playback can be interrupted without
altering the active Hermes session. Heavy audio packages are optional and imported lazily.
"""

from __future__ import annotations

import os
import queue
import subprocess
import threading
from dataclasses import dataclass
from pathlib import Path


class VoiceUnavailable(RuntimeError):
    """Raised when the optional local voice dependency is not installed or usable."""


@dataclass(frozen=True, slots=True)
class VoiceConfig:
    language: str = "auto"
    speaking_rate: int = 170
    record_seconds: float = 8.0
    model_cache_dir: Path = Path("D:/Ved-AI/hermes-data/cache/whisper")
    silence_threshold: float = float(os.getenv("VED_AI_SILENCE_THRESHOLD", "0.0010"))
    silence_seconds: float = 0.8
    # Device indices are process/session-local on Windows.  None means resolve
    # the current endpoint by capability and name on every recovery attempt.
    input_device: int | None = None
    preferred_input_name: str | None = "Microphone Array (Realtek"
    capture_rate: int = 44_100


class LocalSpeechRecognizer:
    """Whisper-based local recognizer; no audio leaves the machine."""

    def __init__(self, config: VoiceConfig | None = None, model: str = "small"):
        self.config = config or VoiceConfig()
        self.model_name = model
        self._model = None
        self._capture_lock = threading.Lock()
        self._active_input_device = self.config.input_device
        self.last_capture_device: int | None = None
        self.last_capture_device_name: str | None = None
        self.last_capture_error: str | None = None

    def _load_model(self):
        if self._model is not None:
            return self._model
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise VoiceUnavailable(
                "Local speech recognition requires the optional faster-whisper package."
            ) from exc
        cache_dir = Path(os.environ.get("VED_AI_WHISPER_CACHE", self.config.model_cache_dir))
        cache_dir.mkdir(parents=True, exist_ok=True)
        device = os.environ.get("VED_AI_WHISPER_DEVICE", "cpu").strip() or "cpu"
        self._model = WhisperModel(
            self.model_name, device=device, compute_type="int8", download_root=str(cache_dir)
        )
        return self._model

    def transcribe_file(self, path: str | Path) -> str:
        audio = Path(path)
        if not audio.is_file():
            raise VoiceUnavailable(f"Audio file not found: {audio}")
        # Decode WAV/FLAC through soundfile when available.  This avoids a
        # PyAV API mismatch (newer PyAV removed ``metadata_errors``) while
        # retaining Faster-Whisper's normal path for other containers.
        source = str(audio)
        try:
            import soundfile as sf

            samples, _ = sf.read(source, dtype="float32")
            source = samples
        except Exception:
            # Desktop recordings are normally WebM/Opus.  The installed
            # Faster-Whisper/PyAV versions disagree about the optional
            # ``metadata_errors`` argument, so avoid Faster-Whisper's path
            # decoder and decode through PyAV directly when soundfile cannot
            # read the container.  Passing a 16 kHz mono float array keeps the
            # rest of the recognizer independent of the container format.
            source = self._decode_audio_with_pyav(audio)
        segments, _ = self._load_model().transcribe(
            source,
            language=None if self.config.language in {"auto", "hinglish"} else self.config.language,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": int(self.config.silence_seconds * 1000)},
        )
        return " ".join(
            segment.text.strip() for segment in segments if segment.text.strip()
        ).strip()

    @staticmethod
    def _decode_audio_with_pyav(audio: Path):
        try:
            import av
            import numpy as np
        except ImportError as exc:
            raise VoiceUnavailable(
                "This audio container needs PyAV and NumPy for local transcription."
            ) from exc
        container = None
        try:
            container = av.open(str(audio), mode="r")
            stream = next((item for item in container.streams if item.type == "audio"), None)
            if stream is None:
                raise VoiceUnavailable("Audio recording has no audio stream.")
            resampler = av.audio.resampler.AudioResampler(format="flt", layout="mono", rate=16_000)
            chunks = []
            for frame in container.decode(stream):
                converted = resampler.resample(frame)
                if not isinstance(converted, list):
                    converted = [converted]
                for item in converted:
                    chunks.append(item.to_ndarray().reshape(-1).astype("float32", copy=False))
            tail = resampler.resample(None)
            if tail is not None:
                if not isinstance(tail, list):
                    tail = [tail]
                for item in tail:
                    chunks.append(item.to_ndarray().reshape(-1).astype("float32", copy=False))
            if not chunks:
                raise VoiceUnavailable("Audio recording contained no decodable samples.")
            return np.concatenate(chunks)
        except VoiceUnavailable:
            raise
        except Exception as exc:
            raise VoiceUnavailable(f"Audio decoding failed: {type(exc).__name__}: {exc}") from exc
        finally:
            if container is not None:
                try:
                    container.close()
                except Exception:
                    pass

    def listen_once(self) -> str:
        """Capture a new command window after wake detection.

        Wake detection supplies short frames separately; this call opens a
        fresh blocking capture window, so the wake frame is not included in
        the command audio passed to transcription.
        """
        samples = self.listen_audio_frame(
            frame_samples=max(1, int(self.config.record_seconds * 16_000)),
            allow_multiple=True,
        )
        import numpy as np

        flat = np.asarray(samples, dtype="float32").reshape(-1)
        if not flat.size or not np.isfinite(flat).all():
            raise VoiceUnavailable("Microphone capture returned invalid command audio.")
        rms = float(np.sqrt(np.mean(flat * flat)))
        if rms < self.config.silence_threshold:
            print(
                f"[Ved-AI] Command audio below silence threshold: rms={rms:.6f}",
                flush=True,
            )
            return ""
        import tempfile

        handle = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        path = handle.name
        handle.close()
        try:
            import soundfile as sf

            sf.write(path, samples, 16_000)
            return self.transcribe_file(path)
        finally:
            Path(path).unlink(missing_ok=True)

    def listen_audio_frame(self, frame_samples: int = 1_280, *, allow_multiple: bool = False):
        """Capture local 16 kHz mono PCM for wake-word or speech processing."""
        try:
            import sounddevice as sd
        except ImportError as exc:
            raise VoiceUnavailable(
                "Microphone capture requires the optional sounddevice package."
            ) from exc

        target_rate = 16_000
        with self._capture_lock:
            devices = list(enumerate(sd.query_devices()))
            by_index = {index: info for index, info in devices}
            hostapis = sd.query_hostapis() if hasattr(sd, "query_hostapis") else ()

            def host_name(info):
                hostapi = info.get("hostapi")
                try:
                    return str(hostapis[hostapi]["name"])
                except (IndexError, KeyError, TypeError):
                    # PortAudio's MME host API is index 0.  This fallback keeps
                    # lightweight test doubles useful without guessing at real
                    # Windows host APIs.
                    return "MME" if hostapi in (None, 0) else str(hostapi)

            default = sd.default.device
            default_input = default[0] if isinstance(default, (tuple, list)) else default
            candidates = []

            def input_host_priority(info):
                try:
                    name = host_name(info).casefold()
                except Exception:
                    return 99
                # Prioritize Windows WASAPI shared mode and MME endpoints for
                # reliable, non-exclusive microphone capture on Windows 11.
                # DirectSound and WDM-KS follow as fallbacks.
                return {
                    "windows wasapi": 0,
                    "mme": 1,
                    "windows directsound": 2,
                    "windows wdm-ks": 3,
                }.get(name, 99)

            def usable_input(index):
                if index not in by_index:
                    return False
                info = by_index[index]
                name = str(info.get("name", "")).casefold()
                return (
                    bool(info.get("max_input_channels"))
                    and input_host_priority(info) < 99
                    and not any(
                        token in name
                        for token in (
                            "stereo mix",
                            "pc speaker",
                            "sound mapper",
                            "primary sound",
                            "speaker",
                            "output",
                        )
                    )
                )

            # Device indices and the Windows default endpoint are not stable.
            # Resolve the preferred identity first, then host API capability;
            # never let a stale/default headset outrank the verified Realtek
            # microphone merely because its numeric index is current.
            preferred_name = str(self.config.preferred_input_name or "").casefold().strip()

            def preferred_identity(info):
                name = str(info.get("name", "")).casefold()
                return bool(preferred_name and preferred_name in name)

            candidates = [index for index, info in devices if usable_input(index)]
            candidates.sort(
                key=lambda index: (
                    0 if preferred_identity(by_index[index]) else 1,
                    input_host_priority(by_index[index]),
                    0 if "microphone" in str(by_index[index].get("name", "")).casefold() else 1,
                    0
                    if index in (self._active_input_device, self.config.input_device, default_input)
                    else 1,
                    index,
                )
            )
            samples = None
            sample_rate = self.config.capture_rate
            last_error = None
            attempt_errors = []
            for device in candidates:
                info = by_index[device]
                if not info["max_input_channels"]:
                    continue
                is_wasapi = "wasapi" in host_name(info).casefold()
                extra = (
                    sd.WasapiSettings(exclusive=False)
                    if (is_wasapi and hasattr(sd, "WasapiSettings"))
                    else None
                )
                native_rate = int(round(float(info.get("default_samplerate", 0) or 0)))
                rates = []
                if native_rate > 0:
                    rates.append(native_rate)
                for r in (self.config.capture_rate, 48_000, 44_100, 16_000):
                    if r not in rates:
                        rates.append(r)
                max_channels = max(1, int(info["max_input_channels"]))
                channels_to_try = [1] + ([min(2, max_channels)] if max_channels > 1 else [])
                for sample_rate in rates:
                    for channels in channels_to_try:
                        try:
                            sd.check_input_settings(
                                device=device,
                                samplerate=sample_rate,
                                channels=channels,
                                extra_settings=extra,
                            )
                            capture_samples = max(
                                1, int(round(frame_samples * sample_rate / target_rate))
                            )
                            samples = sd.rec(
                                int(capture_samples),
                                samplerate=sample_rate,
                                channels=channels,
                                device=device,
                                dtype="float32",
                                extra_settings=extra,
                            )
                            sd.wait()
                            import numpy as np

                            samples = np.asarray(samples, dtype="float32")
                            if samples.ndim == 2 and samples.shape[1] > 1:
                                samples = samples.mean(axis=1, dtype="float32")
                            flat = samples.reshape(-1)
                            if not np.isfinite(flat).all() or float(np.max(np.abs(flat))) > 1.5:
                                raise VoiceUnavailable(
                                    f"Input device {device} returned invalid PCM levels."
                                )
                            self._active_input_device = device
                            self.last_capture_device = device
                            self.last_capture_device_name = str(info.get("name", ""))
                            self.last_capture_error = None
                            break
                        except Exception as exc:
                            last_error = exc
                            attempt_errors.append(
                                f"device={device} hostapi={info.get('hostapi', '?')} "
                                f"rate={sample_rate} channels={channels}: {exc}"
                            )
                            samples = None
                            try:
                                sd.stop()
                            except Exception:
                                pass
                    if samples is not None:
                        break
                if samples is not None:
                    break
            if samples is None:
                self.last_capture_error = (
                    "; ".join(attempt_errors[-12:])
                    if attempt_errors
                    else (str(last_error) if last_error else "no input devices")
                )
                if last_error is not None:
                    raise VoiceUnavailable(
                        f"Microphone capture failed after {len(attempt_errors)} endpoint attempts: "
                        f"{self.last_capture_error}"
                    ) from last_error
                raise VoiceUnavailable("No usable microphone input device is available.")
            samples = samples.reshape(-1).astype("float32", copy=False)
            return self._normalize_capture(samples, sample_rate, frame_samples, target_rate)

    @staticmethod
    def _normalize_capture(samples, sample_rate: int, frame_samples: int, target_rate: int):
        if sample_rate != target_rate:
            import numpy as np

            source_axis = np.linspace(0.0, 1.0, num=len(samples), endpoint=False)
            target_axis = np.linspace(0.0, 1.0, num=frame_samples, endpoint=False)
            samples = np.interp(target_axis, source_axis, samples).astype("float32")
        return samples

    def close(self) -> None:
        """Close the current input stream so the device can be released/reopened."""
        return None


@dataclass
class _SpeechRequest:
    text: str
    done: threading.Event
    cancelled: threading.Event
    error: BaseException | None = None


class LocalSpeechSynthesizer:
    """Thread-safe local TTS adapter with one engine owner.

    pyttsx3 engines, especially the Windows SAPI driver, must not be driven by
    multiple threads.  All engine calls therefore happen on this class's one
    worker thread; callers only communicate through the request queue.
    """

    def __init__(self, config: VoiceConfig | None = None):
        self.config = config or VoiceConfig()
        self._engine = None
        self._powershell_process = None
        self._queue: queue.Queue[_SpeechRequest | None] = queue.Queue()
        self._worker: threading.Thread | None = None
        self._worker_lock = threading.Lock()
        self._current: _SpeechRequest | None = None
        self._current_lock = threading.Lock()
        self._speaking = threading.Event()
        self._shutdown = threading.Event()

    def _load_engine(self):
        if self._engine is not None:
            return self._engine
        try:
            import pyttsx3
        except ImportError as exc:
            raise VoiceUnavailable(
                "Local speech synthesis requires the optional pyttsx3 package."
            ) from exc
        try:
            self._engine = pyttsx3.init()
        except Exception:
            # SAPI is present on Windows even when pyttsx3's COM apartment cannot
            # initialize (common in worker/non-interactive threads).
            self._engine = False
        if self._engine is not False:
            self._engine.setProperty("rate", self.config.speaking_rate)
        return self._engine

    def speak(self, text: str) -> None:
        if not text.strip():
            return
        if self._shutdown.is_set():
            raise VoiceUnavailable("Speech synthesizer is shut down.")
        self._ensure_worker()
        request = _SpeechRequest(text, threading.Event(), threading.Event())
        self._queue.put(request)
        request.done.wait()
        if request.error is not None:
            raise request.error

    def _ensure_worker(self):
        with self._worker_lock:
            if self._worker is None or not self._worker.is_alive():
                self._worker = threading.Thread(
                    target=self._run, name="ved-ai-tts-owner", daemon=True
                )
                self._worker.start()

    def _run(self):
        while not self._shutdown.is_set():
            request = self._queue.get()
            if request is None:
                break
            if request.cancelled.is_set():
                request.done.set()
                continue
            with self._current_lock:
                self._current = request
            self._speaking.set()
            try:
                engine = self._load_engine()
                if engine is False:
                    self._speak_with_sapi(request)
                else:
                    engine.say(request.text)
                    engine.runAndWait()
            except BaseException as exc:  # never kill the background owner thread
                request.error = exc
            finally:
                self._speaking.clear()
                with self._current_lock:
                    self._current = None
                request.done.set()

    def _speak_with_sapi(self, request: _SpeechRequest):
        if os.name != "nt":
            raise VoiceUnavailable("Windows SAPI fallback is unavailable on this platform.")
        escaped = request.text.replace("'", "''")
        command = (
            "Add-Type -AssemblyName System.Speech; "
            "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$s.Speak('{escaped}')"
        )
        process = subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self._powershell_process = process
        try:
            process.wait()
        finally:
            self._powershell_process = None

    @property
    def is_speaking(self) -> bool:
        return self._speaking.is_set()

    def stop(self) -> None:
        with self._current_lock:
            current = self._current
        if current is not None:
            current.cancelled.set()
            # pyttsx3 exposes stop() specifically to break its blocking
            # runAndWait loop.  This does not start or re-enter the event loop;
            # the owner thread remains the only caller of runAndWait().
            engine = self._engine
            if engine is not None and engine is not False:
                try:
                    engine.stop()
                except Exception:
                    pass
        # Cancel queued requests without touching the engine from another
        # thread.  The owner will finish the current runAndWait safely.
        while True:
            try:
                pending = self._queue.get_nowait()
            except queue.Empty:
                break
            if pending is not None:
                pending.cancelled.set()
                pending.done.set()
        process = self._powershell_process
        if process is not None and process.poll() is None:
            process.terminate()

    def shutdown(self, timeout: float = 5.0) -> None:
        self._shutdown.set()
        self.stop()
        self._queue.put(None)
        # _ensure_worker publishes the Thread before calling start(). Acquire
        # the same lock so shutdown cannot join that short startup window.
        with self._worker_lock:
            worker = self._worker
        if (
            worker is not None
            and worker is not threading.current_thread()
            and worker.ident is not None
        ):
            worker.join(timeout)


class VoiceAssistant:
    """Connect local audio to an existing SessionManager without a second agent loop."""

    def __init__(self, session_manager, recognizer=None, synthesizer=None):
        self.session_manager = session_manager
        self.recognizer = recognizer or LocalSpeechRecognizer()
        self.synthesizer = synthesizer or LocalSpeechSynthesizer()
        self._speak_thread: threading.Thread | None = None
        self._cancel = threading.Event()
        self._response_pending = threading.Event()
        self._speech_lock = threading.Lock()
        self._speech_generation = 0
        self.last_speech_error: str | None = None
        self.last_transcription_error: str | None = None
        self.last_submission_accepted: bool | None = None
        session_manager.assistant_message.connect(self._speak_response)
        error_signal = getattr(session_manager, "error_occurred", None)
        if error_signal is not None:
            error_signal.connect(self._speak_error)

    def submit_recording(self) -> str:
        """Capture one utterance and submit it to the existing session."""
        self.last_transcription_error = None
        self.last_submission_accepted = None
        try:
            text = self.recognizer.listen_once().strip()
        except Exception as error:
            self.last_transcription_error = str(error)
            print(f"[Ved-AI] Faster-Whisper transcription failed: {error}", flush=True)
            raise
        print(
            f"[Ved-AI] Faster-Whisper transcription: {text!r}"
            if text
            else "[Ved-AI] Faster-Whisper transcription: <empty>",
            flush=True,
        )
        if not text:
            self.last_submission_accepted = False
            return ""
        self.last_submission_accepted = bool(self.session_manager.submit_instruction(text))
        print(
            f"[Ved-AI] SessionManager submission accepted={self.last_submission_accepted}",
            flush=True,
        )
        return text

    def _speak_response(self, text: str) -> None:
        self.stop_speaking()
        self._cancel.clear()
        self.last_speech_error = None
        with self._speech_lock:
            self._speech_generation += 1
            generation = self._speech_generation
        self._response_pending.set()
        print("[Ved-AI] Hermes final response received; sending to TTS.", flush=True)
        self._speak_thread = threading.Thread(
            target=self._speak_safely, args=(text, generation), daemon=True
        )
        self._speak_thread.start()

    def _speak_error(self, message: str) -> None:
        """Speak a failed task outcome instead of silently dropping it."""
        self._speak_response(f"I couldn't complete that request. {message}")

    def _speak_safely(self, text: str, generation: int) -> None:
        speech_error = None
        try:
            self.synthesizer.speak(text)
        except Exception as error:
            # TTS is auxiliary; a driver/COM failure must not kill the task
            # or the wake-word service.
            speech_error = str(error)
            with self._speech_lock:
                if generation == self._speech_generation:
                    self.last_speech_error = speech_error
            print(f"[Ved-AI] TTS playback failed: {error}", flush=True)
        finally:
            with self._speech_lock:
                current = generation == self._speech_generation
            if current:
                self._response_pending.clear()
            if current and speech_error is None:
                print("[Ved-AI] TTS playback completed.", flush=True)

    def stop_speaking(self) -> None:
        self._cancel.set()
        self.synthesizer.stop()

    def emergency_stop(self) -> None:
        self.stop_speaking()
        self.session_manager.stop_task()

    @property
    def is_speaking(self) -> bool:
        return self._response_pending.is_set() or bool(
            getattr(self.synthesizer, "is_speaking", False)
        )

    @property
    def response_generation(self) -> int:
        """Monotonic response marker used by the wake service for re-arming."""
        with self._speech_lock:
            return self._speech_generation

    def shutdown(self) -> None:
        self.stop_speaking()
        shutdown = getattr(self.synthesizer, "shutdown", None)
        if callable(shutdown):
            shutdown()
