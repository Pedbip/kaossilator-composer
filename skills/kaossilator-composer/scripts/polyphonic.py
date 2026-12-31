"""Measure simultaneous chord partials in two sustained, isolated C-root samples."""

import argparse
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from calibrate import ASSETS, load, profiles
from scipy.signal import find_peaks

CHORDS = {51: "C01", 57: "C02"}
# Intervals from C3, including the inversion and register heard on each take.
VOICINGS = {51: (3, 10, 12, 19), 57: (0, 12, 16, 19, 23)}
C3 = 440 * 2 ** (-21 / 12)
FILE = ASSETS / "chords.json"


def analyze(p, path):
    x, s = load(path)
    source = profiles()[CHORDS[p]]
    if hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
        raise ValueError("Use the same source as the monophonic profile")
    x = x[source["start"] : source["end"]]
    size = round(0.09 * s)
    times = np.arange(0.045, len(x) / s - 0.045, 0.10)
    frames = []
    for t in times:
        start = round((t - 0.045) * s)
        segment = x[start : start + size]
        frames.append(abs(np.fft.rfft(np.hanning(size) * segment, n=s)) * 4 / size)
    frames = np.array(frames)
    # Keep one oscillator per distinct spectral peak, even when several voices share it.
    avg = np.percentile(frames, 86, axis=0)
    peaks = find_peaks(avg, distance=21, height=avg.max() * 0.008)[0]
    candidates = [
        (C3 * 2 ** (n / 12) * h, n, h) for n in VOICINGS[p] for h in range(1, 21)
    ]
    components = []
    for k in peaks:
        f, n, h = min(candidates, key=lambda c: abs(c[0] - k))
        if abs(f - k) > max(4, 0.008 * f):
            continue
        levels = frames[:, k - 4 : k + 5].max(axis=1)
        components.append(
            {
                "interval": n,
                "partial": h,
                "hz": int(k),
                "level": levels.round(6).tolist(),
            }
        )
    if not {v["interval"] for v in components} >= set(VOICINGS[p]):
        raise ValueError("Incomplete chord")
    return {
        "source": CHORDS[p],
        "sha256": source["sha256"],
        "seconds": times.round(4).tolist(),
        "components": components,
    }


@lru_cache(maxsize=1)
def fits():
    return json.loads(FILE.read_text(encoding="utf8"))


def synthesize(p, t, freq, y, s):
    fit = fits()[str(p)]
    wave = np.zeros_like(t)
    for j, osc in enumerate(fit["components"]):
        n = osc["interval"]
        # Shift the 3rd and 7th together when switching to the minor voicing.
        if p == 57 and n in (16, 23):
            n = n - (y < 0.5)
        hz = freq * 2 ** (n / 12) * osc["partial"]
        a = np.interp(t, fit["seconds"], osc["level"])
        if p == 57:
            a *= np.exp(-6 * np.maximum(t - fit["seconds"][-1], 0))
        phase = np.cumsum(hz) / s
        fundamental = np.sin(2 * np.pi * phase + 1.017 * j) * np.clip(
            (0.48 - hz / s) * 24, 0, 1
        )
        if p == 51:
            octave = np.sin(4 * np.pi * phase + 1.017 * j) * np.clip(
                (0.48 - 2 * hz / s) * 24, 0, 1
            )
            fundamental = fundamental * np.cos(y * np.pi / 2) + octave * np.sin(
                y * np.pi / 2
            )
        wave += a * fundamental
    return wave


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    data = {p: analyze(p, folder / f"Kaoss_{name}.mp3") for p, name in CHORDS.items()}
    FILE.write_text(json.dumps(data, indent=1) + "\n", encoding="utf8")
    for p, d in data.items():
        print(p, [(o["hz"], o["interval"], o["partial"]) for o in d["components"]])
