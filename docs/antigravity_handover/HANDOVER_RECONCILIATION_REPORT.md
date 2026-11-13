# VED-AI — Handover Comparison & Reconciliation Report

**Date:** 12 November 2026  
**Compared Sources:**
1. **Antigravity Handover Package** (`VED_AI_Antigravity_Complete_Handover_2026-11-12.zip`: 10 Markdown files + `README.md` + `EVIDENCE_MANIFEST.json`, now in `docs/antigravity_handover/`).
2. **Existing Gemini Migration Package** (`GEMINI.md` + `docs/gemini_migration/*`, dated 12 Nov ~04:07 IST).
3. **Codex Archive & Migration Report** (`CODEX_MIGRATION_REPORT.md`, `docs/gemini_migration/CODEX_MIGRATION_REPORT.md`, `docs/gemini_migration/codex_sessions/*`, dated 12 Nov ~10:49–11:04 IST).
4. **Current Repository & Local Workspace** (`D:\Ved-AI\Ved-AI`, `D:\Ved-AI\hermes-agent`, `D:\Ved-AI\hermes-data`, `D:\Ved-AI\harness-standalone`), verified read-only without Git commands or code changes.

---

## 1. New Information Recovered

### From Antigravity Handover Package (beyond `GEMINI.md` / `docs/gemini_migration/`)
1. **12 Nov Pasted Local Audit Details:**
   - Outer repo (`D:\Ved-AI`, `chore/m0-project-baseline`, `28f28af`, 8 behind origin) vs nested app repo (`D:\Ved-AI\Ved-AI`, `fix/repository-recovery`, base `996308e`, reported 90 staged `+8,410/-4`, 11 unstaged `+1,269/-103`, 40 untracked).
   - Hermes repo commit (`865dc92021`) and modified/untracked files (`agent/secret_sources/registry.py`, `hermes_cli/config_defaults.py`, `agent/secret_sources/windows_credential.py`), plus `hermes-data` state artifacts (`config.yaml`, `state.db` 4.6 MB, `kanban.db`, model caches).
   - Latest test milestone (**95 passed, 15 subtests passed**), PIDs (`Ollama 30272`, `Wake service 20292`), Desktop MCP **29 tools** (`shell=False` diagnostics `whoami`, `tasklist`, `where`, `ver`, `echo`), live Calculator/Chrome additions alongside Notepad, OnePlus Nord Buds 4 audio probe, Ollama models `qwen2.5:7b` and `qwen2.5:3b` alongside `qwen3:4b`, and NVIDIA NIM HTTP 200 stream/non-stream probes (bypassing dead proxy `127.0.0.1:9`).
2. **Code-Level Architectural Drift Flagged:**
   - `ModelRouter` (`model_router.py`) heuristic routing + automatic fallback violates Master Blueprint v1.8 / ADR-HIST-07.
   - `src/ved_ai/main.py` defaults to `HermesDesktopLauncher` unless `VED_AI_LEGACY_UI=1`, sidelining PySide6 `MainWindow`.
3. **Refined Sequencing:** `ANTIGRAVITY_HANDOVER.md` and `PENDING_TASKS.md` place architecture-drift repair (P1) and text-driven Hermes→Desktop MCP vertical slice (P2) ahead of voice acceptance (P6).
4. **ChatGPT Coverage Clarified:** Enumerates the 9 named workstream summaries explicitly while confirming exact total thread count is unavailable.

### From Codex Archive & Direct Repository Inspection (beyond BOTH ChatGPT packages)
1. **Complete Codex Extraction Already Present:** `CODEX_HISTORY.zip` (3,234,991 bytes) was already extracted into 7 transcripts (7.90 MB total), uncovering the unindexed March 15 precursor (`019cf295...`), the **"Stoxra"** voice bot lineage (`019d07d1...`, March 19–20, origin of `sounddevice`+`numpy`, `pyttsx3`/SAPI, and Notepad/Calculator commands), and full 9 Nov recovery/Guardian enforcement logs (`01a1c0df...`, `01a1c10c...`, `01a1c11e...`).
2. **12 Nov 09:25–09:27 IST Audio Changes on Disk:** `src/ved_ai/infrastructure/voice.py` and `tools/probe_audio_devices.py` were updated after the 11 Nov `VERIFICATION_AUDIT.md` to restrict microphone capture strictly to **MME-only at 44,100 Hz** (comment explicitly disables WASAPI/WDM-KS fallback until independently verified). `logs/transcription-acceptance/transcript.txt` (`09:27:14`) holds `"Hey, VED!"`.
3. **Resolved ACL Test Blocker:** `tests/test_wake_word_engine.py` already uses `logs/wake-word-test-fixtures` instead of system temp, and **all 95 tests + 15 subtests pass live** in this session with zero ACL-blocked or skipped tests.
4. **Undeclared Desktop MCP Dependencies:** `integrations/desktop/desktop_mcp.py` imports `pyautogui`, `pyperclip`, `win32gui` (`pywin32`), `pywinauto`, and `mcp`, none of which are declared in `pyproject.toml`.
5. **Runtime Data Absence:** `D:\Ved-AI\hermes-data\memory.db` is NOT currently present on disk in `hermes-data/`, despite being the default path in `MemoryStore` and listed in the 12 Nov pasted audit summary.

---

## 2. Conflicting Information Matrix

| Topic | Antigravity Package Claim | Gemini Migration / Earlier Docs Claim | Codex Archive / Current Repo Truth | Resolution / Treatment |
|---|---|---|---|---|
| **Codex Archive Status** | Marked `not extracted/processed` and `not_recovered` in `EVIDENCE_MANIFEST.json`. | Not yet indexed/processed in `docs/gemini_migration/README.md` (4:07 AM). | **100% extracted & summarized** (`CODEX_MIGRATION_REPORT.md`, 6 summaries + 7 transcripts = 7.90 MB, 10:49–11:04 AM). | Codex archive is recovered and available; Antigravity snapshot predates Stage 1 Codex extraction. |
| **ACL-Blocked Tests** | `PENDING_TASKS.md` (P6) & `IMPLEMENTATION_STATUS.md` still list 2 detector tests ACL-blocked (though audit table shows 95 passed). | `GEMINI.md` & `NEXT_TASKS.md` report 11 passed, 2 ACL-blocked. | `test_wake_word_engine.py` already fixed to use `logs/wake-word-test-fixtures`. **Live run today: 95 passed, 15 subtests passed, 0 blocked.** | Resolved in `test_wake_word_engine.py` (though `test_memory.py` / `test_health.py` still use pytest `tmp_path` and need a writable basetemp). |
| **Python Version** | 12 Nov audit states `CPython 3.13.2 x64`. | `Python 3.13 x64`. | `.\.venv\Scripts\python.exe --version` is **`Python 3.13.17`** (matches `RECOVERY_AUDIT.md`). | Treat `3.13.17` as verified runtime version in `D:\Ved-AI\Ved-AI\.venv`. |
| **Audio Backend Strategy** | `MASTER_ARCHITECTURE.md` specifies WASAPI/MME; mentions Realtek + Nord Buds probes. | `VERIFICATION_AUDIT.md` (11 Nov) specifies WASAPI shared-mode → DirectSound/MME → WDM-KS with native-rate negotiation. | `src/ved_ai/infrastructure/voice.py` (12 Nov 09:25) restricts capture to **MME-only at 44.1 kHz**, intentionally excluding WASAPI/WDM-KS. | Live physical microphone acceptance remains `NOT VERIFIED`; verify MME-only capture on actual host hardware before changing again. |
| **Wake Threshold** | `0.27` noted as temporary. | `hey_ved.json` & `VERIFICATION_AUDIT.md` state `0.8`; `MASTER_CHECKLIST.md` notes `0.27` used in physical attempt. | `hey_ved.json` & `OfflineWakeWordDetector` default `0.8`; `tools/ved_ai_wake_service.py` passes `0.27`. | Calibrate threshold on real positive/negative speaker corpus (P6). |
| **Browserbase / Playwright MCP** | Claims `mcp__browser__*` tools were not exposed to the app despite auth working. | `CLOUD_BROWSER_INTEGRATION.md` documents working `mcp__browser__*` smoke flow (`Example Domain`). | Codex Sessions 04 & 06 (`04-recover-ved-ai-repository.md`, `06-guardian-review-part2.md`) confirm live Instagram cloud navigation succeeded via `@playwright/mcp@0.0.84` + Browserbase CDP. | Keep Harness/Browserbase strictly as `EXPERIMENT`; Blueprint v1.8 mandates Hermes + local Playwright. |
| **Model Routing & Fallback** | Prohibited by v1.8 / ADR-HIST-07; flags `ModelRouter` drift. | Prohibited by v1.8 / `GEMINI.md`; `MASTER_CHECKLIST.md` (11 Nov) ironically marked routing/fallback `VERIFIED`. | `model_router.py` & `fallback_runtime.py` perform heuristic routing and automatic fallback; `main.py` & `ved_ai_wake_service.py` both inject `ModelRouter`. | **Active architectural drift (`CONFLICT`)**: must refactor to explicit manual provider selection. |
| **Primary UI Surface** | PySide6 preferred; flags `main.py` drift as open. | PySide6 desktop workspace normative in `MASTER_ARCHITECTURE.md`. | `src/ved_ai/main.py` launches `HermesDesktopLauncher` unless `VED_AI_LEGACY_UI` is `1`/`true`/`yes`. | **Active architectural conflict**: owner decision / P1 fix required. |
| **Priority Order (P1)** | P0 Git → P1 Drift fix → P2 Text vertical slice → P6 Voice. | `DEVELOPMENT_ROADMAP.md` puts Voice 10-cycle vertical slice at P1; `NEXT_TASKS.md` puts Text vertical slice at P1 before voice. | Text vertical slice + drift fix before voice is safer and aligns with `ANTIGRAVITY_HANDOVER.md` & `NEXT_TASKS.md`. | Follow P0 (Git reconcile) → P1 (Drift fix) → P2 (Text slice) → Voice acceptance. |
| **Normative Authority Ref** | Blueprint v1.8 + Roadmap v1.2. | Blueprint v1.8 + Roadmap v1.2. | Root `CONTRIBUTING.md` still references **Master Blueprint v1.7** and **Roadmap v1.1**. | Preserve `CONTRIBUTING.md` until owner authorizes docs update PR. |

---

## 3. Duplicated Information Summary

- **Exact / Near-Exact Root vs Migration Copies:**
  - `GEMINI.md` (root) and `docs/gemini_migration/GEMINI.md` are byte-for-byte identical.
  - `CODEX_MIGRATION_REPORT.md` (root) and `docs/gemini_migration/CODEX_MIGRATION_REPORT.md` differ only by two Markdown hyperlinks and one header word (`This report` vs `Detailed report`).
- **Overlap Between `docs/gemini_migration/` and `docs/antigravity_handover/`:**
  - Both packages reconstruct Blueprint v1.8, Roadmap v1.2, ADR decisions, historical failures (`openrouter_provider.py`, SQLCipher `0.6.5` NO-GO, `pyttsx3` `RuntimeError: run loop already started`, `cublas64_12.dll`, Continue/PowerShell errors), and engineering guardrails. `docs/gemini_migration/` preserves deeper prose/schema details (e.g., open reference URLs, planning estimates, risk register, early `infrastructure/ai/` layout), whereas `docs/antigravity_handover/` adds the 12 Nov audit telemetry and drift analysis.
- **Internal Repetition in Antigravity Package:** Git counts (`90 staged / 11 unstaged / 40 untracked`), `ModelRouter` / `main.py` drift, `95 passed + 15 subtests`, PIDs `30272`/`20292`, Desktop MCP `29 tools`, and `CODEX_HISTORY.zip` metadata appear repeatedly across 6 of the 10 handover documents.

---

## 4. Missing Historical Information (Unrecovered; Not Invented)

1. **Raw ChatGPT Export:** Full `conversations.json` and turn-by-turn message history across all project threads (exact total thread count unknown; 9 workstreams exist only as summaries).
2. **Original Master Blueprint & Progress Files:** Standalone raw files for Master Blueprint `v1.0`/`v1.7`/`v1.8`, Roadmaps `v1.0`/`v1.1`/`v1.2`, Word reports (`VED_AI_Technical_Stack_Git_and_Execution_Report.docx`, `VED_AI_Short_Development_Progress_Report.docx`, `Ved_AI_Project_Progress_Report.docx`), and pasted 9 Nov / 11 Nov master prompts are not in the workspace.
3. **10–11 Nov & 12 Nov Morning Agent Transcripts:** `CODEX_HISTORY.zip` ends on 9 Nov 2026 (`17:04 UTC`). Raw Codex/Continue/VS Code conversation transcripts for the Hermes pivot, NVIDIA NIM, MemoryStore, Desktop MCP expansion, wake-model training, and the 12 Nov `09:25` MME-only `voice.py` update were not archived.
4. **Cloud Browser / STOXRA Raw Traces:** Full Cloud Browser ChatGPT chat, screenshots (beyond `.playwright-mcp/page-*.yml`), exact Browser Use `v0.13.14` STOXRA retrieval commands, and `harness-standalone` creation conversation before Session 04.
5. **Early Failure Traces & Stashed Probes:** Raw stack traces from the corrupted `openrouter_provider.py` / Continue repair loops, and uninspected `stash@{1}` (`tools/test_browser_agent.py`, `tools/test_playwright.py`) + live Git diffs/branches (uninspected here due to the `Do not perform Git operations` rule).
6. **Commercial Validation:** Pricing, TAM/SAM/SOM, customer interviews, and investor business case were absent in accessible records.
