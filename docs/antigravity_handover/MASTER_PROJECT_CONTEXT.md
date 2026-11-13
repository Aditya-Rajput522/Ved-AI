# VED-AI — Master Project Context
**Snapshot:** 12 November 2026

## Mission
Windows-first, local-first personal AI Computer Operator: understand text/voice instructions, plan bounded tasks, use approved browser/file/Windows capabilities, verify side effects and report accurately. Initial users: individuals and students.

## Constraints and working preferences
- Near-zero initial budget; reuse mature open-source components.
- Local-first by default; cloud only by explicit selection.
- Modular monolith; replaceable adapters; no premature microservices.
- Prefer concise, actionable, step-by-step development.
- Reuse existing repositories; avoid rebuilding commodity components.
- Preserve uncommitted work. Never reset/clean/overwrite.
- No commit/push without explicit authorization.
- Distinguish local-only, committed, CI-verified and live hardware-verified.
- Do not claim tests pass without actual output.

## Environment
Reported Windows 11; Intel i5-13450HX; RTX 4050 Laptop GPU 6GB; 16GB RAM; Python 3.13 x64 (12 Nov audit: 3.13.2); `uv`; VS Code.
Paths: `D:\Ved-AI` outer repo; `D:\Ved-AI\Ved-AI` app repo; `D:\Ved-AI\hermes-agent`; `D:\Ved-AI\hermes-data`; `D:\Ved-AI\harness-standalone` (Harness upstream unknown). These are audit-reported paths, not live access guarantees.

## Source-of-truth hierarchy
1. Master Blueprint v1.8 (11 Nov).
2. Development Roadmap v1.2 (11 Nov).
3. Blueprint v1.7 / Roadmap v1.1 historical approvals.
4. 12 Nov pasted read-only audit (latest local evidence; not independently rerun here).
5. Actual current Git tree and reproducible tests.
6. Chat summaries and experiments.

## Stack
- UI: PySide6 preferred; primary entry-point authority unresolved.
- Agent runtime: Hermes Agent via adapter; no duplicate agent loop.
- Local inference: Ollama; qwen3:4b benchmark candidate; qwen2.5:7b and qwen2.5:3b also reported installed.
- Optional cloud inference: NVIDIA NIM, explicit choice only.
- Continue + OpenRouter + Cohere North Mini Code for coding; `VEDAI_CONNECTION_OK` verified connection only.
- Browser: Playwright primary, isolated BrowserContext per task; Browserbase/Harness experiment only.
- Desktop: Desktop MCP (29 tools reported), UIA/pywinauto only for proven gaps.
- Voice: openWakeWord 0.6.0 custom ONNX; Faster-Whisper 1.2.1; pyttsx3/Windows SAPI serialized worker.
- Memory: `memory.db`, SQLite/FTS5; task journal `operator.db`.
- Encryption: SQLCipher only after provenance/license/reproducible-build gate; no plaintext fallback.
- Quality: pytest, compileall, git diff --check; Ruff/Hypothesis in baseline tooling.

## Git
Private repo `Aditya-Rajput522/Ved-AI`; PR #1 merge `996308e39063a1b6cee8afdb2d49a4cbbe70575d`. 12 Nov audit reports nested `fix/repository-recovery` with 90 staged, 11 unstaged, 40 untracked; outer repo 8 behind origin. Do not treat these as remote commits.

## Scope
Internal alpha: text, local AI, bounded browser research, scoped files, durable journal, policy/approval/verification.
Feature-complete MVP: controlled voice, independent memory, bounded Windows automation.
Deferred: unattended high-impact autonomy, arbitrary shell, automatic cloud fallback, purchases/payments/publishing, arbitrary MCP marketplace, multi-agent/microservices, mobile sync, always-listening ambient mode, vector DB before FTS5 is insufficient, vision-driven desktop control as default.
