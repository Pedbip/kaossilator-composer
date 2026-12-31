"""Compare intermediate time windows with the reference file at its assumed root."""

import argparse
import csv
from pathlib import Path

import numpy as np
from calibrate import PAIRS, load, profiles, spectrum
from voices import render


def evaluate(folder):
    results = []
    for p, name in PAIRS.items():
        row = profiles()[name]
        a, s = load(folder / f"Kaoss_{name}.mp3")
        a = a[row["start"] : row["end"]]
        note = row["note"]
        f = 440 * 2 ** ((note - 69) / 12)
        t = np.arange(len(a)) / s
        z = np.ones_like(t)
        window = np.array(row["times"])[:-1] + 0.06
        if not len(window):
            continue

        def frames(y, s=s, f=f, window=window):
            return np.stack([spectrum(y, s, f, u) for u in window])

        ref = frames(a)

        def score(mode, p=p, t=t, z=z, note=note, s=s, ref=ref, frames=frames):
            y = render(
                p,
                t,
                0 * z,
                0.5 * z,
                note * z,
                s,
                120,
                t[-1],
                np.random.default_rng(12),
                mode,
                correction=False,
            ).mean(axis=1)
            pred = frames(y)
            return round(
                float(
                    np.median(
                        np.sum(ref * pred, 1)
                        / (
                            np.linalg.norm(ref, axis=1) * np.linalg.norm(pred, axis=1)
                            + 1e-10
                        )
                    )
                ),
                4,
            )

        results.append([p, name, len(window), score("synth"), score("model")])
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    rows = evaluate(args.folder)
    with args.out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("program", "candidate", "frames", "synth", "model"))
        w.writerows(rows)
    print(*rows, sep="\n")
    print(
        "median",
        np.median(np.array([r[3:] for r in rows]), axis=0),
        "improved",
        sum(r[4] > r[3] for r in rows),
    )
