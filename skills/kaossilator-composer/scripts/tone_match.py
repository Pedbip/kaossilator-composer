"""Broad timbre correction derived from aggregate listening measurements, never audio clips."""

import json
from functools import lru_cache

import numpy as np
from calibrate import ASSETS
from scipy.signal import fftconvolve, firwin2, minimum_phase

EDGES = np.array(
    [30, 60, 100, 160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300, 9500, 11500]
)
CENTRES = np.sqrt(EDGES[:-1] * EDGES[1:])
MATCH_FILE = ASSETS / "tone_match.json"


def video_id(p):
    return "BUwT1UL-HKk" if p == 0 else "JtI89mlCQKM"


def source_url(p, start):
    return f"https://www.youtube.com/watch?v={video_id(p)}&t={start}s"


@lru_cache(maxsize=1)
def settings():
    return (
        json.loads(MATCH_FILE.read_text(encoding="utf8")) if MATCH_FILE.exists() else {}
    )


def design(curve, sr):
    # With half-length minimum phase synthesis, the prototype power is square-rooted.
    # Squaring the requested amplitude here gives the intended response at playback.
    nodes = np.r_[0, CENTRES, 13500, sr / 2]
    gains = 10 ** (np.r_[curve[0], curve, 0.0, 0.0] / 10)
    fir = firwin2(2049, nodes, gains, fs=sr)
    return minimum_phase(fir, n_fft=16384)


@lru_cache(maxsize=256)
def kernel(p, sr):
    return design(settings()[str(p)]["db"], sr)


def apply(a, impulse):
    return fftconvolve(a, impulse[:, None], axes=0)[: len(a)]


REGISTER_FILE = ASSETS / "register_eq.json"


@lru_cache(maxsize=1)
def register_curves():
    return (
        json.loads(REGISTER_FILE.read_text(encoding="utf8"))
        if REGISTER_FILE.is_file()
        else {}
    )


@lru_cache(maxsize=256)
def upper_kernel(p, sr):
    curve = np.array(settings()[str(p)]["db"]) + np.array(register_curves()[str(p)])
    return design(curve, sr)


def adjust(p, a, sr, r=0.0):
    if str(p) not in settings():
        return a
    if not np.any(r) or str(p) not in register_curves():
        return apply(a, kernel(p, sr))
    upper = apply(a, upper_kernel(p, sr))
    if np.ndim(r) == 0 and r == 1:
        return upper
    base = apply(a, kernel(p, sr))
    return base + np.asarray(r).reshape(-1, 1) * (upper - base)
