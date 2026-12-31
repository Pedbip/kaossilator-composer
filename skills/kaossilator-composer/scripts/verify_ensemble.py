"""Fast local tests plus optional checks on the Paper Satellites integration render."""

import json
import sys
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from followers import PPQ, VOICES, synth_score, touches, triggers
from kaossilator import gestures
from panel import ASSETS
from partners import ENGINES, synced
from voicings import intervals


def check():
    def follow(p, **event):
        score = {
            "bpm": 120,
            "tracks": [{"program": p, "events": [{"dur": 2, **event}]}],
        }
        return list(touches(score, gestures, "model"))

    assert intervals(51, 0.45) == (3, 10, 12, 19)
    assert intervals(51, 0.45, "synth") == (0, 4, 7)
    assert intervals(55, 0) == (0, 7, 12)
    assert intervals(57, 0.49) == (0, 12, 15, 19, 22)
    assert intervals(57, 0.5) == (0, 12, 16, 19, 23)
    assert intervals(59, 0.49) == (0, 3, 7, 10)
    assert intervals(59, 0.5) == (0, 4, 7, 11)
    fits = json.loads((ASSETS / "chords.json").read_text())
    for p in (51, 57):
        assert set(intervals(p, 0.8)) == {
            c["interval"] for c in fits[str(p)]["components"]
        }
    events = follow(57, xy=[[0, 0, 0], [2, 0, 1]])
    assert [row[1] for row in events] == [0, PPQ]
    assert [row[3] for row in events] == [(48, 60, 63, 67, 70), (48, 60, 64, 67, 71)]
    for p in range(100):
        take = synth_score(follow(p), "cross", 120)
        assert take["tracks"][0]["bars"][0][0][1]
    for voice in VOICES:
        assert synth_score(events, voice, 120)["tracks"][0]["voice"] == voice
    assert synth_score(follow(51), {"follow": "root"}, 120)["tracks"][0]["bars"][0][0][
        1
    ] == [48]
    assert len(follow(43, gate=0)) == 8
    assert synth_score(follow(83), {"follow": "hits", "note": 41}, 120)["tracks"][0][
        "bars"
    ][0][0][1] == [41]

    def msg(kind, **kw):
        return mido.Message(kind, **kw)

    seq = [
        msg("control_change", control=c, value=v)
        for c, v in [(101, 0), (100, 0), (6, 12)]
    ]
    seq += [msg("pitchwheel", pitch=-4096), msg("note_on", note=65, velocity=91)]
    attacks = list(
        triggers(
            [("bend", [(0, 0, m) for m in seq] + [(960, 0, msg("note_off", note=65))])]
        )
    )
    assert attacks[0][3] == (59,)
    for invalid in ({"bpm": 130}, {"tempoMap": [[0, 100]]}, {"speed": 0.9}):
        try:
            synced("chiptune", invalid, 120)
        except ValueError:
            continue
        raise AssertionError("Unexpected change of ensemble tempo")
    print(
        "100 KO-1 programs, chord switches, gates, MIDI pitch bend and seven synth voices passed."
    )


def check_mix(base):
    mix, sr = sf.read(str(base) + ".wav")
    assert np.isfinite(mix).all() and 0 < abs(mix).max() < 1
    acc = np.zeros_like(mix)
    score = json.loads(Path(str(base) + ".json").read_text(encoding="utf8"))
    instruments = ["kaossilator"] + [p["instrument"] for p in score["ensemble"]]
    assert set(instruments) == set(ENGINES) | {"kaossilator"}
    for i, n in enumerate(instruments, 1):
        at = score["ensemble"][i - 2].get("at", 0) if i > 1 else 0
        start = round(at * 60 * sr / score["bpm"])
        for suffix in ("", "-synth"):
            a, rate = sf.read(f"{base}-{i:02}-{n}{suffix}.wav")
            assert rate == sr and a.shape == mix.shape and np.std(a) > 1e-6
            assert not np.any(a[:start])
            acc += a
    assert np.allclose(acc, mix, atol=1e-6)
    mid = mido.MidiFile(str(base) + ".mid")
    assert abs(mid.length - len(mix) / sr) < 0.002
    assert len({m.port for t in mid.tracks for m in t if m.type == "midi_port"}) >= 18
    print(
        "Nine native players, nine Stylophone followers, offsets, MIDI ports, durations and stem sum passed."
    )


if __name__ == "__main__":
    check()
    if len(sys.argv) > 1:
        check_mix(Path(sys.argv[1]))
