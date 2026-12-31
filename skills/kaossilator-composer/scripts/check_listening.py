"""Additional check with moving gestures. Write an A/B made solely from the synthesizer."""

import base64
import csv
import io
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from fit_listening import ASSETS, PROGRAMS, distance, notes, relative, render, spectrum
from tone_match import source_url

RATE = 48000
DEMO = (0, 2, 21, 23, 26, 39, 44, 51, 57, 75)


def gesture(p, forward, correction):
    t = np.arange(RATE * 2) / RATE
    u = np.minimum(1, t / 1.65)
    x = 0.02 + 0.96 * u
    y = 0.5 + 0.42 * np.sin(2 * np.pi * u)
    if not forward:
        x, y = 1 - x, 1 - y
    return render(
        p,
        t,
        x,
        y,
        notes(p, x, "ION", 60),
        RATE,
        120,
        1.68,
        np.random.default_rng(p + 712),
        correction=correction,
        tracking=False,
    )


def main():
    rows = []
    demo = []
    panels = []
    for p, start, _, _, held in json.loads((ASSETS / "listening.json").read_text()):
        errors = []
        pair = []
        series = []
        mp3 = []
        for flag in (False, True):
            a, b = (gesture(p, d, flag) for d in (True, False))
            observed = relative(spectrum(np.concatenate((a, b)), RATE))
            errors.append(round(distance(observed, np.array(held)), 3))
            series.append(observed.round(2).tolist())
            piece = (
                a if p != 82 else np.concatenate([z[: RATE // 2] for z in (a, b, a, b)])
            )
            pair.append(
                piece
                * min(
                    0.12 / max(np.std(piece), 1e-6),
                    0.78 / max(np.abs(piece).max(), 1e-6),
                )
            )
            buf = io.BytesIO()
            sf.write(buf, pair[-1], RATE, format="MP3", compression_level=0.45)
            mp3.append(base64.b64encode(buf.getvalue()).decode())
        rows.append([PROGRAMS[p]["id"], *errors])
        panels.append(
            {
                "name": PROGRAMS[p]["id"] + "   " + PROGRAMS[p]["name"],
                "start": start,
                "url": source_url(p, start),
                "errors": errors,
                "mp3": mp3,
                "series": [*series, held],
            }
        )
        if p in DEMO:
            demo.extend(pair)
    template = Path("compare.html.in").read_text(encoding="utf-8-sig")
    Path("Comparar.html").write_text(
        template.replace("__DATA__", json.dumps(panels)), encoding="utf8"
    )
    with (ASSETS.parent / "references/gestures.csv").open(
        "w", newline="", encoding="utf8"
    ) as f:
        csv.writer(f).writerows([["program", "before_dB", "after_dB"], *rows])
    print(
        "median dB",
        np.median([r[1:] for r in rows], axis=0),
        "non-improvements",
        [r for r in rows if r[1] <= r[2]],
    )
    assert len(demo) == 2 * len(DEMO)
    out = Path("previews/ko1-31-antes-depois.mp3")
    out.parent.mkdir(exist_ok=True)
    sf.write(out, np.concatenate(demo), RATE, format="MP3", compression_level=0.12)
    audio, rate = sf.read(out)
    assert (
        rate == RATE
        and np.max(np.abs(audio)) < 1
        and len(audio) == RATE * 4 * len(DEMO)
    )
    print(out, len(audio) / RATE, np.max(abs(audio)))


if __name__ == "__main__":
    main()
