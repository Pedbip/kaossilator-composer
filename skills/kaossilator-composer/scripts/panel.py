import json
import re

import numpy as np
from calibrate import ASSETS

PANEL = json.loads((ASSETS / "panel.json").read_text(encoding="utf8"))
PROGRAMS = PANEL["programs"]
SCALES = PANEL["scales"]
GATES = PANEL["gates"]


def program(value):
    for i, row in enumerate(PROGRAMS):
        if str(value).lower() in (
            row["id"].lower(),
            row["name"].lower(),
            str(i),
            f"{i:02}",
        ):
            return i
    raise ValueError(f"Unknown program {value}")


def key(value):
    m = re.fullmatch(r"([A-Ga-g])([#b]?)([0-8])", value)
    if not m:
        raise ValueError(f"Use note names such as C4 or Eb3, got {value}")
    return (
        12 * (1 + int(m[3]))
        + "C D EF G A B".index(m[1].upper())
        + {"#": 1, "b": -1, "": 0}[m[2]]
    )


def register_shift(p):
    return 24 if 30 <= p < 50 or p in (87, 91, 98) else 12 if 50 <= p < 60 else 0


def notes(p, x, scale, root):
    steps = SCALES[scale]["notes"]
    base = root - register_shift(p)
    if not PROGRAMS[p]["scale"]:
        return np.zeros_like(x) + 60
    if not steps:
        return base + 24 * x
    i = np.rint(x * len(steps) * 2).astype(int)
    return base + np.array(steps)[i % len(steps)] + 12 * (i // len(steps))


def gate_windows(gate, dur):
    if gate is None:
        yield 0, dur
        return
    if type(gate) != int or not 0 <= gate < 50:
        raise ValueError("gate must be null or 0..49")
    pat = GATES[gate]
    for offset in np.arange(0, dur, pat["length"]):
        for a, b in pat["steps"]:
            if a + offset < dur - 1e-7:
                yield a + offset, min(dur, b + offset)


def loop_length(beats, bpm):
    if beats not in (1 / 16, 1 / 8, 1 / 4, 0.5, 1, 2, 4, 8):
        raise ValueError("Invalid KO-1 loop length")
    return beats * (0.25 if bpm < 37.5 else 0.5 if bpm < 75 else 1)
