# Calibration and sources

The engine models the yellow KO-1. Program assignments and performance ranges are estimates. Compare rendered notes under a common key, Y position, attack window and playback level. A noisy mixed performance cannot identify the internal converter, filters, clock or circuit response. No measurement here establishes identical sound to an individual hardware unit.

## Evidence and limits

- The [historical pack](https://op1.fun/users/taro/packs/korg-kaossilator-pack) informed 29 harmonic profiles and two polyphonic fits. The [associations](benchmark.csv) and [chord comparisons](chords.csv) are model choices. Bank IDs alone cannot prove a KO-1 program number. [Level checks](levels.csv) cover the other programs.
- [Felix Hamburg](https://www.youtube.com/watch?v=JtI89mlCQKM&t=7s) covers L.01 through P.99. [RegisCartoons](https://www.youtube.com/watch?v=BUwT1UL-HKk&t=55s) is a separate source for L.00. The package ships numerical measurements and synthesized examples. See [time ranges](listening.csv), [gestures](gestures.csv), [register tests](registers.csv) and [band data](../assets/listening.json). The earlier sample estimates remain uncertain.
- Version 1.4 introduced pitch-dependent filter tracking, smoothed over 6 ms. The change grows from the reference pitch to two octaves above it. An additional bounded 13-band correction covers 73 melodic programs. P.91 and P.98 adjust bass separately. The 25 programs without scale input retain their X mappings. The new session features preserve this solo model.
- In the [treble test](treble.csv), compare energy above 2.5 times the nominal frequency between 50 and 270 ms after onset. With ION, C4 and centered Y, the count of drops over 3 dB fell from 19 to 7 in Python and 11 to 8 in the browser. The [sweep comparison](tracking.csv) improved in 55 of 75 scale-enabled programs, regressed in 19 and tied in one. These checks informed the adjustment and are not independent hardware validation.
- The [development log in Portuguese](https://github.com/Pedbip/kaossilator-composer/blob/v1.5.0/docs/calibration.pt-BR.md) preserves prior measurements, source links and limitations. Use `--calibration` to inspect program references and initial level correction.

## Personal recordings

Use `--banks` to inspect optional files. The registry contains analysis profiles. Playback with `--bank A02` requires the corresponding local recording. The optional E01 profile comes from [electrafa](https://op1.fun/users/electrafa/patches/kaossilator1) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The development recording was converted to mono, trimmed, normalized and faded. Its original model and program are unknown. Keep external recordings and credits local. The installer excludes the samples directory.

For a single authorized note, run `python scripts/calibrate.py --sample note.wav --note 60` from the skill directory. Review the printed profile before changing data. Refit only on a working copy. The fitting scripts overwrite model assets. Use `python scripts/verify.py` to test all programs. Render a familiar phrase after changes to the bank.
