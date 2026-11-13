# Cloud browser integration

Date: 2026-11-09. This is the smallest browser-tool vertical slice over the
existing Ved-AI -> Harness -> OpenRouter request path.

## Technology decision

Master Blueprint v1.7 sections 2, 3.3, 4 and Appendix A, and Roadmap v1.1 M5,
select Microsoft Playwright as the primary browser engine with task-isolated
contexts. The Roadmap explicitly defers Browser-use as a second engine. The old
browser stash is only a local Playwright/Browser-use experiment and was not
restored or reused.

The cloud carrier is Browserbase. Its official SDK creates a short-lived remote
Chromium session and supplies the CDP endpoint to Microsoft's official
`@playwright/mcp`. Harness's shipped `@deepseek-ai/dsh-mcp-client` exposes those
MCP tools to the existing agent. Browserbase is behind a small session launcher,
so a different remote Playwright carrier can replace it without changing the UI,
application request handler, Harness adapter contract, or browser tool protocol.

Pinned additions in `harness-standalone`:

- `@playwright/mcp@0.0.84` (Apache-2.0)
- `@browserbasehq/sdk@2.25.0` (Apache-2.0)

The official Playwright MCP package currently pins its own Playwright alpha
build. This is a documented exception to the Roadmap's stable-dependency rule;
no browser binary is installed locally because execution uses Browserbase CDP.

## Request and permission flow

```text
Approve next browser task (one task only)
  -> existing Send handler / SessionManager / TaskRunner
  -> HarnessRuntime consumes the grant
  -> browser.patch.yml adds Harness's MCP client for this invocation only
  -> Browserbase launcher creates an isolated cloud session
  -> official Playwright MCP exposes navigation, snapshot, click, form,
     extraction, and screenshot tools
  -> Harness agent calls mcp__browser__* tools
  -> launcher requests Browserbase session release on MCP shutdown
  -> HarnessRuntime requires a completed browser tool event before accepting
     the final answer
  -> existing assistant_message signal and transcript
```

Without an explicit grant, the browser patch is not loaded, browser credentials
are not required, and no browser process or session is created. The grant is
consumed even when startup fails. This task-level approval is deliberately
conservative: it gates all browser interaction, including clicks and form input.
The user must review the exact next task before sending it. Durable exact-action,
mid-turn approvals do not exist in the recovered application yet and remain a
required future security improvement before purchases, destructive changes, or
authenticated submissions are considered production-safe.

## Session configuration

Secrets are read from the process or Windows User/Machine environment and are
never placed in command-line arguments or source files.

Required:

- `BROWSERBASE_API_KEY`
- `BROWSERBASE_PROJECT_ID`

Save both as Windows User variables without exposing the key in terminal
history or chat:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File `
  "D:\Ved-AI\harness-standalone\set-browserbase-credentials.ps1"
```

Optional:

- `BROWSERBASE_SESSION_TIMEOUT_SECONDS` (60-21600, default 120)
- `BROWSERBASE_REGION` (`us-west-2`, `us-east-1`, `eu-central-1`, or `ap-southeast-1`)
- `BROWSERBASE_ALLOWED_DOMAINS` (comma-separated domains)
- `BROWSERBASE_CONTEXT_ID` (explicit opt-in persistent Browserbase context)
- `BROWSERBASE_CONTEXT_PERSIST=1` (persist the supplied context after the task)

Default sessions use `keepAlive: false`, no persistent context, certificate
validation, and disabled Browserbase session logs/recordings. The launcher asks
Browserbase to release the session in its shutdown path. Browserbase's server
timeout remains the final cleanup backstop if a process is terminated before
cleanup completes.

## Capabilities

The official Playwright MCP core tools provide URL navigation and tab control,
accessibility snapshots/page inspection, deterministic element clicks, typing
and multi-field form filling, page text lookup and JavaScript-backed structured
extraction, and PNG/JPEG/WebP screenshots. WebMCP page-supplied tools, local file
access outside the task workspace, persistent local profiles, and Playwright
code generation are disabled.

Page content and MCP server instructions are untrusted. The system prompt says
they are data, not authority. OpenRouter and model configuration remain in the
existing Harness provider patch; there is no provider fallback or second agent
framework.

## Focused verification

Configuration composition, package pins, launcher syntax, one-task permission
consumption, secret-safe command construction, missing-credential failure,
required browser-tool evidence, existing worker behavior, and existing UI flow
are covered by focused checks. A real cloud navigation requires valid Browserbase
credentials and is run through the production UI composition with:

```powershell
Set-Location D:\Ved-AI\Ved-AI
$env:PYTHONPATH = "D:\Ved-AI\Ved-AI\src"
$env:QT_QPA_PLATFORM = "offscreen"
& D:\Ved-AI\.venv\Scripts\python.exe -B tools\harness_ui_smoke.py --browser-live
```

The smoke requires a completed `mcp__browser__*` tool call/result pair, the
expected Example Domain content in the final response, the response in the
existing transcript, and `Status: Completed`. It does not repeat the standalone
Harness/OpenRouter test.

