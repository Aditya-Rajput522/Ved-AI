# VED-AI — Unified Development Timeline

**Snapshot Date:** 12 November 2026  
**Scope:** Complete chronological synthesis integrating ChatGPT project history (`docs/gemini_migration/PROJECT_HISTORY.md`, `docs/antigravity_handover/COMPLETE_DEVELOPMENT_TIMELINE.md`), Codex transcript evidence (`docs/gemini_migration/codex_sessions/`), local audit reports (`docs/RECOVERY_AUDIT.md`, `docs/M1/VERIFICATION_AUDIT.md`), and directly observed file timestamps.  
**Evidence Guardrail:** Missing periods or unarchived sessions are explicitly marked; no missing sessions are fabricated.

---

## Phase 0 — Precursor Local Prototypes (Codex Archive, March–July 2026)

- **15 March 2026 (`019cf295-8321-7760-89e6-398e956f40d0`, unindexed Codex precursor, `C:\Users\LOQ`):** Python CLI and Tkinter desktop calculator experiments; Windows path handling; API limit checks.
- **15–16 March 2026 (`019cf2c1-7c1d-7103-b9f8-2039726f9d6c`, `e:\models`):** React 18 / Vite + Node.js / Express to-do app. Established Windows background process detachment (`Start-Job`) patterns and sandbox `EPERM` diagnostics.
- **19–20 March 2026 (`019d07d1-c663-7cc1-acc9-c4db5fb86a14`, `e:\PROJECT  KALKI 1`):** **"Stoxra" Windows Voice Bot prototype** (`REPORTED / CODEX-VERIFIED`). Direct architectural ancestor to VED-AI's voice/desktop subsystem:
  - Replaced PyAudio (Windows x64 compilation errors) with `sounddevice` + `numpy` 16 kHz capture.
  - Used `pyttsx3` + Windows SAPI5 (source of later COM threading/run-loop constraints).
  - Implemented Notepad, Calculator, notes, and weather intents (later echoed in `desktop_mcp.py` allowlist).
  - *(Note: Transcript contains one trailing `thread_settings_applied` metadata event at `2026-11-09T17:04:52Z`; all coding turns occurred on 19 March UTC / 20 March IST.)*
- **30 July 2026 (`019fb2b0-3158-7041-a23c-7272d7e91026`, `c:\Users\LOQ\Desktop\Java Workshop`):** Academic Java Bank Account Management System exercise (no code connection to VED-AI).

---

## Phase 1 — Product Definition & M0 Foundation (Early Nov – 7 Nov 2026)

- **Early Product Definition (exact pre-7 Nov dates unrecovered):** Defined autonomous Windows-first, local-first AI Computer Operator ("VED-AI"), modular monolith ports-and-adapters architecture, Master Blueprint v1.0 / v1.7 (`REPORTED`; raw early ChatGPT turns missing).
- **7 November 2026 — Roadmap v1.0 / v1.1 & M0 Baseline (`VERIFIED-REMOTE`):**
  - Phase 4 Development Roadmap v1.1 marked `APPROVED AND CLOSED`, defining M0–M10 and vertical-slice internal alpha before feature-complete MVP.
  - GitHub PR #1 merged M0 baseline into `Aditya-Rajput522/Ved-AI` `main` at commit `996308e39063a1b6cee8afdb2d49a4cbbe70575d` (Windows CI run #17 green on `fe6aaec`; `pyproject.toml` with `dependencies = []`, `src/ved_ai/__init__.py`, `tests/test_project_baseline.py`).
  - Interim private-repo governance recorded (`docs/M0/repository-governance.md`).
  - **SQLCipher Compatibility Spike (`docs/M0/sqlcipher-compatibility-spike.md`):** GitHub Actions run #8 passed technical probes (`sqlcipher3==0.6.5`, SQLCipher CE 4.20.0, encrypted roundtrip, plaintext header check, wrong-key rejection, FTS5, WAL) on CPython 3.13 x64, but **NO-GO** for adoption due to missing PyPI provenance and incomplete license/notice metadata.

---

## Phase 2 — Initial M1 Work, Corruption & Repository Recovery (7–9 Nov 2026)

- **7–9 November 2026 (`REPORTED`):**
  - Initial PySide6 shell (`MainWindow`, `SessionManager`, `TaskRunner`, `TaskStatus`, `diagnostics.py`) and direct `ollama` / `qwen3:4b` coupling built, then stashed (`stash@{0}` *"M1 work before harness reboot"* and `stash@{1}` *"WIP browser experiments before M1"*).
  - Unsuccessful Continue + OpenRouter app-provider migration attempt (`openrouter_provider.py` syntax/logic corruption, VS Code stalls, PowerShell errors); paused to preserve local work. (`VEDAI_CONNECTION_OK` proved Continue coding-agent connectivity only, not app runtime integration.)
  - Full planned engine (`TaskPlanner`, `TaskManager`, `ToolRegistry`, `ExecutionEngine`, `PermissionGateway`, `ResultVerifier`, `ExecutionHistory`) specified in docs but not implemented.
- **9 November 2026 (`20:44–22:17 IST` / `15:14–16:47 UTC`) — Codex Recovery & Harness/Cloud-Browser Prototype (`CODEX-VERIFIED` / `EXPERIMENT`):**
  - **Codex Session 04 (`01a1c0df...`) & Guardian Sessions 05–06 (`01a1c10c...`, `01a1c11e...`):**
    - Audited outer `D:\Ved-AI` (`chore/m0-project-baseline`, `28f28af`) and nested `D:\Ved-AI\Ved-AI` (`backup/pre-harness-reboot`, `996308e`); created `fix/repository-recovery` without discarding stashes or `ved_ai_m1_batch/`.
    - Restored 14 files from `stash@{0}`, repaired regex double-escaping in `diagnostics.py`, hardened `TaskRunner` timeouts/cancellation, fixed `MainWindow` busy/close race conditions, pruned unused `langchain-ollama` for `ollama>=0.6.3,<0.7`, formatted with Ruff 0.17.4 (`21` tests passing; recorded in `docs/RECOVERY_AUDIT.md`).
    - Integrated standalone DeepSeek Harness (`D:\Ved-AI\harness-standalone`, `@deepseek-ai/dsh@0.2.2-rc.1`, Node `v24.22.2`, OpenRouter `liquid/lfm-3-1.7b:free`) via `src/ved_ai/infrastructure/harness_runtime.py` (`tools/harness_ui_smoke.py --live` passed offscreen Qt test; recorded in `docs/M1/HARNESS_INTEGRATION.md`).
    - Built Cloud Browser vertical slice (`BrowserPermissionGate`, `integrations/browser/browserbase_playwright_mcp.mjs`, `integrations/harness/browser.patch.yml`, `@playwright/mcp@0.0.84`, `@browserbasehq/sdk@2.25.0`), enforced Guardian denial of cross-project Browserbase session queries, and executed live remote CDP navigation to Instagram / Example Domain (`docs/browser/CLOUD_BROWSER_INTEGRATION.md`). *(Note: ChatGPT later summaries claimed `mcp__browser__*` tools weren't exposed, conflicting with Codex/CLOUD_BROWSER_INTEGRATION evidence; Browser Use `v0.13.14` was also tested experimentally on a STOXRA page around this window.)*
    - Initial `integrations/desktop/desktop_mcp.py` work (`23:28–23:47 IST`, `logs/desktop_mcp.log`, `logs/test_desktop_mcp.py`).

---

## Phase 3 — Hermes Pivot, Blueprint v1.8 & Voice/Desktop/Memory Expansion (10–11 Nov 2026)

- **10–11 November 2026 (`AUDIT-REPORTED` / `IMPLEMENTED_NOT_LIVE_VERIFIED` — raw coding-agent transcripts absent):**
  - **Architectural Pivot — Master Blueprint v1.8 & Development Roadmap v1.2 (11 Nov 2026):**
    - Replaced DeepSeek Harness with **Hermes Agent** (`D:\Ved-AI\hermes-agent`, `main` at `865dc92021`) as primary agent/session runtime; Playwright designated primary local browser adapter; Desktop MCP/UIA primary desktop adapter; manual provider selection (`Ollama` + optional `NVIDIA NIM`) reaffirmed.
    - **Drift Introduced During Implementation:** `src/ved_ai/infrastructure/model_router.py` and `fallback_runtime.py` introduced keyword routing + automatic fallback, and `src/ved_ai/main.py` switched default UI to `HermesDesktopLauncher` unless `VED_AI_LEGACY_UI` is set.
  - **10 Nov late – 11 Nov (`docs/M1/VERIFICATION_AUDIT.md`, `docs/M1/MASTER_CHECKLIST.md`):**
    - Added Windows Credential Manager secret source (`hermes-agent/agent/secret_sources/windows_credential.py`, `tools/store_windows_nvidia_credential.py`) and verified NVIDIA NIM HTTP 200 stream/non-stream probes (`tools/verify_nvidia_nim.py`) with dead proxy `127.0.0.1:9` bypassed.
    - Fixed Qwen3 JSON schema/`response` field handling in `ollama_runtime.py`; set up dedicated Ollama server script (`tools/ved_ai_ollama_server.ps1` on `127.0.0.1:11435`); verified `qwen3:4b` CUDA inference (`READY`).
    - Built `MemoryStore` (`src/ved_ai/infrastructure/memory.py`) with plaintext SQLite CRUD + secret rejection.
    - Built `tools/hermes_local_stt.py` (`Faster-Whisper`, WAV/WebM/Opus decoding, `auto`/`en`/`hi`/`hinglish` modes, configured `ved_ai_local` in `hermes-data/config.yaml`), serialized `LocalSpeechSynthesizer` with Windows SAPI fallback (`RuntimeError: run loop already started` fix), `tools/train_hey_ved_model.py` + `models/wakeword/hey_ved.onnx` (`openWakeWord 0.6.0`), `tools/ved_ai_wake_service.py` (threshold `0.27`), and `tools/ved_ai_service.ps1` (`Ved-AI Wake Word` Scheduled Task registered for user `LOQ`, `Limited` run level).
    - Fixed `HermesRuntime` (`--toolsets desktop` removal, MCP `tool_result` enforcement) and `desktop_mcp.py` (expanded from 24 to **29 tools**, added `APP_ALIASES` for `.exe` names); live Hermes-to-Desktop actions verified Notepad open/close, Calculator open, Chrome open, and completion-to-TTS (`test count` progressed across passes: `72 → 74 → 75 → 87 → 88 → 92 → 94 → 95` + 15 subtests).
    - **Physical Acceptance Attempt (11 Nov 18:05–19:05 IST):** `logs/physical_acceptance.log` recorded two wake triggers at `0.27` with no STT transcript, Hermes execution, or TTS completion (`FAIL / NOT ACCEPTED`). Subsequent repair passes (`physical_repair.log`, `physical_audio_fix.log`) added stage logging, generation guards, bounded backoff, and multi-API device probing; speakers passed (`LIVE_VERIFIED`), but all Windows microphone backends failed (`Invalid sample rate` / `Invalid device`), leaving full physical E2E voice `PHYSICAL_VERIFICATION_PENDING`.

---

## Phase 4 — Handover Migrations & 12 November 2026 Current State

- **12 November 2026, ~04:07 IST:** ChatGPT-to-Gemini migration baseline generated at root `GEMINI.md` and `docs/gemini_migration/` (`README.md`, `GEMINI.md`, `PROJECT_HISTORY.md`, `MASTER_ARCHITECTURE.md`, `TECHNICAL_DECISIONS.md`, `IMPLEMENTATION_STATUS.md`, `DEBUGGING_HISTORY.md`, `DEVELOPMENT_ROADMAP.md`, `NEXT_TASKS.md`).
- **12 November 2026, 09:25–09:27 IST (`VERIFIED (REPO)` — undocumented in earlier ChatGPT/Gemini exports):**
  - `src/ved_ai/infrastructure/voice.py`, `tools/probe_audio_devices.py`, and `tests/test_voice.py` updated to restrict microphone capture to **MME-only at `44_100` Hz** (explicitly excluding WASAPI/WDM-KS pending independent verification).
  - `logs/ved-ai-ollama.pid` (`30272`) and `logs/ved-ai-wake.pid` (`20292`) recorded (`09:26:45`); `logs/transcription-acceptance/transcript.txt` recorded `"Hey, VED!"` (`09:27:14`, without full pipeline execution log).
- **12 November 2026, 09:31–11:04 IST (`CODEX_MIGRATION_REPORT.md`):**
  - `C:\Users\LOQ\Downloads\CODEX_HISTORY.zip` (3,234,991 bytes) created at 09:31:17 AM, then forensically extracted and summarized into `docs/gemini_migration/codex_sessions/` (`01`–`06` + 7 rollout `.jsonl` transcripts = 7.90 MB) and `CODEX_MIGRATION_REPORT.md` (`10:49–11:04`).
- **12 November 2026, ~11:05–11:15 IST (Current Antigravity Handover Session — `VERIFIED (LIVE)`):**
  - `VED_AI_Antigravity_Complete_Handover_2026-11-12.zip` (10 Markdown files + `README.md` + `EVIDENCE_MANIFEST.json`) extracted, verified, and integrated into `docs/antigravity_handover/` alongside unified context, timeline, and reconciliation records.
  - Verified live on current tree: **`95 passed, 15 subtests passed` in 3.57s** (`pytest`), in-memory **`PY_COMPILE_OK`**, Python **`3.13.17`**, `tools/ved_ai_diagnostics.py` (`ved_ai`, `hermes_storage`, `nvidia_credentials`, `wake_word_service` READY; `ollama` ERROR in sandbox on default port 11434).
