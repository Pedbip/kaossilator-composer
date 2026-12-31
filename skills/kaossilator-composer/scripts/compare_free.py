"""Compare the user-supplied free pack by spectral shape only. Never install or extract WAV files."""

import csv
import io
import json
import sys
from zipfile import ZipFile

import numpy as np
import soundfile as sf
from fit_listening import ASSETS, PROGRAMS, distance, relative, spectrum


def compare(path):
    families = {
        "chord": range(50, 60),
        "drum": range(80, 90),
        "lead": range(20),
        "loops 120": range(90, 100),
        "bass": range(30, 50),
    }
    refs = {
        p: np.mean([ref, test], axis=0)
        for p, _, _, ref, test in json.loads((ASSETS / "listening.json").read_text())
    }
    rows = []
    with ZipFile(path) as pack:
        for name in sorted(pack.namelist()):
            if not name.lower().endswith(".wav"):
                continue
            group = families[name.split("/")[0].lower()]
            with sf.SoundFile(io.BytesIO(pack.read(name))) as file:
                a = file.read(always_2d=True)
                v = relative(spectrum(a, file.samplerate))
                error, p = min((distance(v, refs[p]), p) for p in group if p in refs)
                rows.append(
                    [
                        name,
                        file.samplerate,
                        file.channels,
                        file.subtype,
                        round(file.frames / file.samplerate, 3),
                        PROGRAMS[p]["id"],
                        round(error, 3),
                    ]
                )
    with (ASSETS.parent / "references/free-kaoss.csv").open(
        "w", encoding="utf8", newline=""
    ) as f:
        csv.writer(f).writerows(
            [
                [
                    "file",
                    "Hz",
                    "channels",
                    "encoding",
                    "seconds",
                    "nearest_same_family_among_100",
                    "distance_dB",
                ],
                *rows,
            ]
        )
    print(len(rows), "files analyzed, no program assignments.")


if __name__ == "__main__":
    compare(sys.argv[1])
