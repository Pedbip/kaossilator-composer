"""Check register tracking at 48 kHz against the same video blocks used in version 1.3."""

import csv
import json

import numpy as np
from fit_listening import ASSETS, PROGRAMS, distance, notes, relative, render, spectrum
from panel import register_shift


def sweep(p, sr, tracking):
    t = np.arange(round(sr * 1.8)) / sr
    x = np.clip(0.5 - 0.48 * np.cos(2 * np.pi * t / 1.6), 0, 1)
    y = 0.5 + 0.31 * np.sin(2 * np.pi * t / 1.6)
    return render(
        p,
        t,
        x,
        y,
        notes(p, x, "OFF", 60),
        sr,
        120,
        1.63,
        np.random.default_rng(1400 + p),
        tracking=tracking,
    )


def main():
    rows = []
    for p, _, _, _, ref in json.loads((ASSETS / "listening.json").read_text()):
        signals = [sweep(p, 48000, enabled) for enabled in (False, True)]
        for a in signals:
            assert np.isfinite(a).all() and np.std(a) > 1e-6 and not a[-1].any()
        if not PROGRAMS[p]["scale"]:
            assert np.array_equal(*signals), p
        err = [
            round(distance(relative(spectrum(a, 48000)), np.array(ref)), 3)
            for a in signals
        ]
        t = np.arange(12000) / 48000
        xy = t * 0 + 0.5

        def take(note, on, p=p, t=t, xy=xy):
            return render(
                p,
                t,
                xy,
                xy,
                xy * 0 + note - register_shift(p),
                48000,
                120,
                0.22,
                np.random.default_rng(p),
                tracking=on,
            )

        assert np.allclose(take(60, False), take(60, True), atol=1e-10, rtol=1e-10), p
        high = take(107, True)
        assert np.isfinite(high).all() and not high[-1].any(), p
        rows.append([PROGRAMS[p]["id"], int(PROGRAMS[p]["scale"]), *err])
    with (ASSETS.parent / "references/tracking.csv").open(
        "w", encoding="utf8", newline=""
    ) as f:
        csv.writer(f).writerows(
            [["program", "scale_enabled", "v13_shape_dB", "v14_shape_dB"], *rows]
        )
    active = np.array([row[2:] for row in rows if row[1]])
    print(
        "Median shape deviations, 75 programs:",
        np.median(active, axis=0),
        "Improved",
        sum(active[:, 1] < active[:, 0]),
        "Increased",
        sum(active[:, 1] > active[:, 0]),
        "largest increase",
        np.max(active[:, 1] - active[:, 0]),
    )


if __name__ == "__main__":
    main()
