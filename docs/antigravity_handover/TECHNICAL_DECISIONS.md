# VED-AI — Technical Decisions Register

**Current authority:** Master Blueprint v1.8 + Development Roadmap v1.2 (11 Nov 2026).

| ID | Decision | Status |
|---|---|---|
| ADR-HIST-01 | Windows-first AI Computer Operator | APPROVED |
| ADR-HIST-02 | Modular monolith, ports-and-adapters | APPROVED |
| ADR-HIST-03 | Local-first | APPROVED |
| ADR-HIST-04 | PySide6 preferred UI; licensing check | APPROVED / UI authority open |
| ADR-HIST-05 | Ollama; Qwen3 4B benchmark candidate | APPROVED candidate |
| ADR-HIST-06 | NVIDIA NIM optional cloud inference | APPROVED optional |
| ADR-HIST-07 | Manual provider selection; no auto fallback | APPROVED; implementation drift found |
| ADR-HIST-08 | Hermes Agent via adapter | APPROVED |
| ADR-HIST-09 | Playwright primary browser adapter | APPROVED |
| ADR-HIST-10 | Desktop MCP; UIA/pywinauto only for gaps | APPROVED |
| ADR-HIST-11 | Faster-Whisper STT | APPROVED candidate |
| ADR-HIST-12 | openWakeWord custom ONNX “Hey Ved” | APPROVED candidate |
| ADR-HIST-13 | pyttsx3/Windows SAPI serialized worker | APPROVED candidate |
| ADR-HIST-14 | Independent memory service; SQLite FTS5 first | APPROVED |
| ADR-HIST-15 | Separate `operator.db` and `memory.db` | APPROVED design |
| ADR-HIST-16 | SQLCipher source build; no plaintext fallback | OPEN |
| ADR-HIST-17 | Windows Credential Manager/OS vault and DPAPI | APPROVED |
| ADR-HIST-18 | Least privilege, central gateway, R0–R3 | APPROVED |
| ADR-HIST-19 | Durable journal, checkpoints, idempotency, UnknownOutcome | APPROVED |
| ADR-HIST-20 | Raw chat 30d; task/audit 90d; user-controlled memory | APPROVED |
| ADR-HIST-21 | Signed installer/update metadata, SBOM, provenance, rollback | APPROVED |

## Risk tiers
R0 observe; R1 reversible local; R2 sensitive/reversible external explicit approval; R3 high-impact/irreversible explicit approval; prohibited actions remain prohibited. Approval is persistent, expiring, single-use, bound to exact task/step/capability/version/argument hash/target/policy. Voice wake is not approval.

## Historical / experimental
- Direct Ollama/Qwen3 hardcoding: historical, replaced by provider contract.
- OpenRouter app provider: attempted but corrupted/incomplete. Continue/OpenRouter connection is separate.
- DeepSeek Harness/Browserbase: experiment; not selected after Hermes v1.8.
- Browser Use v0.13.14: experiment; STOXRA page title/text retrieved only.
- Qwen2.5 7B: considered/available in later diagnostics, not primary candidate.
- Alternatives: whisper.cpp, Piper, PydanticAI, LangGraph, Mem0, Qdrant, UI-TARS, Stagehand, Chrome DevTools, SQLite SEE. Not selected or deferred.
- NVIDIA NIM: optional cloud provider, explicit selection only.

## Open conflicts
1. ModelRouter auto-fallback violates ADR-HIST-07.
2. PySide6 MainWindow vs Hermes Desktop Launcher primary UI unresolved.
3. Harness must not replace Hermes without ADR.
4. SQLCipher compliance/source build unresolved.
5. New MCP/plugin surfaces require threat model and approval.
