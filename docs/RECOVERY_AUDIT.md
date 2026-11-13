# Repository recovery audit

Date: 2026-11-09 (Asia/Calcutta). Scope: repositories already under `D:\Ved-AI`.
No remote history was fetched and no framework integration was performed.

## Initial state

Git status and diff were run before changes in both repositories. Both tracked
working trees had empty diffs and no modified or deleted tracked files.

| Location | Initial branch / HEAD | Initial untracked work |
|---|---|---|
| `D:\Ved-AI` | `chore/m0-project-baseline` / `28f28af` | Nested `Ved-AI/` repository and all 13 files in `ved_ai_m1_batch/` |
| `D:\Ved-AI\Ved-AI` | `backup/pre-harness-reboot` / `996308e` | `HARNESS_INTEGRATION_AUDIT.md` |

The nested repository had two intact stashes:

- `34bb195c40167a29b0e57ebe398fa5365d3e13c6`: M1 work before harness reboot.
- `c75900ebe851f8acc1a44493aafae0c882481a21`: WIP browser experiments before M1.

Branches, reflogs, stashes, tracked trees, and `git fsck --full --no-reflogs`
were inspected. The older stash is reported as dangling when reflogs are
excluded, but remains reachable through the stash reflog. No object corruption
was reported. Neither stash was applied, popped, or dropped.

Recovery changes are on `fix/repository-recovery` in the nested repository,
uncommitted and unstaged. HEAD remains `996308e`.

## Structure and capabilities

```text
D:\Ved-AI\                         outer M0 repository, source unchanged
  .github/                         CI and dependency bot
  docs/{M0,dependencies}/          baseline records
  src/ved_ai/__init__.py           version-only package
  tests/test_project_baseline.py   one baseline test
  tools/sqlcipher_probe.py         optional compatibility probe
  pyproject.toml, uv.lock          empty M0 runtime dependencies
  .venv/                          separate verification environment
  Ved-AI/                         nested repository, recovery target
    .github/, docs/, tests/, tools/
    src/ved_ai/main.py             recovered PySide6 entry point
    src/ved_ai/application/        SessionManager and Ollama TaskRunner
    src/ved_ai/domain/             TaskStatus and TaskResult
    src/ved_ai/infrastructure/     logging redaction
    src/ved_ai/ui/                 existing MainWindow
    integrations/harness/         empty adapter/docs/tests directory skeleton
    .venv/                        original experimental environment, unchanged
    HARNESS_INTEGRATION_AUDIT.md   pre-existing untracked prompt, unchanged
  ved_ai_m1_batch/                 all 13 original files unchanged
    docs/M1/README.md
    pyproject.toml                 PySide6 dependency, no lockfile
    src/ved_ai/                    ten source/package files
    tests/test_m1_contracts.py
```

Source, metadata, tests, CI, documentation, and local Git history were inspected.
Generated environments, caches, and bytecode were treated separately from
source. Stashed source was used for recovery, rather than cached bytecode.
No AGENTS.md files were found under the workspace.

- **Ollama:** recovered from the newer stash, directly embedded in TaskRunner.
  Uses the existing `qwen3:4b` model, JSON output, and one user message per call.
  There is no provider interface, conversation persistence, configurable model
  selector, or tool execution. The M1 README incorrectly still described the
  older simulated implementation; that description is corrected.
- **OpenRouter:** no application implementation, configuration, provider class,
  or tests were found in available source or stashes. The audit prompt mentions
  it; that does not establish an implementation. No provider was invented.
- **Provider policy:** existing Ollama/model selection was retained. No retry
  cascade, cloud fallback, or automatic switching was added.
- **Task Engine:** no separate Task Engine implementation was found in available
  source/history. The untracked `ved_ai_m1_batch` has an older simulated
  TaskRunner with a sleep loop and cooperative pause/resume. The recovered app
  has one Ollama TaskRunner and one SessionManager. These are alternate snapshots,
  not two live engines. The original batch was retained without merging its
  demo loop into the application.
- **Unused framework dependency:** active source did not use LangChain despite
  declaring langchain-ollama. The manifest now declares the directly imported
  Ollama SDK, and unused dependencies were pruned from the lockfile.
- **Browser experiments:** the older stash holds `tools/test_browser_agent.py`
  and `tools/test_playwright.py`, plus manifests. These are manual browser/network
  probes, not unittest suites or application integrations. The agent probe
  catches errors without a failing process exit and attempts to close the browser
  after leaving its Playwright context. They remain stashed, unexecuted.

## Repair batches and results

| Batch | Confirmed issue / change | Tests immediately afterward |
|---|---|---|
| 1 | Restored 14 missing application, metadata, documentation, and test files byte-for-byte from M1 stash before fixes | Nested 2/2; outer 1/1; original demo 1/1 |
| 2 | Double-escaped regex/replacement leaked ordinary token/password fields; fixed with regression coverage | Nested 4/4 |
| 3 | Non-string JSON answers displayed as text; no HTTP timeout; cancellation errors became failures; shutdown did not report a live worker | Nested 13/13 |
| 4 | Status messages/demo approval enabled Send during inference; rejected input was lost; close accepted a live worker | Nested 21/21 |
| 5 | Manifest declared indirect LangChain dependency rather than directly imported SDK; corrected manifest and lock | Nested 21/21; separate environment verified |
| 6 | Recovered source failed existing import/format checks; applied Ruff 0.17.4 | Nested 21/21; lint and format pass |

The layout, branding, widgets, PySide6 framework, session boundary, worker model,
and domain contracts remain. Pause/Resume stay in the layout but are disabled
because recovered inference cannot pause. No source files were deleted. The
original batch, audit prompt, outer source, original environment, and both
stashes were preserved. Stashed editor configuration was not restored.

## Changed files

Paths are relative to `D:\Ved-AI\Ved-AI`. Restored files are untracked unless
they already existed in the M0 baseline.

| Files | Change |
|---|---|
| `pyproject.toml`, `uv.lock` | Restored runtime metadata; direct Ollama SDK and PySide6; 19 locked packages including virtual project |
| `src/ved_ai/__init__.py` | Restored description; version unchanged; formatting |
| `src/ved_ai/application/__init__.py` | Restored empty package initializer |
| `src/ved_ai/application/session_manager.py` | Restored runner/session; validation, HTTP timeout, cancellation status, status messaging, shutdown result, formatting |
| `src/ved_ai/domain/__init__.py`, `src/ved_ai/domain/task.py` | Restored contracts and initializer; formatting only afterward |
| `src/ved_ai/infrastructure/__init__.py`, `src/ved_ai/infrastructure/diagnostics.py` | Restored logging/package; redaction repair and formatting |
| `src/ved_ai/main.py` | Restored entry point; import formatting |
| `src/ved_ai/ui/__init__.py`, `src/ved_ai/ui/main_window.py` | Restored UI; busy/input/close repairs, disabled unsupported pause/resume, formatting |
| `tests/test_m1_contracts.py` | Original contract test restored unchanged |
| `tests/test_diagnostics.py` | New redaction regression tests |
| `tests/test_session_manager.py` | New response, timeout, cancellation, shutdown tests |
| `tests/test_main_window.py` | New offscreen UI and real QThread tests with mocked inference |
| `docs/M1/README.md` | Restored and corrected to current behavior/run commands |
| `docs/dependencies/README.md` | Recorded restored runtime, local metadata, and review limits |
| `docs/RECOVERY_AUDIT.md` | This report |

## Dependencies

Python 3.13.17 satisfies `>=3.13,<3.14`. The recovered runtime locks Ollama 0.6.3
and PySide6 6.12.0. The corrected lock has 19 packages including the project,
versus 43 in the restored lock. Separate `D:\Ved-AI\.venv` was created offline
from this lock using existing cache, with 18 installed distributions.
`uv pip check` reports all installed packages compatible. All application
modules import. Dependency metadata and review limits are recorded in
[the dependency register](dependencies/README.md).

The original `D:\Ved-AI\Ved-AI\.venv` has 128 installed distributions and eight
incompatibilities. It was not synchronized, upgraded, or pruned:

| Installed consumer | Required | Installed |
|---|---|---|
| browser-harness | websockets ==15.0.1 | 17.4 |
| google-genai | tenacity >=8.2.3,<9.2.0 | 9.2.1 |
| google-genai | websockets >=13.0.0,<17.0 | 17.4 |
| browser-use | anyio ==4.12.1 | 4.16.0 |
| browser-use | ollama ==0.6.1 | 0.6.3 |
| browser-use | pydantic ==2.13.5 | 2.14.3 |
| browser-use | requests ==2.33.0 | 2.34.2 |
| browser-use | typing-extensions ==4.15.0 | 4.16.0 |

sqlcipher3 is absent in both environments. It remains an optional M0 probe,
not an application import or runtime dependency. Its encryption probe was not
validated, and no binding was installed for recovery.

## Verification and limits

- All 17 Python source files initially present passed in-memory syntax checks.
  Python source in both stashes also compiled without syntax errors.
- Baseline tests passed before writes in all three trees. Each repair batch
  reran the active repository's full existing unittest suite.
- Recovered suite: 21 tests pass using real Qt objects and a real QThread with
  mocked Ollama calls, including error/stop paths.
- Offscreen window show/close passed with the original Unicode title/placeholder.
  A visible interactive desktop session was not exercised.
- Compilation, imports, locked dependency verification, Ruff 0.17.4 lint/format,
  and Git whitespace checks were run. Windows sandbox permissions initially
  blocked old bytecode replacement and Ruff atomic writes; approved reruns
  completed. No source syntax error was found.
- Live Ollama service/model availability and actual model output were not tested.
  No real inference, browser task, or external automation was run.
- Stop suppresses a late answer but does not interrupt an in-flight request.
  The 30-second HTTP timeout is not a total wall-clock deadline. Closing waits
  up to 10 seconds and is ignored if a worker remains active; a later close can
  succeed once the request finishes.
- Pause/Resume and manual provider/model selection settings remain absent.
  OpenRouter remains absent. These were not filled by new feature work.
- The original demo batch retains its original redaction/formatting defects;
  it is an unchanged recovery artifact, not the recovered application.
- The outer repository remains an older baseline. Run the desktop application
  from the nested repository using [the M1 commands](M1/README.md).
- Dependency provenance/license adoption review and optional SQLCipher
  compatibility remain outstanding; tests do not establish those approvals.

This is a recovered, tested desktop source baseline, not verification of the
complete provider/automation roadmap.
