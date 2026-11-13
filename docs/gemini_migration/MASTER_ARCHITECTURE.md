# VED-AI — Master Architecture and System Design

**Architecture baseline:** Master Blueprint v1.8, 11 November 2026  
**Platform:** Windows 11 primary; Windows 10 best-effort  
**Architecture style:** Local-first modular monolith, ports-and-adapters  
**Repository:** `Aditya-Rajput522/Ved-AI` (private)

## 1. System purpose

VED-AI is a personal AI Computer Operator. It converts user instructions into bounded plans and performs approved work across browser, files and Windows desktop, then independently verifies results and reports accurately.

The model may reason and propose. The VED-AI application owns authorization and side effects.

## 2. Architecture principles

1. Application authority: LLM output is untrusted proposal data.
2. Modular monolith: one desktop app and application core for MVP; no microservices/broker/Kubernetes requirement.
3. Ports and adapters: UI, model providers, Hermes, memory, browser, Windows UIA, files and voice are replaceable adapters.
4. Local-first: local inference and storage default; cloud access explicitly selected and disabled by default.
5. Manual model selection: no task-based automatic routing, no automatic fallback and no silent cloud call.
6. Durable execution: task state machine, journal, checkpoints, leases, idempotency and `UnknownOutcome` reconciliation.
7. Central policy: all tool calls and computer side effects pass through VED-AI's policy boundary.
8. Independent verification: a tool's success response is not sufficient proof.
9. Least privilege: no unrestricted admin or shell by default.
10. User-controlled memory: no automatic permanent ingestion of every conversation; no secrets in memory.
11. No silent downgrade: no plaintext DB fallback, provider switch or unannounced cloud transfer.
12. Evidence-based completion: distinguish code-present, unit-tested, hardware-tested, integrated and end-to-end verified.

## 3. Logical architecture

```text
VED-AI DESKTOP WORKSPACE (PySide6)
  Chat / listening indicator / task status / approvals / stop
                         |
                  Application Facade
                         |
       +-----------------+-------------------+
       |                 |                   |
   Session Core      Task Service        Voice Runtime
       |           (VED-AI-owned)              |
       |                 |             +------+------+
       |              Policy PEP       |             |
       |              + Approval   Wake Service   Audio I/O
       |                              |         capture / TTS
       +------------------------------+-------------+
                                      |
                              Capability Gateway
                                      |
               +----------------------+-------------------+
               |                      |                   |
          Hermes Adapter        Browser Adapter      Windows Adapter
          (agent/session)       Playwright            Desktop MCP/UIA
               |                      |                   |
          Model providers        isolated context      scoped target
               |
          Ollama / NVIDIA NIM
          (manual selection only)

        Result Verification + Durable Task Journal
                         |
           +-------------+------------------+
           |                                |
   operator.db                         memory.db
   tasks/audit/journal                 personal memory/FTS5
           +---------------+----------------+
                           |
              Logs / Health / Recovery
```

## 4. Ownership boundaries

| Concern | Owner | Adapter/implementation |
|---|---|---|
| Task lifecycle, cancellation, durable state | VED-AI application core | Task service/journal |
| Risk classification and approvals | VED-AI Policy Enforcement Point | Policy/approval service |
| Agent reasoning, session and tool-oriented conversation | Hermes Agent | VED-AI Hermes adapter |
| Model provider configuration | Explicit provider-selection boundary | Ollama / optional NVIDIA NIM |
| Windows actions | VED-AI capability gateway | Desktop MCP; UIA/pywinauto only for gaps |
| Browser workflows | VED-AI capability gateway | Playwright primary adapter |
| Microphone stream | One Audio I/O service | WASAPI/audio capture |
| Wake detection | One WakeWordService | openWakeWord custom ONNX model (reported) |
| STT | One STT adapter | Faster-Whisper |
| TTS | One serialized TTS worker | pyttsx3 / Windows SAPI |
| Personal memory | Memory Service | `memory.db`, FTS5, JSONL export/import |
| Operational history | VED-AI core | `operator.db` |
| Side-effect verification | VED-AI verifier | Target-specific postcondition checks |

## 5. Hermes integration

Hermes Agent is the primary agent/session runtime in v1.8. Reuse:
- Conversation history.
- Session management.
- Agent loop and tool calling.
- Model execution through its supported integration.
- Memory retrieval where appropriate.
- Cancellation and tool context where supported.

VED-AI remains responsible for:
- Attaching through the actual supported Hermes CLI/gateway/session/provider contract.
- Passing transcript and correlation ID to the correct session.
- Receiving response/tool events.
- Mapping events to VED-AI task state.
- Enforcing registered capabilities and policy before any computer side effect.
- Durable task state, approval records, emergency stop, recovery and independent verification.

**Do not invent endpoints. Do not create a duplicate Hermes orchestrator.** Inspect the installed Hermes version and use its real supported interface.

## 6. AI provider architecture

```text
User / Task
    |
VED-AI Session + Task Core
    |
Explicit Provider Selection (user/config)
    |
Provider Contract
    +---- Ollama (local; Qwen3 4B benchmark candidate)
    |
    +---- NVIDIA NIM (optional cloud; explicit selection)
```

- Ollama remains local runtime.
- Qwen3 4B is a benchmark candidate, not a guaranteed final model.
- NVIDIA NIM is optional cloud inference. Previous direct tests were reported, but current Hermes tool-use must be revalidated.
- Manual provider selection is normative.
- No automatic fallback, task-based switching or silent cloud use.
- Keep credentials in Windows Credential Manager/OS vault, not config, logs or memory.
- Classify authentication, quota, rate-limit, network, server, invalid model and unsupported tool-call errors separately.

The earlier OpenRouter application provider migration was attempted but had corruption/integration issues. It is not a currently verified runtime adapter. OpenRouter was verified for Continue coding-agent connectivity only.

## 7. Task execution lifecycle

Required task states from early task-engine specification:

```text
CREATED
  -> PLANNING
  -> AWAITING_APPROVAL (when policy requires)
  -> READY
  -> RUNNING
  -> COMPLETED | FAILED | CANCELLED
        ^        |
        +-- PAUSED (where supported)
```

The v1.8 architecture adds durable step/attempt state, checkpoints, leases, idempotency and `UnknownOutcome` reconciliation.

Core components:
- `TaskPlanner`: typed bounded plan proposal.
- `TaskManager`: lifecycle and state transitions.
- `ToolRegistry`: allowlisted capability discovery.
- `ExecutionEngine`: executes authorized steps.
- `PermissionGateway`: policy decision and exact-action approval.
- `ResultVerifier`: independently checks postconditions.
- `ExecutionHistory`: durable task/step/attempt journal.

These are architecture responsibilities. The accessible evidence does not prove all components have been implemented in the current repository.

### Approval model
Risk tiers:
- R0: observe/read-only; scope and privacy restrictions still apply.
- R1: reversible local; registered capability and bounded scope.
- R2: sensitive/reversible external; explicit user approval.
- R3: high-impact/irreversible; explicit approval; prohibited operations remain prohibited.

Approval records should be persistent, expiring, single-use and bound to task, step, capability/version, argument hash, target and policy version.

Sensitive examples: external messages/emails, purchases/payments, publishing/submissions, destructive file operations, shell/software installation/system changes where policy classifies them high-risk.

Emergency stop must block new and queued operations and cancel active work where possible.

## 8. Browser automation

- Playwright is the approved primary browser adapter.
- One isolated BrowserContext per task.
- Page content is untrusted input; prompt injection must not grant tool authority.
- Protect authentication state; exclude it from logs, prompts and personal memory.
- Validate/quarantine downloads.
- Enforce local-network/SSRF restrictions.
- Limit page count, navigation and execution time.
- Verify resulting state independently.
- A cloud browser, if retained, is a separate remote execution adapter with explicit data-transfer policy. It must not be merged into an unrestricted browser/desktop tool.

### Experimental Cloud Browser Agent
The 9 November rapid-prototype direction proposed DeepSeek Harness + manually selected OpenRouter model + Playwright/cloud browser + existing VED-AI UI. This remains an experiment, not the v1.8 authority architecture. Browser Use Cloud via remote CDP/WebSocket was discussed, but exact endpoint/implementation evidence is missing.

## 9. Windows desktop automation

- Desktop MCP is the reported existing integration.
- One real test reportedly opened Notepad and typed `ADITYA`.
- Keep Desktop MCP behind a narrow VED-AI capability adapter.
- Freeze a supported-app/control matrix before release; initial candidate apps: Notepad, File Explorer and Calculator.
- Validate process/window/control identity and foreground state before acting.
- Verify postconditions after important actions.
- Use UIA/pywinauto only for demonstrated gaps; do not duplicate working Desktop MCP functions.
- No unrestricted shell, admin or arbitrary third-party MCP servers.
- Emergency stop blocks new and queued desktop operations.

## 10. Voice architecture

### State machine

```text
STOPPED -> INITIALIZING -> LISTENING_FOR_WAKE
 -> WAKE_CONFIRMED -> CAPTURING_COMMAND -> END_OF_SPEECH
 -> TRANSCRIBING -> SUBMITTING_TO_HERMES -> WAITING_FOR_AGENT
 -> EXECUTING_TOOLS -> VERIFYING -> SPEAKING_RESPONSE
 -> COOLDOWN / BUFFER_FLUSH -> LISTENING_FOR_WAKE

Any state -> STOPPING -> STOPPED
Errors -> RECOVERING -> safe state
```

One state owner controls transitions. Events carry task/session IDs so repeated wake events cannot submit duplicate instructions.

### Audio ownership rules
- One microphone capture owner opens the selected WASAPI input.
- Wake detection consumes frames from that service; it must not open a competing stream.
- Pause/reset detector while command audio is captured.
- End-of-speech uses VAD/silence hangover, maximum utterance duration and cancellation.
- TTS uses one dedicated serialized worker that exclusively owns pyttsx3 and its event loop.
- Never run concurrent `runAndWait()` calls or multiple pyttsx3 owners.
- Pause wake detection during playback; flush stale frames and apply cooldown before re-arming.
- Emergency stop stops playback and prevents queued TTS or desktop actions from continuing.

### Components and evidence
- Wake phrase: “Hey Ved”.
- Engine: openWakeWord with custom ONNX model; version 0.6.0 reported.
- Model initialization and standalone physical wake detection reported successful.
- Realtek WASAPI device index 15 used in latest test; index is not stable. Resolve stable device name/ID and handle re-enumeration.
- Threshold `0.27` is temporary calibration, not production default.
- STT: Faster-Whisper 1.2.1; initial `tiny` model; cache reported at `D:\Ved-AI\hermes-data\cache\whisper`.
- English/Hindi and automatic language groundwork; Hinglish is an evaluation target, not a guarantee.
- CPU is safe STT baseline because prior CUDA attempt reported missing `cublas64_12.dll`.
- TTS: pyttsx3/Windows SAPI; serialized worker reported to fix `RuntimeError: run loop already started`.
- Hindi TTS depends on installed voices and must be tested.

### Hermes STT bridge
`tools/hermes_local_stt.py` reportedly accepts an audio path, calls `LocalSpeechRecognizer`/Faster-Whisper and writes transcript to stdout. Earlier Hermes diagnostics reported `No STT provider available`, commented `stt.provider` setting and missing `HERMES_LOCAL_STT_COMMAND` in that environment.

Local transcription and Hermes provider registration are separate gates. Confirm the installed Hermes supported external STT interface; do not invent one.

## 11. Memory and persistence

Separate databases:
- `operator.db`: tasks, steps, approvals, audit and execution journal.
- `memory.db`: user-approved personal memory, provenance, confidence, sensitivity and FTS5 index.

Memory policy:
- User-approved preferences/context only; no automatic permanent ingestion of every conversation.
- No credentials or secrets.
- User correction/deletion and retention lifecycle.
- Versioned JSON/JSONL export/import for model/provider portability.
- SQLite FTS5 initial retrieval; no mandatory vector DB/knowledge graph until measured need.
- Local-only by default; no cloud memory synchronization.

SQLCipher:
- `sqlcipher3==0.6.5` reportedly passed technical probes on Windows CPython 3.13: encrypted round-trip, plaintext-header check, wrong-key rejection, FTS5 and WAL.
- It was not approved as a runtime dependency because PyPI provenance and complete license/notice evidence were insufficient.
- Next candidate: reproducible pinned source build from upstream SQLCipher with hashes, Windows CI and complete notices.
- No plaintext SQLite fallback.
- DPAPI-protected keys, recovery/loss behavior, encrypted backup/restore, migrations, integrity, rekey, retention, deletion and tombstone replay remain required.

## 12. Security and privacy

- Model output is untrusted.
- Web pages/files are untrusted content and cannot alter policy.
- Registered capabilities only.
- Exact-action approvals for R2/R3.
- No credentials in ordinary memory/logs/prompts.
- No unrestricted shell/admin.
- Isolated browser contexts and download quarantine.
- Local Ollama endpoint loopback-only; firewall exposure checks.
- Local-first and no telemetry by default.
- Any optional diagnostics upload requires explicit user action and redaction.
- No silent cloud provider, plaintext database or security downgrade.
- Avoid blind retries after uncertain side effects.

## 13. Desktop UI and service management

PySide6 remains preferred, subject to LGPL compliance.
UI should surface:
- Chat transcript/composer.
- Listening/microphone state.
- Task status and planned steps.
- Approval request and exact action details.
- Progress and errors.
- Pause/cancel/stop/emergency stop.
- Diagnostics and service health.

Keep Qt event loop responsive; run STT, inference and automation in controlled background workers. Ensure single-instance behavior, dependency readiness, bounded retry/backoff, redacted logs and graceful shutdown.

Reported local service artifacts:
- `tools/ved_ai_service.ps1`
- `tools/ved_ai_wake_service.py`
- `tools/ved_ai_ollama_server.ps1`
- `tools/ved_ai_diagnostics.py`

Remote commit status is not established.

## 14. Cloud Browser Agent vs. approved system

The experimental Harness approach can be evaluated as a replaceable runtime adapter only after answering:
- Does it preserve VED-AI task/policy authority?
- Does it expose a supported, auditable tool boundary?
- Can it preserve session/history/cancellation?
- Can it be used without creating a second orchestrator?
- What data leaves the device when using cloud browser?
- How are cookies, downloads, credentials and browser contexts isolated?
- Does it satisfy licensing, reliability and security gates?

Until an ADR is approved, Hermes remains the v1.8 primary agent runtime and Playwright the primary browser adapter.

## 15. Open technical references

Canonical upstream project pages (verify exact version/commit before dependency adoption):
- Ollama: https://github.com/ollama/ollama
- Playwright Python: https://github.com/microsoft/playwright-python
- PySide6: https://doc.qt.io/qtforpython-6/
- Faster-Whisper: https://github.com/SYSTRAN/faster-whisper
- openWakeWord: https://github.com/dscripka/openWakeWord
- pyttsx3: https://github.com/nateshmbhat/pyttsx3
- Browser Use: https://github.com/browser-use/browser-use
- Qdrant: https://github.com/qdrant/qdrant
- Mem0: https://github.com/mem0ai/mem0
- LangGraph: https://github.com/langchain-ai/langgraph
- PydanticAI: https://github.com/pydantic/pydantic-ai
- Hermes Agent: https://github.com/NousResearch/hermes-agent (verify this is the exact installed upstream checkout)
- NVIDIA NIM docs: https://docs.nvidia.com/nim/
- NVIDIA NIM catalog: https://build.nvidia.com/

DeepSeek Harness exact repository/commit and Cloud Browser provider references were not reliably present in accessible source materials; do not invent a URL.
