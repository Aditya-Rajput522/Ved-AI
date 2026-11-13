"""Comprehensive microphone capture test across all Realtek endpoints."""

import numpy as np
import sounddevice as sd

print("=== COMPREHENSIVE MICROPHONE CAPTURE TEST ===")
print()

devices = list(enumerate(sd.query_devices()))
hostapis = sd.query_hostapis()

realtek_mics = []
for idx, info in devices:
    name = str(info.get("name", "")).lower()
    if "realtek" in name and info.get("max_input_channels", 0) > 0:
        api_name = hostapis[info["hostapi"]]["name"] if info["hostapi"] < len(hostapis) else "?"
        realtek_mics.append((idx, info, api_name))
        print(f"Device {idx} [{api_name}]: {info['name']}")
        print(f"  channels={info['max_input_channels']} rate={info['default_samplerate']}")

print()
print("=== CAPTURE TEST (2s on each endpoint, no speech expected) ===")
print()

for idx, info, api_name in realtek_mics:
    native_rate = int(info["default_samplerate"])
    channels = 1
    is_wasapi = "wasapi" in api_name.lower()
    extra = (
        sd.WasapiSettings(exclusive=False)
        if (is_wasapi and hasattr(sd, "WasapiSettings"))
        else None
    )

    try:
        sd.check_input_settings(
            device=idx, samplerate=native_rate, channels=channels, extra_settings=extra
        )
        print(f"Device {idx} [{api_name}] at {native_rate}Hz, {channels}ch:")

        recording = sd.rec(
            int(native_rate * 2),
            samplerate=native_rate,
            channels=channels,
            device=idx,
            dtype="float32",
            extra_settings=extra,
        )
        sd.wait()
        flat = recording.reshape(-1)

        rms = float(np.sqrt(np.mean(flat**2)))
        peak = float(np.max(np.abs(flat)))
        print(f"  rms={rms:.8f}  peak={peak:.8f}  min={flat.min():.8f}  max={flat.max():.8f}")

        if rms < 0.0001:
            print("  WARNING: Very low RMS - capturing near-silence")
        else:
            print("  OK: Significant audio level detected")
        print()
    except Exception as e:
        print(f"Device {idx} [{api_name}]: FAILED - {e}")
        print()

# Now test MME device specifically with the known-working configuration
print("=== MME DEVICE TEST ===")
for idx, info in devices:
    name = str(info.get("name", "")).lower()
    api_idx = info.get("hostapi", -1)
    if api_idx < len(hostapis):
        api_name = hostapis[api_idx]["name"]
    else:
        api_name = "?"
    if "realtek" in name and "mme" in api_name.lower() and info.get("max_input_channels", 0) > 0:
        native_rate = int(info["default_samplerate"])
        print(f"MME Device {idx}: {info['name']} at {native_rate}Hz")
        try:
            recording = sd.rec(
                int(native_rate * 2),
                samplerate=native_rate,
                channels=1,
                device=idx,
                dtype="float32",
            )
            sd.wait()
            flat = recording.reshape(-1)
            rms = float(np.sqrt(np.mean(flat**2)))
            peak = float(np.max(np.abs(flat)))
            print(f"  rms={rms:.8f}  peak={peak:.8f}")
        except Exception as e:
            print(f"  FAILED: {e}")
