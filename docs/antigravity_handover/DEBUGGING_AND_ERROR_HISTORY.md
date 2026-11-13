# VED-AI — Debugging and Error History

## Ollama/Qwen3
Initial direct integration had empty/inconsistent responses, Qwen-specific parsing and hardcoded `qwen3:4b`. Later audit reports `src/ved_ai/infrastructure/ollama_runtime.py` normalizes `answer`/`response` into strict `{"answer":"..."}` JSON and local CUDA inference passed. Re-run on current tree.

## OpenRouter provider corruption
Malformed function definitions/syntax, wrong response handling/default model, incorrect Ollama availability checks, missing SessionManager integration, inconsistent env config and missing provider tests. Recovery report contradicted completion claims. App provider remains unverified. `VEDAI_CONNECTION_OK` only verifies Continue coding-agent connectivity.

## Continue / PowerShell
Incorrect PowerShell command formatting; VS Code unresponsive during large agent operations; repeated repair narration; file-read errors. Correction: bounded tasks, exact command outputs, diff review, preserve local changes.

## Browserbase / Playwright MCP
Browserbase auth/session launcher reportedly worked; app could not see tools because Harness exposed no Playwright MCP tools. Expected namespace `mcp__browser__*`. Auth and tool exposure are separate layers. Harness remains experimental.

## Hermes STT registration
Earlier diagnostics: `No STT provider available`; `stt.provider` commented; `HERMES_LOCAL_STT_COMMAND` missing. Local bridge reported `tools/hermes_local_stt.py`. Inspect actual Hermes version/config contract; do not invent endpoint/config.

## Faster-Whisper CUDA
CUDA attempt reported missing `cublas64_12.dll`. CPU is safe baseline until correct CUDA runtime dependencies are installed and verified. Fixture transcription does not prove noisy live microphone acceptance.

## pyttsx3
Error: `RuntimeError: run loop already started`. Cause: concurrent ownership/run-loop calls. Fix reported: one serialized worker thread owns pyttsx3/Windows SAPI; interruption/cancellation contracts later reported verified. Physical no-overlap/echo/re-arm still need pipeline tests.

## Wake/audio
Custom openWakeWord 0.6.0 ONNX `models/wakeword/hey_ved.onnx`; 1,280-sample frames reported. Earlier standalone physical wake report conflicts with later audit: live human positive wake acceptance not completed; Nov 11 physical attempt logged RMS/two triggers but no auditable STT transcript, Hermes action or TTS. Threshold `0.27` temporary only. Realtek device index 15 unstable; use stable device identity. Later Realtek/Nord Buds capture/output probes passed.

## Windows temp ACL
Focused voice tests: 11 passed; 2 detector tests blocked by Windows temp-directory ACL. Use a test-owned writable temp directory; do not count blocked tests as passes.

## NVIDIA NIM proxy
Audit reports HTTP 200 stream/non-stream via Windows Credential Manager and dead proxy `127.0.0.1:9` bypassed. Do not log secrets; connectivity probe is not full tool-use verification.

## SQLCipher
`sqlcipher3==0.6.5` technical probes passed (encrypted roundtrip, plaintext header check, wrong key, FTS5, WAL) but NO-GO due to missing PyPI provenance attestation, absent license metadata and incomplete bundled notices. Do not add to pyproject/uv lock. Build pinned upstream source with hash/license/CI. No plaintext fallback.

## Architectural drift
ModelRouter keyword heuristics (`_desktop_markers`, `_complex_markers`, `_local_markers`) and auto-fallback violate v1.8 manual provider selection. `src/ved_ai/main.py` launches Hermes Desktop unless `VED_AI_LEGACY_UI=1`. These require correction/owner decision.

## Recovery safety
Never `git reset`, `git clean`, destructive checkout or overwrite. Capture status, branch, commits, staged/unstaged diffs and untracked inventory first. Never blindly retry uncertain non-idempotent actions.
