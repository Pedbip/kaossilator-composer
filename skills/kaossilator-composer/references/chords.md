# Ten chord programs

[Listen to the chord tour](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/chord-tour.mp3) · [Edit the two-touch test](../assets/chord-tour.json)

Set the key to C4 and touch X = 0. The chord programs start one octave lower, so the reference root is C3. In this recording each row lasts two seconds. The first attack uses Y = 0.16 and the second uses Y = 0.84. Intervals count semitones above the reference root. These are the voicings of the default Python model. Filters, beating oscillators and quiet octave layers also affect the sound.

| Start | Program | Intervals and C example | How to play it |
|---|---|---|---|
| 0:00 | c.50 Trance Chord | 0, 4, 7 · C3 E3 G3 | Raise Y to open the low-pass filter. Gate a held triad for a rhythmic build. |
| 0:02 | c.51 Sine Chord | 3, 10, 12, 19 · E♭3 B♭3 C4 G4 | An open Cm7 voicing. Y crossfades toward the upper octave. The low root can come from a separate bass. |
| 0:04 | c.52 Organ Chord | 0, 4, 7 · C3 E3 G3 | Y raises drawbar harmonics. Hold the chord and vary the brightness through a phrase. |
| 0:06 | c.53 Sweep Chord | 0, 4, 7 · C3 E3 G3 | Y changes the rate of a moving filter. Use a long touch to hear a whole cycle. |
| 0:08 | c.54 Choir Chord | 0, 4, 7 · C3 E3 G3 | Y moves the formant. Allow time for the soft attack and release. |
| 0:10 | c.55 Power Chord | 0, 7, 12 · C3 G3 C4 | Root, fifth and octave leave the third open. Y adds drive. Add E or E♭ on a separate track to choose the quality. |
| 0:12 | c.56 BPF Chord | 0, 4, 7 · C3 E3 G3 | Sweep Y to move the audible frequency band. Leave gaps in a busy bass line. |
| 0:14 | c.57 E.Piano Chord | Low 0, 12, 15, 19, 22 · C3 C4 E♭4 G4 B♭4. High 0, 12, 16, 19, 23 · C3 C4 E4 G4 B4 | Y below 0.5 plays minor seventh. At 0.5 and above it plays major seventh. A fresh touch restores the electric piano attack. |
| 0:16 | c.58 Rave Chord | 0, 4, 7 · C3 E3 G3 | Y opens the filter on a bright square and saw mixture. Use short offbeat stabs. |
| 0:18 | c.59 Chord Hit | Low 0, 3, 7, 10 · C3 E♭3 G3 B♭3. High 0, 4, 7, 11 · C3 E3 G3 B3 | The same quality switch as c.57 with a close voicing and a fast decay. Retrigger to repeat the attack. |

## Changing the root and quality

X picks a root from the selected scale. The program supplies the intervals. With ION and key C4, X = 1/14 selects D, so c.50 gives D F♯ A even though F♯ lies outside C major. With c.57 and Y = 0.2 the same X gives Dm7. For D7, write D F♯ A C as four separate pitched tracks or use a Stylophone synth chord. A major seventh contains C♯ over D.

The command `python compose.py --chords --key D4` prints all nominal shapes at X = 0 with sharp spellings. In `--mode synth`, c.51 uses a major triad with octave blending and c.57 uses close seventh chords like c.59. A local sample bank replaces the oscillator. A sample retains its recorded harmony.

The standard KO-1 MIDI track describes the gesture root. In a joint performance, a Stylophone follower can play the nominal notes together with `"follow":"chords"`, or just the assigned root with `"follow":"root"`. Its MIDI track contains those notes. An octave blend changes timbre continuously, so the follower uses the base voicing.
