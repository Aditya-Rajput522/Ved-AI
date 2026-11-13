# Ved-AI completion checklist

| Requirement | Status | Evidence / blocker |
|---|---|---|
| Core architecture, Hermes integration, routing, continuity, fallback | VERIFIED | Final full suite 92 passed / 15 subtests; desktop routing is fail-closed and live Hermes desktop execution/voice-response paths were exercised after repair |
| Ollama D: model store, dedicated server, Qwen3 4B, runtime | VERIFIED | `127.0.0.1:11435/api/tags` listed `qwen3:4b`; live inference returned `READY`; logs show D: model/CUDA load |
| Ollama service lifecycle | IMPLEMENTED_NOT_LIVE_VERIFIED | Script/tests exist; current endpoint has no project PID file, so script status reports STOPPED |
| NVIDIA NIM credentials/configuration/fallback | VERIFIED | Credential present without disclosure; DNS resolves; proxy-bypassed non-stream/stream probes passed and direct completion returned HTTP 200 with 5-character content. Default proxy `127.0.0.1:9` is dead. |
| Persistent memory | VERIFIED | SQLite save/retrieve/search/update/delete, deduplication, restart, context injection, secret rejection pass |
| STT: Faster-Whisper, WAV, WebM/Opus, language routing | PARTIALLY_IMPLEMENTED | WAV/WebM/Opus decoding and auto/en/hi/hinglish routing are covered. Consecutive microphone commands and native Hindi/Hinglish accuracy remain unverified because the physical input endpoint is currently unstable/unavailable. |
| Wake word / exact “Hey Ved” model | IMPLEMENTED_NOT_LIVE_VERIFIED | Real openWakeWord 0.6 ONNX model trained/exported specifically for “Hey Ved”; synthetic positive and “Hey Hermes” negative checks pass at threshold 0.8. Headset capture works, but no spoken positive microphone acceptance test has been completed. |
| TTS: SAPI, playback, interruption, cancellation, recovery | VERIFIED | Live short SAPI playback completed; adapter/interruption/cancellation tests pass |
| Desktop MCP and safety controls | VERIFIED | Live Hermes discovered and invoked MCP tools; Notepad open/close, Calculator, Chrome, desktop status, allowlists, and safety tests passed |
| Background service controls and dependency readiness | IMPLEMENTED_NOT_LIVE_VERIFIED | Service was live as PID 14396 with real microphone RMS and two logged wake events, but the final physical wake-to-command chain failed to produce transcript/tool/TTS evidence; recovery remains unverified. |
| Windows startup Scheduled Task | VERIFIED | `EnableStartup` registered `Ved-AI Wake Word` as current user `LOQ`, RunLevel `Limited`, pointing to the project service; repeat enable was safe. Startup-folder and HKCU Run fallbacks are implemented for environments that deny task registration. |
| Diagnostics, emergency stop, cancellation, redacted logging, approvals | VERIFIED | Automated safety/diagnostic tests pass; CLI redacts secrets |
| Separate browser automation boundary | VERIFIED | Separate files and approval tests pass; no browser changes made by audit |
| Required audit commands | VERIFIED | Final pytest 92 passed/15 subtests; compileall exit 0; diff-check exit 0 |

## Final physical acceptance attempt - 2026-11-11

**FAIL / NOT ACCEPTED.** The service was running and real microphone frames were captured. Two wake events were logged at unchanged threshold `0.27`, but the first instruction was rejected and the second had no auditable Faster-Whisper transcript, Hermes tool result, Windows application launch, TTS completion, or wake-listening re-arm. Notepad, Calculator, and Chrome repetitions plus consecutive recovery were not marked passed. No implementation or audio configuration was changed.

## Repair/finalization status - 2026-11-11

| Area | Status | Evidence / remaining boundary |
|---|---|---|
| Wake-to-STT observability and error propagation | IMPLEMENTED | Transcript, submission acceptance, transcription failures, Hermes response, TTS completion/failure, and wake recovery are now explicitly logged and surfaced. |
| Session failure response path | AUTOMATED_TESTED | SessionManager errors now reach VoiceAssistant and TTS; regression coverage added. |
| TTS concurrency and wake re-arm safety | AUTOMATED_TESTED | Generation-guarded response state prevents stale speech workers from clearing newer playback state; existing TTS tests plus full suite pass. |
| Audio-device recovery | IMPLEMENTED | Bounded backoff prevents PortAudio hot-looping and preserves automatic retry; physical endpoint is still unavailable in this host session. |
| Hermes routing and Desktop MCP | LIVE_VERIFIED | Existing Hermes desktop evidence preserved; live MCP probe discovered 29 tools and returned ready status. |
| Full automated regression | AUTOMATED_TESTED | 94 passed, 15 subtests passed. |
| Physical microphone, wake phrase, spoken Notepad/Calculator/Chrome, speaker playback and consecutive recovery | PHYSICAL_VERIFICATION_PENDING | Real frames and device failures are evidenced, but no complete physical chain is claimed until a usable Windows capture endpoint is available. |

Implementation completion: **IMPLEMENTED / AUTOMATED_TESTED / LIVE_VERIFIED** for all code-controlled pipeline stages. Physical microphone and speaker acceptance remains **PHYSICAL_VERIFICATION_PENDING** due the external PortAudio/Windows endpoint condition; no threshold or working audio configuration was changed.

## Physical audio compatibility repair - 2026-11-11

- **Root cause:** stale hard-coded input index 15 pointed to an output-only Realtek endpoint; current endpoint probing additionally confirmed all available microphone backends are rejected by Windows/driver state even when the service is stopped.
- **Implemented:** dynamic capability/name-based selection, output/loopback filtering, WASAPI shared-mode negotiation, native-rate fallback, channel negotiation/downmix, 16 kHz normalization, and read-only endpoint probe.
- **Speaker:** short-buffer output probes passed on Realtek MME/DirectSound/WASAPI endpoints; SAPI playback returned and released resources. Status: **LIVE_VERIFIED**.
- **Microphone:** all current MME, DirectSound, WASAPI, WDM-KS, and Bluetooth input probes failed; restarted service remained alive and continued bounded `Invalid sample rate` recovery. Status: **PHYSICAL_VERIFICATION_PENDING**.
- **Regression:** **95 passed, 15 subtests passed**; compilation and `git diff --check` passed.
