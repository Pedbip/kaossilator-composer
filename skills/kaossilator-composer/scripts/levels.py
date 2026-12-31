"""Match the output levels of the 71 new models to the original 29 in the renderer."""

import csv
import json

import numpy as np
from calibrate import ASSETS, PAIRS, level_gains
from panel import PROGRAMS, notes
from polyphonic import CHORDS
from voices import render


def measure(p, positions, s=44100):
    measurements = []
    for i, (x, y) in enumerate(positions):
        seconds = 2 if p >= 90 else 0.70
        t = np.arange(round(seconds * s)) / s
        xx = np.full_like(t, x)
        yy = np.full_like(t, y)
        stereo = render(
            p,
            t,
            xx,
            yy,
            notes(p, xx, "ION", 60),
            s,
            120,
            seconds - 0.04,
            np.random.default_rng(i + 130),
            correction=False,
        )
        stereo /= level_gains().get(str(p), 1.0)
        w = round(s * 0.05)
        rms = np.sqrt(
            np.mean(stereo[: len(t) // w * w].reshape(-1, 2 * w) ** 2, axis=1)
        )
        measurements.append(20 * np.log10(max(1.0e-9, rms.max())))
    return float(np.median(measurements))


def build():
    positions = [(x, y) for x in (0.05, 0.38, 0.62, 0.95) for y in (0.15, 0.5, 0.85)]
    check = [(0.18, 0.32), (0.65, 0.68), (0.86, 0.42), (0.34, 0.72)]
    levels = [measure(p, positions) for p in range(100)]
    target = float(np.median([levels[p] for p in PAIRS]))
    records = []
    corrections = {}
    for p, prog in enumerate(PROGRAMS):
        if p in PAIRS:
            continue
        before = measure(p, check, 48000)
        db = float(np.clip(target - levels[p], -9, 9))
        corrections[p] = round(10 ** (db / 20), 7)
        records.append(
            [
                prog["id"],
                prog["name"],
                CHORDS.get(p, ""),
                round(target, 3),
                round(levels[p], 3),
                round(db, 3),
                round(before, 3),
                round(before + db, 3),
            ]
        )
    with (ASSETS.parent / "references" / "levels.csv").open(
        "w", encoding="utf-8", newline=""
    ) as out:
        w = csv.writer(out)
        w.writerow(
            [
                "program",
                "name",
                "candidate",
                "target_dBFS",
                "fit_dBFS",
                "gain_dB",
                "check_raw_dBFS",
                "check_adjusted_dBFS",
            ]
        )
        w.writerows(records)
    (ASSETS / "levels.json").write_text(
        json.dumps(corrections, indent=1) + "\n", encoding="utf8"
    )
    level_gains.cache_clear()
    print(
        len(records),
        "programs. Target, median absolute deviations before and after",
        target,
        *[np.median([abs(r[i] - target) for r in records]) for i in (-2, -1)],
    )


if __name__ == "__main__":
    build()
