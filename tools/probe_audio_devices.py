"""Read-only physical Windows audio endpoint probe for Ved-AI acceptance."""

from __future__ import annotations

import time


def main() -> int:
    try:
        import numpy as np
        import sounddevice as sd
    except ImportError as exc:
        print(f"DEPENDENCY_ERROR {exc}")
        return 2

    hostapis = sd.query_hostapis()
    print(f"DEFAULT input={sd.default.device[0]} output={sd.default.device[1]}")
    for index, info in enumerate(sd.query_devices()):
        host = hostapis[info["hostapi"]]["name"]
        print(
            f"DEVICE {index} host={host!r} name={info['name']!r} "
            f"in={info['max_input_channels']} out={info['max_output_channels']} "
            f"rate={info['default_samplerate']}"
        )

    input_candidates = [
        index
        for index, info in enumerate(sd.query_devices())
        if info["max_input_channels"]
        and hostapis[info["hostapi"]]["name"] == "MME"
        and "stereo mix" not in info["name"].casefold()
        and "pc speaker" not in info["name"].casefold()
        and "speaker" not in info["name"].casefold()
    ]
    output_candidates = [
        index for index, info in enumerate(sd.query_devices()) if info["max_output_channels"]
    ]
    for kind, candidates in (("INPUT", input_candidates), ("OUTPUT", output_candidates)):
        for index in candidates:
            info = sd.query_devices(index)
            rate = int(round(float(info["default_samplerate"])))
            try:
                if kind == "INPUT":
                    channels = 1
                    started = time.perf_counter()
                    try:
                        sd.check_input_settings(device=index, samplerate=44_100, channels=channels)
                        samples = sd.rec(
                            int(5.0 * 44_100),
                            samplerate=44_100,
                            channels=channels,
                            device=index,
                            dtype="float32",
                        )
                        sd.wait()
                        elapsed = time.perf_counter() - started
                        flat = samples.reshape(-1)
                        if not np.isfinite(flat).all() or float(np.max(np.abs(flat))) > 1.5:
                            raise ValueError("invalid PCM")
                        peak = float(np.max(np.abs(flat)))
                        rms = float(np.sqrt(np.mean(flat * flat)))
                        print(
                            f"PROBE {kind} {index} PASS host=MME rate=44100 channels=1 "
                            f"duration=5.000s elapsed={elapsed:.3f}s peak={peak:.7f} rms={rms:.7f}"
                        )
                    except Exception as exc:
                        print(
                            f"PROBE {kind} {index} FAIL rate=44100 channels=1 "
                            f"{type(exc).__name__}: {exc}"
                        )
                else:
                    sd.check_output_settings(device=index, samplerate=rate, channels=1)
                    silence = np.zeros((1600, 1), dtype="float32")
                    sd.play(silence, samplerate=rate, device=index)
                    sd.wait()
                    print(f"PROBE {kind} {index} PASS rate={rate}")
            except StopIteration:
                pass
            except Exception as exc:
                print(f"PROBE {kind} {index} FAIL {type(exc).__name__}: {exc}")
            finally:
                sd.stop()
                time.sleep(0.05)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
