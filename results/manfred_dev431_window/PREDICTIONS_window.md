# Predictions for the window-level quality experiment (E16) — written BEFORE running it

Written 2026-12-02. Code under test is commit `<CODE COMMIT HASH>`; this file is committed and pushed
**before** any E16 run on real data, and the hash of that commit is `<THIS FILE'S COMMIT HASH>`.
The "What happened" and "Right?" columns and the Reflection are filled in only after the run, in a
later commit.

The submitted model is **not** affected. The final model stays frozen at E14 (commit `ebc203d`), the
hold-out has already been predicted once, and `experiments/final.py predict` is not run. E16 is a
logged extension on the 25 training folds only.

## Why this iteration

Every quality measure tried so far (E03c, E11, E13) is computed once per whole recording, and the
RR features (our biggest single gain, +0.037) use every beat in the recording. A 30-s strip with a few
seconds of motion artefact therefore feeds wrong RR intervals into the AF and Other features. The
information we have not tried is **where in the strip the noise sits**, not how much of it there is.

One change per run, same harness, same 25 folds (5-fold StratifiedGroupKFold by record × 5 seeds),
same data (8,408 records), same decision rule as every earlier iteration.

What is added:

- **Window flags.** Each strip is cut into about 5-s windows. A window is flagged bad from signal
  measures only: flat-line, clipping, an RMS burst (> 3 × the strip's median window RMS), or a second
  detector (run on that window alone) that disagrees with our Pan–Tompkins beats (agreement < 0.6).
  RR irregularity is never used to flag a window, so real AF is not deleted.
- **E16a:** +3 summary features (fraction of strip in bad windows, longest clean run, fraction of RR
  intervals that survive gating) added to the E14 feature set. The RR features are unchanged.
- **E16b:** E16a, plus the RR features are computed only from RR intervals whose two beats and all
  windows between them are good. If fewer than 8 intervals survive, all RR intervals are used.

Reference for E16a: **E14** (macro-F1 0.756 ± 0.018, κ 0.688, F1(N,A,O) 0.807; per-class F1
N / A / O / ~ = 0.89 / 0.80 / 0.73 / 0.60). Reference for E16b: **E16a**, so the effect of gating is
separated from the effect of the new features.

Noise floor (reference moved by the fold shuffle alone): about 0.004.

## Predictions

Our last three attempts of this kind (E10 denoising, E13 quality indices, E15 ectopy features) all
ended as "no detectable difference" (+0.000, +0.001, +0.004). We take that as the base rate.

| Run | Prediction (before running) | Why we expect it | What happened | Right? |
|---|---|---|---|---|
| E16a E14 + 3 window summaries | **Most likely no detectable difference** (about 65 %): macro-F1 within about ±0.005 of 0.756. Real gain about 25 %, real loss about 10 %. If anything moves it is Noisy F1 (0.60 → up to about 0.62–0.64); Normal and AF stay within ±0.01 | The summaries say *where* the noise is, which whole-strip indices (E13) could not. But E04's template-correlation features already carry much of the "noisy beats" information, and Noisy is probably limited by label disagreement between experts, not by features | | |
| E16b E16a + gated RR features | **Most likely no detectable difference vs E16a** (about 60 %). Real gain about 20 %, real loss about 20 %. Possible small gain for Normal and Other (fewer spurious irregular intervals); possible small loss in AF recall if gating removes real irregular intervals or leaves too few to measure entropy | Gating cleans the RR series that feed the strongest feature group. Risks: shorter RR series make sample entropy and COSEn noisier, and a flag that fires on genuine AF would hurt it. The fallback to all RR for short surviving series limits the damage | | |

Also reported for both runs (not used for the keep/drop decision): per-class F1 and recall for A and
~, and the number of strips where the gate fell back to all RR intervals.

## Decision rule (unchanged — set before running)

- Keep a change only if it is a **real gain**: the mean paired difference over the 25 folds is larger
  than both 2 × its standard error and the noise floor (about 0.004).
- Otherwise it is reported as *no detectable difference* (or *real loss*) and not kept; the simpler
  pipeline stays.
- Whatever the outcome, the submitted pipeline stays E14. E16 is reported as an additional,
  honestly labelled experiment, including if it is a null result or if our predictions were wrong.
- No thresholds (5 s, 20 % flat, 3 × RMS, 0.6 agreement) are tuned on the E16 results. If the
  thresholds are adjusted after a look at a handful of real recordings, that happens before the full
  run and the changed values are written here first.

## Reflection (fill in after the run)

- **Did the window flags mark the right parts of the strip?** 
- **Predictions that were wrong, and why:** 
- **What E16 says about Noisy (label quality vs features):** 
- **Decision:** 
