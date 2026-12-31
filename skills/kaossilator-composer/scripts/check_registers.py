"""Check the 31 updated programs on additional registers and paths, without fitting."""

import csv
import json

import numpy as np
from calibrate import ASSETS, PAIRS
from fit_listening import PROGRAMS, distance, notes, relative, render, spectrum
from polyphonic import CHORDS


def trial(p, held, root, scale, sr):
    t = np.arange(round(sr * 1.5)) / sr
    x = 0.49 + 0.44 * np.sin(2 * np.pi * (0.74 * t - 0.135))
    y = 0.5 + 0.47 * np.cos(2 * np.pi * 1.27 * t)
    pitch = notes(p, x, scale, root)
    scores = []
    for enabled in (False, True):
        a = render(
            p,
            t,
            x,
            y,
            pitch,
            sr,
            104,
            1.31,
            np.random.default_rng(217 + p),
            correction=enabled,
            tracking=False,
        )
        assert np.isfinite(a).all() and np.std(a) > 1e-5
        scores.append(round(distance(relative(spectrum(a, sr)), held), 3))
    return scores


def main():
    data = json.loads((ASSETS / "listening.json").read_text())
    rows = []
    for p, _, _, _, held in data:
        if p not in PAIRS and p not in CHORDS:
            continue
        for root, scale, sr in [
            (55, "DOR", 44100),
            (62, "OFF", 48000),
            (65, "AEO", 44100),
        ]:
            scores = trial(p, np.array(held), root, scale, sr)
            rows.append([PROGRAMS[p]["id"], root, scale, sr, *scores])
    with (ASSETS.parent / "references/registers.csv").open(
        "w", encoding="utf8", newline=""
    ) as f:
        csv.writer(f).writerows(
            [
                [
                    "program",
                    "root_midi",
                    "scale",
                    "sample_rate",
                    "before_dB",
                    "after_dB",
                ],
                *rows,
            ]
        )
    print(
        len(rows),
        np.median([r[-2:] for r in rows], axis=0),
        [r for r in rows if r[-2] <= r[-1]],
    )


if __name__ == "__main__":
    main()
