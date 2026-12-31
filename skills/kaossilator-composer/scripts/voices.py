"""Continuous XY gestures, modelled voices, filtered noise, FM and sample profiles."""

import numpy as np
from calibrate import PAIRS, level_gains, matched, profiles, sampler
from panel import PROGRAMS, register_shift
from polyphonic import CHORDS, synthesize
from scipy.signal import butter, lfilter, resample_poly, sosfilt
from tone_match import adjust

TAU = 2 * np.pi


def sin(phase):
    return np.sin(TAU * phase)


def saw(phase):
    return 2 * (phase % 1) - 1


def sq(phase):
    return np.tanh(9 * sin(phase))


def tri(phase):
    return 1 - 2 * abs(saw(phase))


def phase(hz, s):
    return np.cumsum(hz) / s


def filt(a, c, s, kind="lowpass", order=2):
    return sosfilt(
        butter(order, np.clip(c, 25, 0.46 * s), fs=s, btype=kind, output="sos"), a
    )


def register(p, note, s):
    """Follow sounding pitch, including continuous bends, with 6 ms de-zippering."""
    if not PROGRAMS[p]["scale"]:
        return 0.0
    v = np.clip((np.asarray(note) + register_shift(p) - 60.0) / 24, 0.0, 1.0)
    if np.ndim(v) == 0 or v.min() == v.max():
        return float(v.flat[0])
    b = 1 - np.exp(-1 / (0.006 * s))

    return lfilter([b], [1, b - 1], v, zi=[(1 - b) * v[0]])[0]


def tracking_lp(a, c, s, r):
    # Morph between stable filter outputs. Never interpolate recursive coefficients.
    if not np.any(r):
        return filt(a, c, s)
    return (1 - r) * filt(a, c, s) + r * filt(a, 2.25 * c, s)


# Maximum high shelf in dB at +24 semitones. Source-specific, before the envelope.
PRESENCE = {
    0: 1.0,
    2: 4.6,
    4: 2.3,
    9: 0.8,
    10: 1.0,
    11: 1.4,
    15: 3.0,
    20: 4.0,
    21: 4.0,
    22: 6.0,
    23: 1.0,
    26: 4.0,
    28: 5.0,
    29: 1.3,
    35: 1.0,
    39: 1.6,
    41: 1.0,
    45: 2.0,
    47: 3.0,
    49: 2.0,
    51: 1.7,
    75: 4.0,
    87: 1.6,
}


def presence(p, a, r, s):
    if not np.any(r):
        return a
    # Gentle compensation outside the calibrated register. Avoid enhancing noise-only patches.
    db = PRESENCE.get(p, 0.55)
    corner = 2200 * 2 ** (-register_shift(p) / 12)
    low = filt(a, corner, s, order=1)
    lift = 10 ** (db * r / 20) - 1
    a = a + lift * (a - low)
    trim = {
        2: 1.5,
        15: 1,
        20: 3,
        22: 5,
        28: 4,
        35: 1,
        37: 1,
        39: 1,
        41: 1,
        44: 1,
        45: 2,
        47: 1,
        48: 1,
        75: 2,
        87: 1,
    }.get(p, 0.0)
    # The fixed video EQ can favor the fundamental over the upper partials.
    # A two-pole tilt near the top of the pad keeps peak gain under control.
    tilt = {
        4: 3.0,
        11: 2.5,
        14: 3.0,
        15: 3.0,
        20: 4.0,
        21: 2.0,
        22: 4.0,
        26: 1.4,
        28: 5.0,
        39: 1.0,
        41: 2.5,
        45: 2.0,
        47: 2.5,
        49: 2.25,
        56: 2.0,
        75: 4.0,
    }.get(p, 0.0)
    if tilt:
        amount = tilt * r**1.6
        gain = 10 ** (amount / 40)
        for _ in range(2):
            a = a + (gain - 1) * (a - filt(a, corner, s, order=1))
        a *= 10 ** (-0.46 * amount / 20)
    return a * 10 ** (-trim * r / 20) if trim else a


def sweep(a, y, s, kind="lowpass", res=0.0, track=0.0):
    cuts = [95, 300, 960, 3100, 11000]
    y = np.clip(y, 0, 1)
    active = np.any(track)
    base = y * 4
    z = (y + track * (1 - y * y) * np.minimum(1, y * 2.5)) * 4
    out = np.zeros_like(a)
    if active:
        dry = np.zeros_like(a)
    for i, c in enumerate(cuts):
        weight = np.maximum(0, 1 - abs(z - i))
        if active:
            old_weight = np.maximum(0, 1 - abs(base - i))
        if not weight.any() and not (active and old_weight.any()):
            continue
        band = filt(a, c, s, kind)
        if np.any(res):
            band += res * filt(filt(a, c * 1.2, s), c * 0.8, s, "highpass") * 3
        out += band * weight
        if active:
            dry += band * old_weight
    if active:
        # Keep the resonance and the gesture's own level changes. Limit added energy locally.
        b = 1 - np.exp(-1 / (0.018 * s))

        def energy(signal):
            return 1e-9 + lfilter([b], [1, b - 1], signal**2)

        ratio = np.sqrt(energy(dry) / energy(out))
        out *= np.clip(ratio * 1.09, 0.3, 1.0)
    return out


def echo(a, s, delay, wet, feedback=0.45):
    k = max(1, round(s * delay))
    out = a.copy()
    for i in range(1, min(7, len(a) // k + 1)):
        out[i * k :] += a[: -i * k] * wet * feedback ** (i - 1)
    return out


def chord(p, t, f, y, s, r):
    z = phase(f, s)
    intervals = (
        [0, 4, 7] if p not in (55, 57, 59) else [0, 7, 12] if p == 55 else [0, 4, 7, 11]
    )
    a = np.zeros_like(t)
    for j, n in enumerate(intervals):
        if p in (57, 59) and n in (4, 11):
            n = n - (y < 0.5)
        q = phase(f * 2 ** (n / 12) * (1 + 0.00075 * j), s)
        if p == 51:
            v = sin(q) * (1 - y) + sin(q * 2) * y
        elif p == 52:
            v = sin(q) + y * (sin(2 * q) + 0.6 * sin(3 * q) + 0.35 * sin(4 * q))
        elif p == 57:
            v = sin(q + 0.22 * np.exp(-t * 4) * sin(q * 2)) * np.exp(-t * 1.9)
        elif p == 55:
            v = np.tanh((1 + 5 * y) * (tri(q) + 0.4 * saw(q)))
        elif p == 58:
            v = sq(q) + 0.5 * saw(q * 1.99)
        else:
            v = saw(q) + 0.48 * saw(q * 0.995)
        a += v
    a /= np.sqrt(len(intervals))
    if p in (50, 58):
        a = sweep(a, y, s, res=0.45, track=0.09 * r)
    if p == 53:
        a = sweep(a, 0.5 + 0.45 * sin(phase(0.3 + y * 6, s)), s, track=0.09 * r)
    if p == 54:
        a = sweep(a, 0.36 + 0.32 * y, s, res=1.4, track=0.055 * r) + 0.2 * sin(2 * z)
    if p == 56:
        a = sweep(
            sweep(a, y * 0.75, s, "highpass"), 0.22 + 0.75 * y, s, res=1, track=0.11 * r
        )
    if p == 59:
        a *= np.exp(-t * 6)
    return a


def lead(p, t, f, x, y, s, rng, r):
    l = sin(phase(0.8 + 12 * y, s))
    if p == 0:
        f = f * (1 + 0.008 * y * sin(5.3 * t))
    if p == 11:
        f = f * 2 ** (np.floor(y * 2.99) - 1)
    if p == 19:
        f = f * (1 + 0.075 * y * sin(6.7 * t))
    if p == 30:
        f = f * (1 + 0.7 * y * np.exp(-t * 12))
    if p == 38:
        f = f * (1 + 1.7 * np.exp(-t * 6))
    z = phase(f, s)
    det = saw(z * 0.993) + saw(z * 1.008)
    if p == 0:
        a = 0.8 * tri(z) + 0.4 * sin(z * 2.003) + 0.25 * saw(z * 0.998)
    elif p == 1:
        a = tri(z) + 0.62 * tri(z * 1.498)
    elif p in (2, 7, 10, 30, 35):
        a = (det + saw(z)) * 0.62
    elif p == 3:
        a = sin(z + 0.004 * sin(6 * t))
    elif p == 4:
        a = sin(z + 0.08 * (1 + y * 7) * sin(z + sin(z * 2)))
    elif p == 5:
        a = saw((z % 1) * (1 + 5 * y))
    elif p == 6:
        a = 0.58 * sq(z) + 0.32 * sin(3.51 * z) + 0.24 * sin(5.97 * z)
    elif p in (8, 16, 37):
        a = saw(z + (0.08 + 0.19 * y if p == 8 else 0.14) * sin(z * 2.01))
    elif p in (9, 43):
        a = sq(z)
    elif p == 11:
        a = 0.5 * sq(z) + 0.55 * tri(z * 2)
    elif p == 12:
        a = tri(z) + 0.6 * sin(phase(65.406 * 2 ** (np.rint(y * 12) / 12), s))
    elif p == 13:
        seq = np.floor(phase(2 + 15 * y, s)) % 4
        a = np.choose(seq.astype(int), [saw(z), tri(z), sq(z), sin(z * 3)])
    elif p == 14:
        a = sweep(saw(z), 0.28 + 0.44 * y, s, res=2, track=0.085 * r)
    elif p == 15:
        a = sweep(saw(z), 0.5 + 0.45 * l, s, track=0.14 * r)
    elif p == 17:
        a = sq(z) * (0.5 + 0.5 * l)
    elif p == 18:
        a = sin(z + 0.21 * sin(z * 3.42)) + 0.3 * sin(z * 2.01)
    elif p == 19:
        a = tri(z) + 0.35 * saw(z)
    elif p == 20:
        a = np.tanh(2 * saw(z)) + 0.15 * sin(z * 5)
    elif p == 21:
        a = (
            sin(z)
            + 0.5 * sin(2.001 * z)
            + 0.27 * sin(3.004 * z)
            + 0.21 * sin(4.015 * z) * np.exp(-3 * t)
        )
    elif p == 22:
        a = sweep(
            saw(z * 0.25) + 0.2 * sq(z * 0.5),
            0.33 + 0.18 * l,
            s,
            res=1.6,
            track=0.145 * r,
        )
    elif p == 23:
        a = sin(z + (0.2 + 0.3 * y) * sin(z * 2.98)) + 0.4 * saw(z * 1.003)
    elif p == 24:
        a = 0.7 * (saw(z) + 0.7 * saw(z * 0.994)) + y * saw(z * 1.5)
    elif p == 25:
        a = sin(z + (0.1 + 0.85 * y) * sin(z * 3.518) * np.exp(-t * 3))
    elif p == 26:
        a = (
            tri(z + 0.02 * sin(5 * t))
            + 0.3 * sin(2 * z)
            + 0.11 * sin(4 * z) * np.exp(-t * 9)
        )
    elif p == 27:
        a = tri(z) + 0.44 * sin(2 * z) + 0.25 * sin(3 * z)
    elif p == 28:
        a = 0.7 * sq(z) + y * 0.7 * sq(z * 1.01)
    elif p == 29:
        a = sin(z + 0.002 * sin(5 * t)) + 0.2 * sin(2.001 * z)
    elif p == 31:
        a = sin(z + 3 * (1 - np.exp(-t * 45)))
    elif p == 32:
        a = saw(z) + 0.33 * sq(z * 0.5)
    elif p == 33:
        a = np.tanh(
            (1 + 6 * y)
            * sweep(saw(z), 0.33 + 0.48 * np.exp(-t * 5), s, res=1.6, track=0.06 * r)
        )
    elif p == 34:
        a = saw((z % 1) * (2.8 + 1.75 * l))
    elif p == 36:
        a = np.tanh(2.6 * (tri(z) + 0.5 * sin(z * 2)))
    elif p == 38:
        a = saw(z)
    elif p == 39:
        a = sin(z + 0.39 * np.exp(-t * 3) * sin(2 * z))
    elif p == 40:
        a = sin(z + 0.33 * y * sin(z * 3.01))
    elif p == 41:
        a = tri(z) + y * 0.4 * sq(z * 1.01)
    elif p == 42:
        a = sin(z) + 0.68 * saw(z) * sin(36 * z)
    elif p == 44:
        a = np.tanh(4 * saw(z))
    elif p == 45:
        a = saw(z) + 0.53 * sq(z * 1.005) + 0.27 * sin(z * 0.5)
    elif p == 46:
        a = np.round(3 * saw(z)) / 3 + 0.35 * sq(z * 1.995)
    elif p == 47:
        a = saw(z) + 0.5 * tri(z * 2)
    elif p == 48:
        a = np.tanh(1.9 * (sin(z) + 0.5 * saw(z)))
    else:
        a = sin(z) + 0.65 * sin(z * 2) + y * sin(z * 3) * np.exp(-8 * t)
    return a


def effects(p, t, f, x, y, s, rng, r):
    l = sin(phase(0.2 + 10 * y, s))
    z = phase(f, s)
    noise = rng.normal(size=len(t))
    if p == 60:
        return sweep(saw(66 * t) + saw(66.6 * t), x, s, res=y * 2)
    if p == 61:
        return saw(phase(f * 2 ** ((2 * y - 1) * np.minimum(t, 3)), s))
    if p == 62:
        a = sweep(noise, x, s, res=2) * np.exp(-5 * t)
        return echo(a, s, 0.03 + 0.27 * y[0], 0.8, 0.85)
    if p == 63:
        return sin(z) + 0.3 * tri(z * 2)
    if p == 64:
        return sweep(noise, x, s, res=3 * y)
    if p == 65:
        return sq(phase(f * 2 ** (y * np.round(6 * sin(t * 9)) / 12), s))
    if p == 66:
        return sweep(sq(z) * sin(1.414 * z + 0.13 * l), x, s, track=0.08 * r)
    if p == 67:
        return sweep(
            saw(phase(550 + 330 * y * sin(phase(0.3 + 6 * x, s)), s)), 0.4 + 0.6 * x, s
        )
    if p == 68:
        return np.where(x < 0.5, sin(phase(1800 * np.exp(-t * 3), s)), noise) * np.exp(
            -t / (0.06 + 0.74 * y)
        )
    if p == 69:
        return sq(
            phase(
                f
                * 2
                ** rng.uniform(-1.5, 1.5, len(t) + 1)[
                    np.floor(phase(2 + 21 * y, s)).astype(int)
                ],
                s,
            )
        )
    if p == 70:
        return sin(110 * t + 0.75 * y * sin(z))
    if p == 71:
        return sweep(saw(95 * t) + 0.35 * y * noise, x, s) * (
            0.5 + 0.5 * sq(phase(2 + 18 * x, s))
        )
    if p == 72:
        return sq(z) * sin(z * 2.71 + y * 0.7 * sin(3 * t))
    if p == 73:
        return sweep(
            sq(z) * (0.5 + 0.5 * sq(phase(1 + 16 * x, s))), y, s, track=0.1 * r
        )
    if p == 74:
        return sq(phase(110 * 2 ** (x * 3) * (1 + 0.5 * sq(phase(3 + y * 14, s))), s))
    if p == 75:
        return sweep(saw(z), 0.28 + 0.43 * y, s, res=2, track=0.13 * r) * (
            0.7 + 0.3 * sq(phase(1 + 9 * x, s))
        )
    if p == 76:
        return sweep(detune(z), 0.55 + 0.4 * l, s, track=0.07 * r)
    if p == 77:
        a = noise.copy()
        for k in range(1, 9):
            idx = np.maximum(
                0, np.arange(len(t)) - (s * k / (100 + x * 1300)).astype(int)
            )
            a += y**k * noise[idx]
        return a * 0.25
    if p == 78:
        return sin(z + 0.4 * sin(z * 2.333)) * np.exp(-t / (0.07 + y))
    return sweep(noise, x, s, res=1) * np.exp(-10 * (phase(2 + 18 * y, s) % 1))


def detune(z):
    return saw(z) + saw(z * 1.01)


def drum(p, t, x, y, f, s, rng):
    n = rng.normal(size=len(t))
    hi = filt(n, 5400, s, "highpass")
    if p in (80, 83, 86, 89):
        k = {80: 52, 83: 43, 86: 38 + 47 * y, 89: 58}[p]
        kick = sin(phase(k + 160 * np.exp(-t * 38) + 0 * t, s)) * np.exp(
            -t * (6 if p == 83 else 10)
        ) + 0.13 * hi * np.exp(-t * 200)
        sn = 0.4 * filt(n, 1300, s, "highpass") * np.exp(
            -t / (0.04 + 0.14 * y if p == 83 else 0.083)
        ) + 0.5 * sin(184 * t) * np.exp(-22 * t)
        if p == 80:
            kick = np.tanh((1 + 3 * y) * kick)
            sn = sweep(sn, 0.45 + 0.55 * y, s)
        if p == 86:
            sn *= y
        a = np.where(x < 0.5, kick, sn)
        if p == 89 and y[0] > 0.5:
            n_rev = min(len(t), int(0.32 * s))
            a[:n_rev] = a[:n_rev][::-1]
        return a
    if p == 81:
        return np.where(
            x < 0.5, sin(44 * t + 30 * (1 - np.exp(-t * 24))), 0.5 * hi
        ) * np.exp(-t / (0.02 + 0.24 * y))
    if p == 82:
        return (sin((158 + 70 * (x < 0.5)) * t) + 0.19 * sin(384 * t)) * np.exp(
            -t * (7 + 38 * y)
        )
    if p == 84:
        return echo(
            (n * 0.45 + sin(96 * t)) * np.exp(-t / (0.02 + 0.18 * x)), s, 0.082, y[0]
        )
    if p == 85:
        return sin(phase(f, s) + 0.6 * y * sin(phase(f * (1 + 4 * y), s))) * np.exp(
            -t * 10
        )
    if p == 87:
        return (
            (
                0.17 * n * np.exp(-38 * t)
                + sin(phase(f, s))
                + 0.48 * sin(phase(1.49 * f, s))
            )
            * np.exp(-3.4 * t)
            * y
        )
    return (sweep(n, x, s) + y * sin(174 * t)) * np.exp(-t * 13)


# Each string encodes the onsets in a 16-step bar, in hexadecimal.
PATTERNS = [
    ("048c", "4c", "26ae"),
    ("038b", "4c", "02468ace"),
    ("06a", "4c", "236aef"),
    ("037a", "4bc", "268ae"),
    ("058a", "4c", "0369be"),
    ("038e", "4c", "12679ae"),
    ("049b", "47c", "026aef"),
    ("048c", "4c", "267ae"),
    ("048c", "4c", "0268ae"),
    ("038a", "4c", "024679acef"),
]


def rhythm(p, t, f, x, y, s, rng, bpm, r):
    beat = 60 / bpm
    a = np.zeros_like(t)
    for i in range(int(t[-1] * 4 / beat) + 1):
        k = round(i * s * beat / 4)
        if k >= len(t):
            break
        end = min(len(t), k + round(s * 0.42))
        u = t[: end - k]
        variant = int((y[k] if p in (91, 98) else x[k]) * 3.99)
        for j, seq in enumerate(PATTERNS[p - 90]):
            step = i % 16
            if j == 2 and p != 99:
                step = (step + variant) % 16
            if format(step, "x") not in seq and not (
                j == 0 and step == 6 and variant >= 2
            ):
                continue
            typ = 81 if j == 2 else (83 if p % 2 else 80)
            xx = np.full_like(u, float(j != 0))
            hit = drum(typ, u, xx, np.full_like(u, 0.24), f[k:end], s, rng)
            if p == 94:
                hit = np.tanh(hit * 2) * np.exp(-7 * u)
            if p == 99 and j == 2:
                hit = sweep(rng.normal(size=len(u)), x[k:end], s) * np.exp(
                    -u / (0.01 + 0.14 * y[k])
                )
            a[k:end] += hit * [1, 0.64, 0.35][j]
        if p in (91, 98) and i % 4 in ((0, 3) if variant < 2 else (1, 2)):
            bass = saw(phase(f[k:end], s))
            a[k:end] += (
                0.55
                * presence(p, bass, r[k:end] if np.ndim(r) else r, s)
                * np.exp(-9 * u)
            )
    if p in (90, 93, 96):
        grain = beat / (4 if p == 90 else 8 if p == 96 else 2 ** (1 + round(y[0] * 4)))
        k = max(1, round(s * grain))
        idx = np.arange(len(a))
        cut = idx // (k * 4) * (k * 4) + idx % k
        mix = 0.65 if p == 93 else y
        a = a * (1 - mix) + a[cut] * mix
    if p == 91:
        a += (
            0.5
            * y
            * a[
                np.maximum(
                    0,
                    np.arange(len(a))
                    - (s * (0.003 + 0.002 * sin(t * 0.64))).astype(int),
                )
            ]
        )
    if p == 92:
        a = sweep(a, 0.72 * y, s, "highpass")
    if p == 95:
        k = 1 + np.rint(y * 25).astype(int)
        a = a[np.arange(len(t)) // k * k]
    if p == 98:
        a = sweep(a, 0.35 + 0.65 * y, s)
    return a


def refine_profile(p, a, t, f, y, s, r):
    """Keep the envelope and pitch controls while adjusting the measured harmonic balance."""
    z = phase(f, s)
    if p == 0:
        q = phase(f * (1 + 0.008 * y * sin(5.3 * t)), s)
        bright = (
            sin(4 * q)
            + 0.45 * sin(7 * q) * np.clip((0.46 - 7 * f / s) * 16, 0, 1)
            + 0.38 * sin(9 * q) * np.clip((0.46 - 9 * f / s) * 16, 0, 1)
        )
        return 0.72 * a + 0.25 * bright + 0.038 * tri(0.25 * q)
    if p == 2:
        return 0.84 * a + 0.38 * (tri(z * 0.5) + tri(z * 0.501))
    if p == 9:
        return 0.77 * a + 0.31 * sq(2 * z) + 0.16 * tri(0.5 * z)
    if p == 20:
        return (
            0.56 * tracking_lp(a, 4200, s, 0.8 * r) + 0.37 * sq(z) + 0.19 * sin(2 * z)
        )
    if p == 21:
        # A damped lower string and a velocity-sensitive hammer transient.
        return (
            0.77 * tracking_lp(a, 1850, s, r)
            + (1 - 0.42 * r)
            * (0.32 * sin(0.5 * z) + 0.09 * sin(0.25 * z))
            * np.exp(-0.85 * t)
            + (0.08 + 0.14 * r) * y * tri(3 * z) * np.exp(-10 * t)
            + 0.20 * 4 * r * (1 - r) * sin(3.004 * z + 0.5) * np.exp(-2.7 * t)
        )
    if p == 23:
        return (
            0.64 * tracking_lp(a, 3450, s, 0.2 * r)
            + 0.24 * tri(z * 0.25)
            + (0.2 + 0.22 * y) * sin(z * 3.008)
        )
    if p == 26:
        return (
            0.54 * tracking_lp(a, 2150, s, r)
            + (1 - 0.32 * r) * 0.45 * tri(0.5 * z)
            + (1 - 0.32 * r) * 0.3 * sin(0.25 * z)
            + 0.14 * sin(z * 1.5)
        )
    if p == 27:
        return 0.72 * tracking_lp(a, 3400, s, r) + 0.29 * tri(0.5 * z) + 0.29 * sin(z)
    if p == 31:
        q = z + 3 * (1 - np.exp(-t * 45))
        return 0.78 * a + 0.20 * tri(q * 0.5) + 0.29 * sin(q * 2) * np.exp(-t * 2)
    if p == 36:
        return 0.78 * a + 0.48 * np.tanh(3.4 * saw(2 * z))
    if p == 39:
        # Decaying phase modulation spreads sidebands around the bass fundamental.
        index = 0.23 + 0.6 * np.exp(-3.5 * t)
        return (
            0.52 * a
            + 0.51 * sin(2 * z + index * sin(7 * z + 0.21 * sin(z * 3)))
            + 0.18 * saw(z * 3)
        )
    if p == 40:
        return (
            0.72 * a + 0.32 * sin(2 * z + 0.17 * y * sin(3 * z)) + 0.11 * tri(0.5 * z)
        )
    if p == 42:
        carrier = (
            sin(9 * z)
            + 0.48 * sin(19 * z)
            + 0.32 * sin(31 * z) * np.clip((0.46 - 31 * f / s) * 16, 0, 1)
        )
        return 0.39 * a + 0.55 * saw(z) * carrier + 0.37 * sin(4 * z)
    if p == 43:
        return 0.76 * a + 0.26 * sq(2 * z) + 0.13 * sq(4 * z)
    if p == 44:
        driven = np.tanh(5 * (saw(2 * z) + 0.36 * saw(6 * z)))
        return 0.3 * a + 0.24 * driven + 1.1 * filt(driven, 1500, s, "highpass")
    if p == 47:
        return 0.89 * a + 0.23 * tri(z * 0.5)
    if p == 48:
        return 0.65 * a + 0.38 * np.tanh(3 * saw(3 * z))
    if p in CHORDS:
        lower = synthesize(p, t, f * 0.5, y, s)
        return (
            0.59
            * tracking_lp(
                a, 1050 if p == 51 else 2600, s, 0.60 * r if p == 51 else 0.65 * r
            )
            + 0.62 * (1 - 0.18 * r) * lower
        )
    if p == 75:
        return 0.69 * tracking_lp(a, 2300, s, 0.78 * r) + 0.32 * sweep(
            saw(z), 0.28 + 0.25 * y, s, res=1.4, track=0.12 * r
        )
    return a


def render(
    p,
    t,
    x,
    y,
    note,
    s,
    bpm,
    duration,
    rng,
    mode="model",
    bank=None,
    *,
    correction=True,
    equalize=True,
    tracking=True,
):
    # Oversample the upper extension to keep oscillator products out of the audible band.
    if (
        tracking
        and correction
        and not bank
        and p < 60
        and s <= 48000
        and np.max(note) > 84
    ):
        grid = np.arange(len(t) * 2) / 2

        def expand(v):
            return np.interp(grid, np.arange(len(t)), np.broadcast_to(v, t.shape))

        high = render(
            p,
            t[0] + grid / s,
            expand(x),
            expand(y),
            expand(note),
            2 * s,
            bpm,
            duration,
            rng,
            mode,
            bank,
            correction=correction,
            equalize=equalize,
            tracking=tracking,
        )
        result = resample_poly(high, 1, 2, axis=0)
        result[-1] = 0.0
        return result
    freq = 440 * 2 ** ((note - 69) / 12)
    tune = mode == "model" and not bank and correction
    r = register(p, note, s) if tracking and correction and not bank else 0.0
    if bank:
        a = sampler(bank, freq, s)
    elif p < 50:
        a = lead(p, t, freq, x, y, s, rng, r)
    elif p in CHORDS and mode == "model":
        a = synthesize(p, t, freq, y, s)
    elif p < 60:
        a = chord(p, t, freq, y, s, r)
    elif p < 80:
        a = effects(p, t, freq, x, y, s, rng, r)
    elif p < 90:
        a = drum(p, t, x, y, freq, s, rng)
    else:
        a = rhythm(p, t, freq, x, y, s, rng, bpm, r)
    if tune and p in (1, 3, 4, 6, 11, 12, 25, 52, 78, 82, 85):
        z = phase(freq, s)
        if p == 1:
            a = (
                0.64 * a
                + 0.37 * (saw(z) + 0.63 * saw(1.498 * z))
                + 0.26 * tri(z * 0.5)
                + 0.14 * tri(z * 0.25)
            )
        elif p == 3:
            a = 0.80 * a + 0.44 * sin(2 * z) + 0.31 * sin(3 * z) + 0.13 * sin(4 * z)
        elif p == 4:
            a = 0.46 * a + 0.54 * tri(z * 0.5) + 0.35 * sin(z)
        elif p == 6:
            a = (
                0.91 * a
                + 0.29 * tri(z * 0.5)
                + 0.17 * sin(z * 0.25)
                + 0.1 * sin(z * 2.98)
            )
        elif p == 11:
            q = phase(freq * 2 ** (np.floor(y * 2.99) - 1), s)
            a = 0.66 * a + 0.34 * saw(2 * q) + 0.18 * sq(4 * q)
        elif p == 12:
            bass = phase(130.8128 * 2 ** (np.rint(y * 12) / 12), s)
            a = (
                0.82 * sin(z)
                + 0.51 * sin(bass)
                + 0.21 * sin(2 * bass)
                + 0.13 * sin(2 * z)
            )
        elif p == 25:
            a = 0.85 * a + 0.32 * sin(z * 0.5) + 0.14 * sin(z * 0.25) * np.exp(-3 * t)
        elif p == 52:
            for j, n in enumerate((0, 4, 7)):
                q = z * 2 ** (n / 12) * (1 + 0.00075 * j)
                a += (
                    0.19 * sin(q * 0.5) + y * (0.29 * sin(q * 6) + 0.14 * sin(q * 8))
                ) / np.sqrt(3)
        elif p == 78:
            a = 0.83 * a + (0.34 * tri(z * 0.5) + 0.17 * saw(z * 0.25)) * np.exp(
                -t / (0.08 + y)
            )
        elif p == 82:
            # Membrane and a short noisy slap, with mute still controlled by Y.
            body = phase(234 + 82 * (x < 0.5) + 84 * np.exp(-t * 65), s)
            a = (sin(body) + 0.13 * sin(1.56 * body)) * np.exp(-t * (7 + 38 * y))
            a += 0.28 * filt(rng.normal(size=len(t)), 6200, s) * np.exp(-95 * t)
        elif p == 85:
            a = 0.88 * a + 0.25 * sin(z * 0.5 + 0.42 * y * sin(z * 0.25)) * np.exp(
                -10 * t
            )
    if not bank and mode == "model" and p in PAIRS and PAIRS[p] in profiles():
        profile = profiles()[PAIRS[p]]
        model_freq = freq
        if p == 0:
            model_freq = freq * (1 + 0.008 * y * sin(5.3 * t))
        target = matched(profile, phase(model_freq, s), t, model_freq, s)
        mix = np.clip(0.91 - abs(y - 0.5) * 1.2, 0.25, 0.91)
        a = (1 - mix) * a + mix * target
    if tune and (p in PAIRS or p in CHORDS):
        a = refine_profile(p, a, t, freq, y, s, r)
    if p == 24 and not bank:
        a += 0.42 * y * tri(phase(freq * 1.5, s))
    if p == 49 and not bank:
        a += 0.45 * y * sin(phase(freq * 3, s)) * np.exp(-8 * t)
    if p in (2, 9, 10, 16, 30, 32, 35, 36, 37, 38, 42, 43, 44, 45, 46, 47):
        a = sweep(
            a,
            np.clip(0.25 + 0.76 * y + (0.23 * sin(0.5 * t) if p == 10 else 0), 0, 1),
            s,
            res=0.9 if p == 32 else 0.15,
            track=(0.13 if p in (2, 35, 45, 47) else 0.06) * r,
        )
    if p < 90:
        a = presence(p, a, r, s)
    if p == 28 and np.any(r):
        a += 0.25 * r * r * sin(phase(freq * 3.008, s))
    if p == 29 and np.any(r):
        a += 0.052 * r * sin(phase(freq * 3.001, s))
    if p in (20, 27, 29):
        a = (a + 0.045 * rng.normal(size=len(t))) * (0.18 + 0.95 * y)
    if p in (21, 26):
        a *= 0.18 + 0.95 * y
    if p == 3:
        a *= y
    if p in (6, 31, 39, 48):
        a *= np.exp(-t / (0.07 + 1.9 * y))
    if p in (18, 23, 25):
        a *= np.exp(-t * 1.75)
    if p == 21:
        a *= np.exp(-0.5 * t)
    if p == 26:
        a *= np.exp(-2.3 * t)
    if p in (24, 54):
        attack = 0.085
    elif p in (0, 20, 27, 29):
        attack = 0.022
    else:
        attack = 0.001 if p >= 80 else 0.004
    release = 0.18 if p in (0, 6, 18, 21, 23, 24, 25, 26, 54, 57, 87) else 0.026
    env = np.minimum(1, t / attack) * np.exp(-np.maximum(0, t - duration) / release)
    a = a * env
    if p in (0, 1, 7, 18, 78, 92, 94, 97, 99):
        wet = float(y.mean()) * 0.65
        delay = 60 / bpm * 0.75 if p != 18 else 0.055 + 0.36 * y[0]
        if p == 1:
            wet = 0.47
        tail = echo(a, s, delay, wet, 0.3 + wet * 0.48) - a
        if p == 1:
            tail = sweep(tail, y, s, track=0.06 * r)
    else:
        tail = np.zeros_like(a)
    pan = (
        2 * y - 1
        if p == 1
        else 2 * x - 1
        if p in (13, 75, 76, 81)
        else 0.9 * sin(phase(0.2 + 7 * y, s))
        if p == 63
        else y * sin(1.5 * t)
        if p == 7
        else 0
    )
    stereo = np.column_stack(
        (
            a * np.sqrt(1 - pan) + tail,
            a * np.sqrt(1 + pan) + 0.78 * np.pad(tail, (int(0.013 * s), 0))[: len(a)],
        )
    )
    if tune and equalize:
        stereo = adjust(p, stereo, s, r)
    stereo[-max(2, int(0.003 * s)) :] *= np.linspace(
        1, 0, min(len(a), max(2, int(0.003 * s)))
    )[:, None]
    if mode == "model" and not bank:
        stereo *= level_gains().get(str(p), 1.0)
    return stereo
