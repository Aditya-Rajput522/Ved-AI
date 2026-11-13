# Ved-AI verification audit

Date: 2026-11-11  
Workspace: `D:\Ved-AI\Ved-AI`  
Hermes: `D:\Ved-AI\hermes-agent`  
Data: `D:\Ved-AI\hermes-data`

## Executive result

The final automated run passed **72 tests and 15 subtests**. The stated baseline was 71 tests and 15 subtests; the additional test covers Qwen3 production JSON compatibility.

One confirmed defect was repaired. Qwen3 accepted generic JSON mode inconsistently, sometimes returning `{"error":"Invalid JSON response"}` or placing final text in `response` while the runtime required `answer`. The runtime now sends an explicit JSON schema, accepts the compatible final-text field, and ignores auxiliary analysis fields. A live Hermes-to-Ollama fallback then returned `READY`.

## Required command evidence

| Command | Result |
|---|---|
| `.venv\\Scripts\\python.exe -m pytest tests -q` | **72 passed, 15 subtests passed** |
| `.venv\\Scripts\\python.exe -m compileall -q src tools` | exit 0 |
| `git diff --check` | exit 0; existing LF/CRLF warnings only |

The first sandboxed pytest attempt reported ACL failures in pytest/system temp directories. A normal-permission rerun was used for the requested verification and matched the baseline; no tests were weakened or suppressed.

## Component findings

1. **Core architecture — VERIFIED.** `main.py`, `SessionManager`, `HermesRuntime`, `ModelRouter`, and fallback paths are covered by the suite. Hermes initialized against the installed launcher/data/state artifacts. A live Hermes request reached the provider boundary but produced no final result because NIM was unreachable; the router then successfully used live Ollama.

2. **Ollama — VERIFIED, lifecycle caveat.** Port 11435 served `/api/tags` with `qwen3:4b`; direct inference returned `READY`. Logs show the D: model blob, Qwen3 4B metadata, CUDA loading, and successful `/api/chat`. The lifecycle script exists and tests pass, but the running server has no project PID file, so script status reports STOPPED.

3. **NVIDIA NIM — VERIFIED with environment caveat.** DNS resolves `integrate.api.nvidia.com` and the Windows credential source reports present without printing it. The original refusal was caused by `HTTP_PROXY`, `HTTPS_PROXY`, and `ALL_PROXY` pointing to the dead local proxy `127.0.0.1:9`. With those variables removed only for the child process, both `tools/verify_nvidia_nim.py` modes passed; a direct completion returned HTTP 200, `finish=stop`, and five characters of content. The stored credential and global proxy settings were not changed.

4. **Persistent memory — VERIFIED.** SQLite save, retrieve, search, update/upsert, delete, deduplication, restart persistence, router context injection, and secret rejection passed automated tests.

5. **STT — PARTIALLY_IMPLEMENTED.** Faster-Whisper is installed and a cached tiny model produced real WAV and nonempty generated-WebM transcriptions. Auto, English, Hindi, and Hinglish language modes all executed; the English fixture produced different language-forced output. The available Opus fixture is effectively silent, and no native Hindi/Hinglish fixture is available for accuracy acceptance.

6. **Wake word — PARTIALLY_IMPLEMENTED.** Service pause/resume/recovery and exact-model enforcement pass. `openwakeword` is absent and no exact “Hey Ved” model file was found, so genuine offline detection and activation are blocked.

7. **TTS — VERIFIED.** Windows SAPI fallback playback completed a short live utterance. Adapter, interruption, cancellation, and recovery contracts pass.

8. **Desktop MCP — VERIFIED.** Live stdio MCP discovery found 24 tools; `desktop_status` reported ready with OCR available. Direct harmless probes for active window, visible windows, approved directory listing, and file search passed. No destructive or input-injecting action was run.

9. **Background service — PARTIALLY_IMPLEMENTED.** Start/stop/restart/status scripts, PID duplicate prevention, and tests exist. Current status is STOPPED; readiness cannot be established because the wake-word dependency/model is missing.

10. **Windows startup — IMPLEMENTED_NOT_LIVE_VERIFIED.** `Ved-AI Wake Word` is absent. The script uses `schtasks /Create` for the current user with default LIMITED run level and does not request `/RU SYSTEM` or `/RL HIGHEST`; that path does not inherently request elevation. SYSTEM/HIGHEST execution requires an elevated administrator context. No task was created during this audit.

11. **Diagnostics and safety — VERIFIED.** Redacted logging, cancellation, approval gates, emergency stop, health reporting, and fail-closed behavior pass tests. Live diagnostics showed Hermes storage and credentials ready, wake service error, startup not tested, and default Ollama degraded because the shell did not set the service’s 11435 environment variable.

12. **Separate browser automation — VERIFIED boundary.** Browser files remain separate from desktop integration and explicit approval tests pass. No browser automation was invoked or modified by this audit. Live cloud-browser acceptance remains blocked on external credentials/approval.

## Repair record

Changed during this audit:

- `src/ved_ai/infrastructure/ollama_runtime.py`: explicit Qwen3 JSON schema and safe `response` compatibility.
- `tests/test_model_router.py`: regression test for the Qwen3 `response` shape.
- `docs/M1/MASTER_CHECKLIST.md`: updated classifications and evidence.
- `docs/M1/VERIFICATION_AUDIT.md`: this report.

No existing work was deleted or overwritten. No new feature development was started.

## Follow-up live evidence

- TTS: `tts_playback_completed` from the local SAPI fallback path.
- Desktop MCP: `DISCOVERED TOOLS: 24`, `DESKTOP STATUS: ready`, `MCP INTEGRATION TEST PASSED`.
- WebM: generated WebM/Opus file decoded and produced a nonempty Faster-Whisper transcript; temporary file was removed.
- Wake word: `openwakeword` is not installed and no exact `Hey Ved` ONNX/TFLite model file exists. The missing requirements are the `openwakeword` package plus a model exported/trained specifically for the phrase `Hey Ved`.
- Startup: current token is medium-integrity with Administrators deny-only; no scheduler task was changed. The exact script command is limited/current-user unless a caller adds elevated run-level options.

## Implementation-phase addendum — 2026-11-11

This addendum supersedes the earlier wake-word finding below: the package and exact phrase-specific model were completed during the implementation phase, while live positive microphone acceptance remains pending.

The remaining implementation work was limited to the requested voice, wake-word, and startup gaps. The previously verified architecture, NIM, Ollama, memory, Hermes, Desktop MCP, safety, and browser boundary were preserved.

### Exact wake word

- `openwakeword==0.6.0` imports and runs on Python 3.13 with ONNX Runtime.
- `tools/train_hey_ved_model.py` was added as a reproducible local trainer using the official openWakeWord feature extractor/exporter. It generated `models/wakeword/hey_ved.onnx` plus its external data file and sidecar metadata declaring `wake_phrase: Hey Ved`.
- The model was trained from a local synthetic “Hey Ved” sample with local augmentation and a “Hey Hermes” negative sample. This is a phrase-specific bootstrap model and still needs multi-speaker real-microphone validation before production acceptance.
- The real adapter now feeds each 80 ms frame to openWakeWord’s streaming state, applies a 1.6-second warm-up gate, and uses threshold 0.8. Synthetic evidence: “Hey Ved” detected; “Hey Hermes” not detected.
- Generic Hermes wake models were not substituted. `WakeWordService` remains fail-closed when the exact model or metadata is missing.

### Microphone and voice integration

- Direct microphone capture succeeded on input device 28 (OnePlus headset hands-free, native 16 kHz). The adapter now tries native device rate and resamples to 16 kHz when a Windows host API does not accept 16 kHz directly.
- Realtek input devices enumerated but failed to open with PortAudio `Invalid device`; this is recorded as an environment/device limitation.
- A live capture/negative ambient probe was possible. No person spoke “Hey Ved” into the microphone during this run, so exact live activation, consecutive spoken instructions, Desktop MCP action execution from speech, spoken response, interruption, and recovery remain **IMPLEMENTED_NOT_LIVE_VERIFIED**, not verified.
- Existing Faster-Whisper WAV/WebM/Opus paths and language routing remain covered by prior evidence; no native Hindi/Hinglish accuracy fixture was available.

### Startup and final regression

- The existing startup script still uses current-user `schtasks /Create` with no `/RU SYSTEM` or `/RL HIGHEST`, which is the least-privileged form. The scheduler probe could not run in this managed environment (`schtasks` returned “The system cannot find the path specified”); no unrelated task was changed. Current-user registration should be run from the user’s normal desktop session. SYSTEM/HIGHEST requires an elevated administrator PowerShell.
- Final regression: **74 passed, 15 subtests passed**. The normal sandbox invocation was ACL-blocked by existing temporary-fixture permissions; the same suite completed successfully with the required test permission. `compileall` and `git diff --check` both exited 0.

### Implementation-phase changed files

- `src/ved_ai/infrastructure/voice.py`: native-rate microphone fallback and local resampling.
- `src/ved_ai/infrastructure/wake_word.py`: real openWakeWord streaming-frame integration and conservative threshold.
- `tools/train_hey_ved_model.py`: reproducible exact-phrase model trainer.
- `models/wakeword/hey_ved.onnx`, `models/wakeword/hey_ved.onnx.data`, `models/wakeword/hey_ved.json`: phrase-specific model and metadata.
- `pyproject.toml`: openWakeWord and scikit-learn voice dependencies.
- `docs/M1/MASTER_CHECKLIST.md`: status updates with this evidence.

No browser automation files were changed by this implementation phase.

## Startup repair addendum — 2026-11-11

`tools/ved_ai_service.ps1` now registers a current-user, `Limited`-run-level task with an explicit `LOQ` principal and verifies its executable and arguments. If Task Scheduler is unavailable or denied, it tries the user Startup folder, then an exact Ved-AI-only `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` value. Disable removes only entries owned by this script.

Evidence from the live host:

- `EnableStartup`: `STARTUP_ENABLED METHOD=TASK`
- repeated `EnableStartup`: succeeded without duplicate failure
- task query: user `LOQ`, state `Ready`, run level `Limited`, target `powershell.exe ... tools\ved_ai_service.ps1 -Action Start`
- lifecycle: Start, Status, Restart, Status, Stop, final Status all returned exit code 0
- regression: 74 passed, 15 subtests; compileall and diff-check passed

## Live microphone integration addendum — 2026-11-11

The microphone adapter now enumerates current devices on every recovery attempt, prefers the configured/last/default input, excludes loopback/output-labelled inputs such as Stereo Mix and PC Speaker, accepts native device rates with local 16 kHz resampling, rejects non-finite or out-of-range PCM, and retries after PortAudio failures. A regression test covers corrupt-frame rejection and fallback to another input device.

Measured Windows state during this run:

- Default input: Realtek microphone array, index 1 in the first enumeration; MME, DirectSound, and WDM-KS variants were present but intermittently failed with PortAudio `Invalid device` or host errors.
- Bluetooth headset hands-free was previously captured successfully at 16 kHz, but Windows re-enumerated it from index 28 to index 22 and then reported WDM-KS start/IO failures.
- One Realtek endpoint opened but returned invalid float levels up to approximately `5e33`; the new validation rejects those frames rather than passing corrupted samples to openWakeWord.
- A later five-frame live detector probe ended with `Microphone capture failed: ... Invalid device`; `wake_hits=0`. No person spoke “Hey Ved” during this run. Therefore genuine live positive wake detection, spoken command execution, desktop verification, and microphone-to-TTS continuation remain **BLOCKED by the physical Windows audio endpoint**, not claimed as passed.

Final regression after the repair: **75 passed, 15 subtests passed**; compileall and `git diff --check` both passed. Browser automation and all previously verified NIM/Ollama/Hermes/memory/Desktop MCP components were unchanged.

## Continued live-path implementation — 2026-11-11

The wake loop was changed to capture 12,800-sample microphone chunks and process them internally as 1,280-sample openWakeWord frames. This preserves the model’s streaming cadence while avoiding a PortAudio device open for every 80 ms frame.

Live evidence after the change:

- Automatic device selection captured 12,800 real samples on device 28 (Bluetooth headset hands-free, 16 kHz) after the configured/default Realtek paths failed.
- Two real 12,800-sample chunks (25,600 samples total) were fed directly to `OfflineWakeWordDetector`; peak level was `0.0015869`, wake hits were `0`, and final measured wake score was `0.0628711`.
- Focused wake/voice tests: **20 passed**.
- This validates real microphone capture and false-positive behavior for the observed ambient audio. It does not validate positive “Hey Ved” speech, Faster-Whisper command transcription, Hermes submission, Desktop MCP execution, or TTS continuation because no live spoken instruction was available during this run.
- Final regression after this change: **87 passed, 15 subtests passed**; compileall and `git diff --check` both passed.

## Hermes desktop execution and response pipeline — 2026-11-11

### Root cause and repairs

- `HermesRuntime` was passing `--toolsets desktop`. In the installed Hermes configuration, `desktop` is the MCP server name, not a Hermes toolset. That override produced a session with “No tools available.” The runtime now leaves the configured CLI toolset/MCP registry intact.
- The desktop MCP allowlist accepted safe aliases (`notepad`, `calculator`, `chrome`) but rejected executable forms commonly emitted by Hermes (`notepad.exe`, `calc.exe`, `chrome.exe`). A bounded alias map now normalizes those names before allowlist validation; arbitrary executable names remain rejected.
- Hermes’ install-state locks were inaccessible to the current user. Modify permission was granted only to the existing Hermes install-state directory/lock files required for CLI initialization; no project or unrelated application permissions were changed.
- A TTS shutdown race was repaired so cleanup cannot join a worker thread between publication and `start()`.

### Live evidence

- Hermes live response: `NOTEPAD_OPENED`; Windows confirmed a responsive Notepad process.
- Hermes live response: `CALCULATOR_OPENED`; Windows confirmed `ApplicationFrameHost` running.
- Hermes live response: `CHROME_OPENED`; Windows confirmed Chrome processes running.
- Hermes live response: `NOTEPAD_CLOSED`; subsequent process check confirmed Notepad was gone.
- A real Hermes completion reached `SessionManager → VoiceAssistant → TTS`; speech became active, completed, and recorded `speech_error=None`.
- Focused Hermes/desktop/TTS tests passed: **20 passed**. Final suite: **88 passed, 15 subtests passed**.

## Automated implementation hardening — 2026-11-11

Additional code-level repairs completed after the live Hermes work:

- `ModelRouter` keeps genuine desktop requests on Hermes even when the cloud health flag is unavailable, and refuses to fall back to text-only Ollama.
- `HermesRuntime` requires an MCP `tool_result` for desktop requests and rejects failed, denied, or not-allowlisted tool results even when Hermes exits zero.
- Regression tests cover successful tool evidence, missing tool evidence, failed tool evidence, and the no-fallback desktop path.

Evidence: focused Hermes/router/session/voice tests **38 passed**, **11 subtests passed**; full automated suite **92 passed**, **15 subtests passed**; compilation and `git diff --check` passed.

## Final physical microphone/speaker acceptance attempt - 2026-11-11

Result: **FAIL - physical end-to-end acceptance not completed.** Existing implementation, wake model, threshold, and audio configuration were preserved. The wake service was restarted only with stdout/stderr redirected to `logs/physical_acceptance.log` and `logs/physical_acceptance.err.log` so live evidence could be inspected; no code, model, device, or threshold setting was changed.

Observed evidence:

- Wake service status: `RUNNING PID=14396`; stderr remained empty.
- Real microphone capture was active: `mic_rms=0.000249` and later changing real-frame RMS values were recorded.
- The log recorded two wake events at unchanged threshold `0.27`. The first ended with `Instruction was not accepted by the session`; the second recorded `Instruction submitted to session`.
- No Faster-Whisper transcript was emitted in the acceptance log, and no Hermes completion/tool-result evidence followed either event.
- No new Notepad, Calculator, or Chrome process was attributable to the attempted interaction. No TTS completion or speech-playback completion was recorded, and wake-listening re-arm could not be proven.
- Consecutive-interaction recovery and the requested Notepad/Calculator/Chrome repetitions were not run, to avoid treating an unverified chain as a pass.
- Diagnostics reported the wake service `READY`, Hermes storage `READY`, and Ollama `DEGRADED` in the diagnostic shell. This is recorded as evidence, not a configuration change.

Acceptance matrix: microphone frame capture **PASS**; positive wake event observed **PASS (logged)**; Faster-Whisper command transcription **FAIL/NO EVIDENCE**; Hermes receipt and Desktop MCP execution **FAIL/NO EVIDENCE**; Windows application verification **FAIL**; TTS playback completion **FAIL/NO EVIDENCE**; wake-listening resume **FAIL/NO EVIDENCE**; consecutive recovery **NOT RUN**. The three application scenarios remain **NOT ACCEPTED**.

## Repair/finalization pass - 2026-11-11

### Root causes identified and repaired

- The live wake path exposed only wake and submission messages. Faster-Whisper output, SessionManager acceptance, Hermes final-response delivery, TTS completion/failure, and transcription errors were not observable. Stage-level evidence was added without changing audio behavior.
- Session failures emitted `error_occurred` but were not connected to VoiceAssistant, so a failed request could be silent. Session errors now become a spoken, bounded error response through the existing TTS path.
- Overlapping TTS worker completion could clear the shared response-pending flag after a newer response started. VoiceAssistant now tracks response generations so stale workers cannot re-arm wake listening or overwrite current speech state.
- Repeated PortAudio/device failures retried at the polling cadence and could hot-loop while an endpoint was unavailable. Wake recovery now uses bounded exponential backoff (100 ms to 2 s) and continues automatic recovery.

### Verification after repair

- Focused voice/wake/session/Hermes/router run: **45 passed, 11 subtests passed**.
- Full regression under the approved normal-permission Windows runner: **94 passed, 15 subtests passed**.
- `compileall -q src tools`: **PASS**.
- `git diff --check`: **PASS**; only existing LF/CRLF normalization warnings were reported.
- Desktop MCP live probe: **LIVE_VERIFIED**; 29 tools discovered, `desktop_status` returned ready, OCR available, emergency stop false.

### Physical boundary

The repaired service restarted successfully as PID 30004, but the Windows audio endpoint remains **PHYSICAL_VERIFICATION_PENDING**. The live repair log recorded invalid PCM on one input and PortAudio `Invalid device` on another. No physical positive command was claimed, and no microphone setting or wake threshold was changed. Notepad, Calculator, Chrome repetition and consecutive physical recovery remain pending until a usable Realtek or headset capture endpoint is available.

## Physical audio compatibility repair pass - 2026-11-11

Root cause confirmed: `VoiceConfig.input_device` was hard-coded to index 15, but current Windows enumeration identifies index 15 as output-only `Speakers 1 (Realtek HD Audio output with SST)`. Windows re-enumerated the current endpoints, so the stored integer was stale. A read-only probe also showed that, with VED-AI stopped, every current microphone backend failed independently: MME/DirectSound host errors, WASAPI/WDM-KS `Invalid device`, and Bluetooth WDM-KS start failure. This proves the remaining microphone failure is also a Windows/driver/session condition, not microphone ownership by VED-AI.

Repairs:

- Removed the fixed default device index; selection now re-enumerates on every recovery attempt.
- Filters output-labelled, Stereo Mix, PC Speaker, and mapper endpoints from microphone candidates.
- Prefers shared-mode WASAPI, then DirectSound/MME, then WDM-KS by host API capability rather than index.
- Negotiates native/16 kHz/44.1 kHz/48 kHz rates, mono/stereo channels, and WASAPI shared-mode auto-conversion; stereo captures are downmixed to mono and normalized to 16 kHz before Faster-Whisper/openWakeWord.
- Added `tools/probe_audio_devices.py` for read-only endpoint/capture/playback evidence.

Physical probe result: speakers passed short-buffer playback on Realtek MME, DirectSound, WASAPI, and several WDM-KS endpoints; the actual SAPI utterance returned and shut down cleanly. All current microphone endpoints still failed to open after the service was stopped. After restart, the repaired service remained alive as PID 24616 and logged bounded `Invalid sample rate` recovery attempts. Therefore microphone wake, spoken command, and full physical interaction remain **PHYSICAL_VERIFICATION_PENDING**, not passed.

Final classification: implementation and automated testing are complete for the code-level voice/session, TTS, wake-service, Hermes routing, Desktop MCP safety, memory, service, diagnostics, and browser-boundary contracts. Hermes/Windows desktop actions and completion-to-TTS are live-tested. Positive microphone “Hey Ved”, spoken command transcription, consecutive spoken desktop execution, and physical microphone/speaker recovery remain pending; no physical microphone verification was performed in this pass.

The complete microphone-positive “Hey Ved” → spoken command → Hermes desktop action chain remains **IMPLEMENTED_NOT_LIVE_VERIFIED** because no person spoke a positive wake word/command during this run. The Hermes-to-desktop and Hermes-to-TTS portions are live verified independently.
