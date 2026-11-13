import argparse
from pathlib import Path
import os
import sys

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--language", default="en")
    p.add_argument("--model", default="tiny")
    a = p.parse_args()

    audio = Path(a.input)
    outdir = Path(a.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)

    if not audio.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio}")

    from faster_whisper import WhisperModel

    cache = Path(r"D:\Ved-AI\hermes-data\cache\whisper")
    model = WhisperModel(
        a.model,
        device="cpu",
        compute_type="int8",
        download_root=str(cache)
    )
    segments, _ = model.transcribe(
        str(audio),
        language=a.language,
        vad_filter=True
    )
    transcript = " ".join(s.text.strip() for s in segments).strip()

    (outdir / "transcript.txt").write_text(transcript, encoding="utf-8")
    print(transcript, flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"LOCAL_STT_ERROR: {e}", file=sys.stderr)
        raise
