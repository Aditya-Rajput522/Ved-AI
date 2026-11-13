try:
    import pytest
except ImportError:

    class _DummyPytest:
        @staticmethod
        def fixture(func):
            return func

    pytest = _DummyPytest()
import json
import sys
import types
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

from ved_ai.infrastructure.wake_word import OfflineWakeWordDetector


@pytest.fixture
def workspace_tmp_path():
    path = Path("logs") / "wake-word-test-fixtures"
    path.mkdir(parents=True, exist_ok=True)
    for child in path.iterdir():
        if child.is_file():
            child.unlink(missing_ok=True)
    try:
        yield path
    finally:
        for child in path.iterdir():
            if child.is_file():
                child.unlink(missing_ok=True)


def test_exact_model_is_required_for_offline_detector(workspace_tmp_path):
    with pytest.raises(FileNotFoundError):
        OfflineWakeWordDetector(workspace_tmp_path / "hey-ved.onnx")


def test_exact_phrase_metadata_and_onnx_detector_are_used(workspace_tmp_path, monkeypatch):
    model_path = workspace_tmp_path / "hey_ved.onnx"
    model_path.write_bytes(b"placeholder")
    model_path.with_suffix(".json").write_text(
        json.dumps({"wake_phrase": "Hey Ved", "engine": "openwakeword"}), encoding="utf-8"
    )

    class FakeModel:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

        def predict(self, audio):
            return {"hey_ved": 0.95}

    package = types.ModuleType("openwakeword")
    module = types.ModuleType("openwakeword.model")
    module.Model = FakeModel
    package.model = module
    monkeypatch.setitem(sys.modules, "openwakeword", package)
    monkeypatch.setitem(sys.modules, "openwakeword.model", module)

    detector = OfflineWakeWordDetector(model_path, threshold=0.8)
    assert not detector.detect(np.zeros(1280, dtype=np.int16))
    assert any(detector.detect(np.zeros(1280, dtype=np.int16)) for _ in range(20))

    model_path.with_suffix(".json").write_text(
        json.dumps({"wake_phrase": "Hey Hermes"}), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="expected 'hey ved'"):
        OfflineWakeWordDetector(model_path)


def test_real_onnx_model_scores_positive_sample():
    model_path = Path("models") / "wakeword" / "hey_ved.onnx"
    sample_path = Path("logs") / "hey-ved-sample.mp3"
    if not model_path.is_file() or not sample_path.is_file():
        pytest.skip("Model or positive sample fixture not present")

    import soundfile as sf

    try:
        detector = OfflineWakeWordDetector(model_path, threshold=0.27)
        # Warm up buffer
        detector.detect(np.zeros(25600, dtype=np.float32))
    except Exception as exc:
        pytest.skip(f"openWakeWord base resources unavailable: {exc}")

    samples, sr = sf.read(str(sample_path), dtype="float32")
    if sr != 16000:
        target_len = int(len(samples) * 16000 / sr)
        source_axis = np.linspace(0, 1, len(samples), endpoint=False)
        target_axis = np.linspace(0, 1, target_len, endpoint=False)
        samples = np.interp(target_axis, source_axis, samples).astype("float32")
    if samples.ndim > 1:
        samples = samples.mean(axis=1)

    # Process in chunks of 12800 samples (as WakeWordService does)
    detected_any = False
    for i in range(0, len(samples), 12800):
        chunk = samples[i : i + 12800]
        if detector.detect(chunk):
            detected_any = True

    # Allow trailing silence chunk for receptive field completion
    if detector.detect(np.zeros(12800, dtype=np.float32)):
        detected_any = True

    assert detected_any is True
    assert detector.last_score >= 0.8
