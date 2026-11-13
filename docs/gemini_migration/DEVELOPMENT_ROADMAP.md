# VED-AI — Development Roadmap and Release Gates

**Authority:** Development Roadmap v1.2, 11 November 2026  
**Architecture authority:** Master Blueprint v1.8  
**Platform:** Windows 11 primary; Windows 10 best-effort  
**Sequence:** Preserve original M0–M10 order. Out-of-sequence voice/Hermes/desktop work is spike evidence, not milestone closure.

## 1. Delivery strategy

Build a reliable vertical slice first. Do not build every long-term capability before delivering a dependable first product.

### First usable internal alpha
- Text interaction.
- Local AI.
- Controlled browser research.
- Scoped file/document output.
- Durable task journal.
- Policy checks and approvals.
- Independent verification.

### Feature-complete MVP candidate
Adds:
- Independent personal memory.
- Basic Windows UI Automation for a frozen supported-app set.
- Push-to-talk/controlled voice input/output.

### Deferred beyond MVP
- Always-listening ambient microphone.
- Unattended background autonomy.
- Unrestricted PowerShell/cmd or arbitrary shell.
- Autonomous messages, purchases, payments, account changes or irreversible deletion.
- General-purpose plugin execution / arbitrary MCP servers.
- Multi-agent framework, microservices, message broker, distributed database.
- Mobile client, multi-device sync, hosted control plane.
- General vision-driven desktop control as default.

## 2. Current milestone status

| ID | Milestone | 11 Nov status | Main remaining gate |
|---|---|---|---|
| M0 | Project and Dependency Baseline | Complete, verified remotely | Maintain dependency/provenance register |
| M1 | Desktop Shell and Application Core | In progress; remote implementation absent | UI/core contracts, background workers, tests |
| M2 | Persistence, Encryption and Security | In progress; SQLCipher candidate no-go | Accepted crypto build/provenance and full lifecycle |
| M3 | Model Gateway and Planning | Partially implemented locally | Provider contracts, benchmark, manual selection |
| M4 | Durable Orchestration, Policy and Approvals | Partially implemented locally | Hermes adapter plus VED-AI authority |
| M5 | Browser Automation | Groundwork/incomplete | Playwright isolation, security and verified workflow |
| M6 | File and Document Operations | Partially implemented/unverified | Scoped safe operations and verification |
| M7 | Personal Memory | Implemented locally by report; integration pending | Encrypted storage, app integration, deletion/export |
| M8 | Windows Desktop Automation | One real workflow demonstrated; incomplete | Supported-app matrix, policy gateway, verification |
| M9 | Voice | Partially implemented; E2E not verified | Live end-to-end integration and repeated cycles |
| M10 | Integration, Hardening and Packaging | Not started as release gate | Full tests, security, recovery, performance and packaging |

## 3. Prioritized work packages

### P0 — Preserve, reconcile and baseline the working tree
**Objective:** prevent loss of local work and establish one reviewable source tree.

Tasks:
- Capture `git status`, branch, commits and tracked/modified/untracked files for `D:\Ved-AI\Ved-AI` and `D:\Ved-AI\hermes-agent`.
- Preserve all local changes; do not reset or clean.
- Confirm active branch and whether M1 branch exists locally.
- Separate VED-AI code, Hermes upstream modifications, generated models, logs and runtime data.
- Create change inventory and module ownership map.
- Use feature branches and PRs; no direct push to `main`.

Acceptance:
- Complete inventory.
- No local work discarded.
- Reproducible environment/test commands documented.
- CI green on first implementation PR.
- Remote/local divergence explicitly reconciled.

### P1 — Complete voice-to-Hermes-to-desktop vertical slice
Use existing wake, STT, Hermes, Desktop MCP and TTS components.

Sequence:
1. Single audio capture owner and stable Realtek device selection.
2. One wake activation event.
3. Pause/reset detector and start bounded recording.
4. VAD/end-of-speech closes clip; maximum duration/cancellation.
5. Faster-Whisper returns transcript/language/confidence.
6. Submit exactly one request to correct Hermes session with correlation ID.
7. Hermes returns response/capability request.
8. VED-AI policy gateway validates/authorizes.
9. Desktop MCP performs harmless Notepad open/type.
10. Independent verifier checks window and expected text.
11. Serialized TTS speaks result.
12. Flush/cooldown/reset/re-arm wake listener.
13. Repeat for at least 10 consecutive cycles.

Acceptance: one correlation ID; no duplicate submission; no policy bypass; correct transcript/response; verified postcondition; audible interruptible non-overlapping TTS; no self-trigger; listener returns to wake state; 10 cycles without restart/crash/duplicate action; redacted logs.

### P2 — Fix and validate voice reliability
- Resolve two detector tests blocked by Windows temp-directory ACL using test-owned writable temp root.
- Calibrate wake threshold on positive/negative audio sets; `0.27` remains temporary.
- Measure false accepts, false rejects and latency.
- Test microphone unplug/replug, default-device change, sample-rate change and no-device state.
- Verify Hindi/English; document Hinglish accuracy on corpus.
- Verify TTS interruption, queue cancellation, device recovery and shutdown.
- Test cooldown/re-arm with repeated wake events.

Acceptance: no blocked release-critical detector tests; no duplicate activation; device recovery or actionable error; single TTS owner; 10 physical voice cycles.

### P3 — Complete M1 desktop shell and application core
- PySide6 workspace: chat, listening indicator, task state, transcript, response, approvals, progress, emergency stop.
- Non-blocking Qt event loop; long operations in controlled workers.
- Typed application/session interfaces and cancellation.
- Structured redacted logging and diagnostics.
- Single-instance and service-readiness integration.

Acceptance: responsive UI during STT/inference/desktop action; UI reflects task/voice state; stop/cancel blocks queued work; unit/contract tests and PR CI pass.

### P4 — Finish M2 persistence, encryption and security
- Resolve SQLCipher candidate through reproducible source build/provenance/license evidence.
- Separate `operator.db` and `memory.db`.
- DPAPI-protected keys and documented recovery/loss behavior.
- Encrypted backup/restore, migrations, integrity, rekey, retention, deletion and tombstone replay.
- Windows Credential Manager integration and redacted audit.

Acceptance: encrypted DB/backups/temp artifacts; wrong-key rejection/key recovery; restore does not resurrect deleted memory; no secrets in logs/memory/source control; no plaintext fallback.

### P5 — Stabilize M3 provider gateway and model integration
- One application-owned provider interface.
- Ollama local adapter and explicit model config.
- NVIDIA NIM adapter only if current integration verified and cloud explicitly selected.
- Benchmark Qwen3 4B; record retain/replace decision.
- Typed plan/structured response validation.
- Provider health and classified error handling.

Acceptance: provider contract tests; manual selection only; no automatic fallback/silent cloud; model cannot invoke unregistered tools; secrets redacted; target hardware benchmark.

### P6 — Complete M4 Hermes orchestration and policy boundary
- Hermes adapter via supported API/CLI/gateway.
- Preserve conversation, memory retrieval, tool context and cancellation.
- VED-AI task/step/attempt journal authoritative.
- Capability registry, risk classification, exact-action approvals and emergency stop.
- All tool calls through VED-AI policy gateway.
- Result verifier and `UnknownOutcome` recovery.

Acceptance: one request = one durable task and one Hermes request; no policy bypass; R2/R3 approval persistent/bound/expiring/single-use; no duplicate non-idempotent side effects after crash/timeout; verify effects or mark uncertain.

### P7 — Complete M5 browser and cloud-browser integration
- Playwright primary adapter with isolated task contexts.
- Public-web research workflow and controlled page limits.
- SSRF/local-network restrictions.
- Protected auth state, download quarantine, untrusted-content boundary.
- Cloud browser, if retained, separate adapter with explicit remote-data policy.

Acceptance: repeatable browser corpus; no cross-task context leakage; local network/SSRF blocked; downloads validated/quarantined; cloud browser visible and disabled when policy forbids remote transfer.

### P8 — Complete M6 file/document capabilities and M7 memory integration
- Allowlisted roots, canonical path/reparse-point validation.
- Staging/atomic replacement and backup before destructive changes.
- Supported document creation and structural verification.
- Memory Service with FTS5, provenance, confidence, sensitivity, user confirmation, correction/deletion and JSONL portability.

Acceptance: path traversal/archive-bomb tests; independently verified file outputs; memory lifecycle/export/import/retention/deletion/tombstone tests; secrets rejected.

### P9 — Complete M8 Windows desktop automation
- Freeze supported application/control matrix.
- Reuse Desktop MCP for supported operations; UIA/pywinauto only for demonstrated gaps.
- Process/window/control identity, foreground validation and coordinate fallback safeguards.
- Independent postcondition verification.

Acceptance: Notepad, File Explorer and Calculator (or approved replacement set) workflows; no wrong-target actions; stop/cancel/recovery; journaled and verified effects.

### P10 — Close M10 integration, hardening and packaging
- Full regression, contract, integration, security, recovery, performance and compatibility suites.
- Prompt injection, local-network, credential leak, approval bypass, path traversal, duplicate side effect and crash tests.
- Windows installer, SBOM, license notices, provenance, signed update metadata and rollback.
- Auto-update disabled until signature verification and rollback pass.

Acceptance from roadmap v1.2:
- 20+ declared supported workflows.
- At least 90% success after one permitted retry on supported non-adversarial cases.
- Zero unapproved R2/R3 side effects.
- Zero unregistered capability execution.
- No blind retries of uncertain non-idempotent actions.
- No unexplained skipped/blocked release-critical tests.
- Release gates G0–G6 satisfied.

## 4. Release gates

| Gate | Evidence required | Outcome |
|---|---|---|
| G0 — Roadmap kickoff | Phase 4 reviewed; Phase 5 authorization recorded | Implementation kickoff |
| G1 — Foundation ready | Repo/lock/CI/license baseline, PySide6 path, SQLCipher M0 go/no-go | Core implementation |
| G2 — Persistence/security ready | Encrypted DB, key recovery, retention/deletion, backup/restore | Durable task/memory writes |
| G3 — AI/orchestration ready | Model contract, Qwen3 evaluation, typed plans, journal, policy/approval/recovery tests | Controlled adapters |
| G4 — First usable internal alpha | Text + local AI + browser research + file output, journal, policy and verification | Internal alpha |
| G5 — Feature-complete MVP | Memory, basic UIA and push-to-talk gates | Private beta candidate |
| G6 — Release candidate | Security, compatibility, performance, packaging, SBOM/update gates | Public distribution review |

## 5. Risk register

| Risk | Severity | Mitigation |
|---|---|---|
| SQLCipher binding/provenance unsuitable | High | Reproducible source build; never plaintext fallback |
| DPAPI key loss | Critical | Recovery path, encrypted backup, restore drill |
| Qt LGPL obligations missed | High | Module inventory, notices/relinking obligations, review |
| Unsafe model tool proposal | Critical | Typed schemas, allowlist, policy gate, adversarial tests |
| Web/file prompt injection | Critical | Untrusted-content boundary and tool restrictions |
| Ollama endpoint exposed | High | Loopback-only, firewall check |
| Wrong desktop window receives input | Critical | UIA-first, target identity, foreground check, abort on drift |
| Duplicate side effect after timeout | Critical | Journal, idempotency, UnknownOutcome, reconciliation |
| Browser auth leakage | Critical | Isolated contexts, protected state, no Git/log/memory |
| Path traversal/parser exploit | High | Canonical path/reparse checks, staging, limits |
| RTX 4050 / 16 GB RAM resource exhaustion | High | Single model, CPU STT baseline, bounded context/concurrency |
| Restore resurrects deleted memory | High | Tombstones replayed before restore activation |
| Supply-chain compromise | Critical | Lockfile, provenance, SBOM, scans, signed release |
| Scope expansion before vertical slice | High | Milestone gates and deferred feature list |

## 6. Planning estimates

Roadmap v1.1 contained broad indicative calendar ranges for one developer:
- 35–40 focused hours/week: roughly 5–7 months.
- 20 hours/week: roughly 9–14 months.
- 10–15 hours/week: roughly 13–24 months.

These are provisional estimates, not commitments. Refresh after M2 and M5. Do not compress security, encryption, recovery or release gates to meet a date.
