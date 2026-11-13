# VED-AI — Integration History

## Coding workflow
VS Code + Git/GitHub + Continue + OpenRouter/Cohere North Mini Code. Connection returned `VEDAI_CONNECTION_OK`. Codex used for focused implementation/debugging. Claude Code discussed. NVIDIA NIM explored and later audit-reported HTTP 200 stream/non-stream probes. Coding-agent connection is not application provider integration.

## Ollama
12 Nov audit reports PID 30272, models `qwen3:4b`, `qwen2.5:7b`, `qwen2.5:3b`; Qwen3 JSON mode on RTX 4050 CUDA. Source path `src/ved_ai/infrastructure/ollama_runtime.py`. Manual provider selection only.

## NVIDIA NIM
Credentials from Windows Credential Manager; HTTP 200 stream/non-stream; dead proxy `127.0.0.1:9` bypassed. Optional cloud inference, not automatic fallback.

## Hermes
Checkout `D:\Ved-AI\hermes-agent`, branch main, commit `865dc92021`. CLI stream-JSON integration reported. Hermes owns agent/session loop; VED-AI maps events to task IDs, policy and verification. Hermes modifications reported: `agent/secret_sources/registry.py`, `hermes_cli/config_defaults.py`; untracked `agent/secret_sources/windows_credential.py`.

## Desktop MCP
`integrations/desktop/desktop_mcp.py`; 29 tools reported. Allowlist Notepad, Calculator, Chrome, Explorer, Paint, Settings; UIA checks; emergency stop `VED_AI_EMERGENCY_STOP`; restricted terminal commands `whoami`, `tasklist`, `where`, `ver`, `echo` using `shell=False`. Notepad/Calculator/Chrome operations reported live on 11 Nov.

## Browser
Approved: Playwright task-isolated BrowserContext, policy gateway, download quarantine, navigation limits, SSRF/local-network protection, untrusted page content and independent verification.
Experiment: DeepSeek Harness + Browserbase + Playwright MCP. Auth launcher worked but `mcp__browser__*` tools not exposed. Browser Use v0.13.14 read STOXRA title/text only. Exact CDP config/Harness remote unknown.

## Voice
Audio capture Realtek Array and OnePlus Nord Buds 4. Custom openWakeWord ONNX `models/wakeword/hey_ved.onnx`; Faster-Whisper 1.2.1; `tools/hermes_local_stt.py`; serialized pyttsx3/SAPI worker in `src/ved_ai/infrastructure/voice.py`; service `tools/ved_ai_wake_service.py`; startup helper `tools/ved_ai_service.ps1`; PID 20292 reported.

## Memory
`src/ved_ai/infrastructure/memory.py`; SQLite `memory.db`, CRUD/fuzzy search/dedupe/credential rejection reported. Encryption, retention, deletion, export/import and recovery still pending.

## Git
Private `Aditya-Rajput522/Ved-AI`; PR #1 merge `996308e39063a1b6cee8afdb2d49a4cbbe70575d`. Local audit reports outer and nested Git repos, 90 staged, 11 unstaged, 40 untracked; not confirmed pushed.
