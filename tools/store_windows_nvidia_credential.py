"""One-time migration of NVIDIA_API_KEY into Windows Credential Manager.

Only status metadata is printed; the secret is never echoed or logged.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

HERMES_SRC = Path(r"D:\Ved-AI\hermes-agent")
if str(HERMES_SRC) not in sys.path:
    sys.path.insert(0, str(HERMES_SRC))

from agent.secret_sources.windows_credential import (  # noqa: E402
    read_generic_credential,
    write_generic_credential,
)

TARGET = "Ved-AI/NVIDIA_API_KEY"


def main() -> int:
    value = os.environ.get("NVIDIA_API_KEY", "").strip()
    if not value:
        print("NVIDIA_API_KEY not present in this process environment")
        return 2
    if not write_generic_credential(TARGET, value):
        print("Credential Manager write failed")
        return 1
    stored = read_generic_credential(TARGET)
    print(f"Credential Manager write verified (present={bool(stored)}, length={len(stored or '')})")
    return 0 if stored == value else 1


if __name__ == "__main__":
    raise SystemExit(main())
