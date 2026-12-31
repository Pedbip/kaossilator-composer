"""Exercise every panel entry and the export path without requiring third party audio."""

import itertools
import json
import sys
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from calibrate import ASSETS, PAIRS, level_gains, profiles
from kaossilator import export, performance
from panel import GATES, PROGRAMS, SCALES, gate_windows, loop_length, notes
from polyphonic import CHORDS, fits
from tone_match import apply, kernel, register_curves, settings, upper_kernel, video_id
from voices import render


def check():
    assert (len(PROGRAMS), len(SCALES), len(GATES)) == (100, 32, 50)
    for i, pat in enumerate(GATES):
        seq = list(gate_windows(i, 8))
        assert seq and seq[0][0] == 0 and all(0 <= a < b <= 8 for a, b in seq)
        assert all(a[1] <= b[0] + 1e-7 for a, b in itertools.pairwise(seq))
    for scale in SCALES:
        pitches = notes(0, np.linspace(0, 1, 800), scale, 60)
        assert pitches[0] == 60 and pitches[-1] == 84 and np.min(np.diff(pitches)) >= 0
    assert [loop_length(8, b) for b in (20, 37.5, 75, 120)] == [2, 4, 8, 8]
    assert set(PAIRS.values()) <= profiles().keys()
    assert set(level_gains()) == {str(p) for p in range(100) if p not in PAIRS}
    assert all(abs(20 * np.log10(v)) <= 9.001 for v in level_gains().values())
    assert set(CHORDS.values()) <= profiles().keys()
    for p, name in CHORDS.items():
        assert fits()[str(p)]["sha256"] == profiles()[name]["sha256"]
    assert set(map(int, settings())) == set(range(100))
    measurements = json.loads((ASSETS / "listening.json").read_text(encoding="utf8"))
    assert [r[0] for r in measurements] == list(range(100))
    last = {}
    for p, start, end, fit, test in measurements:
        src = video_id(p)
        assert last.get(src, 0) <= start < end <= (596 if p == 0 else 1103)
        last[src] = end
        data = settings()[str(p)]
        assert (start, end) == (data["start"], data["end"])
        for vector in (fit, test):
            assert len(vector) == 13 and min(vector) >= -63 and max(vector) == 0
    assert set(map(int, register_curves())) == {
        p for p in range(90) if PROGRAMS[p]["scale"]
    }
    for k, curve in register_curves().items():
        assert len(curve) == 13 and np.max(np.abs(curve)) <= 3.0
        for rate in (44100, 48000):
            assert np.isfinite(upper_kernel(int(k), rate)).all()
    impulse = np.zeros((2048, 2))
    impulse[0] = [1, -0.5]
    for key, value in settings().items():
        assert len(value["db"]) == 13 and np.max(np.abs(value["db"])) <= 14.81
        assert 0 < value["start"] < value["end"] <= 1103
        for rate in (44100, 48000):
            response = apply(impulse, kernel(int(key), rate))
            assert np.isfinite(response).all() and np.max(abs(response)) > 0
            assert np.allclose(response[:, 0], -2 * response[:, 1])
    sr = 44100
    t = np.arange(round(sr * 0.54)) / sr
    x = np.linspace(0.01, 0.99, len(t))
    for p in range(100):
        f = notes(p, x, "ION", 60)
        a = render(p, t, x, x[::-1], f, sr, 112, 0.48, np.random.default_rng(80))
        assert not np.any(a[-1])
        assert a.shape == (len(t), 2) and np.isfinite(a).all() and np.std(a) > 1e-4, p
    # Verify the octave and 3rd/7th switch with steady-state spectral peaks.
    for p, expected in ((51, [(156, 233), (311, 466)]), (57, [(311, 466), (330, 494)])):
        for v, targets in enumerate(expected):
            wave = render(
                p,
                t,
                0 * t,
                t * 0 + v,
                t * 0 + 48,
                sr,
                120,
                0.52,
                np.random.default_rng(0),
            )
            mag = abs(np.fft.rfft(wave[:, 0] * np.hanning(len(t)), sr))
            for hz in targets:
                assert max(mag[hz - 3 : hz + 4]) > 0.03 * max(mag), (p, v, hz)
    score = {
        "loop": 2,
        "repeat": 2,
        "bpm": 120,
        "tracks": [{"program": "L.09", "gate": 0, "events": [{"dur": 2, "x": 0.5}]}],
    }
    a, b, mid, rows = performance(score, 48000)
    assert np.allclose(a, b[0]) and len(a) == round(48000 * 3.2)
    assert len([m for m in mid.tracks[1] if m.type == "note_on"]) == 16
    assert rows[0][5] == 72
    base = Path(sys.argv[1] if len(sys.argv) > 1 else "output/test") / "loop"
    export(score, base, 48000, True, True, "model")
    assert sf.info(str(base) + ".wav").subtype == "PCM_24"
    assert sf.info(str(base) + ".mp3").channels == 2
    assert len(mido.MidiFile(str(base) + ".mid").tracks) == 2
    print(
        "100 programs, 32 scale settings, 50 gates, low-tempo loop, MIDI, stems and stereo export passed."
    )


if __name__ == "__main__":
    check()
