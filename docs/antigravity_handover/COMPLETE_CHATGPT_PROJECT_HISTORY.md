# VED-AI — Complete Available ChatGPT Project History
**Snapshot:** 12 November 2026. **Scope:** accessible project summaries, saved Library documents and pasted local audit records; not a complete account export.

## Accessible conversation coverage
Nine named workstreams are represented in the available project context:
1. Product Vision & Strategy
2. Core Architecture Development
3. Personal Memory System
4. Desktop Automation
5. Voice Assistant Development
6. MVP Integration Testing
7. AI Assistant Blueprint Management
8. Cloud Browser Agent
9. AI Assistant & Browser

The 12 November migration/recovery discussions are also available. The interface does not expose a complete thread inventory or every raw turn. **Exact total conversation count is unavailable.** These nine are named workstreams represented by summaries, not a verified total.

## Product origin
VED-AI evolved from the AI Computer Operator idea: a Windows-first personal AI that accepts outcome-level instructions, plans bounded tasks, operates browser/desktop/file capabilities, communicates by voice/text, maintains user-approved memory and verifies side effects. It is not merely a chatbot, macro, voice assistant or LLM wrapper. Initial users are individuals and students; adjacent users are productivity-focused Windows users and developers. Low initial budget and open-source reuse are core constraints.

## Planning and architecture
Early design established a local-first modular monolith, ports-and-adapters, replaceable providers and central VED-AI authority for task state, policy, approvals, persistence, recovery and verification. Master Blueprint v1.7 and Roadmap v1.1 were historical approved baselines. Master Blueprint v1.8 and Roadmap v1.2 (11 Nov) are current authorities.

## Cloud Browser Agent workstream (9 Nov)
A rapid 2–3 day prototype explored DeepSeek Harness, manually selected OpenRouter model, Browserbase/cloud browser, Playwright MCP/remote CDP and the existing VED-AI/PySide6 identity. A later integration report says Browserbase authentication/session launcher worked, but the application did not receive Playwright MCP tools; expected namespace `mcp__browser__*`. Browser Use Cloud via remote CDP/WebSocket was also explored. Browser Use v0.13.14 later retrieved a STOXRA page title/text experimentally; robust agent execution was not established. This remains experimental. v1.8 selects Hermes Agent and local Playwright; do not silently replace that architecture.

Missing: full Cloud Browser chat transcript, screenshots, all commands, remote CDP configuration and exact DeepSeek Harness upstream URL/commit.

## Desktop Automation
Approved adapter is Desktop MCP behind the VED-AI capability/policy gateway; UIA/pywinauto only for demonstrated gaps. The 12 Nov pasted audit reports `integrations/desktop/desktop_mcp.py`, 29 tools, allowlist Notepad/Calculator/Chrome/Explorer/Paint/Settings, UIA window checks, emergency-stop file `VED_AI_EMERGENCY_STOP`, and read-only terminal diagnostics `whoami`, `tasklist`, `where`, `ver`, `echo` with `shell=False`. Hermes-driven Notepad, Calculator and Chrome operations reportedly verified on 11 Nov. Earlier evidence only showed Notepad typing `ADITYA`; do not overgeneralize.

## Voice Assistant
Reported stack: WASAPI/MME audio capture; Realtek Array and OnePlus Nord Buds 4 probes; openWakeWord 0.6.0 custom ONNX `models/wakeword/hey_ved.onnx`; Faster-Whisper 1.2.1 (tiny initially); bridge `tools/hermes_local_stt.py`; serialized pyttsx3/Windows SAPI worker; wake service `tools/ved_ai_wake_service.py`; startup helper `tools/ved_ai_service.ps1`. Historical Realtek WASAPI index 15 is not stable. 12 Nov audit reports component tests and audio probes pass, but full physical wake→STT→Hermes→desktop→verify→TTS→re-arm was not accepted.

## Personal Memory
Design separates `operator.db` (task/audit journal) from `memory.db` (user-approved personal memory, SQLite/FTS5). Reported local implementation: CRUD, fuzzy search, dedupe, credential rejection. Encryption lifecycle, retention, deletion tombstones, backup/restore and full app integration remain incomplete.

## Models and coding tools
VS Code, Git/GitHub, Python 3.13 x64, `uv`, Continue, OpenRouter, Cohere North Mini Code, Ollama/Qwen3 4B, NVIDIA NIM, Codex and Claude Code discussions. Continue/OpenRouter test returned `VEDAI_CONNECTION_OK`; this proves coding-agent connectivity only. 12 Nov local audit reports Ollama models qwen3:4b, qwen2.5:7b, qwen2.5:3b and NVIDIA NIM HTTP 200 stream/non-stream probes via Windows Credential Manager. Codex was used for focused implementation/debugging. Claude Code was explored, not established as VED-AI runtime.

## GitHub/recovery
Private repo `Aditya-Rajput522/Ved-AI`. PR #1 merged to main at `996308e39063a1b6cee8afdb2d49a4cbbe70575d`; M0 CI reported green. 11 Nov remote inspection showed M0-only baseline (`pyproject.toml dependencies=[]`, `src/ved_ai` only `__init__.py`, tests only `test_project_baseline.py`; no remote `feat/m1-desktop-shell`). 12 Nov pasted local audit reports nested repo `D:\Ved-AI\Ved-AI`, branch `fix/repository-recovery`, 90 staged files (+8,410/-4), 11 unstaged (+1,269/-103), 40 untracked. These local changes are not thereby pushed to GitHub.

## 12 November pasted read-only audit
Reported Windows 11 / CPython 3.13.2 x64; `pytest tests -q`: 95 passed, 15 subtests passed (10s); compileall exit 0; `git diff --check` exit 0; diagnostics READY; audio probes PASS; Ollama PID 30272; wake service PID 20292; NIM HTTP 200; Desktop MCP 29 tools; Hermes desktop actions; memory CRUD/search/dedupe/credential rejection. It also found architectural drift: ModelRouter heuristic routing/automatic fallback (forbidden by v1.8) and `src/ved_ai/main.py` launching Hermes Desktop by default unless `VED_AI_LEGACY_UI=1`. These are pasted audit claims, not independently rerun by this ChatGPT runtime.

## Codex archive
Reported path `C:\Users\LOQ\Downloads\CODEX_HISTORY.zip`, size 3,234,991 bytes, timestamp 12 Nov 2026 9:31:17 AM. Read-only index inspection listed six sessions:
- `019cf2c1-7c1d-7103-b9f8-2039726f9d6c` Create React Node to-do app (15 Mar)
- `019d07d1-c663-7cc1-acc9-c4db5fb86a14` Build Stoxra Windows voice bot (19 Mar)
- `019fb2b0-3158-7041-a23c-7272d7e91026` Develop banking and student systems (30 Jul)
- `01a1c0df-dd23-74a2-a381-aa1f08072a03` Recover Ved-AI repository (9 Nov)
- `01a1c10c-7122-7bf0-a345-053a2d62681d` Guardian review (9 Nov)
- `01a1c11e-57b1-7cf3-b03a-966021fdcb2c` Guardian review (9 Nov)

Archive bytes were not available here and the sessions were not extracted/synthesized.

## Missing sources
Complete ChatGPT `conversations.json`; raw turn-by-turn chats; raw Codex archive; full Cloud Browser screenshots/transcript/CDP settings; live GitHub and local Windows workspace; exact Harness upstream URL/commit; original Word progress reports.
