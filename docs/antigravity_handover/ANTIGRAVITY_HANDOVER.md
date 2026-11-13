# VED-AI — Antigravity Handover Protocol

**Prepared:** 12 November 2026

## Read first
Read `MASTER_PROJECT_CONTEXT.md`, `MASTER_ARCHITECTURE.md`, `IMPLEMENTATION_STATUS.md`, `TECHNICAL_DECISIONS.md`, `DEBUGGING_AND_ERROR_HISTORY.md`, `COMPLETE_DEVELOPMENT_TIMELINE.md`, `INTEGRATION_HISTORY.md`, `PENDING_TASKS.md`, then `COMPLETE_CHATGPT_PROJECT_HISTORY.md`.

Architecture authority: Master Blueprint v1.8. Roadmap authority: Development Roadmap v1.2.

## First task: repository reconciliation, not new coding
The 12 Nov audit reports outer `D:\Ved-AI`, nested app repo `D:\Ved-AI\Ved-AI`, Hermes checkout `D:\Ved-AI\hermes-agent`, Hermes data `D:\Ved-AI\hermes-data`. Nested branch `fix/repository-recovery` at `996308e`; 90 staged, 11 unstaged, 40 untracked. These are historical audit facts. Re-run read-only status, branch, log, remotes, staged/unstaged diff and untracked inventory. Do not discard anything.

## Then
1. Correct ModelRouter automatic fallback to explicit provider selection.
2. Resolve PySide6 vs Hermes Desktop Launcher primary UI authority.
3. Verify Hermes supported CLI stream-JSON/session/tool event/cancellation interface.
4. Prove one text-driven Notepad action through VED-AI policy gateway and independent verifier.
5. Add voice after text vertical slice; target 10 consecutive full wake→STT→Hermes→action→verify→TTS→re-arm cycles.
6. Continue SQLCipher source-build, Playwright isolation, memory lifecycle and release gates.

## Non-negotiable rules
- VED-AI owns task state, policy, approvals, persistence, recovery and verification.
- Hermes owns agent loop/session/tool calling; do not duplicate.
- Manual provider selection only; no silent fallback/cloud transfer.
- No arbitrary model-generated shell/Python or unrestricted admin.
- Exact-action approval for sensitive operations; voice wake is not approval.
- Independent postcondition verification; no blind retry of non-idempotent actions.
- No plaintext DB fallback.
- No secrets in logs/prompts/memory.
- Do not invent Hermes endpoints/config keys; inspect installed version.
- No commit/push without explicit authorization.
- Keep Harness/Browserbase experiment isolated.

## Historical commands
```powershell
Set-Location D:\Ved-AI\Ved-AI
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\python.exe -m compileall -q src tools
git diff --check
```
Historical audit reported 95 passed + 15 subtests; rerun after changes rather than assuming.

## Codex archive
Reported at `C:\Users\LOQ\Downloads\CODEX_HISTORY.zip`, 3,234,991 bytes, 12 Nov 2026 9:31:17 AM. It was indexed but not extracted/processed. Preserve original and process read-only; prioritize 9 Nov `Recover Ved-AI repository` and two `Guardian review` sessions. Full ChatGPT export is also missing.

## Evidence labels
`VERIFIED`, `AUDIT-REPORTED`, `REPORTED`, `IMPLEMENTED_NOT_LIVE_VERIFIED`, `PROPOSED`, `EXPERIMENT`, `BLOCKED`, `UNKNOWN`. Never promote a status without reproducible evidence.
