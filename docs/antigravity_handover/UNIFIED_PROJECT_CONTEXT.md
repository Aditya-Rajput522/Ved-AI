# VED-AI — Unified Project Context

**Snapshot Date:** 12 November 2026  
**Scope:** Reconciled context integrating Master Blueprint v1.8 / Roadmap v1.2, `GEMINI.md` and `docs/gemini_migration/`, the 12 November 2026 Antigravity ChatGPT Handover Package (`docs/antigravity_handover/`), Codex Archive Migration (`CODEX_MIGRATION_REPORT.md` & `docs/gemini_migration/codex_sessions/`), and direct read-only inspection of the local workspace (without modifying code or executing Git commands).

---

## 1. Evidence Classification Legend

Every claim in this document uses one of these strict evidence labels:

- **`VERIFIED (REPO / LIVE)`**: Directly observed in current workspace files or executed live in this 12 Nov 2026 session (`pytest`, in-memory `py_compile`, diagnostics, file inspection).
- **`VERIFIED-REMOTE (HISTORICAL)`**: Reported as verified on GitHub `Aditya-Rajput522/Ved-AI` `main` / CI (M0 baseline `996308e`).
- **`AUDIT-REPORTED`**: Reported in the 12 Nov pasted local audit or `docs/M1/VERIFICATION_AUDIT.md` / `MASTER_CHECKLIST.md`, not re-executed live in this session (including Git counts and external network/GPU/desktop/audio runs).
- **`REPORTED`**: Documented in prior ChatGPT summaries or historical progress reports without full raw transcript/command logs.
- **`IMPLEMENTED_NOT_LIVE_VERIFIED`**: Code and unit/contract tests exist in the repository, but live hardware/E2E acceptance or architectural compliance is incomplete.
- **`EXPERIMENT`**: Exploratory spike or prototype (`DeepSeek Harness`, `Browserbase`, `Browser Use`, `Stoxra` predecessor) isolated from the normative runtime.
- **`CONFLICT / DRIFT`**: Current implementation or documentation directly diverges from Master Blueprint v1.8 / Development Roadmap v1.2.
- **`PLANNED / OPEN`**: Approved design requirement in Blueprint v1.8 / Roadmap v1.2 not yet implemented or blocked on an unresolved gate.

---

## 2. Mission & Product Scope

**Mission:** VED-AI is a Windows-first, local-first personal AI Computer Operator:
> *"Your personal AI that can think, communicate and operate your computer."*

**Target Users:** Individuals and students initially; productivity-focused Windows users and developers as adjacent early adopters.

**Delivery Strategy (Roadmap v1.2 — `APPROVED`):**
1. **Internal Alpha (Vertical Slice First):** Text interaction, local AI, controlled browser research, scoped file/document output, durable task journal, policy checks/approvals, and independent verification.
2. **Feature-Complete MVP:** Adds independent personal memory, bounded Windows desktop automation for a frozen supported-app set, and controlled "Hey Ved" / push-to-talk local voice.
3. **Explicitly Deferred Beyond MVP:** Always-listening ambient microphone, unattended background autonomy, unrestricted PowerShell/shell, autonomous purchases/payments/publishing, unrestricted MCP/plugin marketplace, multi-agent/microservices, mobile/cloud control plane, vector DB/knowledge graph before FTS5 is proven insufficient, and general vision-driven desktop control as default.

---

## 3. Source-of-Truth Precedence

1. **Master Blueprint v1.8 (11 Nov 2026)** (`docs/gemini_migration/MASTER_ARCHITECTURE.md`, `docs/antigravity_handover/MASTER_ARCHITECTURE.md`): Normative architecture and integration baseline; carries forward v1.7 security, privacy, retention, encryption, approval, recovery, licensing, and deployment rules.
2. **Development Roadmap v1.2 (11 Nov 2026)** (`docs/gemini_migration/DEVELOPMENT_ROADMAP.md`): Normative M0–M10 sequence and release gates G0–G6.
3. **Master Blueprint v1.7 & Roadmap v1.1 (7 Nov 2026)**: Historical approved baselines retained for decision chronology (`CONTRIBUTING.md` still cites these).
4. **Live Workspace State & Reproducible Tests (12 Nov 2026)**: Authoritative evidence of what actually exists and executes (`src/`, `tests/`, `tools/`, `integrations/`, `logs/`, `models/`).
5. **11–12 Nov Verification Audits & Codex Archive (`docs/M1/VERIFICATION_AUDIT.md`, `CODEX_MIGRATION_REPORT.md`)**: Historical execution and recovery evidence.
6. **Experimental Prototypes (`DeepSeek Harness`, `Browserbase`, `Browser Use`)**: Non-normative experiments; must never silently replace Hermes/Playwright without a formal ADR.

---

## 4. Workspace & Repository Topology

| Path | Role | Observed State (12 Nov 2026) | Evidence Tier |
|---|---|---|---|
| `D:\Ved-AI\` | Outer M0 repo & workspace parent | Contains `.git`, M0 skeleton, `ved_ai_m1_batch/`, `harness-standalone/`, `hermes-agent/`, `hermes-data/`, `Ved-AI/`. Audit reported `chore/m0-project-baseline` (`28f28af`, 8 behind origin). | `VERIFIED (REPO)` / `AUDIT-REPORTED` (Git) |
| `D:\Ved-AI\Ved-AI\` | Nested primary app repo | Active source tree (`src/`, `tests/`, `tools/`, `integrations/`, `docs/`, `models/`, `logs/`, `_research/voice/`). Audit reported branch `fix/repository-recovery` (base `996308e`), 90 staged, 11 unstaged, 40 untracked. | `VERIFIED (REPO)` / `AUDIT-REPORTED` (Git) |
| `D:\Ved-AI\Ved-AI\.venv\` | Active Python environment | Verified `Python 3.13.17` (64-bit, MSC v1944). Audit doc had misreported `3.13.2`. | `VERIFIED (LIVE)` |
| `D:\Ved-AI\hermes-agent\` | Local Hermes Agent checkout | Checked out locally (`main` at `865dc92021` per audit); `agent/secret_sources/windows_credential.py` present on disk alongside `registry.py`. | `VERIFIED (REPO)` / `AUDIT-REPORTED` (Git) |
| `D:\Ved-AI\hermes-data\` | Hermes runtime home | Contains `config.yaml`, `state.db` (4.60 MB), `kanban.db` (118.8 KB), `shared-state.db` (184.3 KB), `projects.db` (45.1 KB), `cache/`, `.env` (uninspected). Note: `memory.db` is NOT currently present on disk in `hermes-data/`, despite being the default path in `MemoryStore`. | `VERIFIED (REPO)` |
| `D:\Ved-AI\harness-standalone\` | Experimental Harness sandbox | Isolated Node `v24.22.2` + `@deepseek-ai/dsh@0.2.2-rc.1` + `@playwright/mcp@0.0.84` + `@browserbasehq/sdk@2.25.0`. | `VERIFIED (REPO)` (`EXPERIMENT`) |
| `D:\Ved-AI\ved_ai_m1_batch\` | Original M1 pre-recovery snapshot | Preserved 13-file snapshot referenced in `docs/RECOVERY_AUDIT.md`. | `VERIFIED (REPO)` |

---

## 5. Architecture & Current Implementation Reality

| Subsystem | Normative Blueprint v1.8 Design | Current Observed Implementation & Status | Evidence Tier |
|---|---|---|---|
| **Desktop UI & Entry Point** | PySide6 desktop workspace owns UI, chat, listening indicator, approvals, stop/cancel, diagnostics (`ADR-HIST-04`). | `src/ved_ai/ui/main_window.py` (`MainWindow`) and `SessionManager` exist and pass offscreen Qt tests. However, `src/ved_ai/main.py` defaults to `HermesDesktopLauncher().launch()` unless `VED_AI_LEGACY_UI` is `1`/`true`/`yes`. | `CONFLICT / DRIFT` (`PARTIAL`) |
| **Agent Runtime** | Hermes Agent via adapter owns reasoning/session/tool-calling loop (`ADR-HIST-08`). Do not duplicate agent loop. | `src/ved_ai/infrastructure/hermes_runtime.py` invokes `D:\Ved-AI\hermes-agent\cli.py --query ... --output_format stream-json` without overriding `--toolsets`, enforces `tool_result` checks for desktop prompts, and handles cancellation/timeouts. Unit-tested with mocks; live Notepad/Calculator/Chrome actions `AUDIT-REPORTED` on 11 Nov. | `IMPLEMENTED_NOT_LIVE_VERIFIED` / `AUDIT-REPORTED` |
| **Model Selection & Routing** | Manual provider selection only; no task-based heuristic routing, no auto-fallback, no silent cloud transfer (`ADR-HIST-07`). | `src/ved_ai/infrastructure/model_router.py` routes heuristically via `_desktop_markers`, `_complex_markers`, `_local_markers`, and word count `> 24`, with automatic fallback between Hermes and Ollama. `fallback_runtime.py` also auto-falls back. `main.py` and `ved_ai_wake_service.py` both inject `ModelRouter`. | `CONFLICT / DRIFT` |
| **Local Inference (Ollama)** | Ollama local runtime; `qwen3:4b` benchmark candidate (`ADR-HIST-05`). | `src/ved_ai/infrastructure/ollama_runtime.py` enforces strict JSON schema `{"answer": ...}` (and `response` fallback) with 30s timeout and cancellation check. `tools/ved_ai_ollama_server.ps1` manages `127.0.0.1:11435` (`D:\Ved-AI\storage\ollama\models`). `logs/ved-ai-ollama.pid` records PID `30272`. Sandbox diagnostics failed loopback `127.0.0.1:11434` (sandbox + port mismatch). | `IMPLEMENTED_NOT_LIVE_VERIFIED` / `AUDIT-REPORTED` |
| **Cloud Inference (NVIDIA NIM / OpenRouter)** | Optional NVIDIA NIM via explicit user selection only; credentials in Windows Credential Manager (`ADR-HIST-06`, `ADR-HIST-17`). | `agent/secret_sources/windows_credential.py` + `tools/store_windows_nvidia_credential.py` + `tools/verify_nvidia_nim.py` exist; `tools/ved_ai_diagnostics.py` reported `nvidia_credentials: READY`. HTTP 200 stream/non-stream probes `AUDIT-REPORTED` (bypassing dead proxy `127.0.0.1:9`). OpenRouter app adapter remains absent/unverified (only used in Continue & Harness experiment). | `AUDIT-REPORTED` (NIM) / `PLANNED / OPEN` (Hermes tool-use revalidation) |
| **Task Lifecycle, Policy & Verifier** | VED-AI-owned `TaskPlanner`, `TaskManager`, `ToolRegistry`, `ExecutionEngine`, `PermissionGateway` (persistent/expiring/single-use R0–R3 exact-action approvals), `ResultVerifier`, `ExecutionHistory`, `UnknownOutcome` reconciliation (`ADR-HIST-18..20`). | Only `SessionManager` + `TaskRunner` (`Idle`/`Running`/`Paused`/`Waiting for approval`/`Completed`/`Stopped`/`Failed`) and Harness `BrowserPermissionGate` exist in `src/ved_ai/`. Desktop approvals currently use `tkinter.messagebox` inside `integrations/desktop/desktop_mcp.py`. Full durable journal & central PEP/verifier are absent. | `PLANNED / OPEN` |
| **Desktop Automation** | Desktop MCP behind VED-AI capability gateway; UIA/pywinauto only for gaps (`ADR-HIST-10`). | `integrations/desktop/desktop_mcp.py` implements **29 `@mcp.tool()` tools** (allowlist: `notepad`, `calculator`, `chrome`, `explorer`, `paint`, `settings`; executable alias map; emergency stop `logs/VED_AI_EMERGENCY_STOP`; `shell=False` diagnostic allowlist `whoami`/`tasklist`/`where`/`ver`/`echo`; OCR `verify_screen`). Note: `pywinauto`, `pyautogui`, `pyperclip`, `pywin32`, `mcp` are not declared in `pyproject.toml`. | `IMPLEMENTED_NOT_LIVE_VERIFIED` / `AUDIT-REPORTED` |
| **Browser Automation** | Playwright primary adapter with isolated `BrowserContext` per task, SSRF blocking, download quarantine, untrusted content handling (`ADR-HIST-09`). | Local Playwright adapter not yet built in `src/ved_ai/`. Cloud browser (`HarnessRuntime` + `integrations/browser/browserbase_playwright_mcp.mjs` + `browser.patch.yml` + `BrowserPermissionGate`) succeeded in 9 Nov Codex smoke tests (Instagram / Example Domain) despite later ChatGPT summary confusion, and remains an isolated **EXPERIMENT**. | `PLANNED / OPEN` (Primary) / `EXPERIMENT` (Cloud Harness) |
| **Personal Memory & Persistence** | Separate `operator.db` + `memory.db`; SQLCipher reproducible source build + DPAPI keys + FTS5 + tombstones + JSONL portability; **no plaintext fallback** (`ADR-HIST-14..16`). | `src/ved_ai/infrastructure/memory.py` implements plaintext SQLite (`sqlite3`) CRUD, `LIKE` search, upsert, and regex secret rejection. No `operator.db`, no FTS5, no encryption, no tombstones, no JSONL export/import. `sqlcipher3==0.6.5` remains **NO-GO**. | `CONFLICT / DRIFT` (`PARTIAL` / `OPEN`) |
| **Voice Pipeline** | Single capture owner → `openWakeWord` ONNX ("Hey Ved") → bounded recording/VAD → `Faster-Whisper` → single Hermes call → policy/action/verify → serialized `pyttsx3`/SAPI → flush/cooldown/re-arm (`ADR-HIST-11..13`). | `models/wakeword/hey_ved.onnx` + `hey_ved.json` (`threshold: 0.8`), `tools/ved_ai_wake_service.py` (sets `threshold=0.27`), `wake_word.py` (generation/state guards, exponential backoff), `voice.py` (`LocalSpeechRecognizer` + serialized `LocalSpeechSynthesizer` with SAPI fallback), `tools/hermes_local_stt.py` (`ved_ai_local` in `hermes-data/config.yaml`), `tools/ved_ai_service.ps1` (PID `20292` in logs). **12 Nov 09:25 AM edits** restricted `voice.py` and `probe_audio_devices.py` to **MME-only at 44.1 kHz** (excluding WASAPI/WDM-KS). Full E2E physical cycle remains **NOT VERIFIED**. | `IMPLEMENTED_NOT_LIVE_VERIFIED` (Code) / `NOT VERIFIED` (Physical E2E) |

---

## 6. Verified Test & Runtime Baseline (12 Nov 2026)

- **Live Automated Suite (this session):** `.\.venv\Scripts\python.exe -B -m pytest tests -q` → **95 passed, 15 subtests passed in 3.57s** (0 skipped, 0 blocked; note `test_wake_word_engine.py` now uses workspace-local `logs/wake-word-test-fixtures` rather than system temp, resolving the historical ACL block).
- **Live Compilation Check (this session):** In-memory `py_compile` across `src/` and `tools/` → **`PY_COMPILE_OK`**.
- **Live Diagnostics (sandboxed, this session):** `tools/ved_ai_diagnostics.py` → `ved_ai: READY`, `hermes_storage: READY`, `nvidia_credentials: READY`, `wake_word_service: READY` (PID file `20292` present), `ollama: ERROR` (sandbox + default port `11434` vs `11435`), `model_router: NOT_TESTED`, `startup: NOT_TESTED`.
- **Non-Negotiable Engineering Rules:** Preserve all local changes (never reset/clean/overwrite); manual provider selection only; VED-AI owns task/policy/approval/verification; no arbitrary shell/Python; no plaintext DB fallback; no secrets in logs/prompts/memory/Git; no commits or pushes without explicit authorization.
