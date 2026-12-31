---
name: kaossilator-composer
description: Compose, edit, render and explain original Korg Kaossilator KO-1 music. Use for XY pad gestures, all 100 programs, chord voicings, scales, Gate Arp, loop overdubs, calibration, WAV, MP3, MIDI, CSV and stems. Arrange any combination of Kaossilator, Handpan, LIVEN Ambient Ø, Chiptune, HandMusic body percussion, Seaboard MPE, Theremin, Omnichord and Stylophone. Add Stylophone cross, sub, pad, arp, pluck, blip or saw synth followers to any player.
---

# Kaossilator Composer

Write an editable score for the scene. Use a fresh melody for an original brief. Preserve the source on revisions. Choose timing, register, parts and release length around the scene and any dialogue. Ask only for essential missing information. Keep the output in the user's project.

## Choose the playing setup

- Target the first yellow KO-1. Check the [100 program controls](references/panel.md) and [performance guide](references/performance.md) before choosing a voice. The [panel data](assets/panel.json) defines program flags, steps and gates. Set the key, scale, tempo and program explicitly when requested.
- For each chord use the [chord chart](references/chords.md). The scale selects roots. Programs supply their own harmony. Check c.51 and c.57 in the selected engine. Use low Y for minor seventh and high Y for major seventh on c.57 and c.59. Build other qualities as separate notes or use a polyphonic synth.
- For precise timing and gestures read the [score guide](references/score.md) and [50 gate patterns](references/gates.md). Use one touch per lane. Layer tracks for simultaneous gestures. Write X from scale degrees and vary Y according to the chosen program. Leave room for releases. A gate rearticulates a touch. A pattern has its own groove.
- The browser uses synthesized octave zones. Python evaluates the gesture continuously. Use model mode by default. Consult [sources and calibration](references/calibration.md) for measured coverage, optional personal banks and synthesis limits. Avoid promising a hardware match.

## Arrange with the other Composer skills

Read [ensemble routing and player recipes](references/ensemble.md) for any collaboration. Run `--players` and check each selected companion's SKILL.md and reference guide. Use its own engine, model, articulations and score fields. Use only trusted installed skills and explicitly chosen checkouts. Report missing engines and explain how to install them. Keep independent parts in separate rows. Avoid assigning the same bass or drum pattern to multiple players unless the brief calls for doubling.

1. Set one constant BPM. Choose the harmonic plan and write phrases with rests. Reserve a separate lane for each solo and cue entrances with beat offsets. A request for all nine players should include each library audibly. A smaller ensemble can omit the KO-1.
2. For a synth accompaniment, choose a source player, register, rhythm and voice. Use a follower for shared notes or attacks, or write a native Stylophone part for independent notes. A synth needs no stylus track. Export a standalone synth part with `--export-stylophone` for KO-1 scores. Import a matching native part with `--stylophone-score`.
3. Start from [Crossing](assets/crossing.json) for a duet or [Paper Satellites](assets/paper-satellites.json) for all nine engines. [Prisma](assets/prisma.json) demonstrates five KO-1 layers and [Maré de Neon](assets/mare-de-neon.json) a long arrangement. Keep the score, native files, credits and MIDI together.

## Render and verify

In a checkout, run `python setup.py --test` once. Use `python compose.py` instead of `python scripts/kaossilator.py` and prefix the examples with `skills/kaossilator-composer/`. For a standalone installation, use Python 3.10+ in a project virtual environment with [requirements](scripts/requirements.txt). Resolve scripts and assets from the skill folder and use an unused output prefix outside it. Install companion requirements in the same environment. Chiptune uses Node.js 18+.

```sh
python scripts/kaossilator.py --programs
python scripts/kaossilator.py --scales
python scripts/kaossilator.py --chords --key C4
python scripts/kaossilator.py --gates
python scripts/kaossilator.py --players
python scripts/kaossilator.py --score scene.json --out output/take --mp3 --stems
python scripts/kaossilator.py --score assets/paper-satellites.json --rate 48000 --out output/group --mp3 --stems
python scripts/verify_ensemble.py output/group
```

Check duration, edit points, finite nonzero audio, clipping, final release, stem alignment and MIDI ports. Listen to the densest section and the ending when possible. Deliver the requested audio, MIDI and editable JSON. For joint cues preserve the .parts folder and share the synchronized stems when requested. State which players and synth voices were used and any limitations relevant to this render.
