# Codex Session 02: Build Stoxra Windows Voice Bot

**Session ID:** `019d07d1-c663-7cc1-acc9-c4db5fb86a14`  
**Session Title:** Build Stoxra Windows voice bot  
**Date (UTC):** 19–20 March 2026 (Active transcript spans to Nov 2026)  
**Working Directory:** `e:\PROJECT  KALKI 1`  
**Codex CLI Version:** `0.115.0-alpha.27`  
**Model Provider:** OpenAI  
**Preserved Source Transcript:**  
- [rollout-2026-03-20T02-08-01-019d07d1-c663-7cc1-acc9-c4db5fb86a14.jsonl](file:///D:/Ved-AI/Ved-AI/docs/gemini_migration/codex_sessions/transcripts/rollout-2026-03-20T02-08-01-019d07d1-c663-7cc1-acc9-c4db5fb86a14.jsonl) (802,018 bytes)

---

## 1. Overview & Context

This session is the **direct architectural predecessor to VED-AI’s voice subsystem**. On 19–20 March 2026, the user directed Codex to build a real Windows desktop AI voice assistant named **"Stoxra"** under project directory `e:\PROJECT  KALKI 1`.

The prompt specified:
> "You are building a real Windows desktop AI voice assistant called Stoxra. Goal: Create a local, Jarvis-like voice assistant that listens for a wake word, processes speech input, performs desktop actions/intents, and responds with voice."

---

## 2. Technical Implementation & Architecture

* **Original Voice Stack Components:**
  * **Wake Word Engine:** Dedicated listening loop for the wake phrase `"stoxra"`.
  * **Speech Recognition (STT):** `speechrecognition==3.10.0` with Google Speech recognition backend and local microphone capture.
  * **Audio Capture Migration:**
    * Initial implementation used `pyaudio==0.2.14`.
    * Encountered installation and PortAudio C-extension binding compilation failures on Windows 64-bit Python.
    * Replaced PyAudio with `sounddevice==0.4.6` and `numpy==1.26.x`, directly capturing raw PCM buffers and downsampling to 16 kHz mono.
  * **Text-to-Speech (TTS):** `pyttsx3==2.90` utilizing the Windows SAPI5 voice engine.
  * **Intent Architecture:**
    * `notes_intent.py`: Creating, listing, reading, and deleting text notes.
    * `weather_intent.py`: Querying real-time weather using Open-Meteo REST API (zero-API-key fallback) with optional OpenWeatherMap integration.
    * `system_intent.py`: Opening allowlisted Windows applications (Notepad, Calculator) and reporting system time/status.
  * **Configuration & Security:**
    * Introduced `.env.example` and `config/settings.py` for wake thresholds and optional API keys.

---

## 3. Direct Evolution & Lineage to VED-AI

The Stoxra session directly links to the modern VED-AI codebase across several critical subsystems:

1. **Audio Capture Architecture:**
   * The transition from PyAudio to `sounddevice` + `numpy` in Stoxra was carried directly forward into VED-AI (`src/ved_ai/infrastructure/voice.py`). VED-AI retains `sounddevice` and `numpy` for WASAPI/MME capture and 16 kHz normalization.
2. **TTS SAPI5 Engine:**
   * The use of `pyttsx3` with Windows SAPI5 originated in Stoxra. The concurrency issues observed in early VED-AI (`RuntimeError: run loop already started`) trace back to pyttsx3's COM event-loop requirements first surfaced during Stoxra's playback loop.
3. **Application Control Semantics:**
   * Stoxra's initial command set focused on Notepad, Calculator, and window control. This exact candidate application set became the foundational allowlist for VED-AI's Desktop MCP server (`integrations/desktop/desktop_mcp.py`).
4. **Historical Cross-Reference in Blueprint v1.8:**
   * Master Blueprint v1.8 (Section 8.1 / EXP-07) mentions: *"Browser Use v0.13.14 experimentally retrieved a STOXRA page title/text... early voice bot exploration."* This session transcript confirms the origin of the "Stoxra" name and its role as the early voice assistant prototype.

---

## 4. Processing Status

* **Status:** `FULLY_PROCESSED`
* **Transcripts Extracted:** Stored intact in `transcripts/rollout-2026-03-20T02-08-01-019d07d1-c663-7cc1-acc9-c4db5fb86a14.jsonl`.
* **Secrets/Credentials:** Zero hardcoded API keys detected.
