"""Estimate bounded upper-register EQ from the training half of the KO-1 measurements."""

import json

import numpy as np
from fit_listening import ASSETS, PROGRAMS, notes, relative, render, spectrum
from panel import register_shift
from tone_match import CENTRES, REGISTER_FILE, register_curves, upper_kernel


def train():
    # Always start at the video EQ from version 1.3, even after a previous fit.
    register_curves().clear()
    upper_kernel.cache_clear()
    sr = 44100
    t = np.arange(int(sr * 1.25)) / sr
    data = json.loads((ASSETS / "listening.json").read_text())
    curves = {}
    for p, _, _, ref, _ in data:
        if not PROGRAMS[p]["scale"] or p >= 90:
            continue
        model = []
        for j, (scale, v) in enumerate([("DOR", 0.35), ("OFF", 0.68)]):
            x = np.clip(t / 1.12, 0.015, 0.985)
            if j:
                x = 1 - x
            model.append(
                render(
                    p,
                    t,
                    x,
                    t * 0 + v,
                    notes(p, x, scale, 60),
                    sr,
                    120,
                    1.16,
                    np.random.default_rng(600 + p + j),
                )
            )
        estimate = relative(spectrum(np.concatenate(model), sr))
        delta = np.maximum(ref, -38) - np.maximum(estimate, -38)
        weight = 10 ** (estimate / 20)
        delta -= np.average(delta, weights=weight)
        delta *= np.clip((np.maximum(estimate, ref) + 38) / 22, 0, 1)
        smooth = np.convolve(
            np.pad(delta, 1, mode="edge"), [0.2, 0.6, 0.2], mode="valid"
        )
        smooth -= np.average(smooth, weights=weight)
        limits = np.array([1, 1.8, 2.5, 3, 3, 3, 3, 3, 2.5, 2, 2, 3, 1])
        # Preserve the newly restored attack of piano and guitar.
        if p in (21, 26):
            limits[7:11] = 1.0
        curve = np.clip(0.63 * smooth, -limits, limits)
        # Do not let an EQ measured at mixed pitches reintroduce a dark upper octave.
        # Cap the mean negative tilt between the root and the 3rd–6th partials.
        f = 440 * 2 ** ((84 - register_shift(p) - 69) / 12)
        band = np.log2(CENTRES / f)
        near = np.interp([-0.5, 0, 0.5], band, curve).mean()
        upper = np.interp([1.55, 2, 2.55], band, curve).mean()
        if near > upper:
            curve += np.maximum(0, near - upper - 0.25) * np.clip(
                (band - 0.95) / 1.6, -0.6, 0.6
            )
        curves[str(p)] = np.round(np.clip(curve, -limits, limits), 2).tolist()
    REGISTER_FILE.write_text(json.dumps(curves, indent=1) + "\n", encoding="utf8")
    register_curves.cache_clear()
    print(len(curves), "upper register curves")


if __name__ == "__main__":
    train()
