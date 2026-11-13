# VED-AI — Technical Decisions, Alternatives and Rejected Approaches

**Current authority:** Master Blueprint v1.8 and Development Roadmap v1.2 (11 Nov 2026).  
**Labels:** APPROVED = normative decision; HISTORICAL = earlier decision superseded/updated; EXPERIMENT = explored, not selected; REJECTED/NO-GO = explicitly not accepted; OPEN = unresolved.

## 1. Decision register

| ID | Area | Decision / status | Rationale and implications |
|---|---|---|---|
| ADR-HIST-01 | Product | APPROVED — Windows-first AI Computer Operator | Product operates browser, files and desktop with planning, permissions, verification and memory. |
| ADR-HIST-02 | Architecture | APPROVED — modular monolith, ports-and-adapters | Avoid premature microservices; keep adapters replaceable. |
| ADR-HIST-03 | Deployment | APPROVED — local-first | Local inference/storage default; cloud explicitly selected. |
| ADR-HIST-04 | UI | APPROVED — PySide6 preferred | Windows desktop app; LGPL compliance must be validated. |
| ADR-HIST-05 | Local model | APPROVED candidate — Ollama; Qwen3 4B benchmark candidate | Qwen3 4B reportedly installed and inference verified; not final mandated model. |
| ADR-HIST-06 | Cloud model | APPROVED optional — NVIDIA NIM | Explicit user selection only; current Hermes tool-use requires revalidation. |
| ADR-HIST-07 | Provider policy | APPROVED — manual selection; no automatic fallback/silent switching | Avoid surprise cloud transfer, provider drift and context duplication. |
| ADR-HIST-08 | Agent runtime | APPROVED in v1.8 — Hermes Agent via adapter | Reuse agent/session/tool loop; VED-AI remains policy/task authority. |
| ADR-HIST-09 | Browser | APPROVED — Playwright primary adapter | Task-isolated contexts, scoped operations and independent verification. |
| EXP-07 | Browser Use | EXPERIMENT — Browser Use v0.13.14 installed/tested | A STOXRA page title/text was retrieved; robust agent execution not established. |
| ADR-HIST-10 | Windows automation | APPROVED — Desktop MCP adapter; UIA/pywinauto for proven gaps | Avoid duplicate automation implementations. |
| ADR-HIST-11 | Voice STT | APPROVED candidate — Faster-Whisper | Local speech recognition; initial tiny model reported. |
| ADR-HIST-12 | Wake word | APPROVED candidate — openWakeWord custom ONNX “Hey Ved” | Offline detection; actual model quality/false accept/reject must be measured. |
| ADR-HIST-13 | TTS | APPROVED candidate — pyttsx3 / Windows SAPI serialized worker | One owner/event loop; prevent concurrent `runAndWait`. |
| ADR-HIST-14 | Memory | APPROVED — independent memory service; SQLite FTS5 initially | Portable, provider-independent memory; vector DB deferred pending evidence. |
| ADR-HIST-15 | Persistence | APPROVED design — separate `operator.db` and `memory.db` | Separate operational history from personal memory. |
| ADR-HIST-16 | Encryption | OPEN — SQLCipher source-build candidate; no plaintext fallback | `sqlcipher3==0.6.5` technical probe passed but provenance/license gate failed. |
| ADR-HIST-17 | Secrets | APPROVED — Windows Credential Manager/OS vault; DPAPI key protection | No secrets in ordinary config, logs, prompts or memory. |
| ADR-HIST-18 | Execution authority | APPROVED — VED-AI app core owns task/policy/approval/recovery | Model/Hermes cannot bypass capability gateway. |
| ADR-HIST-19 | Verification | APPROVED — independent postcondition verification | Tool success is not proof of effect. |
| ADR-HIST-20 | Safety | APPROVED — risk tiers R0–R3 and exact-action approvals | Sensitive/high-impact operations require explicit, persistent, expiring, single-use approval. |
| ADR-HIST-21 | MVP scope | APPROVED — first usable alpha before feature-complete MVP | Text/local AI/browser/file output first; memory, Windows UIA and push-to-talk follow. |
| EXP-01 | Agent runtime | EXPERIMENT — DeepSeek Harness for 2–3 day prototype | Proposed reusable runtime; conflicts with v1.8 Hermes selection; no integration proof. |
| EXP-02 | Cloud browser | EXPERIMENT — Browser Use Cloud via remote CDP/WebSocket | Proposed remote browser adapter; data-transfer/security and exact implementation unverified. |
| EXP-03 | LLM gateway | HISTORICAL — OpenRouter application adapter | Coding agent used OpenRouter successfully; app provider implementation suffered corruption and remains unverified. |
| EXP-04 | Orchestration | EXPERIMENT — PydanticAI/LangGraph | Considered alternatives; not current selected orchestrator. |
| EXP-05 | Memory | EXPERIMENT — Mem0/Qdrant | Considered alternatives; no mandatory vector DB in MVP. |
| EXP-06 | Desktop interaction | EXPERIMENT — UI-TARS / general vision-driven control | Research only; vision-driven screen control not default MVP strategy. |

## 2. Key approved architecture choices

### Application core over LLM authority
The model may propose plans and arguments, but VED-AI validates typed data, checks capability allowlists, applies risk policy, requests approval, executes through adapters and independently verifies the outcome.

### Reuse Hermes, do not clone it
v1.8 selects Hermes Agent as the primary agent/session runtime. Do not implement a second conversation loop, tool loop or model execution engine. If the installed Hermes interface cannot meet requirements, document a gap and propose an ADR rather than silently replacing it.

### Keep browser and desktop control distinct
Playwright browser operations and Desktop MCP/UIA operations remain separate adapters behind a shared VED-AI capability gateway. Cloud browser is a separate remote execution adapter and must have explicit data-transfer rules.

### Manual model provider selection
Earlier discussions explicitly preferred no automatic fallback or silent provider switching. v1.8 confirms this. A later implementation prompt described routing/fallback from NVIDIA to Ollama, but that conflicts with the approved policy and must not be implemented without a formal ADR. The prompt is not an approved architecture change.

## 3. Rejected / deferred approaches

| Approach | Disposition | Reason |
|---|---|---|
| Automatic model fallback | Rejected under current architecture | Silent provider switch/cloud transfer is prohibited. |
| Task-based automatic provider routing | Rejected under current architecture | Manual provider selection is normative. |
| Silent cloud inference | Rejected | Explicit consent/data-transfer policy required. |
| Duplicate agent orchestrator | Rejected | Hermes already supplies agent/session loop; VED-AI owns app-level control. |
| Microservices, broker, Kubernetes | Deferred/rejected for MVP | Unnecessary complexity for one-user desktop MVP. |
| Unrestricted shell / arbitrary model-generated code | Rejected | Security and containment risk. |
| Unrestricted MCP marketplace | Deferred | Arbitrary third-party tools bypass trust boundaries. |
| Always-listening ambient conversation | Deferred | MVP supports controlled wake/push-to-talk; ambient recording out of scope. |
| Mandatory vector database / knowledge graph | Deferred | FTS5 first; add only if measured retrieval needs justify it. |
| Plaintext SQLite fallback | Rejected | No silent downgrade from encryption requirement. |
| General vision-driven desktop control as default | Deferred | Prefer UIA/known control semantics and verified targets. |
| Autonomous purchases, payments, external publishing | Excluded from MVP | High-impact external side effects require explicit user control. |
| Multiple audio capture owners / multiple TTS event loops | Rejected | Causes device contention, overlapping playback and race conditions. |
| Rebuild Playwright/browser engine or Hermes loop | Rejected absent demonstrated gap | Reuse mature components. |

## 4. SQLCipher decision record

The M0 compatibility probe reportedly tested `sqlcipher3==0.6.5` on Windows CPython 3.13 and passed:
- Encrypted round-trip.
- Plaintext-header check.
- Wrong-key rejection.
- FTS5.
- WAL.

Despite technical success, it was **not approved** as a production runtime dependency because PyPI provenance was absent and complete license/notice evidence was insufficient.

Next candidate: reproducible, pinned source build from upstream SQLCipher source, with hashes, Windows CI and complete notices. Full M2 requirements include DPAPI key protection, recovery/loss behavior, encrypted backups, restore, migrations, integrity, rekey, retention and deletion/tombstone replay. No plaintext fallback.

## 5. OpenRouter vs NVIDIA NIM vs Ollama

- **Ollama:** current local runtime; Qwen3 4B benchmark candidate.
- **NVIDIA NIM:** optional cloud inference in v1.8, explicit selection; live tool-use through Hermes not conclusively verified.
- **OpenRouter:** confirmed Continue coding-agent connection with Cohere North Mini Code free model and `VEDAI_CONNECTION_OK`; application provider migration code was partially generated and corrupted. Do not confuse the coding-agent gateway test with runtime integration.
- **No automatic fallback:** later prompt language suggesting fallback must be treated as conflicting, not approved.

## 6. Cloud Browser Agent / DeepSeek Harness decision

The 9 Nov experiment selected a quick-prototype approach:
- DeepSeek Harness reusable runtime.
- Manually selected OpenRouter model.
- Cloud browser / Playwright.
- Preserve VED-AI PySide6 identity/UI.
- 2–3 day target.
- Defer advanced voice, long-term memory and Windows automation in that prototype.
- No automatic fallback or silent provider switching.

A Harness audit reported MIT runtime, Python SDK, experimental Playwright/Chrome DevTools/Stagehand providers and OpenAI-compatible APIs. Browser Use Cloud via remote CDP/WebSocket was proposed.

This is not the v1.8 architecture. Before adoption, require:
1. Exact upstream repo, commit, license and dependency audit.
2. Evidence the runtime can be used as a VED-AI adapter without taking over task/policy authority.
3. Browser session isolation, credential and download controls.
4. Remote data-transfer threat model.
5. Cancellation, tool event and session correlation.
6. Comparison with current Hermes + Playwright design.
7. Explicit architecture owner approval and ADR.

## 7. Technology alternatives register

| Technology | Intended use | Status in accessible records |
|---|---|---|
| PySide6 | Windows desktop UI | Preferred; compliance and actual UI completion remain open |
| Ollama | Local inference | Selected; local Qwen3 4B reported verified |
| Qwen3 4B | Initial local model candidate | Benchmark candidate |
| Qwen2.5 7B | Alternative local model | Considered; not selected in current baseline |
| NVIDIA NIM | Optional cloud inference | Selected optional adapter; live Hermes tool use needs verification |
| OpenRouter | Model gateway / coding-agent gateway | Coding connection verified; app adapter incomplete/unverified |
| Continue | VS Code coding agent | Used |
| Claude Code / Codex | AI coding agents | Explored; not core runtime |
| Hermes Agent | Agent/session runtime | Current selected runtime |
| DeepSeek Harness | Alternative agent runtime | Experimental, superseded by v1.8 direction unless ADR |
| Playwright | Browser automation | Primary selected browser adapter |
| Browser Use v0.13.14 | Browser agent library | Installed/tested experimentally; page title/text retrieval reported; not selected primary |
| Browser Use | Browser agent/cloud browser alternative | Research/experiment |
| Stagehand / Chrome DevTools | Browser interaction alternatives/providers | Mentioned in Harness audit; not selected baseline |
| Desktop MCP | Windows automation | Existing integration reported; broader coverage pending |
| Windows UIA / pywinauto | Desktop automation fallback/gap-filler | Approved only for demonstrated gaps |
| Faster-Whisper | STT | Selected adapter; language quality and live pipeline require tests |
| whisper.cpp | STT alternative | Considered, not selected |
| openWakeWord | Wake detection | Reported implementation with custom ONNX model |
| pyttsx3 / Windows SAPI | TTS | Current option; serialized worker reported |
| Piper | TTS alternative | Considered, not selected |
| SQLite FTS5 | Initial text retrieval | Selected |
| SQLCipher | Encrypted SQLite | Preferred direction, candidate gate unresolved |
| SQLite SEE | Paid encrypted SQLite alternative | Mentioned as fallback option in planning, not selected |
| DPAPI | Key protection | Planned/approved design |
| Windows Credential Manager | Secrets | Planned/approved design |
| Mem0 | Memory framework alternative | Explored |
| Qdrant | Vector DB alternative | Deferred |
| PydanticAI | Structured agent workflows | Explored |
| LangGraph | Workflow orchestration | Explored; not selected |
| UI-TARS | Computer interaction research | Experimental |
| Git/GitHub | Version control | Selected |
| `uv` | Python dependency/environment management | Selected planning baseline |

## 8. Hardware and resource baseline

The 11 Nov technical execution report records Windows 11, Intel Core i5-13450HX, NVIDIA RTX 4050 Laptop GPU with 6 GB VRAM, 16 GB RAM, Python 3.13 x64 and `uv`. Resource-risk mitigations include a single active model, CPU STT baseline, bounded context/concurrency and profiling. These specifications are reported project context, not a fresh hardware probe.

## 9. Change control

Any change to the following requires an ADR and architecture owner approval:
- Agent runtime or orchestration authority.
- Provider selection/fallback policy.
- Local/cloud data boundary.
- Browser/desktop trust boundary.
- Memory retention, deletion or encryption.
- Approval and risk policy.
- Supported platform or privileged automation.
- New third-party connector/MCP trust surface.

Ordinary dependency updates can proceed only after Windows/Python compatibility, license, provenance and security checks.
