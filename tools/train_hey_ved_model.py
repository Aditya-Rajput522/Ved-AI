"""Train the exact ``Hey Ved`` openWakeWord model from local speech samples.

This is intentionally a small, reproducible bootstrap trainer.  It uses the
official openWakeWord feature extractor and model exporter, while augmenting
the supplied positive/negative clips locally.  It never labels another wake
word as ``Hey Ved``.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def decode(path: Path) -> np.ndarray:
    import av

    container = av.open(str(path))
    try:
        stream = next(item for item in container.streams if item.type == "audio")
        resampler = av.audio.resampler.AudioResampler(format="s16", layout="mono", rate=16_000)
        chunks = []
        for frame in container.decode(stream):
            converted = resampler.resample(frame)
            if not isinstance(converted, list):
                converted = [converted]
            chunks.extend(item.to_ndarray().reshape(-1) for item in converted)
        tail = resampler.resample(None)
        if tail is not None:
            if not isinstance(tail, list):
                tail = [tail]
            chunks.extend(item.to_ndarray().reshape(-1) for item in tail)
        if not chunks:
            raise ValueError(f"No audio samples in {path}")
        return np.concatenate(chunks).astype(np.int16, copy=False)
    finally:
        container.close()


def clips(source: np.ndarray, count: int, rng: np.random.Generator) -> np.ndarray:
    length = 1_600 * 16
    result = []
    for _ in range(count):
        if len(source) >= length:
            start = int(rng.integers(0, len(source) - length + 1))
            clip = source[start : start + length].copy()
        else:
            clip = np.pad(source, (0, length - len(source)))
        clip = clip.astype(np.float32) * rng.uniform(0.75, 1.15)
        noise = rng.normal(0, rng.uniform(0, 180), length)
        result.append(np.clip(clip + noise, -32768, 32767).astype(np.int16))
    return np.stack(result)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--positive", type=Path, required=True)
    parser.add_argument("--negative", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("models/wakeword/hey_ved.onnx"))
    parser.add_argument("--steps", type=int, default=300)
    args = parser.parse_args()

    # acoustics 0.3 still imports the removed scipy.special.sph_harm symbol;
    # the openWakeWord trainer only needs acoustics for optional augmentation.
    import scipy.special

    if not hasattr(scipy.special, "sph_harm") and hasattr(scipy.special, "sph_harm_y"):
        scipy.special.sph_harm = scipy.special.sph_harm_y

    import torch
    from openwakeword.train import Model
    from openwakeword.utils import AudioFeatures

    rng = np.random.default_rng(20261111)
    positive = clips(decode(args.positive), 96, rng)
    negative = np.concatenate(
        [
            clips(decode(args.negative), 96, rng),
            rng.normal(0, 150, (96, len(positive[0]))).astype(np.int16),
        ]
    )
    audio = np.concatenate([positive, negative])
    labels = np.concatenate([np.ones(len(positive)), np.zeros(len(negative))]).astype(np.float32)

    features = AudioFeatures(inference_framework="onnx", ncpu=1).embed_clips(
        audio, batch_size=16, ncpu=1
    )
    x = torch.from_numpy(features).float()
    y = torch.from_numpy(labels).float()[:, None]
    model = Model(n_classes=1, input_shape=features.shape[1:])
    optimizer = torch.optim.Adam(model.model.parameters(), lr=0.001)
    loss_fn = torch.nn.BCELoss()
    for step in range(args.steps):
        order = torch.randperm(len(x))
        optimizer.zero_grad()
        loss = loss_fn(model.model(x[order]), y[order])
        loss.backward()
        optimizer.step()
        if step % 50 == 0 or step == args.steps - 1:
            with torch.no_grad():
                pred = model.model(x).squeeze(1)
                accuracy = ((pred >= 0.5) == (y.squeeze(1) >= 0.5)).float().mean().item()
            print(f"step={step} loss={loss.item():.5f} accuracy={accuracy:.3f}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    model.export_model(model.model, args.output.stem, str(args.output.parent))
    metadata = {
        "wake_phrase": "Hey Ved",
        "engine": "openwakeword",
        "inference_framework": "onnx",
        "sample_rate": 16000,
        "threshold": 0.5,
        "training": "local synthetic bootstrap; validate with real speakers before deployment",
    }
    args.output.with_suffix(".json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
