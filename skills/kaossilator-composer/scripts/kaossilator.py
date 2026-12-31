"""Kaossilator Composer — render a performance or audition a KO-1 program."""

import argparse
import csv
import json
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from calibrate import level_gains, profiles
from followers import VOICES
from panel import (
    ASSETS,
    PROGRAMS,
    SCALES,
    gate_windows,
    key,
    loop_length,
    notes,
    program,
)
from partners import paths, players
from tone_match import settings, source_url
from voices import render
from voicings import chords


def xy(event, dur):
    path = np.array(
        event.get("xy", [[0, event.get("x", 0), event.get("y", 0.55)]]), dtype=float
    )
    if (
        path.ndim != 2
        or path.shape[1] != 3
        or not len(path)
        or not np.isfinite(path).all()
        or path[0, 0] != 0
        or (np.diff(path[:, 0]) <= 0).any()
        or path[-1, 0] > dur + 1e-6
        or ((path[:, 1:] < 0) | (path[:, 1:] > 1)).any()
    ):
        raise ValueError(
            "Use xy=[[0,x,y], ...] in increasing beats, positions in 0..1, within dur"
        )
    return path.T


def gestures(track, score, bpm):
    loop = loop_length(score["loop"], bpm) if "loop" in score else None
    repeats = track.get("repeat", score.get("repeat", 1))
    if type(repeats) != int or not 1 <= repeats <= 2048 or (not loop and repeats != 1):
        raise ValueError("Use a loop with an integer repeat count")
    for i in range(repeats):
        for e in track["events"]:
            p = program(e.get("program", track.get("program", 0)))
            at = float(e.get("at", 0))
            dur = float(e["dur"])
            if not 0 < dur <= 1024 or not 0 <= at <= 100000:
                raise ValueError("Invalid event timing")
            if loop and at + dur > loop + 1e-5:
                raise ValueError(f"Gesture extends past loop of {loop} beats")
            gate = e.get("gate", track.get("gate"))
            if gate is not None and not PROGRAMS[p]["gate"]:
                raise ValueError(f"Gate not available for {p}")
            scale = e.get(
                "scale", track.get("scale", score.get("scale", "ION"))
            ).upper()
            if scale not in SCALES:
                raise ValueError("Unknown scale " + scale)
            root = key(e.get("key", track.get("key", score.get("key", "C4"))))
            pos = xy(e, dur)
            for a, b in gate_windows(gate, dur):
                yield (
                    at + i * (loop or 0) + a,
                    b - a,
                    p,
                    pos,
                    a,
                    root,
                    scale,
                    e.get("bank", track.get("bank")),
                    float(e.get("gain", 1)),
                )


def performance(score, sr, mode="model"):
    bpm = float(score.get("bpm", 120))
    if not 20 <= bpm <= 300:
        raise ValueError("BPM outside 20..300")
    beat = 60 / bpm
    tracks = score["tracks"]
    if not tracks:
        raise ValueError("Empty score")
    plan = [list(gestures(tr, score, bpm)) for tr in tracks]
    last = max((at + dur for row in plan for at, dur, *_ in row), default=0)
    if "loop" in score:
        last = max(
            last,
            loop_length(score["loop"], bpm)
            * max(tr.get("repeat", score.get("repeat", 1)) for tr in tracks),
        )
    length = round(sr * (beat * last + float(score.get("tail", 1.2))))
    if length <= 0 or length < round(sr * beat * last):
        raise ValueError("Invalid tail")
    midi = mido.MidiFile(ticks_per_beat=960)
    midi.add_track("KO-1").append(
        mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm))
    )
    rows = []
    stems = []
    rng = np.random.default_rng(score.get("seed", 7))
    for j, (tr, row) in enumerate(zip(tracks, plan)):
        audio = np.zeros((length, 2), dtype=np.float32)
        channel = j % 16
        mt = midi.add_track(
            str(tr.get("name", "XY " + str(j + 1)))
            .encode("latin1", "replace")
            .decode("latin1")
        )
        mt.append(mido.MetaMessage("midi_port", port=j // 16))
        messages = []

        def add(when, kind, messages=messages, channel=channel, **values):
            messages.append(
                (round(when * 960), mido.Message(kind, channel=channel, **values))
            )

        for at, dur, p, (times, xs, ys), offset, root, scale, bank, vol in row:
            start = round(sr * beat * at)
            sec = beat * dur
            end = min(
                length,
                start
                + max(
                    2,
                    round(
                        sr
                        * (
                            sec
                            + (
                                1.18
                                if p in (0, 1, 7, 18, 78, 92, 94, 97, 99)
                                else 0.65
                                if p in (6, 21, 23, 24, 25, 26, 54, 57, 87)
                                else 0.11
                            )
                        )
                    ),
                ),
            )
            if end <= start:
                continue
            t = np.arange(end - start) / sr
            u = offset + np.minimum(t / beat, dur)
            x = np.interp(u, times, xs)
            y = np.interp(u, times, ys)
            note = notes(p, x, scale, root)
            a = render(p, t, x, y, note, sr, bpm, sec, rng, mode, bank)
            if not np.isfinite(a).all():
                raise ValueError(f"Non-finite output on {p}")
            gain = float(tr.get("gain", 1)) * vol
            if not np.isfinite(gain) or gain < 0:
                raise ValueError("Use a finite non-negative gain")
            audio[start:end] += a * gain
            add(at, "program_change", program=p)
            add(at, "pitchwheel", pitch=0)
            prev = None
            for idx in range(
                0, min(len(t), max(1, round(sec * sr))), max(1, round(sr / 80))
            ):
                when = at + t[idx] / beat
                nn = int(np.clip(round(note[idx]), 0, 127))
                if p in (80, 83, 86, 89):
                    nn = 36 if x[idx] < 0.5 else 38
                if nn != prev:
                    if prev is not None:
                        add(when, "note_off", note=prev)
                    add(
                        when,
                        "note_on",
                        note=nn,
                        velocity=int(np.clip(96 * gain, 1, 127)),
                    )
                    prev = nn
                if scale == "OFF" and PROGRAMS[p]["scale"]:
                    add(
                        when,
                        "pitchwheel",
                        pitch=int(np.clip((note[idx] - nn) * 4096, -8192, 8191)),
                    )
                for cc, v in ((16, x[idx]), (74, y[idx])):
                    add(when, "control_change", control=cc, value=round(v * 127))
                rows.append(
                    (
                        j + 1,
                        round(when, 6),
                        PROGRAMS[p]["id"],
                        round(x[idx], 5),
                        round(y[idx], 5),
                        round(note[idx], 4),
                        bank or "",
                    )
                )
            if prev is not None:
                add(at + dur, "note_off", note=prev)
        cursor = 0
        for tick, msg in sorted(messages, key=lambda z: z[0]):
            msg.time = tick - cursor
            mt.append(msg)
            cursor = tick
        stems.append(audio)
    mix = sum(stems)
    factor = (
        0.86 / max(1e-6, *(float(abs(a).max()) for a in [mix, *stems]))
        if score.get("normalize", True)
        else 1
    )
    for a in stems:
        a *= factor
    return mix * factor, stems, midi, rows


def export(score, out, sr, mp3, stems, mode):
    mix, parts, mid, rows = performance(score, sr, mode)
    out.parent.mkdir(parents=True, exist_ok=True)
    prefix = str(out)
    sf.write(prefix + ".wav", mix, sr, subtype="PCM_24")
    if mp3:
        sf.write(prefix + ".mp3", mix, sr, format="MP3", compression_level=0.16)
    if stems:
        for i, part in enumerate(parts, 1):
            sf.write(f"{prefix}-{i:02}.wav", part, sr, subtype="PCM_24")
    mid.save(prefix + ".mid")
    with open(prefix + ".csv", "w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(("track", "beat", "program", "x", "y", "note", "sample"))
        writer.writerows(rows)
    Path(prefix + ".json").write_text(
        json.dumps(score, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
    print(
        f"{out} | {len(mix) / sr:.2f}s | {sr} Hz | {len(parts)} tracks | peak {abs(mix).max():.3f}"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group(required=True)
    for flag in [
        "demo",
        "programs",
        "scales",
        "banks",
        "calibration",
        "players",
        "chords",
        "gates",
    ]:
        group.add_argument("--" + flag, action="store_true")
    group.add_argument("--score", type=Path)
    group.add_argument("--audition")
    ap.add_argument("--gate", type=int)
    ap.add_argument("--bank")
    ap.add_argument("--key", default="C4")
    ap.add_argument("--scale", default="ION")
    ap.add_argument("--bpm", type=float, default=120)
    ap.add_argument("--mode", choices=["model", "synth"], default=None)
    ap.add_argument("--out", type=Path, default=Path("output/kaossilator"))
    ap.add_argument("--rate", type=int, choices=[44100, 48000], default=44100)
    ap.add_argument("--mp3", action="store_true")
    ap.add_argument("--stems", action="store_true")
    ap.add_argument(
        "--skill",
        action="append",
        default=[],
        metavar="NAME=PATH",
        help="Trusted companion checkout or skill directory",
    )
    ap.add_argument(
        "--with-synth",
        choices=VOICES,
        help="Double the KO-1 part with Stylophone Composer",
    )
    ap.add_argument(
        "--stylophone-dir",
        type=Path,
        help="Trusted Stylophone checkout or skill directory",
    )
    ap.add_argument(
        "--stylophone-score",
        type=Path,
        help="Add a complete Stylophone JSON to a KO-1 score",
    )
    ap.add_argument(
        "--export-stylophone",
        action="store_true",
        help="Write OUT.stylophone.json from KO-1 gestures without companion installation",
    )
    a = ap.parse_args()
    if a.stylophone_dir:
        a.skill.append(f"stylophone={a.stylophone_dir}")
    overrides = paths(a.skill)
    if a.players:
        players(overrides)
        return
    if a.chords:
        chords(a.key, a.mode or "model")
        return
    if a.gates:
        from panel import GATES

        for i, g in enumerate(GATES):
            print(i, g["length"], "beats", g["steps"])
        return
    if a.calibration:
        for p, row in enumerate(PROGRAMS):
            status = f"13 bands / {source_url(p, settings()[str(p)]['start'])}"
            db = 20 * np.log10(level_gains().get(str(p), 1.0))
            print(row["id"], row["name"], "|", status, "|", f"{db:+.2f} dB")
        return
    if a.programs:
        for row in PROGRAMS:
            print(
                row["id"],
                row["name"],
                "| X",
                row["x"],
                "| Y",
                row["y"],
                "| scale",
                row["scale"],
                "gate",
                row["gate"],
            )
        return
    if a.scales:
        for k, v in SCALES.items():
            print(k, v["name"], v["notes"])
        return
    if a.banks:
        for k, v in profiles().items():
            print(
                k,
                v["note"],
                v["seconds"],
                "s",
                (ASSETS / "samples" / (k + ".flac")).is_file(),
            )
        return
    if a.audition is not None:
        score = {
            "key": a.key,
            "scale": a.scale,
            "bpm": a.bpm,
            "tracks": [
                {
                    "program": a.audition,
                    "gate": a.gate,
                    "bank": a.bank,
                    "events": [
                        {
                            "dur": 4,
                            "xy": [
                                [0, 0, 0.5],
                                [1, 0, 0.5],
                                [2, 0.24, 0.85],
                                [3, 0.54, 0.4],
                                [4, 0.5, 0.68],
                            ],
                        }
                    ],
                }
            ],
        }
    else:
        path = ASSETS / "prisma.json" if a.demo else a.score
        score = json.loads(path.read_text(encoding="utf-8-sig"))
    mode = a.mode or score.get("mode", "model")
    if mode not in ("model", "synth"):
        ap.error("Use mode model or synth")
    score["mode"] = mode
    if a.with_synth:
        if "synth" in score:
            ap.error("Use either --with-synth or an embedded synth")
        score["synth"] = a.with_synth
    if a.export_stylophone:
        from followers import synth_score, touches
        from partners import save

        if a.stylophone_score or score.get("ensemble") or not score.get("tracks"):
            ap.error("Export a standalone KO-1 part without guest scores")
        score.setdefault("bpm", 120)
        config = score.get("synth", "cross")
        result = synth_score(touches(score, gestures, mode), config, score["bpm"])
        target = Path(str(a.out) + ".stylophone.json")
        if target.exists():
            ap.error("Use a fresh output prefix")
        target.parent.mkdir(parents=True, exist_ok=True)
        save(target, result)
        print(target)
        return
    if a.stylophone_score:
        guest = json.loads(a.stylophone_score.read_text(encoding="utf-8-sig"))
        score.setdefault("ensemble", []).append(
            {"instrument": "stylophone", "score": guest}
        )
    if "ensemble" in score or "synth" in score:
        from ensemble import render_session

        try:
            render_session(
                score, a.out, a.rate, a.mp3, a.stems, mode, overrides, export, gestures
            )
        except (TypeError, ValueError, OSError) as exc:
            ap.error(str(exc))
    else:
        export(score, a.out, a.rate, a.mp3, a.stems, mode)


if __name__ == "__main__":
    main()
