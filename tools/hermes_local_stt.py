from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_SRC = Path(r"D:\Ved-AI\Ved-AI\src")
sys.path.insert(0, str(PROJECT_SRC))

from ved_ai.infrastructure.voice import LocalSpeechRecognizer, VoiceConfig

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_path")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--language", default="auto")
    parser.add_argument("--model", default="tiny")
    args = parser.parse_args()

    cache = Path(os.environ.get(
        "VED_AI_WHISPER_CACHE",
        r"D:\Ved-AI\hermes-data\cache\whisper"
    ))

    recognizer = LocalSpeechRecognizer(
        VoiceConfig(
            language=args.language or "auto",
            model_cache_dir=cache
        ),
        model=args.model or "tiny"
    )

    transcript = recognizer.transcribe_file(Path(args.input_path))
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    (output_dir / "transcript.txt").write_text(
        transcript,
        encoding="utf-8"
    )
    print(transcript, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
