"""Mix native Composer recordings at a shared tempo, with aligned MIDI and stems."""

import math
import shutil
import tempfile
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from followers import PPQ, add_tracks, synth_score, timeline, touches, triggers
from partners import locate, native, save, synced
from scipy.signal import resample_poly


def gain_pan(part):
    gain = float(part.get("gain", 1))
    pan = float(part.get("pan", 0))
    if not 0 <= gain <= 16 or not -1 <= pan <= 1:
        raise ValueError("Use gain 0..16 and pan -1..1")
    return gain * np.sqrt([1 - pan, 1 + pan])


def read_audio(path, sr):
    a, rate = sf.read(path, dtype="float32", always_2d=True)
    if a.shape[1] == 1:
        a = np.repeat(a, 2, axis=1)
    if (
        a.shape[1] != 2
        or not np.isfinite(a).all()
        or not len(a)
        or np.max(np.abs(a)) < 1e-8
    ):
        raise ValueError("Invalid or silent audio from " + path.name)
    if rate != sr:
        g = math.gcd(sr, rate)
        a = resample_poly(a, sr // g, rate // g, axis=0)
    return a


def parts(score, bpm, overrides):
    plan = []
    if score.get("tracks"):
        solo = {
            k: v
            for k, v in score.items()
            if k not in ("ensemble", "synth", "kaossilatorGain", "kaossilatorPan")
        }
        solo["bpm"] = bpm
        plan.append(
            (
                "kaossilator",
                solo,
                0,
                {
                    "gain": score.get("kaossilatorGain", 1),
                    "pan": score.get("kaossilatorPan", 0),
                    "synth": score.get("synth"),
                },
            )
        )
    elif "synth" in score:
        raise ValueError("Attach synth to a player with notes")
    for part in score.get("ensemble", []):
        if set(part) - {"instrument", "score", "synth", "at", "gain", "pan"}:
            raise ValueError("Unknown ensemble field")
        n = part.get("instrument")
        locate(n, overrides)
        at = float(part.get("at", 0))
        if not 0 <= at <= 100000:
            raise ValueError("Invalid part offset")
        plan.append((n, synced(n, part.get("score"), bpm), at, part))
    if not plan:
        raise ValueError("No ensemble tracks")
    for _, _, _, part in plan:
        gain_pan(part)
        if part.get("synth") is not None:
            locate("stylophone", overrides)
    return plan


def render_session(score, out, sr, mp3, stems, mode, overrides, solo_export, gestures):
    bpm = float(score.get("bpm", 120))
    if not 20 <= bpm <= 300:
        raise ValueError("Use 20..300 BPM")
    plan = parts(score, bpm, overrides)
    out = Path(out).resolve()
    out.parent.mkdir(exist_ok=True, parents=True)
    if any(
        p.name.startswith((out.name + ".", out.name + "-"))
        for p in out.parent.iterdir()
    ):
        raise ValueError("Choose a new output prefix for the ensemble")
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        folder = Path(temp)
        work = folder / (out.name + ".parts")
        work.mkdir()
        mid = mido.MidiFile(ticks_per_beat=PPQ)
        master = mid.add_track("Kaossilator ensemble")
        master.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
        ports = {}
        recordings = []

        def add(label, files, at, balance):
            wav, midi = files
            audio = read_audio(wav, sr)
            audio *= gain_pan(balance)
            start = round(at * 60 * sr / bpm)
            tracks = timeline(midi, bpm)
            add_tracks(mid, tracks, label, round(at * PPQ), ports)
            recordings.append((label, start, audio))
            print(label, round(at, 4), "beats,", round(len(audio) / sr, 3), "seconds")
            return tracks

        for i, (n, data, at, part) in enumerate(plan, 1):
            label = f"{i:02}-{n}"
            dest = work / label
            if n == "kaossilator":
                solo_export(data, dest, sr, False, stems, mode)
                files = (dest.with_suffix(".wav"), dest.with_suffix(".mid"))
                shutil.copyfile(dest.with_suffix(".csv"), folder / (out.name + ".csv"))
            else:
                files = native(n, data, dest, overrides)
            tracks = add(label, files, at, part)
            setting = part.get("synth")
            if setting is None:
                continue
            cfg = {"voice": setting} if isinstance(setting, str) else setting
            if not isinstance(cfg, dict):
                raise TypeError("Use a voice name or a synth object")
            source = (
                touches(data, gestures, mode)
                if n == "kaossilator"
                else triggers(tracks)
            )
            synth = synth_score(source, cfg, bpm)
            synth_label = label + "-synth"
            add(
                synth_label,
                native("stylophone", synth, work / synth_label, overrides),
                at,
                {"gain": cfg.get("gain", 0.32), "pan": cfg.get("pan", 0)},
            )
        total = max(start + len(a) for _, start, a in recordings)
        mix = np.zeros((total, 2), dtype=np.float32)
        peak = 0
        for _, start, a in recordings:
            mix[start : start + len(a)] += a
            peak = max(peak, abs(a).max())
        if abs(mix).max() < 1e-8:
            raise ValueError("Silent ensemble")
        peak = max(peak, abs(mix).max())
        if not score.get("normalize", True) and peak > 1:
            raise ValueError("Reduce ensemble gains or enable normalization")
        gain = 0.84 / peak if score.get("normalize", True) else 1.0
        mix *= gain
        prefix = str(folder / out.name)
        sf.write(prefix + ".wav", mix, sr, subtype="PCM_24")
        if mp3:
            sf.write(prefix + ".mp3", mix, sr, format="MP3", compression_level=0.12)
        if stems:
            for label, start, a in recordings:
                padded = np.zeros_like(mix)
                padded[start : start + len(a)] = a * gain
                sf.write(prefix + "-" + label + ".wav", padded, sr, subtype="FLOAT")
        master.append(
            mido.MetaMessage("end_of_track", time=round(total / sr * PPQ * bpm / 60))
        )
        mid.save(prefix + ".mid")
        save(Path(prefix + ".json"), score)
        for p in folder.iterdir():
            p.rename(out.parent / p.name)
        print(
            f"{out.name} | {total / sr:.2f}s | {len(recordings)} aligned parts | peak {abs(mix).max():.3f}"
        )
