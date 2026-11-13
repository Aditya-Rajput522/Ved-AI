# VED-AI — Debugging and Failure History

**Purpose:** Preserve known failures, attempted fixes and unresolved issues. Exact terminal output is included only where available; missing traces are explicitly marked.

## 1. Initial direct Ollama/Qwen3 integration

**Observed/reported problems**
- Empty model responses.
- Model-specific response parsing.
- Hardcoded `qwen3:4b` in SessionManager/TaskRunner.
- No central provider abstraction.
- Inconsistent response format and configuration.

**Direction taken**
- Introduce provider contract and central configuration.
- Keep Ollama as local adapter.
- Allow optional provider adapters behind manual selection.
- Preserve existing Qt signal/threading behavior.

**Status:** Historical architecture issue; current provider implementation still needs repository verification.

## 2. OpenRouter provider corruption

**Reported failure**
A partial provider implementation was generated. `openrouter_provider.py` reportedly suffered malformed function definitions, syntax errors and incorrect response handling.

Other reported defects:
- Wrong default model string.
- Incorrect Ollama availability checks.
- Missing integration into `SessionManager`.
- Inconsistent environment configuration.
- Missing provider-specific tests.

**Attempted recovery**
- Continue repeatedly attempted to repair the same file.
- A later recovery report claimed files had been created.
- Subsequent Continue inspections contradicted that claim.
- Work was paused to preserve existing modifications.

**Resolution:** Not verified. Classify as incomplete and inspect current source/diffs before repairing.

**Guardrail:** Do not assume the historical proposed file layout is the actual current layout. Do not rewrite provider code until the current repository is inventoried.

## 3. Continue / VS Code Agent workflow problems

**Reported issues**
- Large Agent operations caused VS Code to become unresponsive.
- Continue produced repeated narration.
- Repeated repair attempts targeted the same broken provider file.
- Some file-reading tools returned errors.
- Some PowerShell inspection commands failed due to command formatting.

**Process changes**
- Prefer consolidated implementation assignments.
- Work in manageable batches.
- Have Continue inspect, implement, test and debug.
- Review critical failures and final diffs rather than every file individually.
- Avoid repeated inspections where evidence already exists.
- Preserve uncommitted changes.
- Never claim a test passed without execution.
- Do not commit/push without authorization.

Exact failing command strings and full Continue transcripts were not available in the retrieved source.

## 4. SQLCipher compatibility and provenance

**Technical probe reported**
`sqlcipher3==0.6.5` on Windows CPython 3.13 passed:
- Encrypted round-trip.
- Plaintext-header check.
- Wrong-key rejection.
- FTS5.
- WAL.

**Why it was not accepted**
- PyPI provenance absent.
- Complete license/notice evidence insufficient.

**Disposition:** NO-GO as production runtime dependency despite technical probe success.

**Next path:** reproducible pinned source build from upstream SQLCipher, hashes, Windows CI and complete notices. Do not use plaintext SQLite fallback.

## 5. Voice/audio failure history

### 5.1 Competing microphone ownership risk
The approved design requires one microphone capture owner. Wake detector must consume frames from that service, not open a second microphone stream. Pause/reset detection during command recording.

### 5.2 TTS event-loop failure
**Exact reported error:**
```text
RuntimeError: run loop already started
```
**Cause described:** multiple/concurrent pyttsx3 `runAndWait()` calls or multiple event-loop owners.

**Reported fix:** dedicated serialized TTS worker with one owner/event loop.

**Still to verify:** audible output, interruption/barge-in, queue cancellation, no overlap, device failure recovery and safe wake re-arm.

### 5.3 Wake detection and audio-device issues
- openWakeWord 0.6.0 custom ONNX model initialization reported successful.
- Standalone physical wake detection reported successful.
- Realtek WASAPI device index 15 used in latest test.
- Device indexes are not stable; stable device identity and reconnect handling remain.
- Threshold `0.27` is temporary; needs positive/negative corpus calibration and false accept/reject/latency measurements.
- Wake detection must pause during playback and flush stale frames before cooldown/re-arm to prevent self-triggering.

### 5.4 STT CUDA issue
A prior CUDA STT attempt reportedly failed due to missing:
```text
cublas64_12.dll
```
CPU is the safe STT baseline until GPU path is retested with compatible runtime dependencies.

### 5.5 Hermes STT registration mismatch
The local bridge `tools/hermes_local_stt.py` reportedly transcribes an audio path and writes transcript to stdout. Earlier Hermes diagnostics reported:
```text
No STT provider available
```
and showed a commented `stt.provider` setting and missing `HERMES_LOCAL_STT_COMMAND` in that environment.

**Important distinction:** local transcription success is not the same as Hermes provider registration. Inspect the installed Hermes version's supported external STT interface; do not invent an endpoint or duplicate its conversation loop.

### 5.6 Windows temporary-directory ACL issue
Focused voice/wake tests reportedly:
- 11 passed.
- 2 detector tests blocked by Windows temporary-directory ACL errors.

**Required repair:** use a test-owned writable temporary root and explicit cleanup. Do not weaken Windows security or count blocked tests as passes.

## 6. Desktop MCP / Windows automation

**Reported success**
Hermes + Desktop MCP opened Notepad and typed:
```text
ADITYA
```

**Scope of proof:** one real desktop action sequence only.

**Still unresolved**
- Correct target window/process/control validation.
- Broader app/control matrix.
- VED-AI policy gateway enforcement.
- Independent postcondition verification.
- Cancellation/emergency stop.
- Safe retries and recovery.

## 7. Voice-to-desktop integration gap

Full sequence remains unverified:

```text
"Hey Ved"
 -> wake detection
 -> bounded command recording
 -> VAD/end-of-speech
 -> Faster-Whisper transcript
 -> exactly one Hermes session request
 -> Hermes response / capability request
 -> VED-AI policy authorization
 -> Desktop MCP action
 -> independent verification
 -> serialized TTS
 -> buffer flush/cooldown
 -> wake listener re-arm
```

Known acceptance gaps:
- Correlation ID across all stages.
- Exactly-once request submission.
- Correct transcript and Hermes response.
- No policy bypass.
- Independent Notepad postcondition verification.
- Audible/interrupted/non-overlapping TTS.
- No self-trigger during playback.
- 10 consecutive cycles without restart, crash or duplicate action.

## 8. Provider and fallback conflict

A later implementation prompt asked to test NVIDIA NIM and context-preserving fallback to Ollama. This conflicts with approved v1.8 manual provider selection and no automatic fallback. Treat it as an unapproved request/experiment, not a fix. Do not implement silent fallback.

## 9. Debugging protocol for future work

For every new failure:
1. Capture exact command, stdout/stderr, exit code and timestamp.
2. Record OS, Python version, dependency versions, branch and commit.
3. Reproduce with the smallest safe test.
4. Identify root cause; distinguish environment, dependency, code, provider and hardware failures.
5. Make the smallest targeted repair.
6. Add a regression test.
7. Re-run the failing test and relevant suite.
8. Run `compileall` and `git diff --check` where relevant.
9. Confirm no secrets in logs.
10. Record what was actually verified and what remains unverified.

Never suppress exceptions or weaken security to make a test pass.
