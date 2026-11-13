from __future__ import annotations

import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


ROOT = Path(__file__).parents[1]
HERMES_CONFIG = Path(r"D:\Ved-AI\hermes-data\config.yaml")
BRIDGE = ROOT / "tools" / "hermes_local_stt.py"


def test_bridge_exposes_hermes_command_provider_arguments():
    result = subprocess.run(
        [sys.executable, str(BRIDGE), "--help"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "--output-dir" in result.stdout
    assert "--language" in result.stdout
    assert "--model" in result.stdout


def test_hermes_profile_selects_named_local_stt_provider():
    config = yaml.safe_load(HERMES_CONFIG.read_text(encoding="utf-8"))
    stt = config["stt"]
    provider = stt["providers"][stt["provider"]]
    command = provider["command"]
    assert stt["provider"] == "ved_ai_local"
    assert provider["type"] == "command"
    assert "hermes_local_stt.py" in command
    assert "{input_path}" in command
    assert "{output_dir}" in command
    assert "{language}" in command
    assert "{model}" in command
