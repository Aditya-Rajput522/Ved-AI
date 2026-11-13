# VED-AI — Next Tasks and Immediate Engineering Queue

**Priority:** Work from top to bottom.  
**First objective:** recover the real source-of-truth working tree before adding more features.

## P0 — Repository and workspace reconciliation (do first)

### Main repo
From PowerShell:

```powershell
Set-Location D:\Ved-AI\Ved-AI
git status --short --branch
git branch -avv
git log --oneline --decorate -20
git diff --stat
git diff --check
git ls-files
```

Also capture:
- `git status --porcelain=v1`
- Current commit hash.
- Local branches and upstream tracking.
- Staged diff and unstaged diff.
- Untracked files, excluding `.venv`, model caches, runtime data and large generated artifacts from the summary.
- `pyproject.toml`, lockfile and CI workflow contents.
- Test discovery and exact test command.

### Hermes checkout
Repeat inventory in `D:\Ved-AI\hermes-agent`:
- Status, branch, commit, upstream.
- Modified/untracked files.
- Whether Hermes source was modified or only configured.
- Installed Hermes version and supported gateway/session/STT integration contracts.

**Do not run `git reset`, `git clean`, checkout over modified files, or destructive cleanup. Do not commit or push.**

Deliverable: `REPOSITORY_RECONCILIATION.md` containing exact file inventory and remote/local divergence.

## P1 — Confirm current runtime and one vertical slice

Before implementing:
- Confirm the current approved runtime is Hermes (v1.8).
- Treat DeepSeek Harness as experimental unless an ADR explicitly selects it.
- Identify exact installed Hermes version and supported CLI/gateway/session API.
- Map one user request to one Hermes session request and one VED-AI task ID.
- Verify correlation ID, cancellation and tool event handling.
- Ensure every computer capability passes VED-AI policy gateway.

Target safe test:
1. User asks to open Notepad.
2. Hermes receives exactly one request.
3. Capability gateway authorizes a bounded action.
4. Desktop MCP opens Notepad.
5. Independent verifier confirms correct window.
6. VED-AI reports verified completion.

This is a text-driven integration test first; voice can be added after.

## P2 — Resolve provider architecture and provider status

- Inspect actual model/provider code and configuration.
- Confirm Ollama adapter and model ID.
- Confirm NVIDIA NIM integration, if any, using explicit selection only.
- Do not infer OpenRouter app integration from Continue connection.
- Repair malformed provider code only after locating exact current source and reproducing issue.
- Add provider contract tests and error classification.
- Verify credentials are retrieved from secure storage and never printed.
- Record Qwen3 4B benchmark on actual RTX 4050 / RAM environment.

## P3 — SQLCipher M2 decision

- Reproduce technical probe in controlled environment.
- Investigate pinned upstream SQLCipher source build/binding.
- Record hashes, provenance, licensing and notices.
- Test Windows CPython 3.13 x64, FTS5, WAL, encrypted round-trip, wrong-key rejection, backup/restore and recovery.
- Implement DPAPI-protected keys and separate `operator.db` / `memory.db`.
- No plaintext fallback.

## P4 — Browser/cloud browser vertical slice

- Verify Playwright installed/version and browser binary.
- Build one isolated BrowserContext per task.
- Add page limits, navigation timeouts, download quarantine and SSRF/local-network blocking.
- Treat page text and downloads as untrusted content.
- Verify results independently.
- Decide whether cloud browser is required. If retained, separate remote adapter and explicit data-transfer disclosure.
- Revisit DeepSeek Harness experiment only after comparing it with Hermes and confirming it does not duplicate orchestration.

## P5 — Voice reliability and end-to-end integration

- Resolve the two temp-directory ACL-blocked detector tests using a test-owned writable temp path.
- Calibrate “Hey Ved” threshold; `0.27` is not a production setting.
- Resolve stable microphone identity; do not hardcode device index 15.
- Verify wake pause/reset during recording and TTS.
- Verify VAD, max duration, transcript confidence and cancellation.
- Verify exactly-once Hermes submission.
- Verify serialized TTS, interruption and no overlap.
- Complete 10 consecutive live wake → command → response → re-arm cycles.
- Measure false accepts/rejects and latency.

## P6 — Desktop capability safety

- Freeze supported app matrix (candidate: Notepad, File Explorer, Calculator).
- Confirm process/window/control identity and foreground state.
- Add policy enforcement, emergency stop and independent postcondition checks.
- Use UIA/pywinauto only for demonstrated gaps in Desktop MCP.
- Test harmless files only; no destructive testing.

## P7 — Memory integration

- Inspect existing `src/ved_ai/infrastructure/memory.py`.
- Confirm persistence, search, update, delete, restart behavior.
- Integrate approved encryption, retention and deletion tombstones.
- Add provenance, confidence and sensitivity.
- Confirm no secret ingestion.
- Test JSONL export/import across model providers.
- Ensure backup restore does not resurrect deleted memory.

## P8 — M1 desktop workspace and startup

- Reconcile whether PySide6 UI exists locally.
- Keep Qt event loop responsive; use background workers.
- Add task/voice status, transcript, approvals, progress, error display and emergency stop.
- Implement service readiness, single-instance, start/stop/restart/status.
- Verify Windows login startup only after dependency readiness.
- Test actual login cycle where possible.

## P9 — M10 release gate

- Run full tests, integration, security, recovery, performance and compatibility.
- Run `compileall`, `git diff --check`.
- Run prompt-injection, SSRF, credential leakage, approval bypass, path traversal, duplicate side effect and crash tests.
- Produce SBOM, dependency/license/provenance report and notices.
- Installer/update signing and rollback.
- Do not enable updater before signature and rollback tests.

## Required final evidence bundle for each task

For each completed work package, retain:
- Date/time and environment.
- Commit/branch.
- Exact commands.
- Test output and exit codes.
- Files changed.
- Error/root cause/fix.
- Known limitations.
- Status label and evidence type.
- Whether change is local-only, committed, CI-verified or live hardware-verified.
