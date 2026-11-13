# VED-AI — Complete Available Development Timeline

**Evidence labels:** APPROVED / VERIFIED-REMOTE / AUDIT-REPORTED / REPORTED / EXPERIMENT / UNVERIFIED.

## Early project phase (exact date unavailable)
Product requirements established an AI computer operator with text/voice, browser and desktop automation, files, memory, provider flexibility, approvals and verification. Local-first modular-monolith architecture approved. Raw early transcripts unavailable.

## 7 November 2026
- Roadmap v1.0/v1.1; v1.1 approved/closed, preserving M0–M10.
- First alpha narrowed to text, local AI, bounded browser research, scoped report/file output, task journal, policy and verification.
- PR #1 merged M0 to GitHub main at `996308e39063a1b6cee8afdb2d49a4cbbe70575d`.
- Owner reported 12 commits and CI checks passing.
- SQLCipher compatibility spike was technical-only and not accepted as dependency due to provenance/licensing.

## 7–9 November: initial app and recovery
- Initial PySide6 app reported: SessionManager, TaskRunner, task domain and MainWindow.
- Direct Ollama/Qwen3 4B integration; empty/inconsistent responses and hardcoded model coupling.
- Provider abstraction attempt for Ollama/OpenRouter; malformed OpenRouter code, wrong default model/availability checks, missing SessionManager integration and tests.
- PowerShell formatting errors, VS Code unresponsive on large Continue agent tasks, repeated repair loops, file-read errors.
- Work paused to preserve modifications.
- Planned engine: TaskPlanner, TaskManager, ToolRegistry, ExecutionEngine, PermissionGateway, ResultVerifier, ExecutionHistory. Full engine not proven complete.

## 9 November: Cloud Browser Agent
- 2–3 day prototype explored DeepSeek Harness, manually selected OpenRouter model, Browserbase/cloud browser, Playwright MCP and remote CDP.
- Browserbase auth/session launcher reportedly worked; app did not receive expected `mcp__browser__*` tools.
- Browser Use v0.13.14 experimental STOXRA title/text retrieval; robust agent execution unverified.
- Harness/Browserbase remained experimental.

## 9–11 November: Hermes and voice
- Hermes Agent selected as primary agent/session runtime; local checkout `D:\Ved-AI\hermes-agent`.
- 11 Nov Hermes commit later reported `865dc92021`.
- Desktop MCP and one Notepad open/type workflow; later 12 Nov audit expands to Notepad/Calculator/Chrome.
- Voice work: Faster-Whisper, custom openWakeWord model, audio capture, wake service, serialized TTS.

## 11 November: Blueprint v1.8 / Roadmap v1.2
- v1.8 current architecture; v1.2 implementation-aware roadmap.
- VED-AI owns task state/policy/approval/persistence/recovery/verification; Hermes owns agent loop.
- Playwright primary browser adapter; Desktop MCP/UIA adapter; one audio owner/wake/STT/TTS service.
- Separate `operator.db` and `memory.db`; SQLCipher candidate no-go; no plaintext fallback.
- Earlier separate test runs: 77 passed/15 skipped; focused voice 11 passed/2 ACL-blocked; baseline 70 passed +15 subtests. Do not combine.
- Full voice end-to-end still unverified.

## 12 November: pasted local audit and migration
Reported environment CPython 3.13.2 x64. Nested app repo `D:\Ved-AI\Ved-AI`, branch `fix/repository-recovery`, base `996308e`, 90 staged (+8,410/-4), 11 unstaged (+1,269/-103), 40 untracked. Outer repo `D:\Ved-AI`, branch `chore/m0-project-baseline`, commit `28f28af`, 8 behind origin. Hermes repo `D:\Ved-AI\hermes-agent`, main at `865dc92021`.

Audit-reported tests: 95 passed +15 subtests; compileall exit 0; diff check exit 0; diagnostics READY; audio probe PASS. Ollama PID 30272; wake service PID 20292. NIM HTTP 200 stream/non-stream; Desktop MCP 29 tools; Hermes live Notepad/Calculator/Chrome; memory CRUD/search/dedupe/credential rejection. Architectural drift found: automatic ModelRouter fallback against v1.8 and Hermes Desktop Launcher default in `src/ved_ai/main.py`.

## Codex archive
`C:\Users\LOQ\Downloads\CODEX_HISTORY.zip`, 3,234,991 bytes, 12 Nov 9:31:17 AM; six indexed sessions. Not extracted or processed. Night of 11 Nov is only summarized in local audit; raw Codex history is missing.
