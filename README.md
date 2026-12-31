# Kaossilator Composer 1.4.0

**An AI agent skill for composing original music with a synthesizer inspired by the yellow Korg Kaossilator KO-1.** Describe a scene to Codex or Claude Code, or play the XY pad yourself. Save the gestures as editable JSON and render them locally in Python.

[**Listen to Maré de Neon**](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/main/previews/mare-de-neon.mp3) · [**Download the offline XY pad**](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.4.0/Kaossilator.html) · [Compare 100 sounds](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.4.0/Agudos.html) · [Português](README.pt-BR.md)

**Install** · [Codex marketplace](#codex-marketplace) · [Claude Code marketplace](#claude-code-marketplace) · [Skills CLI](#skills-cli) · [ZIP](#manual-zip) · [Git and Python](#git-and-python)

> Write 20 seconds of music for a night ferry pulling away from the pier. Open with a bell and a filtered bass. Bring in a rising lead halfway through, then let the last note ring. Export MP3, MIDI and the editable score.

[![The offline XY pad with Ambient Lead selected, the Ionian scale in C and an eight-beat loop](docs/panel.png)](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.4.0/Kaossilator.html)

## Play in the browser

Download [Kaossilator.html](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.4.0/Kaossilator.html) once and open it in a browser with Web Audio. The file includes the synthesized sound bank and the Prisma demo. Playback and recording work offline. The display also links to external reference videos.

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

Download the [standalone skill ZIP](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.4.0/kaossilator-composer-v1.4.0.zip). Extract the folder so that `kaossilator-composer/SKILL.md` is one level below your chosen directory. Keep the scripts, assets, agents and references together.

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

For a checkout, run `git pull --ff-only` and repeat setup. The installer preserves differing skill copies. Review local changes before replacing an older copy. For plugin installations, update the marketplace and plugin in your client and start a fresh session.

## Two original recordings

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

## Render from the terminal

```sh
python compose.py --demo --out output/prisma --mp3
python compose.py --score skills/kaossilator-composer/assets/mare-de-neon.json --out output/neon --mp3 --stems
python compose.py --score kaossilator.json --out output/take --rate 48000 --mp3
python compose.py --audition L.00 --key D4 --scale MIP --gate 18 --out output/lead --mp3
python compose.py --programs
python compose.py --scales
python compose.py --calibration
```

The third command uses the JSON recorded in the browser. Use a fresh prefix for each take. The engine writes stereo 24-bit WAV, MIDI, gesture CSV and JSON. MIDI captures the performance controls. For the modeled sound, play the WAV or MP3. See the [four-beat example](skills/kaossilator-composer/references/score.md) to write your own curve or loop.

## Listening tests and limits

[Hear six before-and-after pairs](https://raw.githubusercontent.com/Pedbip/kaossilator-composer/main/previews/agudos.mp3) · [Download the interactive comparison](https://github.com/Pedbip/kaossilator-composer/releases/download/v1.4.0/Agudos.html) · [Note measurements](skills/kaossilator-composer/references/treble.csv) · [Reference times](skills/kaossilator-composer/references/listening.csv)

Version 1.4 adds pitch tracking to the Python filters and multiple octave zones to the browser. In the comparison, choose a program and switch between **Painel HTML** and **Motor Python**. Each pair plays the same three touches in versions 1.3 and 1.4. The browser interpolates synthesized recordings while Python computes the gesture continuously.

Across 73 melodic programs, the count with a treble loss above 3 dB between the outer notes fell from 19 to 7 in Python and from 11 to 8 in the browser. In a separate sweep of 75 scale-enabled programs, 55 moved closer to the demonstration spectra, 19 moved farther away and one tied at the reported precision. The videos use different gestures and recording chains. Brightness alone cannot establish hardware fidelity.

This independent emulation uses 13-band measurements and synthesized audio. It includes no audio extracted from the videos or third-party sample packs. The 31 earlier sample associations remain estimates. See the [calibration report in Portuguese](skills/kaossilator-composer/references/calibration.md) and [sweep results](skills/kaossilator-composer/references/tracking.csv). Korg and Kaossilator are names of their respective owners.

## Other projects

[Omnichord Composer](https://github.com/Pedbip/omnichord-composer) · [Stylophone Composer](https://github.com/Pedbip/stylophone-composer) · [Handpan Composer](https://github.com/Pedbip/handpan-composer)

The installer and launcher were adapted from Pedbip's Seaboard Composer.
