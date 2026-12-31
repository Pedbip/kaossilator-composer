---
name: kaossilator-composer
description: Compose and edit original music for a Korg Kaossilator KO-1 style XY phrase synthesizer. Use touch gestures, 100 program models, scales, gate arpeggiator, overdub loops, calibrated harmonic profiles, local samples, stereo WAV, MP3, MIDI, CSV and stems.
---

# Kaossilator Composer

Write an editable JSON score and render it locally. See the [score guide](references/score.md), the five-track [Prisma](assets/prisma.json) and the longer [Maré de Neon](assets/mare-de-neon.json). Write a fresh melody for each new request. The target is the first yellow KO-1. Use the user's requested key, program, tempo and duration. Check [panel.json](assets/panel.json) for the X and Y mapping, scale and gate flags. Each pad handles a single touch. Layer separate takes to add voices. Vary Y according to its function, and leave space for releases. With a quantized scale, move X between scale degrees. Use OFF for continuous sweeps. A gate chops the current gesture and does not generate different notes.

From a checkout, use Python 3.10+ and run python setup.py --test once. Then run python compose.py --score my.json --out output/take --mp3 --stems. Write to a fresh output prefix. From a standalone skill, prepare a virtual environment, install scripts/requirements.txt and run scripts/kaossilator.py with that interpreter and the same arguments. Keep the working directory for the user's output. No network or audio device is required after setup.

Version 1.4 uses multiple octave zones in the offline panel and pitch-dependent filtering in the Python model. Compare the two engines with Agudos.html in the project root. Comparar.html documents the earlier 1.3 calibration. Preserve the X mapping for the 25 programs without a scale. Optional external samples have their own tone.

Use --programs, --scales, --calibration and --banks to inspect options. All 100 programs use 13-band profiles from KO-1 demonstrations. L.00 uses RegisCartoons and 01 through 99 use Felix Hamburg. The 31 earlier sample associations remain estimates. See the [program guide](references/panel.md), [time ranges](references/listening.csv) and [gesture tests](references/gestures.csv). These are relative spectrum comparisons. Hardware identity remains unverified. Do not infer a program number from an OP-1 bank label. Default to model. Read [calibration](references/calibration.md) before using --bank or describing fidelity. Keep third party recordings local. Distinguish the approximate browser preview from the Python render. Verify duration, nonzero audio and the output files. Return the requested audio and editable source.
