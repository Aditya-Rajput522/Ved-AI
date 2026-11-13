"""Synthesize audio training dataset for the 'LOQ' wake word using Windows SAPI.

Generates positive utterances ('LOQ', 'lock') across multiple SAPI voices, rates,
pitches, and volumes, alongside hard phonetic negatives, conversational phrases,
and noise/silence clips.
"""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]

POSITIVE_PHRASES = [
    "lock",
    "Lock",
    "LOQ",
    "L O Q",
    "lock.",
    "Lock!",
]

HARD_PHONETIC_NEGATIVES = [
    "look",
    "luck",
    "clock",
    "block",
    "rock",
    "dock",
    "sock",
    "talk",
    "walk",
    "loquat",
    "log",
    "lot",
    "lop",
    "low",
    "lockdown",
    "locking",
    "lake",
    "leak",
    "like",
    "locked",
    "mock",
    "knock",
    "shock",
    "flock",
]

CONVERSATIONAL_NEGATIVES = [
    "open notepad",
    "what time is it",
    "turn on the lights",
    "hello world",
    "good morning",
    "cancel",
    "stop listening",
    "exit program",
    "yes please",
    "no thank you",
    "search the web",
    "play music",
    "hey siri",
    "alexa",
    "ok google",
    "hey ved",
    "ved ai",
    "one two three four five",
    "system status check",
    "show desktop",
    "read document",
]


def get_sapi_voices():
    """Enumerate installed SAPI voice tokens."""
    try:
        import win32com.client

        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        voices = speaker.GetVoices()
        return [voices.Item(i) for i in range(voices.Count)]
    except Exception as exc:
        print(f"[Warning] SAPI not available: {exc}")
        return []


def synthesize_utterance_to_pcm(
    text: str, voice_token=None, rate: int = 0, volume: int = 100
) -> np.ndarray | None:
    """Synthesize text to 16kHz mono float32 PCM using Windows SAPI."""
    import win32com.client

    tmp_path = None
    try:
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        stream = win32com.client.Dispatch("SAPI.SpFileStream")
        if voice_token is not None:
            speaker.Voice = voice_token
        speaker.Rate = int(np.clip(rate, -10, 10))
        speaker.Volume = int(np.clip(volume, 0, 100))

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            tmp_path = Path(f.name)

        stream.Open(str(tmp_path), 3)  # 3 = SSFMCreateForWrite
        speaker.AudioOutputStream = stream
        speaker.Speak(text)
        stream.Close()

        data, sr = sf.read(str(tmp_path), dtype="float32")
        if data.ndim > 1:
            data = data.mean(axis=1)

        # Resample to 16 kHz if necessary
        if sr != 16000 and len(data) > 0:
            target_len = int(len(data) * 16000 / sr)
            src_x = np.linspace(0, 1, len(data), endpoint=False)
            dst_x = np.linspace(0, 1, target_len, endpoint=False)
            data = np.interp(dst_x, src_x, data).astype(np.float32)

        return data
    except Exception as err:
        print(f"[Synthesize Error] {text!r}: {err}")
        return None
    finally:
        if tmp_path is not None and tmp_path.is_file():
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass


def augment_and_frame(
    pcm: np.ndarray, rng: np.random.Generator, target_samples: int = 25600
) -> np.ndarray:
    """Pad, shift, scale gain, and inject acoustic noise to fit 25,600 samples (1.6s)."""
    # 1. Gain variation (0.6x to 1.3x)
    gain = float(rng.uniform(0.65, 1.25))
    audio = pcm * gain

    # 2. Fit into target window with time shifting
    if len(audio) >= target_samples:
        max_start = len(audio) - target_samples
        start = int(rng.integers(0, max_start + 1)) if max_start > 0 else 0
        framed = audio[start : start + target_samples].copy()
    else:
        # Place utterance at variable start position (leaving trailing silence)
        max_start = target_samples - len(audio)
        # Prioritize front/middle alignment so trailing silence is preserved
        start = int(rng.integers(0, max(1, int(max_start * 0.75))))
        framed = np.zeros(target_samples, dtype=np.float32)
        framed[start : start + len(audio)] = audio

    # 3. Additive Gaussian background noise (SNR variation)
    noise_level = float(rng.uniform(0.0001, 0.005))
    noise = rng.normal(0, noise_level, target_samples).astype(np.float32)
    output = np.clip(framed + noise, -1.0, 1.0)
    return output


def generate_dataset(
    output_dir: Path, target_positives: int = 250, target_negatives: int = 800
) -> dict:
    """Generate complete positive and negative synthetic dataset for LOQ."""
    rng = np.random.default_rng(20261112)
    pos_dir = output_dir / "positive"
    neg_dir = output_dir / "negative"
    pos_dir.mkdir(parents=True, exist_ok=True)
    neg_dir.mkdir(parents=True, exist_ok=True)

    voices = get_sapi_voices()
    if not voices:
        print("[Error] No SAPI voices found on this system.")
        return {"positives": 0, "negatives": 0}

    print(f"[Info] Found {len(voices)} SAPI voice(s): {[v.GetDescription() for v in voices]}")

    # --- 1. Positive Utterance Generation ---
    rates = [-4, -3, -2, -1, 0, 1, 2, 3, 4]
    volumes = [70, 85, 100]
    raw_positives = []
    print("[Synthesizing] Generating base positive utterances...")
    for voice in voices:
        for phrase in POSITIVE_PHRASES:
            for rate in rates:
                for vol in volumes:
                    pcm = synthesize_utterance_to_pcm(phrase, voice, rate=rate, volume=vol)
                    if pcm is not None and len(pcm) > 0 and np.max(np.abs(pcm)) > 0.01:
                        raw_positives.append(pcm)

    print(f"[Synthesizing] Base positives synthesized: {len(raw_positives)}")
    if not raw_positives:
        raise RuntimeError("Failed to synthesize any positive audio samples.")

    # Augment base positives to reach target_positives
    pos_count = 0
    while pos_count < target_positives:
        base_pcm = raw_positives[pos_count % len(raw_positives)]
        augmented = augment_and_frame(base_pcm, rng)
        wav_path = pos_dir / f"loq_pos_{pos_count:04d}.wav"
        sf.write(str(wav_path), (augmented * 32767).astype(np.int16), 16000)
        pos_count += 1
    print(f"[Synthesizing] Total positive clips written: {pos_count}")

    # --- 2. Hard Phonetic Negatives Generation ---
    raw_hard_negatives = []
    print("[Synthesizing] Generating hard phonetic negative utterances...")
    for voice in voices:
        for phrase in HARD_PHONETIC_NEGATIVES:
            for rate in [-2, 0, 2]:
                pcm = synthesize_utterance_to_pcm(phrase, voice, rate=rate, volume=90)
                if pcm is not None and len(pcm) > 0:
                    raw_hard_negatives.append(pcm)

    print(f"[Synthesizing] Hard phonetic negatives synthesized: {len(raw_hard_negatives)}")

    # --- 3. Conversational Negatives Generation ---
    raw_conv_negatives = []
    print("[Synthesizing] Generating conversational negative utterances...")
    for voice in voices:
        for phrase in CONVERSATIONAL_NEGATIVES:
            for rate in [0, 2]:
                pcm = synthesize_utterance_to_pcm(phrase, voice, rate=rate, volume=85)
                if pcm is not None and len(pcm) > 0:
                    raw_conv_negatives.append(pcm)

    print(f"[Synthesizing] Conversational negatives synthesized: {len(raw_conv_negatives)}")

    # Combine negative sources & augment
    neg_count = 0
    # 50% hard phonetic negatives
    while neg_count < int(target_negatives * 0.50) and raw_hard_negatives:
        base_pcm = raw_hard_negatives[neg_count % len(raw_hard_negatives)]
        augmented = augment_and_frame(base_pcm, rng)
        wav_path = neg_dir / f"loq_neg_{neg_count:04d}.wav"
        sf.write(str(wav_path), (augmented * 32767).astype(np.int16), 16000)
        neg_count += 1

    # 35% conversational negatives
    while neg_count < int(target_negatives * 0.85) and raw_conv_negatives:
        base_pcm = raw_conv_negatives[neg_count % len(raw_conv_negatives)]
        augmented = augment_and_frame(base_pcm, rng)
        wav_path = neg_dir / f"loq_neg_{neg_count:04d}.wav"
        sf.write(str(wav_path), (augmented * 32767).astype(np.int16), 16000)
        neg_count += 1

    # 15% pure ambient room noise / silence
    while neg_count < target_negatives:
        noise_level = float(rng.uniform(0.00005, 0.008))
        noise = rng.normal(0, noise_level, 25600).astype(np.float32)
        wav_path = neg_dir / f"loq_neg_{neg_count:04d}.wav"
        sf.write(str(wav_path), (noise * 32767).astype(np.int16), 16000)
        neg_count += 1

    print(f"[Synthesizing] Total negative clips written: {neg_count}")

    manifest = {
        "wake_word": "loq",
        "sample_rate": 16000,
        "clip_samples": 25600,
        "clip_duration_seconds": 1.6,
        "positive_count": pos_count,
        "negative_count": neg_count,
        "voices": [v.GetDescription() for v in voices],
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[Synthesizing] Dataset manifest written to {manifest_path}")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Synthesize LOQ wake-word audio dataset using Windows SAPI."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "logs" / "loq-dataset",
        help="Directory to store synthesized WAV dataset.",
    )
    parser.add_argument("--positives", type=int, default=250, help="Target positive clip count.")
    parser.add_argument("--negatives", type=int, default=800, help="Target negative clip count.")
    args = parser.parse_args()

    manifest = generate_dataset(
        args.output_dir, target_positives=args.positives, target_negatives=args.negatives
    )
    print(
        f"[Complete] Positive clips: {manifest['positive_count']}, Negative clips: {manifest['negative_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
