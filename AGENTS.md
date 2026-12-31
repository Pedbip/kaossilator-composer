# Composing with Kaossilator Composer

Read [the skill](skills/kaossilator-composer/SKILL.md) for composition, sound design and performance requests. Maintain the source in `skills/kaossilator-composer/`. The installer creates copies for agent discovery.

1. Use the brief to choose tempo, key, arrangement and duration. Keep space for dialogue when scoring a scene.
2. Run `python setup.py` if the local environment is missing. Use `python compose.py` in this checkout to run the project interpreter.
3. Write a fresh, editable [XY score](skills/kaossilator-composer/references/score.md). Check the [program controls](skills/kaossilator-composer/references/panel.md) before assigning a scale or gate. Give simultaneous gestures separate tracks.
4. Render with `python compose.py --score output/cue.json --out output/take --mp3 --stems`. Use an unused output prefix. Preserve the source when revising a piece.
5. Check duration, levels, final release and exported files. Share the requested audio and the editable score. MIDI stores gestures and depends on the receiving instrument for its sound.

## Joint performances

Use the [ensemble guide](skills/kaossilator-composer/references/ensemble.md) and run `python compose.py --players`. Read each selected companion skill and its score contract. Render through the native engines, align the parts at one tempo and give each requested instrument its own role. Add Stylophone synths to any player with `synth`. Preserve native scores and verify the stems and combined MIDI. Use only installed skills or trusted paths supplied on the command line.

## Maintenance

Run `python setup.py --test` after renderer changes. Rebuild Kaossilator.html with `build_catalog.py` after changing the voices, panel or embedded demonstration. Keep third-party samples in the ignored assets/samples folder. Document calibration assumptions in [the report](skills/kaossilator-composer/references/calibration.md). Keep the public introduction in English and preserve the Portuguese guide.
