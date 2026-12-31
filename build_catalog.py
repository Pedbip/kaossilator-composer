"""Build a self-contained multi-register bank for the offline pad."""

import base64
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "skills/kaossilator-composer/scripts"))
from panel import PANEL, register_shift
from tone_match import settings, source_url
from voices import render
from voicings import intervals

SR = 44100
GRID = (80, 81, 82, 83, 84, 86, 88, 89, 90, 92, 93, 94, 95, 96, 97, 99)
ONE_SHOT = (6, 18, 21, 23, 25, 26, 31, 39, 48, 57, 59, 68, 78)


def audio_bytes(a):
    f = io.BytesIO()
    sf.write(f, a, SR, format="MP3", compression_level=0.35)
    return base64.b64encode(f.getvalue()).decode()


def program_bank(p):
    scaled = PANEL["programs"][p]["scale"]
    length = 3.5 if p == 57 else 2 if p >= 90 else 0.85 if p >= 80 else 1.38
    t = np.arange(round(length * SR)) / SR
    # Drum time and bass pitch must remain independent.
    if p in (91, 98):
        roots = list(range(36, 108))
    elif scaled:
        roots = list(range(36, 109, 6 if p in (0, 2, 9, 21, 26, 51, 57, 75) else 12))
    else:
        roots = [60]
    if p in GRID:
        touches = [(0.12, 0.10), (0.84, 0.10), (0.12, 0.9), (0.84, 0.9)]
    elif scaled:
        levels = (
            [0, 1]
            if p in (51, 57)
            else [0.26, 0.79]
            if p in (91, 98)
            else [0.12, 0.5, 0.88]
        )
        touches = [(0.5, v) for v in levels]
    else:
        touches = [(0.12, 0.5), (0.84, 0.5)]
    loop = (p < 80 and p not in ONE_SHOT) or p >= 90
    zones = []
    for root in roots:
        takes = []
        for left, up in touches:
            if p == 66:
                left = np.clip((root - 60) / 24, 0.04, 0.96)
            x = np.full_like(t, left)
            y = np.full_like(t, up)
            n = np.full_like(t, root - register_shift(p))
            a = render(p, t, x, y, n, SR, 120, length - 0.045, np.random.default_rng(p))
            # Match the loop boundary to the samples preceding the restart.
            if loop and p < 90:
                start, end, size = [round(z * SR) for z in (0.45, 1.21, 0.025)]
                w = np.linspace(0, np.pi / 2, size)[:, None]
                a[end - size : end] = a[end - size : end] * np.cos(w) + a[
                    start - size : start
                ] * np.sin(w)
            takes.append(a)
        peak = max(1e-5, max(np.max(abs(a)) for a in takes))
        zones.append(
            {
                "peak": float(peak),
                "data": [audio_bytes(a * (0.79 / peak)) for a in takes],
            }
        )
    return {"roots": roots, "zones": zones, "loop": loop}


def make():
    with ThreadPoolExecutor(max_workers=4) as workers:
        bank = list(workers.map(program_bank, range(100)))
    peak = max(z["peak"] for entry in bank for z in entry["zones"])
    for entry in bank:
        for z in entry["zones"]:
            z["gain"] = z.pop("peak") / peak
    print("Peak", peak, "takes", sum(len(z["data"]) for e in bank for z in e["zones"]))
    return bank


if __name__ == "__main__":
    cache = ROOT / "output/tones-v14.json"
    cache.parent.mkdir(exist_ok=True)
    if "--reuse" not in sys.argv or not cache.exists():
        cache.write_text(json.dumps(make(), separators=(",", ":")))
    for p, info in enumerate(PANEL["programs"]):
        if 50 <= p < 60:
            info["voicing"] = [intervals(p, 0), intervals(p, 1)]
        info["video"] = settings()[str(p)]["start"]
        info["url"] = source_url(p, info["video"])
    demo = base64.b64encode((ROOT / "previews/prisma.mp3").read_bytes()).decode()
    html = (ROOT / "player.html.in").read_text(encoding="utf-8-sig")
    (ROOT / "Kaossilator.html").write_text(
        html.replace("__PANEL__", json.dumps(PANEL))
        .replace("__BANK__", cache.read_text())
        .replace("__DEMO__", demo),
        encoding="utf8",
    )
