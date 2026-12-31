"""Generate the 1.3 vs 1.4 register comparison using Python and the rendered Web Audio clips."""

import base64
import csv
import io
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "skills/kaossilator-composer/scripts"))
from panel import ASSETS, PROGRAMS, notes, register_shift
from tone_match import settings, source_url
from voices import render

SR = 44100
STEP = round(0.55 * SR)


def py_clip(p, tracking):
    t = np.arange(STEP) / SR
    pieces = []
    for u in (0, 0.5, 1):
        x = t * 0 + u
        a = render(
            p,
            t,
            x,
            t * 0 + 0.5,
            notes(p, x, "ION", 60),
            SR,
            120,
            0.47,
            np.random.default_rng(p),
            tracking=tracking,
        )
        pieces.append(a)
    return np.concatenate(pieces)


def high(a, hz):
    w = a[round(0.05 * SR) : round(0.27 * SR)]
    power = (np.abs(np.fft.rfft(w * np.hanning(len(w))[:, None], axis=0)) ** 2).sum(1)
    fr = np.fft.rfftfreq(len(w), 1 / SR)
    return round(
        10 * np.log10(max(1e-10, power[fr > hz].sum() / max(1e-16, power.sum()))), 2
    )


def encoded(a):
    b = io.BytesIO()
    sf.write(b, a, SR, format="MP3", compression_level=0.27)
    return base64.b64encode(b.getvalue()).decode()


def main():
    web = [
        np.load(ROOT / "output" / f"{tag}_web.npy", mmap_mode="r")
        for tag in ["old", "new"]
    ]
    rows = []
    panels = []
    preview = []
    for p, pr in enumerate(PROGRAMS):
        start = settings()[str(p)]["start"]
        tonal = pr["scale"] and p < 90
        base = 60 - register_shift(p)
        labels = (
            [f"C{base // 12 - 1 + i}" for i in range(3)]
            if pr["scale"]
            else ["X 0%", "X 50%", "X 100%"]
        )
        info = (
            "Três notas separadas por uma oitava."
            if tonal
            else "A nota do baixo sobe e o andamento fica em 120 BPM."
            if pr["scale"]
            else "O eixo X controla " + pr["x"] + ". Este programa não segue a escala."
        )
        item = {
            "name": pr["id"] + "   " + pr["name"],
            "labels": labels,
            "url": source_url(p, start),
            "start": start,
            "tonal": tonal,
            "info": info,
        }
        for mode, pair in [
            ("web", [a[p, : 3 * STEP].astype(float) for a in web]),
            ("py", [py_clip(p, f) for f in (False, True)]),
        ]:
            if mode == "py" and not pr["scale"]:
                assert np.array_equal(*pair), p
            metrics = []
            clips = []
            for audio in pair:
                assert np.isfinite(audio).all() and np.std(audio) > 1.0e-8
                metrics.append(
                    [
                        high(
                            audio[j * STEP :],
                            2.5 * 440 * 2 ** ((base + 12 * j - 69) / 12)
                            if tonal
                            else 2000,
                        )
                        for j in range(3)
                    ]
                )
                audio[-220:] *= np.linspace(1, 0, 220)[:, None]
                clips.append(audio / max(np.std(audio), 1e-9))
            level = min(0.10, 0.78 / max(abs(z).max() for z in clips))
            item[mode] = {
                "metrics": metrics,
                "mp3": [encoded(z * level) for z in clips],
            }
            if mode == "py" and p in (0, 2, 21, 26, 51, 75):
                preview.extend([z * level for z in clips])
            rows.append(
                [
                    pr["id"],
                    mode,
                    "2.5*f" if tonal else "2000Hz",
                    *metrics[0],
                    *metrics[1],
                ]
            )
        panels.append(item)
    with (ASSETS.parent / "references/treble.csv").open(
        "w", encoding="utf8", newline=""
    ) as f:
        csv.writer(f).writerows(
            [
                [
                    "program",
                    "engine",
                    "threshold",
                    "old_left_dB",
                    "old_mid_dB",
                    "old_right_dB",
                    "new_left_dB",
                    "new_mid_dB",
                    "new_right_dB",
                ],
                *rows,
            ]
        )
    template = (ROOT / "agudos.html.in").read_text(encoding="utf-8-sig")
    (ROOT / "Agudos.html").write_text(
        template.replace("__DATA__", json.dumps(panels)), encoding="utf8"
    )
    sf.write(
        ROOT / "previews/agudos.mp3",
        np.concatenate(preview),
        SR,
        format="MP3",
        compression_level=0.15,
    )
    for engine in ["web", "py"]:
        filtered = [r for r in rows if r[2] == "2.5*f" and r[1] == engine]
        a = np.array([r[3:] for r in filtered])
        loss = np.maximum(0, a[:, [0, 3]] - a[:, [2, 5]])
        print(
            engine,
            len(a),
            "mean loss",
            np.mean(loss, axis=0),
            "loss > 3dB",
            np.sum(loss > 3, axis=0),
        )
        print([r for r in filtered if r[0] in ("L.00", "L.02", "a.21", "a.26", "S.75")])


if __name__ == "__main__":
    main()
