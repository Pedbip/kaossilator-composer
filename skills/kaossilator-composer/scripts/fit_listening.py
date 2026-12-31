"""Fit and check one bounded EQ per KO-1 program against alternating time blocks."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from calibrate import ASSETS
from panel import PROGRAMS, notes
from scipy.signal import resample_poly
from tone_match import EDGES, MATCH_FILE, apply, design, source_url, video_id
from voices import render


def spectrum(a, s):
    if s != 24000:
        d = np.gcd(s, 24000)
        a = resample_poly(a, 24000 // d, s // d, axis=0)
    win = np.lib.stride_tricks.sliding_window_view(a, 2048, axis=0)[::1200]
    power = (np.abs(np.fft.rfft(win * np.hanning(2048), axis=2)) ** 2).sum(axis=1)
    bins = np.ceil(EDGES * 2048 / 24000).astype(int)
    mag = np.sqrt(np.add.reduceat(power, bins, axis=1)[:, :-1])
    norms = np.linalg.norm(mag, axis=1)
    idx = norms > max(1.0e-7, norms.max() * 10 ** (-23 / 20))
    return np.mean(mag[idx] / norms[idx, None], axis=0)


def relative(v):
    return 20 * np.log10(np.maximum(v / v.max(), 1.0e-5))


def distance(a, b):
    # Shape difference on a bounded 40 dB range, excluding the overall gain.
    a, b = np.maximum(a, -40), np.maximum(b, -40)
    w = 10 ** (np.maximum(a, b) / 35)
    diff = a - b
    return float(
        np.sqrt(np.average((diff - np.average(diff, weights=w)) ** 2, weights=w))
    )


def simulated(p, s, holdout, voicing=False, eq=False):
    rng = np.random.default_rng(1200 + p + int(holdout))
    locations = (
        [(0.06, 0.4), (0.35, 0.75), (0.52, 0.24), (0.8, 0.57)]
        if not holdout
        else [(0.14, 0.32), (0.39, 0.57), (0.68, 0.73), (0.86, 0.39)]
    )
    takes = []
    for u, v in locations:
        length = 2.0 if p >= 90 else 0.76
        t = np.arange(round(length * s)) / s
        x = np.full_like(t, u)
        y = np.full_like(t, v)
        takes.append(
            render(
                p,
                t,
                x,
                y,
                notes(p, x, "ION", 60),
                s,
                120,
                length - 0.12,
                rng,
                correction=voicing,
                tracking=False,
                equalize=eq,
            )
        )
    return np.concatenate(takes)


def fit_one(p, ref, check):
    a = simulated(p, 44100, False, True)
    b = simulated(p, 48000, True)
    initial = relative(spectrum(a, 44100))
    before = relative(spectrum(b, 48000))
    residual = np.clip(ref, -44, 0) - np.clip(initial, -44, 0)
    w = 10 ** (np.maximum(ref, initial) / 35)
    delta = residual - np.average(residual, weights=w)
    # Do not boost bands with little energy in either the recording or the model.
    delta *= np.clip((np.maximum(ref, initial) + 36) / 20, 0, 1)
    delta = np.clip(
        np.convolve(np.pad(delta, 1, mode="edge"), [0.2, 0.6, 0.2], mode="valid"),
        -11,
        10,
    )
    # Restrict the correction to audible, broad colour differences.
    delta[-1] = delta[-2] * 0.4
    curve = np.round(delta * 0.8, 2)
    out = apply(a, design(curve, 44100))
    makeup = np.clip(
        20 * np.log10(np.std(simulated(p, 44100, False)) / max(np.std(out), 1e-7)),
        -6,
        6,
    )
    curve = np.round(curve + makeup, 2)
    from tone_match import kernel, settings

    settings()[str(p)] = {"db": curve.tolist()}
    kernel.cache_clear()
    corrected = relative(spectrum(simulated(p, 48000, True, True, True), 48000))
    return curve.tolist(), distance(before, check), distance(corrected, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--partial",
        action="store_true",
        help="Analyze a work in progress without altering the installed filters",
    )
    a = parser.parse_args()
    data = json.loads((ASSETS / "listening.json").read_text(encoding="utf8"))
    expected = set(range(100))
    got = {row[0] for row in data}
    if (
        not got <= expected
        or len(got) != len(data)
        or (not a.partial and got != expected)
    ):
        raise ValueError(f"Check coverage: {sorted(expected ^ got)}")
    rows = []
    settings = {}
    prev = {}
    for p, start, end, ref, held in data:
        source = video_id(p)
        if (
            not prev.get(source, 0) <= start < end <= (596 if p == 0 else 1103)
            or len(ref) != 13
            or len(held) != 13
        ):
            raise ValueError(f"Invalid interval or profile for {p}")
        prev[source] = end
        curve, before, after = fit_one(p, np.array(ref), np.array(held))
        settings[str(p)] = {"start": start, "end": end, "db": curve}
        rows.append(
            [
                PROGRAMS[p]["id"],
                PROGRAMS[p]["name"],
                start,
                end,
                round(before, 3),
                round(after, 3),
                source_url(p, start),
                round(distance(np.array(ref), np.array(held)), 3),
            ]
        )
    target = Path("output") if a.partial else ASSETS.parent / "references"
    target.mkdir(parents=True, exist_ok=True)
    with (target / "listening.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "program",
                "name",
                "from_s",
                "to_s",
                "before_dB",
                "after_dB",
                "source",
                "reference_blocks_dB",
            ]
        )
        w.writerows(rows)
    print(
        "programs",
        len(rows),
        "median dB before/after",
        np.median([r[4:6] for r in rows], axis=0),
    )
    print("No reduction:", [r[:6] for r in rows if r[4] <= r[5]])
    if not a.partial:
        MATCH_FILE.write_text(json.dumps(settings, indent=1) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
