# Ensemble score guide

## Play all nine libraries together

[Listen to Paper Satellites](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/paper-satellites.mp3) · [Full score](../assets/paper-satellites.json) · [Combined MIDI](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/paper-satellites.mid) · [Hear a simpler duet](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/crossing.mp3) · [Duet score](../assets/crossing.json)

*Paper Satellites* lasts about 20 seconds. At 108 BPM the KO-1 keys, handpan and LIVEN pad set up the opening. The stylus answers on the offbeat. Body percussion enters at beat 4, Chiptune and Omnichord at beat 8, Theremin at beat 12 and Seaboard at beat 16. Each native part has its own quieter Stylophone synth part. The synth parts use cross, pad, arp, blip, sub, saw and pluck.

One score can use any subset of these libraries. Each partner runs its own renderer with its native controls. The coordinator aligns stereo recordings, converts sample rates, preserves release tails and writes a common MIDI timeline with separate ports. The installed companion determines which models and sound banks are available. Use one row per independent entrance or instrument setup.

| Source | Musical role and controls | Marketplace |
|---|---|---|
| [Kaossilator](https://github.com/Pedbip/kaossilator-composer) | Top-level XY tracks, chord gestures, patterns and gate loops | `pedbip-kaossilator` |
| [Handpan](https://github.com/Pedbip/handpan-composer) | Handpan, Hang, tongue drums and accessories. Choose a scale, face and strike. | `pedbip-handpan` |
| [LIVEN Ambient Ø](https://github.com/Pedbip/liven-ambient-composer) | Drone, Pad, Atmos and Noise layers, structures, modulation and step locks | `pedbip-liven` |
| [Chiptune](https://github.com/Pedbip/chiptune-composer) | Pulse, triangle, noise, FM, tracker effects and the partner's preset IDs | `pedbip-chiptune` |
| [HandMusic](https://github.com/Pedbip/handmusic-composer) | Recorded claps, snaps, body and foot hits or a separate synthesized tabletop arrangement | `pedbip-handmusic` |
| [Seaboard](https://github.com/Pedbip/seaboard-composer) | BLOCK, RISE, GRAND and other profiles with Strike, Press, Glide, Slide and Lift | `pedbip-seaboard` |
| [Theremin](https://github.com/Pedbip/theremin-composer) | Etherwave, Claravox and Theremini profiles with continuous pitch and volume phrases | `pedbip-theremin` |
| [Omnichord](https://github.com/Pedbip/omnichord-composer) | OM-27 through OM-108 models, panel chords, strumplate, keyboard, bass and rhythms | `pedbip-omnichord` |
| [Stylophone](https://github.com/Pedbip/stylophone-composer) | Stylus taps, slides, vibrato and seven synth voices usable alongside every player | `pedbip-stylophone` |

Install only the players you want. Each follower requires Stylophone Composer. Use the repository slug and marketplace name from its row. For example, run `codex plugin marketplace add Pedbip/stylophone-composer` and `codex plugin add stylophone-composer@pedbip-stylophone` for the synth player. For LIVEN the plugin ID is `liven-ambient-composer@pedbip-liven`. Chiptune also needs Node.js 18+. The first command below lists resolved paths. Supply a trusted checkout or skill directory with `--skill handpan=PATH` or `--stylophone-dir PATH` when needed.

```sh
python scripts/kaossilator.py --players
python scripts/kaossilator.py --score assets/crossing.json --out output/duet --mp3 --stems
python scripts/kaossilator.py --score assets/paper-satellites.json --out output/group --rate 48000 --mp3 --stems
```

### Stylophone synths on any player

Attach `"synth":{"voice":"cross","gain":0.22}` to the KO-1 score or a partner row. For percussion try `"synth":{"voice":"sub","follow":"hits","note":40,"length":0.12,"gain":0.18}`. Choose **cross** for bright attacks, **blip** for percussive sweeps, **sub** for a low sine layer, **pad** for sustained chords, **arp** for cycling chord notes, **pluck** for FM bells and **saw** for a saturated lead. A standalone Stylophone row can play independent synth lines with or without the stylus.

## Write a session

Choose one constant `bpm` in the overlap of the selected engines' ranges. Use 4/4 and A4 = 440 Hz for the examples. An offset of four beats at 120 BPM delays both the native part and its synth by two seconds. Place changes of tempo in separate sessions. The current coordinator rejects guest tempo maps, per-bar changes and Chiptune playback speeds other than 1.

```json
{
  "bpm": 108,
  "key": "E4",
  "tracks": [{"program":"c.57","events":[{"at":0,"dur":3,"x":0,"y":0.2}]}],
  "synth": {"voice":"cross","follow":"chords","gain":0.19},
  "ensemble": [
    {"instrument":"handmusic","at":1,"gain":0.7,"pan":0.12,
     "score":{"body_only":true,"room":0,"tracks":[{"bars":[[[0,"@passo"],[1,"@estalo"],[2.5,"@palma"]]]}]},
     "synth":{"voice":"sub","follow":"hits","note":40,"length":0.14,"gain":0.16}}
  ]
}
```

- `tracks` belongs to Kaossilator. Omit it for guest-only sessions. Use `kaossilatorGain` and `kaossilatorPan` for the whole KO-1 part. Each partner row has `instrument`, an embedded native `score`, optional `at` in quarter beats, `gain` (0–16), `pan` (−1 left to 1 right) and optional `synth`. Gain defaults to 1 and pan to center. Make separate rows for the same instrument with different offsets, patches or followers. Keep native duet objects out of partner scores.
- The session sets each player's BPM. Omit guest BPM or set it to the parent BPM. Inside each guest keep native units, instrument names and field order. A KO-1 key or scale only affects the KO-1. Write the same harmony into the other parts. The sample code and full demo show both the native fields and the outer offsets.
- Gain and pan of a follower are independent. Use `gain:0` on a source to hear just the synth. Set the synth gain to zero for a dry comparison. A single global factor normalizes the assembled mix and aligned stems. Each companion may already apply native dynamics. A silent mix is rejected. `normalize:false` requires enough headroom.
- Use trusted local engines. The CLI accepts repeated `--skill NAME=PATH` options. Overrides take priority. Automatic discovery checks personal skills and plugin caches in Codex, Claude and .agents locations. For project-only installations pass the directory explicitly. Use absolute paths for permitted external banks, since guest input JSON is staged separately. Keep private paths and recordings out of shared scores.

## Write each player's score

First read that installation's SKILL.md and references/score.md. Check its current catalog for the exact instrument or bank. The entire embedded score goes to the native CLI. Add several tracks inside it when the corresponding engine supports them. Keep recording credits and optional bank requirements with the result.

| ID | Native notation and example | Arrangement advice |
|---|---|---|
| `handpan` | Track `instrument`, `tone`, `scale` and bars of `[beat,field,velocity,stroke]`. Try E Amara 20 and `[0,"top:0",0.75,"thumb"]`. | Verify fields on the chosen scale and face. Alternate hands. Use rim and muted strokes between sustained hits. Use felt or rubber on tongue drums. |
| `liven-ambient` | Set `panel:true`, `steps`, `step` in beats and named `layers`. The first step is 1. A pad can use `[1,["E3","B3"],3.7,0.5]`. | Calculate the grid length including chain passes. Use short Atmos accents, motion for brightness and a low Noise level. For layers with no MIDI notes write independent synth bars. |
| `chiptune` | Use bars and tracks with full `id`, e.g. `chip:glass-soft`. The notes are `[absoluteBeat,duration,midiPitch,level]`. | Check IDs with `node scripts/chip.cjs list pulse` in its skill. Alternate pulse voices. Use speed 1 and leave space for the bass. The partner writes mix.wav and notas.mid. |
| `handmusic` | Zero-based bars contain `[beat,"@palma",strength]`. Use `body_only:true`, `room:0`, @estalo, @peito, @coxa or @passo. | Respect the number of hands and feet. Use fixed-pitch hits for synth doubling. Keep tabletop sounds in a separate synthetic score. |
| `seaboard` | Set a model, tone and notes with `at`, `dur`, `note`, `strike`, `press`, `slide`, `glide`, `lift`. Normalized curves span each note. | Glide is in semitones. Use expressive response, assign breathing room to independent MPE channels and avoid a second lead during bends. |
| `theremin` | Use a tone, source and phrases with `at`, `dur`, normalized `pitch` and `volume` curves. | Keep one line per track. Start softly, slide during quieter moments and apply vibrato after arrival. Use veludo for a synthetic voice. Include Kirkoid credit for recording-derived material. |
| `omnichord` | Choose a model and its supported buttons. Each bar accepts a chord and sweeps such as `[0.06,0,4,0.48,0.72]`. | Check the panel before using extended chords, memory, pedal or rhythm. Avoid doubling the bass when the KO-1 holds that role. |
| `stylophone` | Use a stylus or synth track with bars of `[beat,pitch,duration,level]`. Use `tone:"bright-pink"` for the lead or `sample:"bright-pink"` for cross. | The stylus plays sequential contacts. A synth can play simultaneous notes. Use the native score for slides, chord symbols, step grids or independent lines. |

## Follower settings and exchange

`synth` accepts a voice name or an object. `track` selects one source, starting at 1. For guests this counts MIDI tracks with performance data, excluding the conductor. The default listens to all tracks. `transpose` adds integer semitones. `length` replaces the duration in beats. The default gain is 0.32. Put native synth track controls in `patch`, for example `{"ratio":2,"mod":0.35,"decay":0.09}` for cross.

- `notes` follows KO-1 scale changes and nominal chord voices. A touch without a scale triggers MIDI note 60 or the configured `note`. `chords` skips unpitched touches. `root` plays the assigned KO-1 root. Guest scores supply their MIDI pitches directly. A follower cannot infer chord names from arbitrary guest MIDI.
- `hits` sends one fixed MIDI pitch for each attack. Use `note` to choose the pitch. A KO-1 pattern supplies touch and gate events. For a note on each internal drum hit, program individual drum gestures or use a HandMusic row.
- KO-1 events are read at 80 Hz and quantized to semitones. Gate windows and c.57/c.59 switches are followed. Guest notes use the MIDI pitch at attack, including the channel bend and declared bend range. Moving bends, CC curves and MPE remain in the native audio and original MIDI tracks. Simultaneous unisons merge. The next attack shortens a repeated pitch to prevent overlap.
- Use `--with-synth cross` on a plain KO-1 score without a synth field. Use `--export-stylophone` to turn a KO-1 score into OUT.stylophone.json without installing the companion. Use `--stylophone-score FILE` to add a native, tempo-matched part. Remove an automatic follower if importing its edited replacement. Use `--stylophone-dir PATH` for a trusted checkout.

## Outputs

Use a fresh prefix. OUT.json is the master score. OUT.parts contains native audio, scores, MIDI, generated synth scores and any other native sidecars. The aligned mix follows the longest release. With `--stems`, use the floating-point WAVs beside the mix for reconstruction. Each starts at time zero and includes any lead-in. Native renders inside OUT.parts use their local clocks. OUT.csv describes only the KO-1 gestures when present.

The combined MIDI uses 960 ticks per quarter and separate MIDI ports. Route the ports independently in a DAW, especially for MPE. MIDI players that merge ports may collide on shared channels. Use the stereo render to check tone and effects. For the complete example, run `python scripts/verify_ensemble.py output/group` after rendering with stems.
