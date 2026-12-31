# XY scores

[Program controls](panel.md) · [Prisma](../assets/prisma.json) · [Maré de Neon](../assets/mare-de-neon.json)

A score contains tracks of single touches. A fixed touch uses `x` and `y`. A moving touch uses a list of points in `xy`. This example plays four passes of a four-beat loop.

```json
{
  "bpm": 112, "scale": "MIP", "key": "D4", "loop": 4, "repeat": 4,
  "tracks": [
    {"name": "Bass", "program": "b.43", "gain": 0.65, "gate": 1,
     "events": [{"at": 0, "dur": 4, "xy": [[0,0,0.3],[2,0.3,0.7],[4,0,0.4]]}]},
    {"name": "Lead", "program": "L.00",
     "events": [{"at": 0.5, "dur": 1, "x": 0.3, "y": 0.58},
                {"at": 2, "dur": 1.5, "xy": [[0,0.4,0.35],[1,0.5,0.72]]}]}
  ]
}
```

For multiple instruments use the [ensemble score format](ensemble.md). The [chord table](chords.md) shows every built-in voicing. The [gate list](gates.md) gives exact opening and closing times.

## Timing and touch

- `at` and `dur` use beats. The first beat starts at zero. Set `bpm` between 20 and 300. Each XY point is `[relativeBeat, x, y]` with both coordinates in the range 0–1. Start at time zero and increase time strictly. The last position holds until release.
- X increases to the right, Y upwards. In a scale, pitch steps across two octaves. With `OFF` it moves continuously. The program determines how Y affects each note. A gate repeatedly opens and closes the sound.
- Use a key such as `C4`, `F#3` or `Bb4`. Bass, timpani and bass patterns sound two octaves below the nominal key. Chords start one octave below. The scale selects the root for a built-in chord voicing.
- Set `key` and `scale` globally, per track or per event. Assign `program`, `gate` and optional local `bank` per track or event. Program identifiers accept codes, names and integers. Gate accepts 0–49 or `null`. Track and event gains multiply.

## Loops and exports

Omit `loop` and `repeat` for a long arrangement. A loop accepts 0.0625, 0.125, 0.25, 0.5, 1, 2, 4 or 8 beats. Below 75 BPM the effective length halves, and below 37.5 it drops to one quarter. Each event must fit. Use `repeat` for the number of passes. Each pass generates fresh noise from the seeded sequence.

`tail` reserves seconds after the last gesture. Use `seed` for reproducible noise and `normalize` for a common gain across the mix and stems. The engine writes stereo 24-bit WAV at 44.1 or 48 kHz, an editable JSON score, MIDI and a CSV of gestures. Add `--mp3` or `--stems` as needed. MIDI contains program changes, notes, X on CC16, Y on CC74 and pitch bend in OFF mode. Use a two-semitone bend range. The internal grooves, voicings and timbre need the local engine.

In the browser, use **Gravar** once per layer. **JSON** exports four passes, with a separate track for each recorded gesture. Save the score before closing the tab.
