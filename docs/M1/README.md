# M1 Desktop Shell & Application Core

This batch adds the PySide6 shell, UI/application-service boundary, background task
worker, session manager, task status controls, demo approval panel, and redacting
local diagnostics.

The application now uses the existing installed Harness runtime through a thin
adapter. OpenRouter configuration stays in `harness-standalone/openrouter.patch.yml`.
The existing QThread request flow, PySide6 layout, status controls, and transcript
remain. Browser automation is now an optional, separately approved overlay; it
is absent from ordinary conversation requests. Desktop, file, memory, and other
external automation remain disabled.
There is no automatic provider fallback. The original Ollama implementation is
retained for explicit dependency injection, and is not selected by the entry point.

## Install and run

```powershell
Set-Location D:\Ved-AI\Ved-AI
$env:PYTHONPATH = "D:\Ved-AI\Ved-AI\src"
& D:\Ved-AI\.venv\Scripts\python.exe -m ved_ai.main
```

The recovery verification environment is `D:\Ved-AI\.venv`. The original
`D:\Ved-AI\Ved-AI\.venv` has unrelated experimental dependency conflicts and
was preserved. Harness reuses the installed Node/package and requires
`OPENROUTER_API_KEY` in the process or Windows User/Machine environment.

## Validate

```powershell
Set-Location D:\Ved-AI\Ved-AI
$env:PYTHONPATH = "D:\Ved-AI\Ved-AI\src"
$env:QT_QPA_PLATFORM = "offscreen"
& D:\Ved-AI\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_harness_runtime.py -v
& D:\Ved-AI\.venv\Scripts\python.exe -B tools/harness_ui_smoke.py
```

The optional `tools/harness_ui_smoke.py --live` sends a real request through the
production composition and existing UI Send handler. It was verified to display
`Hello, I'm here to help.` and reach `Status: Completed`. Visible interactive
desktop operation was not tested; verification used real offscreen Qt widgets.
Harness calls have a 120-second adapter deadline. Stop terminates and reaps the
local runtime and suppresses late responses; upstream cancellation is not
guaranteed. Pause/Resume remain disabled. Closing retains the existing safe
worker-shutdown check.

See [the integration record](HARNESS_INTEGRATION.md) for files, decisions,
verification, and scope limits.

See [the recovery audit](../RECOVERY_AUDIT.md) for the full inventory and results.

See [the cloud browser record](../browser/CLOUD_BROWSER_INTEGRATION.md) for the
conditional Playwright/Browserbase capability and its permission boundary.
