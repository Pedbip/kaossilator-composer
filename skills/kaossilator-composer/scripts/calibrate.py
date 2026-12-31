"""Fit moving harmonic envelopes from one-shots. No audio is stored in the profiles."""

import argparse
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BANK = ASSETS / "samples"
# Candidates by sound family, not documented patch identities.
PAIRS = {
    0: "L01",
    2: "L02",
    9: "L03",
    20: "A01",
    21: "A02",
    23: "A03",
    24: "A04",
    26: "A06",
    27: "A07",
    31: "B14",
    32: "B03",
    33: "B06",
    34: "B07",
    35: "B09",
    36: "B04",
    38: "B05",
    39: "B01",
    40: "B08",
    41: "B02",
    42: "B11",
    43: "B16",
    44: "B12",
    45: "B15",
    47: "B10",
    48: "B13",
    49: "B17",
    65: "S01",
    72: "S02",
    75: "S03",
}
LOW = {"B02", "B06", "B09", "B10", "B13", "B15", "L03"}


def load(path):
    a, s = sf.read(path, always_2d=True)
    x = a.mean(1)
    if not np.isfinite(x).all() or np.max(abs(x)) < 1e-5:
        raise ValueError(f"Silent or invalid sample: {path}")
    return x, s


def spectrum(x, s, f, t):
    size = round(s * 0.08)
    start = round(s * t) - size // 2
    z = x[start : start + size]
    fft = abs(np.fft.rfft((z - z.mean()) * np.hanning(len(z)), s)) * 4 / len(z)
    h = f * np.arange(1, 33)
    return np.array(
        [
            np.max(fft[max(1, round(v * 0.98) - 4) : round(v * 1.02) + 5], initial=0.0)
            for v in h
        ]
    )


def measure(path, note):
    a, s = load(path)
    start = int(np.flatnonzero(abs(a) > 0.045 * max(abs(a)))[0])
    x = a[start:]
    w = s // 100
    level = np.std(x[: len(x) // w * w].reshape(-1, w), axis=1)
    end = (np.flatnonzero(level > 0.025 * level.max())[-1] + 1) * w
    if end < 0.18 * s:
        raise ValueError(f"{path}: use at least 180 ms of signal")
    f = 440 * 2 ** ((note - 69) / 12)
    times = np.arange(0.05, min(3, end / s - 0.039), 0.12)
    amps = np.array([spectrum(x, s, f, t) for t in times])
    peak = amps.max()
    return {
        "note": note,
        "start": start,
        "end": int(start + end),
        "sr": s,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "seconds": round(end / s, 3),
        "attackMs": int(np.argmax(level > 0.75 * level.max()) * 10),
        "times": times.round(3).tolist(),
        "amps": (amps / peak).round(5).tolist(),
    }


@lru_cache(maxsize=1)
def profiles():
    path = ASSETS / "profiles.json"
    result = json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
    additional = ASSETS / "additional.json"
    if additional.exists():
        result.update(json.loads(additional.read_text(encoding="utf8")))
    return result


@lru_cache(maxsize=1)
def level_gains():
    table = ASSETS / "levels.json"
    return json.loads(table.read_text(encoding="utf8")) if table.exists() else {}


def extra_bass(path, copy):
    x, s = load(path)
    row = measure(path, 36)
    row["source"] = "https://op1.fun/users/electrafa/patches/kaossilator1"
    row["author"] = "electrafa"
    row["license"] = "CC BY 4.0"
    row["model"] = "Kaossilator, unknown version and program"
    if copy:
        BANK.mkdir(exist_ok=True)
        a = x[max(0, row["start"] - round(s * 0.003)) : row["end"]]
        a = a / max(abs(a))
        a[-s // 100 :] *= np.linspace(1, 0, s // 100)
        sf.write(BANK / "E01.flac", a, s, subtype="PCM_24")
    (ASSETS / "additional.json").write_text(
        json.dumps({"E01": row}, indent=1) + "\n", encoding="utf8"
    )


def matched(profile, phase, t, freq, sr):
    # Additive resynthesis with a soft rolloff below Nyquist.
    a = np.asarray(profile["amps"])
    out = np.zeros_like(t)
    for h, amp in enumerate(a.T, 1):
        if amp.max() < 0.004:
            continue
        gain = np.interp(t, profile["times"], amp) * np.clip(
            (0.48 - h * freq / sr) * 20, 0, 1
        )
        out += gain * np.sin(2 * np.pi * h * phase + (0.71 * h * h))
    return out / max(0.1, np.max(np.linalg.norm(a, axis=1)))


@lru_cache(maxsize=16)
def recorded(name):
    if name not in profiles():
        raise ValueError(f"Unknown bank patch {name}")
    path = BANK / (name + ".flac")
    if not path.exists():
        raise ValueError("Local sample bank missing. See references/calibration.md")
    x, s = load(path)
    return x, s


def sampler(name, freq, sr):
    x, s = recorded(name)
    root = 440 * 2 ** ((profiles()[name]["note"] - 69) / 12)
    pos = np.cumsum(freq / root * s / sr)
    return np.interp(pos - pos[0], np.arange(len(x)), x, right=0)


def build(folder, copy):
    result = {}
    for path in sorted(folder.glob("Kaoss_*.mp3")):
        name = path.stem[6:]
        row = measure(path, 36 if name in LOW else 48)
        if copy:
            BANK.mkdir(exist_ok=True)
            x, s = load(path)
            a = x[max(0, row["start"] - round(s * 0.003)) : row["end"]]
            a = a / max(abs(a))
            a[-s // 100 :] *= np.linspace(1, 0, s // 100)
            sf.write(BANK / (name + ".flac"), a, s, subtype="PCM_24")
        result[name] = row
    if len(result) != 32:
        raise ValueError("Expected the 32 Kimura files. Profiles left unchanged.")
    (ASSETS / "profiles.json").write_text(
        json.dumps(result, indent=1) + "\n", encoding="utf8"
    )
    print(len(result), "profiles fitted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--folder", type=Path)
    group.add_argument("--sample", type=Path)
    group.add_argument("--electrafa", type=Path)
    parser.add_argument("--note", type=int, default=60)
    parser.add_argument("--copy-local", action="store_true")
    args = parser.parse_args()
    if args.electrafa:
        extra_bass(args.electrafa, args.copy_local)
    elif args.folder:
        build(args.folder, args.copy_local)
    else:
        print(json.dumps(measure(args.sample, args.note), indent=1))
