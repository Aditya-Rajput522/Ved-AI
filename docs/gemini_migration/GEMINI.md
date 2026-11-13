# VED-AI — Gemini Project Handover

**Snapshot date:** 12 November 2026  
**Purpose:** Entry point and operating instructions for a new AI assistant continuing this project.  
**Current architecture authority:** `MASTER_ARCHITECTURE.md` (derived from VED-AI Master Blueprint v1.8, 11 Nov 2026).  
**Current roadmap authority:** `DEVELOPMENT_ROADMAP.md` (derived from Development Roadmap v1.2, 11 Nov 2026).

## 1. Mission

VED-AI is a Windows-first, local-first personal AI Computer Operator. Its product promise is:

> Your personal AI that can think, communicate and operate your computer.

It accepts natural-language text or voice instructions, plans bounded work, invokes approved computer capabilities, verifies meaningful side effects, and reports completion, failure or uncertainty accurately.

Initial users: individuals and students. Adjacent early users: productivity-focused Windows users and developers.

## 2. Source-of-truth hierarchy

Use this precedence order:

1. **Master Blueprint v1.8 (11 Nov 2026):** current architecture/integration baseline; supersedes v1.7 for current status and integration guidance while carrying forward its normative security, privacy, retention, encryption, approval, recovery, licensing and deployment rules.
2. **Development Roadmap v1.2 (11 Nov 2026):** current implementation-aware execution plan; supersedes v1.1 for current execution status and remaining work. Preserve the M0–M10 sequence.
3. **Master Blueprint v1.7 and Roadmap v1.1:** historical approved baseline; retain for decision chronology and original rationale.
4. **Implementation reports, local diagnostic transcripts, test reports and project conversations:** evidence of what was attempted or reported. They do not override the current architecture unless a formally approved change is recorded.
5. **Cloud Browser Agent / DeepSeek Harness experiment (9–11 Nov):** a separate experimental acceleration direction. Do not silently treat it as the current approved runtime. See `TECHNICAL_DECISIONS.md`.

If evidence conflicts, record the conflict and ask for repository/runtime evidence. Do not quietly reconcile contradictions.

## 3. Project identity and environments

- Private repository: `Aditya-Rajput522/Ved-AI`
- Main workspace reported: `D:\Ved-AI\Ved-AI`
- Hermes checkout reported: `D:\Ved-AI\hermes-agent`
- Hermes data reported: `D:\Ved-AI\hermes-data`
- Python environment reported: `D:\Ved-AI\Ved-AI\.venv`
- Python executable: `D:\Ved-AI\Ved-AI\.venv\Scripts\python.exe`
- Target: Windows 11 primary; Windows 10 best-effort.
- IDE/workflow: VS Code, Git/GitHub, Python 3.13 x64, `uv`, AI-assisted coding.
- Current repository state is not the same as local development state. The inspected remote `main` contained M0 only; local changes were reported but not reconciled into GitHub.

These paths are historical reported paths, not proof that the same machine/session is currently available.

## 4. Current architecture in one page

- VED-AI owns product identity, UI, durable task lifecycle, policy, approvals, permissions, persistence, cancellation, recovery, verification and user-visible reporting.
- Hermes Agent is the primary agent/session runtime, integrated through a VED-AI adapter. Reuse its session, tool and conversation machinery; do not build a duplicate agent loop.
- Ollama is the local inference runtime. Qwen3 4B is a benchmark candidate, not a permanently mandated model.
- NVIDIA NIM is an optional cloud inference adapter, only when explicitly selected.
- Provider selection is manual. No automatic fallback, task-based switching or silent cloud use.
- PySide6 is the preferred desktop workspace, subject to LGPL compliance.
- Playwright is the primary browser automation adapter; each task receives an isolated BrowserContext.
- Desktop MCP is the reported existing Windows action adapter; UI Automation/pywinauto is for demonstrated gaps, not a duplicate.
- Faster-Whisper is the STT adapter; openWakeWord with a custom ONNX model is the reported wake-word approach for “Hey Ved”; pyttsx3/Windows SAPI is the TTS path.
- Separate `operator.db` and `memory.db`; SQLite FTS5 is the initial retrieval strategy. SQLCipher is preferred only after provenance/license/build gates pass. No plaintext fallback.
- The application—not the LLM or Hermes—must remain the authority for task state, policy, approvals and verification.

## 5. Non-negotiable engineering rules

1. **Do not reset, clean, overwrite or discard local work.** First capture `git status`, branches, commits, tracked/untracked/modified files and diffs.
2. Do not claim a feature is complete based on generated code, narration, unit tests alone or an API connection test.
3. Distinguish: `VERIFIED`, `REPORTED`, `IMPLEMENTED_NOT_LIVE_VERIFIED`, `PROPOSED`, `BLOCKED`, `UNKNOWN`.
4. Do not expose credentials, tokens, raw audio or browser authentication state in prompts, logs, memory or source control.
5. No arbitrary model-generated Python/shell execution.
6. All tool calls and side effects pass through the VED-AI capability registry and policy gateway.
7. Require explicit, persistent, expiring, single-use approval bound to the exact action for sensitive/high-impact operations.
8. Independent verification is required for meaningful side effects. A tool success response is not sufficient evidence.
9. Do not retry uncertain non-idempotent operations blindly. Reconcile `UnknownOutcome`.
10. Manual provider selection only. No automatic provider fallback or silent provider switching.
11. Preserve Qt signals/threading contracts and keep long operations off the Qt event loop.
12. Do not invent Hermes endpoints, provider contracts, repository paths or CLI commands. Inspect the installed version.
13. Do not add a second orchestrator, browser engine, model router or audio service without demonstrating a gap.
14. No commits or pushes without explicit authorization.
15. Preserve approved architecture and roadmap; normative changes require an ADR and owner review.

## 6. Status snapshot (11 Nov 2026 evidence)

### Remote repository
- M0 — Project and Dependency Baseline: complete; PR #1 merged at `996308e39063a1b6cee8afdb2d49a4cbbe70575d`; Windows CI evidence present.
- Remote `main` reportedly had `pyproject.toml` with `dependencies = []`.
- Remote `src/ved_ai` reportedly contained only `__init__.py`.
- Remote `tests` reportedly contained only `test_project_baseline.py`.
- Inspected remote branches reportedly included `main`, `chore/m0-project-baseline` and Dependabot; `feat/m1-desktop-shell` was absent.

### Local implementation reports (not equivalent to remote/CI verification)
- Hermes Agent/Desktop MCP integration.
- One real Notepad open/type workflow; text `ADITYA` was typed.
- Faster-Whisper 1.2.1 bridge/language groundwork.
- openWakeWord 0.6.0 custom “Hey Ved” ONNX model initialized; standalone physical wake detection reported.
- Realtek WASAPI device index 15 used in a test; index is not stable.
- Background wake service and detection/submission logs.
- Serialized pyttsx3 worker and wake lifecycle/cooldown/re-arm fixes.
- Persistent local memory reportedly passed restart/search/update/delete and secret-rejection tests.
- ModelRouter and Ollama Qwen3 4B inference/GPU detection reported verified.
- Full live “Hey Ved → STT → Hermes → approved desktop action → independent verification → TTS → wake re-arm” remains **NOT VERIFIED**.

### Test evidence (separate runs; do not add together)
- Focused voice/wake: 11 passed; 2 detector tests blocked by Windows temporary-directory ACL errors.
- Earlier regression: 77 passed, 15 skipped.
- Earlier baseline: 70 passed and 15 subtests passed.
- Earlier `compileall` and `git diff --check` reported successful.
- Physical audio component evidence and one Desktop MCP workflow do not establish complete end-to-end operation.

## 7. Immediate continuation instructions

Start with the P0 inventory in `NEXT_TASKS.md`. Do not start by writing more architecture or rebuilding working components.

Minimum commands to run from the main repo, after confirming the path and shell:

```powershell
Set-Location D:\Ved-AI\Ved-AI
git status --short --branch
git branch -avv
git log --oneline --decorate -20
git diff --stat
git diff --check
git ls-files
```

Then inspect untracked files separately (for example `git status --short` and a recursive file listing excluding `.venv`, caches, model weights and runtime data). Repeat the inventory for `D:\Ved-AI\hermes-agent` without modifying it.

Regression commands recorded by the project:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\python.exe -m compileall -q src tools
git diff --check
```

Run only after checking actual paths and preserving the working tree. The test count above is historical evidence, not an expected result.

## 8. Product scope

### MVP includes
- PySide6 desktop workspace and text interaction.
- Controlled “Hey Ved” / push-to-talk voice and local STT/TTS.
- Ollama local inference; explicitly selected optional cloud provider.
- Hermes integration behind a VED-AI adapter.
- Controlled Windows automation and Playwright browser workflows.
- Scoped file/document operations.
- Operational and personal memory.
- Policy, approvals, task history, verification, logging, recovery and local-first deployment.

### Deferred / excluded from MVP
- Multi-agent orchestration.
- Unattended high-impact autonomy.
- Arbitrary shell.
- Automatic cloud fallback.
- Autonomous purchases/payments/publishing.
- Unrestricted plugin/MCP marketplace.
- Mobile/multi-device control plane.
- Always-listening ambient conversation.
- Vector DB/knowledge graph before FTS5 is shown insufficient.
- Vision-driven desktop control as the default.

## 9. Gemini handover protocol

When continuing:
1. Read this file, then `MASTER_ARCHITECTURE.md`, `TECHNICAL_DECISIONS.md`, `IMPLEMENTATION_STATUS.md`, `DEBUGGING_HISTORY.md`, `DEVELOPMENT_ROADMAP.md` and `NEXT_TASKS.md`.
2. Treat all implementation claims as dated evidence, not live repository truth.
3. Ask for or inspect the actual repository before changing code.
4. Keep the architecture decision register current.
5. Add dated entries to debugging history for each new error and verified fix.
6. Update status only with reproducible evidence.
7. Keep browser cloud-agent experiments separate from the approved VED-AI architecture until an ADR approves integration.

## 10. Known access limitations

This handover was assembled from accessible ChatGPT project context, saved project files and retrieved conversation summaries. It is not a complete export of every message in every ChatGPT thread. The actual private GitHub repository and the Windows local workspace were not directly inspected during this documentation task. Some project conversations and screenshots were unavailable or only represented by summaries. Detailed cloud-browser agent command-by-command execution history was not fully retrievable. See `PROJECT_HISTORY.md` for the evidence boundary.
