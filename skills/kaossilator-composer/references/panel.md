# KO-1 program controls

Use the code in the first column as the track or event program. X moves horizontally and Y vertically. The scale column indicates pitch control. The gate column indicates whether the gate arpeggiator can chop a touch. The [machine-readable panel](../assets/panel.json) also lists all 50 gate patterns.

| Program | Voice | X | Y | Scale | Gate |
|---|---|---|---|---|---|
| L.00 | Ambient Lead | Note | Ambient Depth, Vibrato | Yes | Yes |
| L.01 | LR 5th Lead | Note | Pan, Delay Cutoff | Yes | Yes |
| L.02 | Unison Lead | Note | Cutoff | Yes | Yes |
| L.03 | Tell Min | Note | Level | Yes | Yes |
| L.04 | Feedback Lead | Note | Feedback Mod | Yes | Yes |
| L.05 | Sync Lead | Note | OSC Sync Pitch | Yes | Yes |
| L.06 | Square Bell | Note | Decay Time | Yes | Yes |
| L.07 | Wide Saw Lead | Note | Delay&AutoPan Depth | Yes | Yes |
| L.08 | XMod Lead | Note | Mod Depth | Yes | Yes |
| L.09 | Square Lead | Note | Cutoff | Yes | Yes |
| L.10 | Unison Sweep | Note | Cutoff | Yes | Yes |
| L.11 | 3Octave Lead | Note | Octave | Yes | Yes |
| L.12 | XY Scale | Note | Bass Note | Yes | Yes |
| L.13 | Wave Seq | Note, Pan | Sequence Speed | Yes | Yes |
| L.14 | Digital Talk | Note | Formant | Yes | Yes |
| L.15 | LFO Lead | Note | LFO Speed | Yes | Yes |
| L.16 | XMod Saw Lead | Note | Cutoff | Yes | Yes |
| L.17 | Flap Lead | Note | LFO Speed | Yes | Yes |
| L.18 | Tape Bell Lead | Note | Echo Time, Feedback | Yes | Yes |
| L.19 | Pitch Mod Lead | Note | Pitch Mod Depth | Yes | Yes |
| a.20 | Trumpet | Note | Breath Pressure | Yes | Yes |
| a.21 | Piano | Note | Velocity | Yes | Yes |
| a.22 | Digerido | Note | LFO Speed | Yes | Yes |
| a.23 | Electric Sitar | Note | Sound Character | Yes | Yes |
| a.24 | Duo Strings | Note | 2nd Strings Level | Yes | Yes |
| a.25 | VPM Bell | Note | Sound Character | Yes | Yes |
| a.26 | Jazz Guitar | Note | Velocity | Yes | Yes |
| a.27 | Tenor Sax | Note | Breath Pressure | Yes | Yes |
| a.28 | Harmonica | Note | 2nd Reed Level | Yes | Yes |
| a.29 | Flute | Note | Breath Pressure | Yes | Yes |
| b.30 | Hoover | Note | Cutoff, Pitch EG | Yes | Yes |
| b.31 | Kick Bass | Note | Decay Time | Yes | Yes |
| b.32 | Reso Bass | Note | Cutoff | Yes | Yes |
| b.33 | Acid Bass | Note | Distortion | Yes | Yes |
| b.34 | Sync LFO Bass | Note | LFO Speed | Yes | Yes |
| b.35 | Unison Bass | Note | Cutoff | Yes | Yes |
| b.36 | Boost Bass | Note | Cutoff | Yes | Yes |
| b.37 | XMod Bass | Note | Cutoff | Yes | Yes |
| b.38 | Fall Bass | Note | Cutoff | Yes | Yes |
| b.39 | VPM Bass | Note | Decay Time | Yes | Yes |
| b.40 | Modulation Bass | Note | Mod Depth | Yes | Yes |
| b.41 | Dark Bass | Note | Mod Depth | Yes | Yes |
| b.42 | Ring Bass | Note | Cutoff | Yes | Yes |
| b.43 | Square Bass | Note | Cutoff | Yes | Yes |
| b.44 | Dist Saw Bass | Note | Cutoff | Yes | Yes |
| b.45 | MG Bass | Note | Cutoff | Yes | Yes |
| b.46 | Bit Bass | Note | Cutoff | Yes | Yes |
| b.47 | Synth Bass | Note | Cutoff | Yes | Yes |
| b.48 | Valve Bass | Note | Decay Time | Yes | Yes |
| b.49 | Organ Bass | Note | 3rd Percussion | Yes | Yes |
| c.50 | Trance Chord | Note | Cutoff | Yes | Yes |
| c.51 | Sine Chord | Note | Octave | Yes | Yes |
| c.52 | Organ Chord | Note | Drawbar Level | Yes | Yes |
| c.53 | Sweep Chord | Note | LFO Speed | Yes | Yes |
| c.54 | Choir Chord | Note | Formant | Yes | Yes |
| c.55 | Power Chord | Note | Sound Character | Yes | Yes |
| c.56 | BPF Chord | Note | Cutoff | Yes | Yes |
| c.57 | E.Piano Chord | Note | Chord (Maj7, min7) | Yes | Yes |
| c.58 | Rave Chord | Note | Cutoff | Yes | Yes |
| c.59 | Chord Hit | Note | Chord (Maj7, min7) | Yes | Yes |
| S.60 | Kaoss Drone | Cutoff | Feedback | No | Yes |
| S.61 | Rise & Fall | Note | Rise, Fall | Yes | Yes |
| S.62 | Feedback Loop | Feedback Filter | Delay Time | No | Yes |
| S.63 | L->R | Note | LFO Speed | Yes | Yes |
| S.64 | Noise Filter | Cutoff | Resonance | No | Yes |
| S.65 | 8bit Game | Note | Pitch Mod Depth | Yes | Yes |
| S.66 | Metal | Note, Cutoff | LFO Speed | Yes | Yes |
| S.67 | Siren | LFO Speed, Cutoff | Pitch Mod Depth | No | Yes |
| S.68 | Missile | Missile, Hit | Decay Time | No | Yes |
| S.69 | Random | Note | LFO Speed | Yes | Yes |
| S.70 | Beam Saber | Modulator Note | Mod Depth | Yes | Yes |
| S.71 | Synth Looper | Cutoff, Looper Speed | Looper, Noise Level | No | Yes |
| S.72 | Ring Mod SFX | Note | LFO Depth | Yes | Yes |
| S.73 | Square LFO | Note, LFO Speed | Cutoff | Yes | Yes |
| S.74 | Dot Eat | Loop Pitch | Dot Eat | No | Yes |
| S.75 | Voice Looper | Note, Looper Speed, Pan | Looper, Formant | Yes | Yes |
| S.76 | Sweep | Note, Pan | LFO Speed | Yes | Yes |
| S.77 | Jet | Comb Freq | Feedback | No | Yes |
| S.78 | Reflection SFX | Note | Decay Time | Yes | Yes |
| S.79 | Drop | Cutoff | Impulse Speed | No | Yes |
| d.80 | BD/SD1 | BD, SD | Sound Character | No | Yes |
| d.81 | Zap/HH | Zap, HH, Pan | Decay Time | No | Yes |
| d.82 | Conga | Conga Hi/Low | Mute | No | Yes |
| d.83 | BD/SD2 | BD, SD | SD Decay Time | No | Yes |
| d.84 | Breakdown | Decay Time | Ambient Depth | No | Yes |
| d.85 | XMod Perc | Pitch | Mod Depth, Mod Pitch | Yes | Yes |
| d.86 | BD/SD3 | BD, SD | BD Pitch, SD Level | No | Yes |
| d.87 | Timpani | Note | Velocity | Yes | Yes |
| d.88 | Filter Snare | Noise Cutoff | SD Body Level | No | Yes |
| d.89 | BD/SD4 | BD, SD | Reverse | No | Yes |
| P.90 | Grain Beat1 | Pattern | Grain Depth | No | No |
| P.91 | Bass&Drum | Bass Note | Pattern, Flanger Depth | Yes | Yes |
| P.92 | HPF Drum | Pattern | Cutoff, Delay Depth | No | No |
| P.93 | Grain Beat2 | Pattern | Grain Speed | No | No |
| P.94 | Beat Box | Pattern | Delay Depth | No | No |
| P.95 | Dirty Drum | Pattern | Decimator Depth | No | No |
| P.96 | Grain Beat3 | Pattern | Grain Depth | No | No |
| P.97 | House | Pattern | Delay Depth | No | No |
| P.98 | Auto Techno | Bass Note | Pattern, Cutoff | Yes | Yes |
| P.99 | Electro | Noise Cutoff | Noise Decay, Delay Depth | No | No |

## Scales

| Code | Browser label (Portuguese) | Semitones from root |
|---|---|---|
| OFF | Livre | Continuous |
| CHR | Cromática | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 |
| ION | Jônio | 0, 2, 4, 5, 7, 9, 11 |
| DOR | Dórico | 0, 2, 3, 5, 7, 9, 10 |
| PHR | Frígio | 0, 1, 3, 5, 7, 8, 10 |
| LYD | Lídio | 0, 2, 4, 6, 7, 9, 11 |
| MXL | Mixolídio | 0, 2, 4, 5, 7, 9, 10 |
| AEO | Eólio | 0, 2, 3, 5, 7, 8, 10 |
| LOC | Lócrio | 0, 1, 3, 5, 6, 8, 10 |
| MAB | Blues maior | 0, 3, 4, 7, 9, 10 |
| MIB | Blues menor | 0, 3, 5, 6, 7, 10 |
| DIM | Diminuta | 0, 2, 3, 5, 6, 8, 9, 11 |
| CDM | Diminuta combinada | 0, 1, 3, 4, 6, 7, 9, 10 |
| MAP | Pentatônica maior | 0, 2, 4, 7, 9 |
| MIP | Pentatônica menor | 0, 3, 5, 7, 10 |
| RG1 | Raga Bhairav | 0, 1, 4, 5, 7, 8, 11 |
| RG2 | Raga Gamanasrama | 0, 1, 4, 6, 7, 9, 11 |
| RG3 | Raga Todi | 0, 1, 3, 6, 7, 8, 11 |
| SPN | Espanhola | 0, 1, 3, 4, 5, 7, 8, 10 |
| GYP | Cigana | 0, 2, 3, 6, 7, 8, 11 |
| ARB | Árabe | 0, 2, 4, 5, 6, 8, 10 |
| EGY | Egípcia | 0, 2, 5, 7, 10 |
| HWI | Havaiana | 0, 2, 3, 7, 9 |
| PLG | Pelog de Bali | 0, 1, 3, 7, 8 |
| JPN | Miyakobushi | 0, 1, 5, 7, 8 |
| RKY | Ryukyu | 0, 4, 5, 7, 11 |
| WHL | Tons inteiros | 0, 2, 4, 6, 8, 10 |
| MI3 | Terças menores | 0, 3, 6, 9 |
| 3RD | Terças maiores | 0, 4, 8 |
| 4TH | Quartas | 0, 5, 10 |
| 5TH | Quintas | 0, 7 |
| OCT | Oitavas | 0 |
