# VED-AI — Implementation Status (12 November 2026)

**Evidence note:** Latest facts below are from a pasted local read-only audit, not independently rerun by this ChatGPT runtime.

## Git state
Remote M0 baseline: PR #1 merge `996308e39063a1b6cee8afdb2d49a4cbbe70575d`. 11 Nov remote inspection found `pyproject.toml dependencies=[]`, `src/ved_ai` only `__init__.py`, tests only `test_project_baseline.py`; no remote `feat/m1-desktop-shell`.

12 Nov local audit:
- Outer `D:\Ved-AI`, branch `chore/m0-project-baseline`, commit `28f28af`, 8 behind origin.
- Nested `D:\Ved-AI\Ved-AI`, branch `fix/repository-recovery`, base `996308e`.
- 90 staged files (+8,410/-4), 11 unstaged (+1,269/-103), 40 untracked.
- Hermes checkout `D:\Ved-AI\hermes-agent`, main `865dc92021`.
- Hermes modified: `agent/secret_sources/registry.py`, `hermes_cli/config_defaults.py`; untracked `agent/secret_sources/windows_credential.py`.
- Runtime data: `config.yaml`, `state.db` 4.6 MB, `kanban.db`, `memory.db`, model caches.

## Latest audit-reported checks
| Check | Result |
|---|---|
| `..venv\Scripts\python.exe -m pytest tests -q` | 95 passed, 15 subtests passed, 10s |
| `..venv\Scripts\python.exe -m compileall -q src tools` | exit 0 |
| `git diff --check` | exit 0 |
| `tools/ved_ai_diagnostics.py` | READY: Hermes storage, NVIDIA credentials, Ollama, wake service |
| `tools/probe_audio_devices.py` | PASS: Realtek Array and OnePlus Nord Buds 4 capture; speaker/headphone output |
| Ollama | PID 30272; qwen3:4b, qwen2.5:7b, qwen2.5:3b; Qwen3 JSON output on RTX 4050 CUDA |
| NVIDIA NIM | HTTP 200 stream/non-stream; Credential Manager; dead proxy `127.0.0.1:9` bypassed |
| Wake service | PID 20292 |

## Component status
| Component | Status |
|---|---|
| Product requirements / v1.8 architecture / v1.2 roadmap | Approved |
| M0 | Verified remote |
| M1 PySide6 shell/core | Partial; entry point drift |
| Ollama runtime | Audit-reported verified local |
| NVIDIA NIM | Audit-reported HTTP 200; full agent path needs test |
| OpenRouter app provider | Incomplete/unverified; Continue connection is separate |
| ModelRouter | Implemented but noncompliant: heuristics/auto-fallback |
| Hermes Agent | Audit-reported CLI stream-JSON integration |
| Desktop MCP | Audit-reported 29 tools, allowlist/UIA/emergency stop |
| Desktop live actions | Audit-reported Notepad/Calculator/Chrome |
| Playwright native adapter | Partial/incomplete |
| Harness/Browserbase | Experimental |
| File/document ops | Partial/unknown |
| Personal memory | Audit-reported SQLite CRUD/search/dedupe/credential rejection |
| Encryption/retention | Incomplete; SQLCipher gate open |
| Wake word | Implemented; physical acceptance unresolved |
| STT | Fixture support reported; noisy live command not accepted |
| TTS | Serialized worker and cancellation/interruption contracts reported verified |
| Full voice loop | Not verified |
| SQLCipher | No-go candidate |
| M10 packaging/release | Not started as release gate |

## Historical test runs — do not add
- 12 Nov audit: 95 passed +15 subtests.
- Earlier regression: 77 passed, 15 skipped.
- Earlier baseline: 70 passed +15 subtests.
- Focused voice/wake: 11 passed; 2 tests ACL-blocked (not passes).
- Other verification audits mention 72/74/88/94-test runs; inspect raw audit docs for exact run context.

## Key source paths reported
`src/ved_ai/infrastructure/ollama_runtime.py`, `memory.py`, `voice.py`, `wake_word.py`, `diagnostics.py`, `health.py`, `src/ved_ai/main.py`, `src/ved_ai/infrastructure/harness_runtime.py`, `integrations/desktop/desktop_mcp.py`, `integrations/browser/browserbase_playwright_mcp.mjs`, `tools/ved_ai_wake_service.py`, `tools/ved_ai_service.ps1`, `tools/ved_ai_diagnostics.py`, `tools/probe_audio_devices.py`, `tools/verify_nvidia_nim.py`, `tools/hermes_local_stt.py`, `models/wakeword/hey_ved.onnx`.

## Release blockers
Reconcile Git; align provider policy; decide UI authority; finish durable task journal/approvals; SQLCipher source build; Playwright isolation; memory encryption/deletion/export; 10-cycle physical voice acceptance; desktop app matrix and verifier; startup/recovery; M10 security/performance/packaging.
