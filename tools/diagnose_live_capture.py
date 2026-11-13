"""Diagnose wake-word: capture live 3-second audio, save to WAV, and score it.

This script captures ~3 seconds of live audio (to ensure a complete "Hey Ved"
utterance fits), saves the raw capture to a WAV for inspection, then scores it
through the same pipeline as detect().

Run this and say "Hey Ved" during the 3-second capture window.
"""
from __future__ import annotations
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np


def main():
    from ved_ai.infrastructure.voice import LocalSpeechRecognizer, VoiceConfig

    recognizer = LocalSpeechRecognizer(VoiceConfig())
    
    # Capture 3 seconds of audio (48000 samples at 16kHz)
    print("=== LIVE WAKE-WORD CAPTURE DIAGNOSTIC ===")
    print()
    print("Say 'Hey Ved' NOW! (capturing 3 seconds...)")
    print()
    
    start = time.time()
    frame = recognizer.listen_audio_frame(frame_samples=48000)  # 3s at 16kHz
    elapsed = time.time() - start
    
    samples = np.asarray(frame, dtype="float32").reshape(-1)
    
    print(f"Capture took: {elapsed:.2f}s")
    print(f"Capture device: {recognizer.last_capture_device} ({recognizer.last_capture_device_name})")
    print(f"Samples: {len(samples)} ({len(samples)/16000:.2f}s at 16kHz)")
    print(f"dtype: {samples.dtype}")
    print(f"min: {samples.min():.8f}")
    print(f"max: {samples.max():.8f}")
    print(f"rms: {np.sqrt(np.mean(samples**2)):.8f}")
    
    # Save raw float32 to WAV
    import soundfile as sf
    wav_path = ROOT / "logs" / "live_hey_ved_capture.wav"
    wav_path.parent.mkdir(exist_ok=True)
    sf.write(str(wav_path), samples, 16000)
    print(f"\nSaved WAV to: {wav_path}")
    
    # Convert to int16 as detect() does
    int16_samples = np.clip(samples * 32767, -32768, 32767).astype(np.int16)
    print(f"\nInt16 stats: min={int16_samples.min()} max={int16_samples.max()} rms={np.sqrt(np.mean(int16_samples.astype(np.float64)**2)):.1f}")
    
    # Score through openWakeWord
    from openwakeword.model import Model
    model_path = str(ROOT / "models" / "wakeword" / "hey_ved.onnx")
    oww = Model(wakeword_models=[model_path], inference_framework="onnx")
    
    max_score = 0.0
    scores_log = []
    for start_idx in range(0, len(int16_samples), 1280):
        chunk = int16_samples[start_idx:start_idx + 1280]
        if len(chunk) < 1280:
            chunk = np.pad(chunk, (0, 1280 - len(chunk)))
        scores = oww.predict(chunk)
        score = max(scores.values()) if scores else 0.0
        scores_log.append(score)
        max_score = max(max_score, score)
    
    print(f"\nFrame-by-frame scores ({len(scores_log)} frames of 80ms):")
    for i, s in enumerate(scores_log):
        bar = "#" * int(s * 50)
        if s > 0.001 or i < 3 or i >= len(scores_log) - 3:
            print(f"  {i*80:5d}ms: {s:.6f} {bar}")
    
    print(f"\nMax score: {max_score:.6f}")
    print(f"Threshold: 0.27")
    print(f"Would detect: {max_score >= 0.27}")
    
    # Also score the known positive sample for comparison
    sample_path = ROOT / "logs" / "hey-ved-sample.mp3"
    if sample_path.is_file():
        ref_samples, ref_sr = sf.read(str(sample_path), dtype="float32")
        if ref_sr != 16000:
            target_len = int(len(ref_samples) * 16000 / ref_sr)
            source_axis = np.linspace(0, 1, len(ref_samples), endpoint=False)
            target_axis = np.linspace(0, 1, target_len, endpoint=False)
            ref_samples = np.interp(target_axis, source_axis, ref_samples).astype("float32")
        if ref_samples.ndim > 1:
            ref_samples = ref_samples.mean(axis=1)
        print(f"\nReference sample comparison:")
        print(f"  Live capture RMS:  {np.sqrt(np.mean(samples**2)):.6f}")
        print(f"  Reference RMS:     {np.sqrt(np.mean(ref_samples**2)):.6f}")
        print(f"  Live capture len:  {len(samples)/16000:.2f}s")
        print(f"  Reference len:     {len(ref_samples)/16000:.2f}s")


if __name__ == "__main__":
    main()
