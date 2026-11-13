# VED-AI — Master Architecture
**Authority:** Master Blueprint v1.8 (11 Nov 2026). **Style:** local-first modular monolith, ports-and-adapters.

## Logical architecture
```text
PySide6 Workspace (chat/status/approvals/stop)
                 |
          VED-AI Application Core
       task state / policy / approvals
       persistence / cancellation / recovery
                 |
       +---------+-----------+
       |                     |
  Hermes Adapter        Voice Runtime
  (agent/session)       Audio I/O owner
       |                WakeWordService
  Hermes Agent          Faster-Whisper
       |                Serialized TTS
  Ollama / NIM                 |
       |                       |
       +----------+------------+
                  |
        Capability / Policy Gateway
           /                 \
     Playwright          Desktop MCP/UIA
     Browser adapter     Windows adapter
           \                 /
          Independent Verification
                  |
       operator.db + memory.db
```

## Ownership
- VED-AI owns UI, task lifecycle, cancellation, risk policy, approval, durable journal, recovery, verification and user reporting.
- Hermes Agent owns reasoning/session/tool-call loop. Integrate via actual supported CLI/gateway interface; do not duplicate it.
- Model providers: Ollama local; NVIDIA NIM optional cloud; manual selection only.
- Browser: Playwright primary, one isolated BrowserContext per task.
- Desktop: Desktop MCP primary; UIA/pywinauto only for proven gaps.
- Audio: one audio owner, one wake service, one STT adapter, one serialized TTS worker.
- Memory: `memory.db`/FTS5; operational journal `operator.db`.

## Task lifecycle
`CREATED → PLANNING → AWAITING_APPROVAL → READY → RUNNING → COMPLETED|FAILED|CANCELLED`; `PAUSED` where supported. Responsibilities: TaskPlanner, TaskManager, ToolRegistry, ExecutionEngine, PermissionGateway, ResultVerifier, ExecutionHistory. Full durable engine not proven complete. v1.8 adds checkpoints, leases, idempotency and `UnknownOutcome` reconciliation.

## Risk policy
R0 observe; R1 reversible local; R2 sensitive/reversible external requires explicit approval; R3 high-impact/irreversible explicit approval; prohibited actions remain prohibited. Approval persistent, expiring, single-use and bound to task/step/capability/version/argument hash/target/policy version. Voice wake is not approval.

## Voice
`WASAPI/MME → Audio owner → openWakeWord "Hey Ved" ONNX → bounded recording/VAD → Faster-Whisper → exactly one Hermes request → capability gateway → action → independent verifier → serialized pyttsx3/SAPI → cooldown/re-arm`.
Model: `models/wakeword/hey_ved.onnx`; bridge reported `tools/hermes_local_stt.py`; service `tools/ved_ai_wake_service.py`. Physical complete pipeline not accepted.

## Persistence/security
`operator.db` tasks/audit; `memory.db` user-approved personal memory. SQLCipher preferred only after reproducible source build/provenance/license checks. No plaintext fallback. DPAPI key protection; Windows Credential Manager/OS vault. Raw conversation retention 30 days; task/audit 90 days; personal memory user-controlled; cloud memory sync disabled in MVP.

## Browser/desktop trust
Browser page text/downloads are untrusted; enforce navigation limits, SSRF/local-network blocking, download quarantine, timeouts and independent verification. Desktop capabilities must be allowlisted and pass central gateway. No unrestricted shell/admin. Restricted diagnostics only.

## Known drift (12 Nov audit)
- ModelRouter keyword heuristics and automatic fallback violate manual provider selection.
- `src/ved_ai/main.py` launches Hermes Desktop Launcher by default unless `VED_AI_LEGACY_UI=1`; UI authority unresolved.
- DeepSeek Harness/Browserbase is experimental, not current primary.
