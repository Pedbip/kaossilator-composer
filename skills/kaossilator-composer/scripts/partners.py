"""Locate companion skills and render through their native command-line interfaces."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ENGINES = {
    "handpan": "handpan.py",
    "liven-ambient": "liven.py",
    "chiptune": "chip.cjs",
    "handmusic": "handmusic.py",
    "seaboard": "seaboard.py",
    "theremin": "theremin.py",
    "omnichord": "omni.py",
    "stylophone": "stylo.py",
}


def paths(entries):
    overrides = {}
    for item in entries:
        n, sep, path = item.partition("=")
        if not sep or n not in ENGINES or not path:
            raise ValueError("Expected --skill NAME=CHECKOUT_OR_SKILL_DIR")
        overrides[n] = Path(path).expanduser().resolve()
    return overrides


def locations(n, overrides):
    name = n + "-composer"
    if n in overrides:
        folder = overrides[n]
        yield folder
        yield folder / "skills" / name
        yield folder / name
        return
    home = Path.home()
    codex = Path(os.environ.get("CODEX_HOME", home / ".codex"))
    claude = Path(os.environ.get("CLAUDE_CONFIG_DIR", home / ".claude"))
    for base in (codex, claude, home / ".agents"):
        yield base / "skills" / name
        for folder in sorted(
            (base / "plugins/cache").glob(f"*/{name}/*/skills/{name}"),
            key=lambda x: x.stat().st_mtime,
            reverse=True,
        ):
            yield folder


def locate(n, overrides):
    if n not in ENGINES:
        raise ValueError("Unknown instrument " + str(n))
    for folder in locations(n, overrides):
        cli = folder / "scripts" / ENGINES[n]
        if (folder / "SKILL.md").is_file() and cli.is_file():
            return cli.resolve()
    raise ValueError(
        f"Install {n}-composer or pass --skill {n}=PATH to a trusted checkout or skill"
    )


def players(overrides):
    for n in ENGINES:
        try:
            print(n, locate(n, overrides))
        except ValueError as exc:
            print(n, exc)
    print("Node.js", shutil.which("node") or "missing (required for Chiptune)")


def save(path, value):
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
    )


def native(n, score, dest, overrides):
    cli = locate(n, overrides)
    src = dest.parent / (dest.name + ".score.json")
    save(src, score)
    if n == "chiptune":
        node = shutil.which("node")
        if not node:
            raise ValueError("Chiptune requires Node.js 18+")
        cmd = [node, str(cli), "render", str(src), str(dest)]
        files = dest / "mix.wav", dest / "notas.mid"
    else:
        cmd = [sys.executable, "-B", str(cli), "--score", str(src), "--out", str(dest)]
        files = dest.with_suffix(".wav"), dest.with_suffix(".mid")
    run = subprocess.run(
        cmd, check=False, capture_output=True, encoding="utf8", errors="replace"
    )
    if run.returncode:
        raise ValueError(
            f"{n} failed. Check its score and install its scripts/requirements.txt for Python engines.\n"
            + (run.stderr or run.stdout)[-1700:]
        )
    if not all(p.is_file() for p in files):
        raise ValueError(f"{n} did not export both WAV and MIDI")
    return files


def synced(n, score, bpm):
    if not isinstance(score, dict) or not score:
        raise ValueError(f"Supply a native score for {n}")
    data = dict(score)
    if data.get("bpm", bpm) != bpm or data.get("tempoMap") or data.get("speed", 1) != 1:
        raise ValueError(
            f"{n} must use the ensemble BPM and playback speed 1. Remove tempo maps."
        )
    if n in ("omnichord", "handpan") and any(
        isinstance(b, dict) and ("bpm" in b or "endBpm" in b)
        for b in data.get("bars", [])
    ):
        raise ValueError("Use one tempo for the ensemble")
    if any(k in data for k in ("omnichord", "stylophone", "ensemble", "synth")):
        raise ValueError("Put companion parts in separate ensemble rows")
    data["bpm"] = bpm
    return data
