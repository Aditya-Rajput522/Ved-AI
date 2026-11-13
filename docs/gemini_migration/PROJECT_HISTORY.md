# VED-AI — Chronological Project History

**Snapshot:** 12 November 2026  
**Scope:** Product and architecture history, implementation chronology, experiments, and evidence provenance.

## 1. Project origin and product strategy

VED-AI evolved from the user's broader idea of a practical AI Computer Operator: a personal AI workspace that can understand instructions, interact with a computer, use a browser, maintain useful memory and communicate through voice.

The target is not merely a chatbot or a browser macro. The product is intended to accept an outcome-level request, construct a bounded plan, use registered capabilities, respect user permissions, verify side effects and explain the result.

**Product promise (Master Blueprint v1.8):** “Your personal AI that can think, communicate and operate your computer.”

**Initial target audience:** individuals and students first; productivity-focused Windows users and developers are adjacent early users. The strategy is to deliver a dependable narrow workflow before attempting a broad autonomous agent.

**Commercial/operating assumptions preserved in planning:**
- Near-zero initial budget; no mandatory paid inference or hosted infrastructure.
- Reuse open-source components rather than rebuilding commodity agent, browser, model and audio infrastructure.
- Windows-first product, with Windows 11 primary and Windows 10 best-effort.
- Local-first privacy and operation; cloud inference is optional and explicitly selected.
- One primary developer using AI-assisted engineering, with owner review and occasional specialist review.
- Reliability, licensing, security, recovery and provenance are release requirements, not polish to defer indefinitely.

A full validated pricing model, customer interviews, TAM/SAM/SOM, willingness-to-pay study, launch plan or investor-grade business case was not present in the accessible source set. Do not invent these.

## 2. Chronological timeline

### Early product definition and architecture work (date not fully recoverable)
The product was described as an autonomous AI computer operator with:
- Text and voice interaction.
- Browser and desktop automation.
- Personal memory and continuity.
- Model/provider flexibility.
- Task planning, execution, approvals and verification.
- A Windows desktop application.

The early architecture work established a modular, local-first, provider-independent design. It separated desktop UI, AI provider, orchestration, planning/execution, tool registry, browser automation, Windows automation, voice, personal memory, operational memory, permissions, history and monitoring.

### 7 November 2026 — Phase 4 Roadmap v1.0 and v1.1
The approved development roadmap preserved M0–M10 and adopted a vertical-slice approach. Roadmap v1.1 is marked **APPROVED AND CLOSED**. It was planning-only at the time of its creation; it did not itself authorize implementation.

The first usable alpha was narrowed to:
1. Text instruction.
2. Local AI.
3. Bounded browser research.
4. Scoped report/file output.
5. Task journal, policy checks and independent verification.

Feature-complete MVP would add independent personal memory, a declared Windows UI Automation application set and push-to-talk voice. Always-on voice, unrestricted shell, unattended background autonomy and multi-agent orchestration were outside MVP.

Original milestones:
- M0 — Project and dependency baseline.
- M1 — Desktop shell and application core.
- M2 — Persistence, encryption and security.
- M3 — Model gateway and planning.
- M4 — Durable orchestration, policy and approvals.
- M5 — Browser automation.
- M6 — File and document operations.
- M7 — Personal memory.
- M8 — Windows desktop automation.
- M9 — Voice.
- M10 — Integration, hardening and packaging.

Roadmap v1.1 included an early SQLCipher compatibility spike in M0, while full encryption/key lifecycle/backup/restore validation remained in M2. It also retained the explicit implementation authorization boundary as it existed then.

### 7–9 November 2026 — Phase 5 implementation and recovery work
The implementation record describes an initial PySide6 application with `SessionManager`, `TaskRunner`, domain task types and a basic `MainWindow`, plus direct Ollama/Qwen3 4B integration.

Reported initial issues:
- Empty or inconsistent model responses.
- Model-specific response handling.
- Hardcoded `qwen3:4b` coupling.
- No central provider abstraction.
- Need to preserve Qt signal/threading contracts.
- Provider code partially generated and then corrupted.
- OpenRouter provider malformed function definitions and incorrect response handling.
- Incorrect default model string and Ollama availability checks.
- Missing provider integration into `SessionManager`.
- Inconsistent environment configuration.
- Missing provider-specific tests.
- PowerShell command formatting errors.
- VS Code becoming unresponsive during large Continue Agent operations.
- Repeated implementation narration and repeated attempts to repair the same file.
- File-reading tool errors.
- Implementation paused to preserve existing modifications.

The proposed provider layout was:

```text
infrastructure/
└── ai/
    ├── __init__.py
    ├── ai_provider.py
    ├── model_config.py
    ├── provider_factory.py
    ├── ollama_provider.py
    └── openrouter_provider.py
```

A recovery report contradicted earlier claims that provider files had been completed. The correct historical classification is **incomplete; repository verification required**.

The task execution engine was planned around:
- `TaskPlanner`
- `TaskManager`
- `ToolRegistry`
- `ExecutionEngine`
- `PermissionGateway`
- `ResultVerifier`
- `ExecutionHistory`

Task states specified:
`CREATED`, `PLANNING`, `AWAITING_APPROVAL`, `READY`, `RUNNING`, `PAUSED`, `COMPLETED`, `FAILED`, `CANCELLED`.

No evidence in the retrieved records proves that this full engine was completed at that time.

### 9 November 2026 — Cloud Browser Agent / Harness experiment
A distinct rapid-prototype direction was explored. The stated target was a 2–3 day prototype using:
- DeepSeek Harness as a reusable agent runtime.
- Manually selected OpenRouter model.
- Cloud browser / Playwright.
- Existing VED-AI identity and UI (PySide6).
- No automatic fallback or silent provider switching.

The audit was reported to identify an MIT-licensed DeepSeek Harness runtime, Python SDK, experimental Playwright/Chrome DevTools/Stagehand providers and custom OpenAI-compatible model APIs. Browser Use Cloud via remote CDP/WebSocket was proposed as a possible remote browser adapter.

This was a proposal/experiment, not a verified migration of the production architecture. The exact repository URL, installed branch, local clone state, package version and end-to-end execution evidence were not established in the accessible record. A separate technical execution report also records Browser Use v0.13.14 as installed/tested experimentally; it retrieved a STOXRA page title/text, but robust agent execution was not established. This page retrieval is a browser experiment, not proof of the final VED-AI browser workflow.

### 11 November 2026 — VED-AI Master Blueprint v1.8
Master Blueprint v1.8 became the current architecture and integration baseline, superseding v1.7 for current status/integration guidance while preserving v1.7's normative security, privacy, retention, encryption, approval, recovery, licensing and deployment requirements.

Key architectural correction: Hermes Agent became the primary agent/session runtime. VED-AI must not duplicate its internal agent loop, conversation history, tool-calling loop or model execution. The application remains the authority for task lifecycle, policy, approval, persistence, recovery and verification.

The v1.8 architecture explicitly separated:
- Hermes Agent adapter.
- Playwright browser adapter.
- Desktop MCP/UIA adapter.
- One Audio I/O service.
- One WakeWordService.
- One Faster-Whisper adapter.
- One serialized TTS worker.
- Memory Service.
- VED-AI task journal and verification.

The blueprint records a reported Hermes → Desktop MCP test that opened Notepad and typed `ADITYA`. This is one demonstrated workflow, not proof of general desktop automation.

Voice progress was reported:
- openWakeWord 0.6.0 and custom ONNX “Hey Ved” model initialization.
- Standalone physical wake detection.
- Realtek WASAPI device index 15 in the tested environment.
- Faster-Whisper 1.2.1, initially `tiny`.
- A local Hermes STT bridge (`tools/hermes_local_stt.py`) was reported.
- Serialized pyttsx3 worker to address `RuntimeError: run loop already started`.
- Wake cooldown/re-arm and audio ownership fixes were reported.

The full live voice-to-desktop-to-spoken-response cycle remained unverified.

### 11 November 2026 — Roadmap v1.2
Roadmap v1.2 became the current implementation-aware roadmap, preserving M0–M10 and recording out-of-sequence voice/Hermes/desktop spikes without closing milestones prematurely.

It reported:
- M0 complete remotely.
- M1 in progress; remote implementation not present.
- M2 in progress; SQLCipher candidate no-go.
- M3 partially implemented locally; remote implementation absent.
- M4 partially implemented locally; integration verification required.
- M5 browser groundwork/incomplete.
- M6 file/document operations partially implemented but evidence insufficient.
- M7 personal memory implemented locally by report; encrypted lifecycle/app integration pending.
- M8 one real desktop workflow demonstrated; broader matrix pending.
- M9 voice partially implemented; full integration not verified.
- M10 integration/hardening/packaging not started as release gate.

### 12 November 2026 — Migration package
This package was assembled for migration from ChatGPT to Google Gemini. It is a documentation reconstruction from accessible context, not a complete account export or repository audit.

## 3. Architecture evolution and conflicts

| Period / record | Direction | Current treatment |
|---|---|---|
| Early architecture | PySide6 + provider abstraction + local-first modular monolith | Preserved |
| Early direct AI integration | Ollama + Qwen3 4B hardcoded in session/task code | Historical implementation; replace with provider contract |
| Provider migration attempt | Ollama + OpenRouter, manual selection | OpenRouter was used successfully for the coding-agent connection; application provider migration remains unverified |
| Cloud Browser Agent spike | DeepSeek Harness + manually selected OpenRouter model + Playwright/cloud browser + VED-AI UI | Experimental branch of thinking; not the current approved orchestrator |
| v1.8 | VED-AI app core + Hermes Agent adapter + Ollama/NVIDIA NIM + Playwright + Desktop MCP/UIA + local voice/memory | Current architecture authority |

**Important conflict:** Cloud Browser Agent work proposed DeepSeek Harness as reusable runtime; v1.8 later identifies Hermes Agent as the primary runtime and prohibits duplicating agent orchestration. Gemini must keep the Harness work as an experiment unless the owner explicitly approves a new ADR replacing Hermes.

**Important scope conflict:** An early rapid prototype target of 2–3 days intentionally excluded advanced voice, long-term memory and Windows automation. The broader v1.8 feature-complete MVP includes controlled voice, memory and Windows automation, but sequences them after a reliable vertical slice. The rapid prototype is not the release scope.

## 4. AI coding-agent and development workflow history

Recorded development hardware (Technical Stack Report, 11 Nov 2026): Intel Core i5-13450HX, NVIDIA RTX 4050 Laptop GPU (6 GB VRAM), 16 GB RAM, Windows 11, Python 3.13 x64 and `uv`. This is the hardware baseline reported for compatibility/performance decisions; it was not re-probed during this migration.

Tools discussed or used:
- VS Code as primary IDE.
- Git/GitHub for version control.
- Continue as the coding agent.
- OpenRouter as the coding-model gateway.
- Cohere North Mini Code free model through Continue/OpenRouter.
- Ollama for local inference.
- Python 3.13 x64 and `uv`.
- Claude Code, OpenAI Codex and NVIDIA NIM were explored as alternatives or integration options.

A Continue-to-OpenRouter connection test returned exactly:

```text
VEDAI_CONNECTION_OK
```

This verifies that coding-agent gateway connection only; it does not prove VED-AI's runtime OpenRouter provider is implemented.

The user preference was to accelerate with existing repositories and consolidated implementation tasks, avoid repeated routine confirmations, inspect only when evidence is needed, preserve uncommitted changes, and not commit/push without permission.

## 5. Conversations and materials not fully accessible

The accessible project sources included:
- Master Blueprint v1.8.
- Development Roadmap v1.2.
- Earlier Master Blueprint v1.7 and Roadmap v1.1.
- Project progress reports and technical stack/Git/execution report.
- A 9 November master documentation prompt/history file.
- An 11 November remaining implementation master prompt.
- Summaries of Cloud Browser Agent continuation and architecture discussions.

Not fully accessible in this reconstruction:
- Every message in every historical project conversation.
- All screenshots, screen recordings, terminal output and images from the Cloud Browser Agent step-by-step chat.
- Full raw Continue/Codex agent sessions.
- The live private GitHub repository and current branch state.
- The actual Windows workspace and current uncommitted diffs.
- The exact DeepSeek Harness repository/commit and Cloud Browser provider configuration used in the experiment.
- All source artifacts referenced by the master blueprint (for example the full repository inspection report, phase-specific research records and provider migration spec) where no retrievable full copy was present.
- Exact error traces for every reported PowerShell, Continue, provider and file-reader failure.

Do not invent these missing details. Ask the user to export/attach the relevant chat or provide repository access if exact command-level reconstruction is required.
