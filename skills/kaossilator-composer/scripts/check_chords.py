"""Compare polyphonic fits on time windows shifted 50 ms from fit centres."""

import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
from calibrate import ASSETS, load, profiles
from polyphonic import CHORDS, fits
from voices import render


def test(folder, preview):
    s = 44100
    rows = []
    ab = []
    for p, name in CHORDS.items():
        path = folder / f"Kaoss_{name}.mp3"
        if hashlib.sha256(path.read_bytes()).hexdigest() != fits()[str(p)]["sha256"]:
            raise ValueError("Reference file differs from measurement")
        raw, sr = load(path)
        assert sr == s
        onset = profiles()[name]["start"]
        reference = raw[onset : onset + 3 * s]
        n = len(reference)
        t = np.arange(n) / s
        points = np.arange(0.095, 2.5, 0.1)

        def frames(signal, points=points):
            w = round(s * 0.04)
            return np.array(
                [
                    abs(
                        np.fft.rfft(
                            signal[round(u * s) - w : round(u * s) + w]
                            * np.hanning(2 * w)
                        )
                    )
                    for u in points
                ]
            )

        ref = frames(reference)
        result = []
        for mode in ("synth", "model"):
            y = np.full_like(t, 0 if p == 51 else 0.8)
            a = render(
                p,
                t,
                0 * t,
                y,
                np.full_like(t, 48),
                s,
                120,
                2.75,
                np.random.default_rng(0),
                mode,
                correction=False,
            ).mean(axis=1)
            spectrum = frames(a)
            sim = np.sum(spectrum * ref, axis=1) / (
                np.linalg.norm(ref, axis=1) * np.linalg.norm(spectrum, axis=1) + 1.0e-12
            )
            result.append(round(float(np.median(sim)), 4))
            ab.append(a * min(0.14 / np.std(a), 0.88 / max(abs(a))))
        rows.append([f"c.{p}", name, len(points), *result])
        print(rows[-1])
    with (ASSETS.parent / "references" / "chords.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("program", "candidate", "frames", "synth", "model"))
        w.writerows(rows)
    if preview:
        import soundfile as sf

        sf.write(preview, np.concatenate(ab), s, compression_level=0.17)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    test(args.folder, args.preview)
