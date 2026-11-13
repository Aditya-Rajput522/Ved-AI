# VED-AI — Pending Tasks

## P0 — Preserve and reconcile repository (first)
Run read-only from PowerShell:
```powershell
Set-Location D:\Ved-AI\Ved-AI
git status --short --branch
git status --porcelain=v1
git branch -avv
git log --oneline --decorate -20
git diff --stat
git diff --cached --stat
git diff --check
git ls-files
```
Inventory untracked files; inspect outer repo and Hermes checkout separately. Preserve 90 staged, 11 unstaged and 40 untracked reported by audit. Record exact branch, commit, upstream, remotes, staged/unstaged diffs, lockfile and tests. Never reset/clean/overwrite/commit/push without authorization.

## P1 — Correct architecture drift
- Remove automatic ModelRouter fallback; implement explicit provider selection.
- Decide PySide6 MainWindow vs Hermes Desktop Launcher authority.
- Keep Harness/Browserbase experimental.
- Ensure every tool side effect passes capability/policy gateway.

## P2 — Hermes text vertical slice
Inspect actual Hermes version/CLI stream-JSON contract. One task ID/correlation ID → exactly one Hermes request → bounded Desktop MCP Notepad action → independent window verification → durable result. Test cancellation/tool events.

## P3 — Provider validation
Inspect Ollama/NIM adapters; manual selection; secure credential retrieval; provider contract/error tests; benchmark Qwen3 4B. Do not infer app OpenRouter from Continue.

## P4 — SQLCipher / persistence
Pinned reproducible upstream source build, hash, provenance, licenses/notices, Windows CPython 3.13 CI; encrypted roundtrip, wrong key, FTS5, WAL, backup/restore; DPAPI key lifecycle; `operator.db` and `memory.db`; no plaintext fallback.

## P5 — Playwright browser
Isolated BrowserContext per task, page/navigation limits, SSRF/local-network blocking, download quarantine, untrusted-content boundary, independent verification. Cloud browser only as separate adapter with data-transfer disclosure.

## P6 — Voice acceptance
Fix two temp ACL-blocked tests; calibrate threshold (`0.27` is temporary); stable mic identity (not device index 15); VAD/clip limits/confidence/cancellation; exactly-once Hermes submission; TTS no overlap/interruption/echo prevention; 10 consecutive live cycles from wake to re-arm; measure latency/false accepts/rejects.

## P7 — Desktop safety
Freeze app matrix; UIA identity/foreground checks; approval dialog for R2/R3; emergency stop; postcondition verification; UIA/pywinauto only for gaps.

## P8 — Memory
Verify restart/search/update/delete; encryption/retention/tombstones; provenance/confidence/sensitivity; no secrets; JSONL export/import; backup must not resurrect deleted memory.

## P9 — UI/startup
Resolve UI authority; responsive Qt background workers; task/voice status/transcript/approvals/progress/errors/stop; service readiness/single-instance/start-stop-restart; login startup test.

## P10 — Release
Regression, integration, security, performance, recovery, compatibility; prompt injection, SSRF, secret leakage, approval bypass, path traversal, duplicate side effects, crash tests; SBOM/license/provenance; signed installer/update and rollback.

## Completion evidence
Date/environment, branch/commit, commands/exit codes, test output, files changed, root cause/fix, limitations, status label, and local-only/committed/CI/hardware evidence.
