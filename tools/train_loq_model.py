"""Train and export the 'LOQ' openWakeWord ONNX binary classifier.

Loads positive and negative clips from the synthetic dataset, extracts [N, 16, 96]
Google speech embedding features via AudioFeatures, trains a 2-block FCN classifier
with Adam optimizer and class-weighted BCELoss, performs threshold calibration,
and exports models/wakeword/loq.onnx and models/wakeword/loq.json.
"""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
import torch.nn as nn
from torch.optim import Adam

ROOT = Path(__file__).resolve().parents[1]

# acoustics 0.3 compatibility workaround for scipy 1.13+
import scipy.special

if not hasattr(scipy.special, "sph_harm") and hasattr(scipy.special, "sph_harm_y"):
    scipy.special.sph_harm = scipy.special.sph_harm_y


class LOQWakeWordNet(nn.Module):
    """FCN architecture matching openWakeWord custom model specification."""

    def __init__(self, input_shape=(16, 96), layer_dim=128):
        super().__init__()
        self.flatten = nn.Flatten()
        in_features = input_shape[0] * input_shape[1]
        self.fc1 = nn.Linear(in_features, layer_dim)
        self.ln1 = nn.LayerNorm(layer_dim)
        self.relu1 = nn.ReLU()
        self.fc2 = nn.Linear(layer_dim, layer_dim)
        self.ln2 = nn.LayerNorm(layer_dim)
        self.relu2 = nn.ReLU()
        self.out = nn.Linear(layer_dim, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.relu1(self.ln1(self.fc1(self.flatten(x))))
        h = self.relu2(self.ln2(self.fc2(h)))
        return self.sigmoid(self.out(h))


def load_dataset_audio(dataset_dir: Path) -> tuple[np.ndarray, np.ndarray]:
    """Load WAV clips from positive and negative directories."""
    pos_dir = dataset_dir / "positive"
    neg_dir = dataset_dir / "negative"

    pos_files = sorted(pos_dir.glob("*.wav"))
    neg_files = sorted(neg_dir.glob("*.wav"))

    if not pos_files:
        raise FileNotFoundError(f"No positive WAV files found in {pos_dir}")
    if not neg_files:
        raise FileNotFoundError(f"No negative WAV files found in {neg_dir}")

    print(f"[Loading] Found {len(pos_files)} positive files and {len(neg_files)} negative files.")

    def read_clips(files):
        clips = []
        for f in files:
            data, sr = sf.read(str(f), dtype="int16")
            if len(data) != 25600:
                if len(data) > 25600:
                    data = data[:25600]
                else:
                    data = np.pad(data, (0, 25600 - len(data)))
            clips.append(data)
        return np.stack(clips)

    pos_audio = read_clips(pos_files)
    neg_audio = read_clips(neg_files)
    return pos_audio, neg_audio


def extract_features(audio: np.ndarray, batch_size: int = 16) -> np.ndarray:
    """Extract [N, 16, 96] Google speech embedding features using AudioFeatures."""
    from openwakeword.utils import AudioFeatures

    embedder = AudioFeatures(inference_framework="onnx", ncpu=1)
    features = embedder.embed_clips(audio, batch_size=batch_size, ncpu=1)
    return features


def train_and_calibrate(
    train_x: torch.Tensor,
    train_y: torch.Tensor,
    val_x: torch.Tensor,
    val_y: torch.Tensor,
    steps: int = 400,
    lr: float = 0.001,
) -> tuple[nn.Module, float, dict]:
    """Train binary classifier with class weighting and calibrate detection threshold."""
    model = LOQWakeWordNet(input_shape=(16, 96), layer_dim=128)
    optimizer = Adam(model.parameters(), lr=lr, weight_decay=1e-4)

    # Calculate class weighting for positive class
    num_neg = (train_y == 0).sum().item()
    num_pos = (train_y == 1).sum().item()
    pos_weight = float(num_neg / max(1, num_pos))
    print(f"[Training] Positive/Negative ratio: 1:{pos_weight:.2f}")

    def weighted_bce_loss(pred, target):
        weights = torch.where(target == 1.0, torch.tensor(pos_weight), torch.tensor(1.0))
        loss = nn.functional.binary_cross_entropy(pred, target, weight=weights)
        return loss

    best_val_loss = float("inf")
    best_weights = None

    for step in range(steps):
        model.train()
        order = torch.randperm(len(train_x))
        x_batch = train_x[order]
        y_batch = train_y[order]

        optimizer.zero_grad()
        pred = model(x_batch)
        loss = weighted_bce_loss(pred, y_batch)
        loss.backward()
        optimizer.step()

        if (step + 1) % 50 == 0 or step == steps - 1:
            model.eval()
            with torch.no_grad():
                val_pred = model(val_x)
                val_loss = weighted_bce_loss(val_pred, val_y).item()
                val_acc = ((val_pred >= 0.5) == (val_y >= 0.5)).float().mean().item()
            print(
                f"Step {step + 1:03d} | Train Loss: {loss.item():.4f} | Val Loss: {val_loss:.4f} | Val Acc: {val_acc * 100:.2f}%"
            )
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                best_weights = copy.deepcopy(model.state_dict())

    if best_weights is not None:
        model.load_state_dict(best_weights)

    # Threshold calibration on validation set
    model.eval()
    with torch.no_grad():
        val_pred = model(val_x).squeeze().cpu().numpy()
        y_true = val_y.squeeze().cpu().numpy()

    pos_mask = y_true == 1
    neg_mask = y_true == 0
    total_pos = pos_mask.sum()
    total_neg = neg_mask.sum()

    print("\n[Calibration] Threshold Sweep Analysis:")
    best_threshold = 0.70
    min_error = float("inf")
    calib_stats = {}

    for thresh in np.arange(0.30, 0.95, 0.05):
        t = round(float(thresh), 2)
        pos_detected = (val_pred[pos_mask] >= t).sum()
        neg_false_accepted = (val_pred[neg_mask] >= t).sum()

        frr = (total_pos - pos_detected) / max(1, total_pos)  # False Rejection Rate
        far = neg_false_accepted / max(1, total_neg)  # False Acceptance Rate

        calib_stats[t] = {"FAR": float(far), "FRR": float(frr)}
        print(
            f"  Threshold {t:.2f} -> FAR: {far * 100:.2f}% ({neg_false_accepted}/{total_neg}) | FRR: {frr * 100:.2f}% ({total_pos - pos_detected}/{total_pos})"
        )

        # Objective: minimize FAR strictly (FAR < 0.01) while FRR < 0.05
        error_score = far * 10.0 + frr
        if far <= 0.01 and error_score < min_error:
            min_error = error_score
            best_threshold = t

    print(f"\n[Calibration] Selected operating threshold: {best_threshold:.2f}")
    return model, best_threshold, calib_stats


def export_onnx(model: nn.Module, output_path: Path, threshold: float) -> None:
    """Export PyTorch model to ONNX with dynamic batch dimension and companion metadata."""
    model.eval()
    model.to("cpu")
    dummy_input = torch.randn(1, 16, 96, dtype=torch.float32)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        model,
        dummy_input,
        str(output_path),
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={"input": {0: "batch_size"}, "output": {0: "batch_size"}},
        opset_version=13,
        do_constant_folding=True,
    )
    print(f"[Export] Saved ONNX model to {output_path}")

    # Metadata sidecar
    metadata = {
        "wake_phrase": "loq",
        "engine": "openwakeword",
        "inference_framework": "onnx",
        "sample_rate": 16000,
        "threshold": threshold,
        "receptive_field_samples": 25600,
        "training": "synthetic multi-voice SAPI dataset with acoustic augmentation and hard-negative calibration",
    }
    json_path = output_path.with_suffix(".json")
    json_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"[Export] Saved metadata to {json_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Train and export LOQ wake-word model.")
    parser.add_argument(
        "--dataset-dir",
        type=Path,
        default=ROOT / "logs" / "loq-dataset",
        help="Path to synthetic dataset directory.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "models" / "wakeword" / "loq.onnx",
        help="Path for exported ONNX model.",
    )
    parser.add_argument("--steps", type=int, default=400, help="Training optimization steps.")
    args = parser.parse_args()

    pos_audio, neg_audio = load_dataset_audio(args.dataset_dir)
    print(f"[Features] Extracting features for {len(pos_audio)} positive clips...")
    pos_features = extract_features(pos_audio)
    print(f"[Features] Extracting features for {len(neg_audio)} negative clips...")
    neg_features = extract_features(neg_audio)

    # Train / Val Split (80% / 20%)
    rng = np.random.default_rng(20261112)
    pos_idx = rng.permutation(len(pos_features))
    neg_idx = rng.permutation(len(neg_features))

    n_pos_train = int(len(pos_features) * 0.8)
    n_neg_train = int(len(neg_features) * 0.8)

    train_pos_f = pos_features[pos_idx[:n_pos_train]]
    val_pos_f = pos_features[pos_idx[n_pos_train:]]
    train_neg_f = neg_features[neg_idx[:n_neg_train]]
    val_neg_f = neg_features[neg_idx[n_neg_train:]]

    x_train = np.concatenate([train_pos_f, train_neg_f], axis=0)
    y_train = np.concatenate([np.ones(len(train_pos_f)), np.zeros(len(train_neg_f))], axis=0)

    x_val = np.concatenate([val_pos_f, val_neg_f], axis=0)
    y_val = np.concatenate([np.ones(len(val_pos_f)), np.zeros(len(val_neg_f))], axis=0)

    t_x_train = torch.from_numpy(x_train).float()
    t_y_train = torch.from_numpy(y_train).float()[:, None]
    t_x_val = torch.from_numpy(x_val).float()
    t_y_val = torch.from_numpy(y_val).float()[:, None]

    model, threshold, _stats = train_and_calibrate(
        t_x_train, t_y_train, t_x_val, t_y_val, steps=args.steps
    )
    export_onnx(model, args.output, threshold)
    print("[Complete] Model training, calibration, and export successful.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
