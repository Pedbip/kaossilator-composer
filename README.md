# Kaossilator Composer 1.5.0

**An AI agent skill for composing original music with a synthesizer inspired by the yellow Korg Kaossilator KO-1.** Describe a scene to Codex or Claude Code, or play the XY pad yourself. Save the gestures as editable JSON and render them locally in Python.

[**Listen to Maré de Neon**](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/main/previews/mare-de-neon.mp3) · [**Download the offline XY pad**](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/Kaossilator.html) · [Compare 100 sounds](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/Agudos.html) · [Português](README.pt-BR.md)

[**Hear nine instruments and their synth parts**](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/paper-satellites.mp3) · [Ensemble guide](#play-all-nine-libraries-together) · [Chord chart](#ten-chord-programs) · [100 program controls](skills/kaossilator-composer/references/panel.md) · [50 gate patterns](skills/kaossilator-composer/references/gates.md)

Version 1.5 adds live chord names and note lists on the pad, native companion rendering, Stylophone synth followers and aligned multitrack MIDI. Existing single-instrument scores still use the same solo engine.

**Install** · [Codex marketplace](#codex-marketplace) · [Claude Code marketplace](#claude-code-marketplace) · [Skills CLI](#skills-cli) · [ZIP](#manual-zip) · [Git and Python](#git-and-python)

> Write 20 seconds of music for a night ferry pulling away from the pier. Open with a bell and a filtered bass. Bring in a rising lead halfway through, then let the last note ring. Export MP3, MIDI and the editable score.

[![The offline XY pad with Ambient Lead selected, the Ionian scale in C and an eight-beat loop](docs/panel.png)](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/Kaossilator.html)

## Play in the browser

Download [Kaossilator.html](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/Kaossilator.html) once and open it in a browser with Web Audio. The file includes the synthesized sound bank and the Prisma demo. Playback and recording work offline. The display also links to external reference videos.

1. Choose a program, **Escala** (scale) and **Tom** (key). Start with L.00 Ambient Lead. Drag horizontally for pitch and vertically for ambience and vibrato. Each program shows its own X and Y controls.
2. Select a loop length, tap **Gravar** and play one pass. Repeat to layer another part. **Fixar** saves a checkpoint for the current session. **Cancelar** returns to it.
3. Use **JSON** before closing the tab. Save the download as `kaossilator.json` in the checkout and use the [render commands](#render-from-the-terminal).

## Get started with an AI agent

Choose one installation method per client. This repository hosts the `pedbip-kaossilator` marketplace with one plugin and one [skill](skills/kaossilator-composer/SKILL.md). The local engine needs Python 3.10 or newer. Its dependencies install once. The bundled models work without a sample pack.

### Codex marketplace

Run these commands in a terminal with a Codex CLI that supports plugins.

```sh
codex plugin marketplace add Pedbip/kaossilator-composer
codex plugin add kaossilator-composer@pedbip-kaossilator
codex plugin list --marketplace pedbip-kaossilator
```

Check that the plugin is installed and enabled. Start a new session. In a desktop client with repository marketplaces, look for **Pedbip Kaossilator** and **Kaossilator Composer** after adding the source.

### Claude Code marketplace

Enter these commands individually in Claude Code.

```text
/plugin marketplace add Pedbip/kaossilator-composer
/plugin install kaossilator-composer@pedbip-kaossilator
/reload-plugins
```

Use `/kaossilator-composer:kaossilator-composer` followed by your brief to invoke the skill explicitly.

### Skills CLI

With Node.js and npx, pick the command for your agent. Add `-g` for a personal installation across projects.

```sh
npx skills add Pedbip/kaossilator-composer --skill kaossilator-composer -a codex
npx skills add Pedbip/kaossilator-composer --skill kaossilator-composer -a claude-code
```

### Manual ZIP

Download the [standalone skill ZIP](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/kaossilator-composer-v1.5.0.zip). Extract the folder so that `kaossilator-composer/SKILL.md` is one level below your chosen directory. Keep the scripts, assets, agents and references together.

| Agent | Current project | All projects |
|---|---|---|
| Codex | `.agents/skills/` | `~/.codex/skills/` or `$CODEX_HOME/skills/` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |

### First render

After a plugin or standalone installation, start a new session in your music project and ask the agent to run this check.

> Use Kaossilator Composer. Find the installed skill folder containing SKILL.md. Create or reuse a Python 3.10+ environment in the project. Install the skill's scripts/requirements.txt and use that interpreter to run scripts/kaossilator.py --demo --out output/prisma --mp3. Keep the output in this project and verify the audio, MIDI and JSON.

The five-track demo lasts about **19.06 seconds** including the release. Use the same Python interpreter for dependency installation and rendering.

### Git and Python

Use a checkout for development, the browser files and the commands below. On Windows you can substitute `py` for `python`. On macOS and Linux you can use `python3`.

```sh
git clone https://github.com/Pedbip/kaossilator-composer.git
cd kaossilator-composer
python setup.py --agent both --test
```

The installer builds an isolated environment, checks the engine, renders `output/test/prisma.mp3` and registers the skill in this project. Replace `both` with `codex` or `claude` for one client. Add `--user` for a user-wide installation. Run `python setup.py --test` for the engine and tests alone.

### Updates

For Codex, refresh the source with `codex plugin marketplace upgrade pedbip-kaossilator` and inspect the version with `codex plugin list --marketplace pedbip-kaossilator`. For Claude Code, use `claude plugin marketplace update pedbip-kaossilator` and `claude plugin update kaossilator-composer@pedbip-kaossilator`. Restart the session after updating.

For a checkout, run `git pull --ff-only` and repeat setup. The installer preserves differing skill copies. Review local changes before replacing an older copy. For plugin installations, update the marketplace and plugin in your client and start a fresh session.

## Play all nine libraries together

[Listen to Paper Satellites](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/paper-satellites.mp3) · [Full score](skills/kaossilator-composer/assets/paper-satellites.json) · [Combined MIDI](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/paper-satellites.mid) · [Hear a simpler duet](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/crossing.mp3) · [Duet score](skills/kaossilator-composer/assets/crossing.json)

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
python compose.py --players
python compose.py --score skills/kaossilator-composer/assets/crossing.json --out output/duet --mp3 --stems
python compose.py --score skills/kaossilator-composer/assets/paper-satellites.json --out output/group --rate 48000 --mp3 --stems
```

### Stylophone synths on any player

Attach `"synth":{"voice":"cross","gain":0.22}` to the KO-1 score or a partner row. For percussion try `"synth":{"voice":"sub","follow":"hits","note":40,"length":0.12,"gain":0.18}`. Choose **cross** for bright attacks, **blip** for percussive sweeps, **sub** for a low sine layer, **pad** for sustained chords, **arp** for cycling chord notes, **pluck** for FM bells and **saw** for a saturated lead. A standalone Stylophone row can play independent synth lines with or without the stylus.

For an independent synth sequence use a separate Stylophone score. For a matching companion line export a KO-1 follower first. These examples use fresh output names.

```sh
python compose.py --demo --with-synth cross --out output/prisma-cross --mp3 --stems
python compose.py --score skills/kaossilator-composer/assets/crossing.json --export-stylophone --out output/keys
python compose.py --score skills/kaossilator-composer/assets/crossing.json --out output/keys-duet --mp3 --stems
```

[Native score recipes for all eight companions](skills/kaossilator-composer/references/ensemble.md) include instrument selection, MIDI routing, `--stylophone-score` import, follower settings, trusted skill paths and timing limits. Install each selected skill's Python dependencies into the environment that renders the session. In the checkout this is `.venv-kaossilator`. Use one fixed BPM for the whole session. The browser exports KO-1 gestures. Partner rendering runs in Python and uses Node.js for Chiptune.

Use a fresh output prefix. The native and expanded synth files stay in OUT.parts. The WAV stems beside the master share its start and end time. For this demo, verify all 18 parts with `python skills/kaossilator-composer/scripts/verify_ensemble.py output/group` using the project environment. Continuous MPE and pitch-bend data stay in the original MIDI tracks. The companion synth plays note attacks at the nearest semitone.

## Ten chord programs

[Listen to the chord tour](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/v1.5.0/previews/chord-tour.mp3) · [Edit the two-touch test](skills/kaossilator-composer/assets/chord-tour.json)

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

### Changing the root and quality

X picks a root from the selected scale. The program supplies the intervals. With ION and key C4, X = 1/14 selects D, so c.50 gives D F♯ A even though F♯ lies outside C major. With c.57 and Y = 0.2 the same X gives Dm7. For D7, write D F♯ A C as four separate pitched tracks or use a Stylophone synth chord. A major seventh contains C♯ over D.

The command `python compose.py --chords --key D4` prints all nominal shapes at X = 0 with sharp spellings. In `--mode synth`, c.51 uses a major triad with octave blending and c.57 uses close seventh chords like c.59. A local sample bank replaces the oscillator. A sample retains its recorded harmony.

The standard KO-1 MIDI track describes the gesture root. In a joint performance, a Stylophone follower can play the nominal notes together with `"follow":"chords"`, or just the assigned root with `"follow":"root"`. Its MIDI track contains those notes. An octave blend changes timbre continuously, so the follower uses the base voicing.

## Two Kaossilator recordings

| Listen | Arrangement | Edit |
|---|---|---|
| [Prisma](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/main/previews/prisma.mp3) · 0:19 | Ambient Lead and electric piano open the piece. Square Bass, House and a gated Square Bell enter together. | [Score](skills/kaossilator-composer/assets/prisma.json) · [MIDI](previews/prisma.mid) |
| [Maré de Neon](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/main/previews/mare-de-neon.mp3) · 1:30 | Twelve tracks at 112 BPM. Listen for the guitar answering the lead, the percussion break and the higher melody at 1:00. | [Score](skills/kaossilator-composer/assets/mare-de-neon.json) · [MIDI](previews/mare-de-neon.mid) |

Maré de Neon includes a separate stereo mix with reverb, delays, panning and dynamics. Rendering the JSON recreates the arrangement and gives you the individual tracks to mix.

## Panel settings

The [program guide](skills/kaossilator-composer/references/panel.md) lists all 100 programs, 31 scales plus continuous pitch, and the touch assignments. The [panel data](skills/kaossilator-composer/assets/panel.json) includes 50 gate patterns. The gate chops the current gesture. Use X to choose pitches where the program supports scales.

| Family | Codes | Try this |
|---|---|---|
| Leads | L.00–19 | Move Y slowly on L.02 to open the cutoff. |
| Acoustic | a.20–29 | Play the same three notes on a.21 Piano and a.26 Jazz Guitar. |
| Bass | b.30–49 | Hold b.43 with a gate and vary the cutoff. |
| Chords | c.50–59 | Move Y between the two halves on c.57 to switch seventh chords. |
| Effects | S.60–79 | Sweep X on S.64 and control resonance with Y. |
| Drums | d.80–89 | Alternate the sides of d.80 for kick and snare. |
| Patterns | P.90–99 | Change the pattern on P.97 with X and the delay depth with Y. |

### How the controls work

| Control | Effect in the model |
|---|---|
| Program | Selects a sound and its X/Y assignments. Change the program between touches. The labels below the pad describe the current mapping. |
| X and Y | X increases to the right. Y increases upwards. One touch is one gesture. Layer takes for simultaneous voices. Use a new touch to restart an attack. |
| Key and scale | X spans two octaves for the 75 scale-enabled programs. For a scale of N notes, degree d starts at the center position X = d / (2 × N). In OFF mode X = semitones / 24. The other 25 programs use X for their own controls. |
| Register | Bass, timpani and the two pitched rhythm programs start two octaves below the key. Chords start one octave below. Octave blends and harmonics can emphasize another register. |
| Gate Arp | Opens and closes a gesture using a repeating set of beat windows. Pattern 0 plays four short pulses per beat. Move X during the gate to make a melodic pattern. Select disabled or JSON null for a continuous gate. |
| BPM and Tap | Enter 20–300 BPM or tap a pulse. One beat lasts 60 / BPM seconds. A gate and loop share this pulse. Guest engines must support the chosen tempo. |
| Loop | Select 1/16, 1/8, 1/4, 1/2, 1, 2, 4 or 8 beats. The effective length halves below 75 BPM and quarters below 37.5 BPM. Use a free-length JSON score for longer passages. |
| Transport | Gravar records a pass. Tocar starts playback. Fixar stores a checkpoint. Cancelar returns to it. Limpar clears the loop. JSON exports four passes for further editing. |
| Monitoring | Fones sets local playback volume, including the demo. Exported gestures keep their own levels. The display time opens the associated reference on YouTube. |
| Sound engine | Browser playback interpolates pre-rendered zones. Python model mode evaluates the gesture and applies register and timbre profiles. Use `--mode synth` for the underlying oscillator designs and `--banks` to inspect optional recordings. |

Read the [performance guide](skills/kaossilator-composer/references/performance.md) for playing techniques across the seven families, the [pitch tables](skills/kaossilator-composer/references/panel.md#scales) for all scale steps and the [rhythm chart](skills/kaossilator-composer/references/gates.md#pattern-onsets) for the ten modeled grooves.

## Render from the terminal

```sh
python compose.py --demo --out output/prisma --mp3
python compose.py --score skills/kaossilator-composer/assets/mare-de-neon.json --out output/neon --mp3 --stems
python compose.py --score kaossilator.json --out output/take --rate 48000 --mp3
python compose.py --audition L.00 --key D4 --scale MIP --gate 18 --out output/lead --mp3
python compose.py --programs
python compose.py --scales
python compose.py --chords --key C4
python compose.py --gates
python compose.py --calibration
```

The command with kaossilator.json uses the JSON recorded in the browser. Use a fresh prefix for each take. The engine writes stereo 24-bit WAV, MIDI, gesture CSV and JSON. MIDI captures the performance controls. For the modeled sound, play the WAV or MP3. See the [four-beat example](skills/kaossilator-composer/references/score.md) to write your own curve or loop.

## Listening tests and limits

[Hear six before-and-after pairs](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/main/previews/agudos.mp3) · [Download the interactive comparison](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.5.0/Agudos.html) · [Note measurements](skills/kaossilator-composer/references/treble.csv) · [Reference times](skills/kaossilator-composer/references/listening.csv)

Version 1.4 adds pitch tracking to the Python filters and multiple octave zones to the browser. In the comparison, choose a program and switch between **Painel HTML** and **Motor Python**. Each pair plays the same three touches in versions 1.3 and 1.4. The browser interpolates synthesized recordings while Python computes the gesture continuously.

Across 73 melodic programs, the count with a treble loss above 3 dB between the outer notes fell from 19 to 7 in Python and from 11 to 8 in the browser. In a separate sweep of 75 scale-enabled programs, 55 moved closer to the demonstration spectra, 19 moved farther away and one tied at the reported precision. The videos use different gestures and recording chains. Brightness alone cannot establish hardware fidelity.

This independent emulation uses 13-band measurements and synthesized audio. It includes no audio extracted from the videos or third-party sample packs. The 31 earlier sample associations remain estimates. See the [calibration report](skills/kaossilator-composer/references/calibration.md) and [sweep results](skills/kaossilator-composer/references/tracking.csv). Korg and Kaossilator are names of their respective owners.

## Other projects

[Omnichord Composer](https://github.com/Pedbip/omnichord-composer) · [Stylophone Composer](https://github.com/Pedbip/stylophone-composer) · [Handpan Composer](https://github.com/Pedbip/handpan-composer)

The installer and launcher were adapted from Pedbip's Seaboard Composer.
