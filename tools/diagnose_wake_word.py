"""Diagnose wake-word detection failure.

Inspects:
1. ONNX model input/output tensors
2. openWakeWord model internals (preprocessing, expected format)
3. Known positive sample (hey-ved-sample.mp3) scoring
4. Live microphone capture format vs model expectations
5. Float32 → int16 conversion correctness
6. Frame-by-frame score accumulation
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np


def section(title: str):
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print(f"{'=' * 70}\n")


def inspect_onnx_model():
    """Inspect raw ONNX model input/output specs."""
    section("1. ONNX MODEL TENSOR INSPECTION")
    model_path = ROOT / "models" / "wakeword" / "hey_ved.onnx"
    try:
        import onnxruntime as ort

        session = ort.InferenceSession(str(model_path))
        print("ONNX model loaded successfully.")
        print("\nInputs:")
        for inp in session.get_inputs():
            print(f"  name={inp.name!r}  shape={inp.shape}  type={inp.type}")
        print("\nOutputs:")
        for out in session.get_outputs():
            print(f"  name={out.name!r}  shape={out.shape}  type={out.type}")
    except Exception as e:
        print(f"Error loading ONNX directly: {e}")


def inspect_openwakeword_model():
    """Inspect openWakeWord Model internals."""
    section("2. OPENWAKEWORD MODEL INTERNALS")
    model_path = ROOT / "models" / "wakeword" / "hey_ved.onnx"
    try:
        from openwakeword.model import Model

        oww = Model(wakeword_models=[str(model_path)], inference_framework="onnx")

        print(f"Model class: {type(oww).__name__}")
        print(
            f"Model models dict keys: {list(oww.models.keys()) if hasattr(oww, 'models') else 'N/A'}"
        )

        # Check what predict() returns for silence
        silence = np.zeros(1280, dtype=np.int16)
        scores = oww.predict(silence)
        print("\nPredict on silence (1280 int16 zeros):")
        print(f"  scores type: {type(scores)}")
        print(f"  scores keys: {list(scores.keys()) if isinstance(scores, dict) else 'N/A'}")
        print(f"  scores values: {scores}")

        # Check internal attributes
        for attr in [
            "n_prepared_samples",
            "prediction_buffer",
            "preprocessor",
            "model_inputs",
            "model_outputs",
            "class_mapping",
        ]:
            if hasattr(oww, attr):
                val = getattr(oww, attr)
                if isinstance(val, dict):
                    print(f"  {attr}: keys={list(val.keys())}")
                elif isinstance(val, (list, np.ndarray)):
                    print(f"  {attr}: len={len(val)}")
                else:
                    print(f"  {attr}: {val}")

        # Check if there's a melspectrogram preprocessor
        if hasattr(oww, "preprocessor"):
            prep = oww.preprocessor
            print(f"\nPreprocessor type: {type(prep).__name__}")
            for pattr in [
                "sr",
                "sample_rate",
                "n_fft",
                "hop_length",
                "n_mels",
                "feature_buffer",
                "raw_data_buffer",
                "accumulated_samples",
            ]:
                if hasattr(prep, pattr):
                    val = getattr(prep, pattr)
                    if isinstance(val, np.ndarray):
                        print(f"  {pattr}: shape={val.shape} dtype={val.dtype}")
                    else:
                        print(f"  {pattr}: {val}")

    except Exception as e:
        import traceback

        print(f"Error: {e}")
        traceback.print_exc()


def test_known_positive_sample():
    """Score the known positive sample through the same pipeline as detect()."""
    section("3. KNOWN POSITIVE SAMPLE TEST")
    model_path = ROOT / "models" / "wakeword" / "hey_ved.onnx"
    sample_path = ROOT / "logs" / "hey-ved-sample.mp3"

    if not sample_path.is_file():
        print(f"Sample file not found: {sample_path}")
        return

    # Load and decode the sample to 16kHz mono float32
    try:
        import soundfile as sf

        samples, sr = sf.read(str(sample_path), dtype="float32")
        print(f"Loaded via soundfile: shape={samples.shape} sr={sr} dtype={samples.dtype}")
    except Exception:
        try:
            import av

            container = av.open(str(sample_path))
            stream = next(s for s in container.streams if s.type == "audio")
            resampler = av.audio.resampler.AudioResampler(format="flt", layout="mono", rate=16000)
            chunks = []
            for frame in container.decode(stream):
                for rf in (
                    resampler.resample(frame)
                    if not isinstance(resampler.resample(frame), list)
                    else resampler.resample(frame)
                ):
                    chunks.append(rf.to_ndarray().reshape(-1).astype("float32"))
            tail = resampler.resample(None)
            if tail:
                for rf in tail if isinstance(tail, list) else [tail]:
                    chunks.append(rf.to_ndarray().reshape(-1).astype("float32"))
            samples = np.concatenate(chunks)
            sr = 16000
            container.close()
            print(f"Loaded via PyAV: shape={samples.shape} sr={sr}")
        except Exception as e:
            print(f"Cannot load sample: {e}")
            return

    # Resample to 16kHz if needed
    if sr != 16000:
        target_len = int(len(samples) * 16000 / sr)
        source_axis = np.linspace(0, 1, len(samples), endpoint=False)
        target_axis = np.linspace(0, 1, target_len, endpoint=False)
        samples = np.interp(target_axis, source_axis, samples).astype("float32")
        print(f"Resampled to 16kHz: {len(samples)} samples ({len(samples) / 16000:.2f}s)")

    if samples.ndim > 1:
        samples = samples.mean(axis=1)

    print("\nSample stats (float32):")
    print(f"  min={samples.min():.6f}  max={samples.max():.6f}")
    print(f"  rms={np.sqrt(np.mean(samples**2)):.6f}")
    print(f"  len={len(samples)} ({len(samples) / 16000:.2f}s)")

    # Convert to int16 same way detect() does
    int16_samples = np.clip(samples * 32767, -32768, 32767).astype(np.int16)
    print("\nSample stats (int16 after conversion):")
    print(f"  min={int16_samples.min()}  max={int16_samples.max()}")
    print(f"  rms={np.sqrt(np.mean(int16_samples.astype(np.float64) ** 2)):.1f}")

    # Run through openWakeWord predict frame-by-frame
    from openwakeword.model import Model

    oww = Model(wakeword_models=[str(model_path)], inference_framework="onnx")

    max_score = 0.0
    scores_log = []
    for start in range(0, len(int16_samples), 1280):
        frame = int16_samples[start : start + 1280]
        if len(frame) < 1280:
            frame = np.pad(frame, (0, 1280 - len(frame)))
        scores = oww.predict(frame)
        score = max(scores.values()) if scores else 0.0
        scores_log.append(score)
        max_score = max(max_score, score)

    print(f"\nFrame-by-frame scores (total {len(scores_log)} frames):")
    for i, s in enumerate(scores_log):
        marker = " <<< PEAK" if s == max_score and s > 0.01 else ""
        if s > 0.001 or i < 3 or i >= len(scores_log) - 3:
            print(f"  frame {i:3d} ({i * 80:5d}ms): score={s:.6f}{marker}")

    print(f"\nMax score: {max_score:.6f}")
    print("Threshold: 0.27")
    print(f"Would detect: {max_score >= 0.27}")


def test_float32_passthrough():
    """Test what happens when float32 audio is passed directly to predict()."""
    section("4. FLOAT32 VS INT16 PASSTHROUGH TEST")
    model_path = ROOT / "models" / "wakeword" / "hey_ved.onnx"
    sample_path = ROOT / "logs" / "hey-ved-sample.mp3"

    if not sample_path.is_file():
        print(f"Sample not found: {sample_path}")
        return

    # Load sample
    try:
        import soundfile as sf

        samples, sr = sf.read(str(sample_path), dtype="float32")
    except Exception:
        try:
            import av

            container = av.open(str(sample_path))
            stream = next(s for s in container.streams if s.type == "audio")
            resampler = av.audio.resampler.AudioResampler(format="flt", layout="mono", rate=16000)
            chunks = []
            for frame in container.decode(stream):
                converted = resampler.resample(frame)
                if not isinstance(converted, list):
                    converted = [converted]
                for rf in converted:
                    chunks.append(rf.to_ndarray().reshape(-1).astype("float32"))
            tail = resampler.resample(None)
            if tail:
                if not isinstance(tail, list):
                    tail = [tail]
                for rf in tail:
                    chunks.append(rf.to_ndarray().reshape(-1).astype("float32"))
            samples = np.concatenate(chunks)
            sr = 16000
            container.close()
        except Exception as e:
            print(f"Cannot load: {e}")
            return

    if sr != 16000:
        target_len = int(len(samples) * 16000 / sr)
        source_axis = np.linspace(0, 1, len(samples), endpoint=False)
        target_axis = np.linspace(0, 1, target_len, endpoint=False)
        samples = np.interp(target_axis, source_axis, samples).astype("float32")
    if samples.ndim > 1:
        samples = samples.mean(axis=1)

    from openwakeword.model import Model

    # Test A: int16 (as detect() does)
    oww_int16 = Model(wakeword_models=[str(model_path)], inference_framework="onnx")
    int16_samples = np.clip(samples * 32767, -32768, 32767).astype(np.int16)
    max_int16 = 0.0
    for start in range(0, len(int16_samples), 1280):
        frame = int16_samples[start : start + 1280]
        if len(frame) < 1280:
            frame = np.pad(frame, (0, 1280 - len(frame)))
        scores = oww_int16.predict(frame)
        max_int16 = max(max_int16, max(scores.values()) if scores else 0.0)

    # Test B: float32 directly (bypassing int16 conversion)
    oww_float = Model(wakeword_models=[str(model_path)], inference_framework="onnx")
    max_float = 0.0
    for start in range(0, len(samples), 1280):
        frame = samples[start : start + 1280]
        if len(frame) < 1280:
            frame = np.pad(frame, (0, 1280 - len(frame)))
        scores = oww_float.predict(frame)
        max_float = max(max_float, max(scores.values()) if scores else 0.0)

    print(f"Max score with INT16 input: {max_int16:.6f}")
    print(f"Max score with FLOAT32 input: {max_float:.6f}")
    print(
        f"\nConclusion: openWakeWord predict() expects {'INT16' if max_int16 > max_float else 'FLOAT32'} input"
    )

    # Test C: Check what openwakeword does internally with the input
    oww_test = Model(wakeword_models=[str(model_path)], inference_framework="onnx")
    test_frame = int16_samples[:1280]

    # Check if predict normalizes internally
    import inspect

    predict_source = inspect.getsource(oww_test.predict)
    if "32768" in predict_source or "32767" in predict_source:
        print("\n[!] openWakeWord predict() internally divides by 32768/32767")
        print("    This means input should be INT16, and it handles normalization")
    elif "float" in predict_source.lower():
        print("\n[!] openWakeWord predict() references float conversion internally")

    # Print first few lines of predict source
    print("\nopenWakeWord predict() source (first 30 lines):")
    for i, line in enumerate(predict_source.split("\n")[:30]):
        print(f"  {line}")


def test_live_microphone_frame():
    """Capture one live frame and inspect its format."""
    section("5. LIVE MICROPHONE CAPTURE FORMAT")
    from ved_ai.infrastructure.voice import LocalSpeechRecognizer, VoiceConfig

    recognizer = LocalSpeechRecognizer(VoiceConfig())
    try:
        # Capture a wake-word sized frame (12800 samples at 16kHz = 0.8s)
        frame = recognizer.listen_audio_frame(frame_samples=12800)
        samples = np.asarray(frame, dtype="float32").reshape(-1)

        print(f"Frame shape: {samples.shape}")
        print(f"Frame dtype: {samples.dtype}")
        print(f"Frame len: {len(samples)} ({len(samples) / 16000:.3f}s at 16kHz)")
        print(f"Frame min: {samples.min():.8f}")
        print(f"Frame max: {samples.max():.8f}")
        print(f"Frame rms: {np.sqrt(np.mean(samples**2)):.8f}")
        print(f"Frame abs_mean: {np.mean(np.abs(samples)):.8f}")
        print(
            f"Capture device: {recognizer.last_capture_device} ({recognizer.last_capture_device_name})"
        )

        # Convert to int16 as detect() does
        int16 = np.clip(samples * 32767, -32768, 32767).astype(np.int16)
        print("\nAfter int16 conversion:")
        print(f"  min: {int16.min()}")
        print(f"  max: {int16.max()}")
        print(f"  rms: {np.sqrt(np.mean(int16.astype(np.float64) ** 2)):.1f}")

        # Save for offline analysis
        out_path = ROOT / "logs" / "live_capture_diagnostic.npy"
        out_path.parent.mkdir(exist_ok=True)
        np.save(str(out_path), samples)
        print(f"\nSaved raw capture to: {out_path}")

    except Exception as e:
        import traceback

        print(f"Microphone capture failed: {e}")
        traceback.print_exc()


def main():
    print("VED-AI Wake-Word Detection Diagnostic")
    print(f"Python: {sys.version}")
    print(f"Root: {ROOT}")

    inspect_onnx_model()
    inspect_openwakeword_model()
    test_known_positive_sample()
    test_float32_passthrough()
    test_live_microphone_frame()

    section("DIAGNOSIS SUMMARY")
    print("Review the above results to determine:")
    print("1. Whether the ONNX model expects int16 or float32 input")
    print("2. Whether openWakeWord predict() does its own normalization")
    print("3. Whether the known positive sample scores correctly")
    print("4. Whether live microphone audio format matches expectations")
    print("5. Whether double-normalization is occurring (float→int16 + internal /32768)")


if __name__ == "__main__":
    main()
