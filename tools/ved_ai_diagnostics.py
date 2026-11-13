from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ved_ai.infrastructure.health import collect_health


if __name__ == "__main__":
    print(json.dumps(collect_health(), indent=2, sort_keys=True))
