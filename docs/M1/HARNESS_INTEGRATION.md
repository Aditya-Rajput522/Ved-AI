# M1 Harness integration record

Date: 2026-11-09. Scope: the existing conversation vertical slice only.

## Decision and architecture

The owner explicitly selected Harness/OpenRouter for this milestone. Master
Blueprint v1.7 sections 3.1, 3.2, 3.3, 3.7-3.9 and Appendix A were read. The
Blueprint and Roadmap remain unchanged. The explicit selection replaces the
application's local Ollama default for this milestone; there is no implicit
cloud fallback or runtime/provider selection cascade.

```text
MainWindow Send/Enter
  -> SessionManager.submit_instruction
  -> existing TaskRunner QThread
  -> AgentRuntime.respond (application-owned protocol)
  -> HarnessRuntime (official CLI over stdin/stdout)
  -> installed Harness headless profile + existing OpenRouter patch
  -> OpenRouter
  -> completed terminal event / UTF-8 assistant text
  -> reply_ready -> assistant_message -> existing transcript
```

The entry point's `create_session_manager()` injects Harness. Replacing that
dependency does not require rewriting the UI or request lifecycle. The original
Ollama request, JSON validation, and model configuration were moved intact into
`OllamaRuntime` and remain covered by the existing regression tests. No custom
LLM provider or second agent framework was created.

## Boundaries retained

- `ui/main_window.py`, domain task/status contracts, diagnostics, Python dependency
  manifest, lockfile, standalone installation/configuration, and existing data
  were not changed. The original Qt signals and worker lifecycle remain.
- Only the explicitly submitted instruction is sent. No automatic memory,
  settings, transcript, project files, or task-history export is introduced.
- The available source has no implemented canonical memory DB, operational
  journal, permission service, or persistent settings store. Their planned
  responsibilities remain application-owned; this milestone does not claim to
  implement or validate those future systems.
- OpenRouter endpoint/model/auth configuration remains inside the existing
  Harness patch. The adapter only forwards the named environment credential,
  including Windows User/Machine environment lookup for an already-running IDE.
  Credentials and raw provider diagnostics are not forwarded to UI errors/logs.
- Provider retries remain disabled by the existing configuration. No automatic
  provider switching is added. HTTP, IPC servers, and new dependencies are not added.
- The proven configuration keeps automation tools disabled. Invocation explicitly
  uses read-only permission mode and rejects requests for approval. The additional
  patch sets Ved-AI identity only; no tool execution is enabled behind Ved-AI's UI.
- Each request uses its own temporary Harness home/workspace. Only this newly
  created scratch directory is cleaned up. Existing standalone sessions, user
  data, settings, and history are never opened, migrated, or deleted. This avoids
  adding persistent raw conversation logs. Request context remains stateless,
  matching the prior single-message Ollama behavior; the UI transcript is retained.
- Stop/timeout kills and reaps the local subprocess. No remote request cancellation
  guarantee is claimed. Model responses remain untrusted display text.

## Files

All paths are relative to `D:\Ved-AI\Ved-AI`.

| Path | Change |
|---|---|
| `src/ved_ai/domain/agent_runtime.py` | New replaceable runtime protocol and safe error types |
| `src/ved_ai/infrastructure/harness_runtime.py` | New subprocess transport, environment wiring, deadlines, cancellation, response/error validation |
| `src/ved_ai/infrastructure/ollama_runtime.py` | Existing Ollama implementation relocated intact for explicit injection |
| `src/ved_ai/application/session_manager.py` | Existing worker delegates to injected runtime; signals and controls retained |
| `src/ved_ai/main.py` | Production composition selects Harness |
| `integrations/harness/ved-ai.patch.yml` | Ved-AI identity patch; no provider configuration |
| `tests/test_harness_runtime.py` | Focused initialization, protocol, safe errors, timeout, cancellation, and actual local child cleanup checks |
| `tests/test_session_manager.py` | Existing local-model regression coverage updated for explicit injection |
| `tests/test_main_window.py` | Existing UI regressions updated for explicit injection |
| `tools/harness_ui_smoke.py` | Opt-in real request through production composition and UI Send handler |
| `docs/M1/README.md` | Current run and focused verification instructions |
| `docs/M1/HARNESS_INTEGRATION.md` | This implementation/decision record |

## Verification

- Adapter initialization passes without installation, network, or model requests.
- Focused adapter, worker, and UI tests pass, including mocked provider failures
  and real local child processes reaped on Stop/deadline.
- One real application request used the production composition, actual QThread,
  existing Send button handler, official Harness runtime, and configured OpenRouter
  model `liquid/lfm-3-1.7b:free`. Returned text: `Hello, I'm here to help.`
- The response appeared in the existing transcript; UI status was `Completed`,
  errors were empty, and the verification process exited 0.
- No standalone installation/research/API tests were repeated for implementation.
  No lengthy full-suite run was performed.
- Ruff checks cover only the changed Python files. Preservation hashes cover
  prior workspace files and the normative Blueprint/Roadmap. Existing stashes,
  HEAD, branch, and unrelated uncommitted work remain intact; nothing was committed.

## Launch

```powershell
Set-Location D:\Ved-AI\Ved-AI
$env:PYTHONPATH = "D:\Ved-AI\Ved-AI\src"
& D:\Ved-AI\.venv\Scripts\python.exe -m ved_ai.main
```

Focused live verification (one real request, explicitly opt-in):

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
& D:\Ved-AI\.venv\Scripts\python.exe -B tools/harness_ui_smoke.py --live
```

No current integration blocker. The free upstream can rate-limit future calls;
that becomes a safe application error. Pause/resume, durable conversation context,
canonical memory/history/policy implementations, packaging, and automation remain
outside this milestone. This development setup reuses the sibling standalone
installation rather than a bundled production deployment.
