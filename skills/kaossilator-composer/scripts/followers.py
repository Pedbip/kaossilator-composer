"""Share MIDI timing and translate attacks to editable Stylophone synth scores."""

import itertools
import math
from bisect import bisect_right
from collections import defaultdict

import mido
import numpy as np
from panel import PROGRAMS, notes
from voicings import intervals

VOICES = ("cross", "pad", "arp", "pluck", "saw", "blip", "sub")
PPQ = 960


def timeline(path, bpm):
    """Convert native MIDI times, including tempo changes, to master ticks."""
    mid = mido.MidiFile(path)
    if mid.type == 2:
        raise ValueError("Use synchronized MIDI tracks")
    changes = {0: 500000}
    for track in mid.tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "set_tempo":
                changes[tick] = msg.tempo
    ticks = sorted(changes)
    elapsed = [0.0]
    factor = PPQ / (mid.ticks_per_beat * mido.bpm2tempo(bpm))
    for a, b in itertools.pairwise(ticks):
        elapsed.append(elapsed[-1] + (b - a) * changes[a] * factor)
    result = []
    for tr in mid.tracks:
        tick = 0
        port = 0
        events = []
        for msg in tr:
            tick += msg.time
            if msg.type == "midi_port":
                port = msg.port
            if not msg.is_meta and msg.type != "sysex":
                j = bisect_right(ticks, tick) - 1
                at = round(elapsed[j] + (tick - ticks[j]) * changes[ticks[j]] * factor)
                events.append((at, port, msg))
        if events:
            result.append((tr.name, events))
    return result


def add_tracks(mid, tracks, label, offset, ports):
    for title, events in tracks:
        tr = mid.add_track(
            (label + " " + title).strip().encode("latin1", "replace").decode("latin1")
        )
        prev = 0
        old = None
        for tick, port, msg in events:
            dest = ports.setdefault((label, port), len(ports))
            if dest >= 128:
                raise ValueError("Exceeded 128 MIDI ports")
            if old != dest:
                tr.append(
                    mido.MetaMessage("midi_port", port=dest, time=offset + tick - prev)
                )
                prev = offset + tick
                old = dest
            tr.append(msg.copy(time=tick + offset - prev))
            prev = tick + offset


def triggers(tracks):
    for i, (_, events) in enumerate(tracks, 1):
        active = defaultdict(list)
        controls = defaultdict(dict)
        spans = defaultdict(lambda: 2)
        bends = defaultdict(int)
        for tick, port, m in events:
            channel = port, m.channel
            if m.type == "control_change":
                cc = controls[channel]
                cc[m.control] = m.value
                if m.control in (6, 38) and cc.get(101) == cc.get(100) == 0:
                    spans[channel] = cc.get(6, 2) + cc.get(38, 0) / 100
            elif m.type == "pitchwheel":
                bends[channel] = m.pitch
            if m.type not in ("note_on", "note_off"):
                continue
            k = port, m.channel, m.note
            if m.type == "note_on" and m.velocity:
                pitch = round(m.note + bends[channel] * spans[channel] / 8192)
                active[k].append((tick, m.velocity, pitch))
            elif active[k]:
                at, v, pitch = active[k].pop(0)
                yield i, at, max(1, tick - at), (pitch,), v / 127, pitch


def touches(score, gestures, mode):
    """Follow touch pitch, gates, scale steps and changes of chord quality at 80 Hz."""
    bpm = score["bpm"]
    for i, tr in enumerate(score["tracks"], 1):
        for at, d, p, (times, xs, ys), offset, root, scale, bank, gain in gestures(
            tr, score, bpm
        ):
            vol = gain * tr.get("gain", 1)
            if not vol:
                continue
            u = np.arange(0, d, bpm / 4800)
            x = np.interp(u + offset, times, xs)
            y = np.interp(u + offset, times, ys)
            pitches = np.rint(notes(p, x, scale, root)).astype(int)
            changes = pitches[1:] != pitches[:-1]
            if p in (57, 59) and not bank:
                changes |= (y[1:] < 0.5) != (y[:-1] < 0.5)
            edges = [0, *list(np.flatnonzero(changes) + 1), len(u)]
            for a, b in itertools.pairwise(edges):
                start = round(PPQ * (at + u[a]))
                end = round(PPQ * (at + (u[b] if b < len(u) else d)))
                nn = int(pitches[a])
                pitches_out = tuple(
                    nn + k for k in ((0,) if bank else intervals(p, y[a], mode))
                )
                yield (
                    i,
                    start,
                    max(1, end - start),
                    pitches_out if PROGRAMS[p]["scale"] else (),
                    min(1, vol * 0.8),
                    nn,
                )


def synth_score(events, config, bpm):
    if isinstance(config, str):
        config = {"voice": config}
    if not isinstance(config, dict):
        raise TypeError("Use a synth voice or an object")
    opts = dict(config)
    voice = opts.pop("voice", "cross")
    if voice not in VOICES:
        raise ValueError("Synth voice must be one of " + ", ".join(VOICES))
    only = opts.pop("track", None)
    method = opts.pop("follow", "notes")
    shift = opts.pop("transpose", 0)
    fixed = opts.pop("note", 60)
    length = opts.pop("length", None)
    patch = opts.pop("patch", {})
    if opts.keys() - {"gain", "pan"} or method not in (
        "notes",
        "root",
        "chords",
        "hits",
    ):
        raise ValueError("Check synth fields and follow mode")
    if not isinstance(patch, dict) or set(patch) & {"bars", "voice", "tracks"}:
        raise ValueError("Invalid synth patch")
    if (
        type(shift) != int
        or type(fixed) != int
        or (length is not None and not 0 < length <= 64)
    ):
        raise ValueError("Use integer pitches and transpose, length in (0,64]")
    # Consolidate simultaneous unisons. Shorten a repeated pitch at its next attack.
    by_pitch = defaultdict(dict)
    for i, t, d, chord, vel, root in events:
        if only is not None and i != only:
            continue
        if method == "hits" or (not chord and method == "notes"):
            chord = (fixed,)
        elif method == "root" and chord:
            chord = (root,)
        if length is not None:
            d = max(1, round(PPQ * length))
        for pitch in chord:
            n = pitch + shift
            if not 0 <= n <= 127:
                raise ValueError(f"Synth note {n} out of range")
            prev = by_pitch[n].get(t, (0, 0))
            by_pitch[n][t] = (max(d, prev[0]), max(vel, prev[1]))
    grouped = defaultdict(list)
    for n, attacks in by_pitch.items():
        ordered = sorted(attacks)
        for j, t in enumerate(ordered):
            d, v = attacks[t]
            if j + 1 < len(ordered):
                d = min(d, ordered[j + 1] - t)
            grouped[t, d, round(max(0.001, v), 4)].append(n)
    if not grouped:
        raise ValueError(
            "No synth triggers. Check track selection or use follow=hits for unpitched programs."
        )
    meter = 4 * PPQ
    bars = [[] for _ in range(math.ceil(max(t + d for t, d, _ in grouped) / meter))]
    for (t, d, v), pitches in sorted(grouped.items()):
        bar, off = divmod(t, meter)
        bars[bar].append([off / PPQ, sorted(pitches), d / PPQ, v])
    return {
        "bpm": bpm,
        "meter": 4,
        "echo": 0,
        "tail": 1.6,
        "tracks": [{"voice": voice, "bars": bars, **patch}],
    }
