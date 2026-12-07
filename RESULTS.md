# Results log — `ecg_cinc2017`, CM2013 Group [X]

**Track:** `ecg_cinc2017` · **Split unit:** record · **Primary metric:** macro-F1 (4 classes) ·
**Evaluation mode:** new-record

How every number here was made: `experiments/run_experiments.py` (harness in `experiments/harness.py`).
Same 25 folds for every row — 5-fold `StratifiedGroupKFold` grouped by record × 5 seeds — so rows are
compared **fold by fold** (paired). "Real gain/loss" = the mean paired difference is larger than both
2 × its standard error and the **noise floor** (how much the reference moves when only the fold seed
changes, ≈ 0.01–0.02 here). Anything smaller is reported as *no detectable difference*.

**Comparison budget (fixed before running):** 21 configurations on the development set, one change
at a time; a change is kept only on a *real gain*, otherwise we keep the simpler option. The short
list `FINAL_SET` (8 configurations) is then re-run once on the large training set.

**How to read the log (course rules of 2026-11-26).** "Better than current best?" compares each change
with the pipeline we had adopted at that point — the last row marked **kept** — never with a rejected
row (where a row was run against something else for a specific question, both comparisons are given).
"Kept" means adopted into the pipeline for the next steps; every change that did not help is logged as
*not kept … reverted*. Rows that share a commit hash were run side by side from that commit: the row id
(E00, E02, …) is the configuration's id in `PLAN` in `experiments/run_experiments.py`, its raw per-fold
results are in `results/<tag>/<id>.json`, and `--only <id>` re-runs it (its reference runs too).

## Iteration log — development set (431 records: N 238 · A 40 · O 113 · ~ 40)

The supplied subset in `data_cache/`, which contains no hold-out records (checked). Earlier
iterations stay on this set (allowed by the course); the final comparison is re-run on ≥ 2,000 records.

| # | Date | What changed & why | Primary metric with spread | Better than current best? | Kept? If not better: why kept, or "reverted" | Commit |
|---|---|---|---|---|---|---|
| E00 | 2026-11-18 | supplied baseline unchanged (11 features, RF, class weights) — the floor | macro-F1 0.634 (sd 0.071, range 0.45–0.81 across 25 record-grouped folds); κ 0.506; F1 N/A/O/~ 0.82/0.62/0.52/0.58 | — (baseline) | — (the floor; current best) | `8285397` |
| E01a | 2026-11-18 | 0.5–40 Hz band-pass + 50 Hz notch: removes wander/hum, may blunt the QRS | macro-F1 0.625 (sd 0.067, range 0.42–0.77 across 25 record-grouped folds); κ 0.493; F1 N/A/O/~ 0.81/0.59/0.51/0.58 | no — vs E00: Δ -0.008, 10/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `8285397` |
| E01b | 2026-11-18 | db4 wavelet denoising: removes transients without a fixed band | macro-F1 0.638 (sd 0.068, range 0.46–0.80 across 25 record-grouped folds); κ 0.521; F1 N/A/O/~ 0.82/0.62/0.55/0.56 | no — vs E00: Δ +0.004, 12/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `8285397` |
| E01c | 2026-11-18 | per-noise-type denoise (median → high-pass 0.5 Hz → notch) | macro-F1 0.605 (sd 0.068, range 0.39–0.73 across 25 record-grouped folds); κ 0.480; F1 N/A/O/~ 0.81/0.56/0.51/0.54 | no — vs E00: Δ -0.029, 6/25 folds, **real loss** | not kept: real loss — reverted (revisited in E10, Revision 1) | `8285397` |
| E02 | 2026-11-18 | Pan–Tompkins with adaptive thresholds + search-back instead of one global 30 % threshold | macro-F1 0.668 (sd 0.049, range 0.58–0.78 across 25 record-grouped folds); κ 0.560; F1 N/A/O/~ 0.84/0.57/0.55/0.71 | **yes** — vs E00: Δ +0.035, 18/25 folds, **real gain** | **kept** → new current best | `8285397` |
| E03a | 2026-11-18 | +21 rhythm features (Poincaré, sample entropy/COSEn, Lorenz plot, ΔRR autocorrelation) | macro-F1 0.770 (sd 0.057, range 0.66–0.86 across 25 record-grouped folds); κ 0.675; F1 N/A/O/~ 0.87/0.78/0.68/0.75 | **yes** — vs E02: Δ +0.101, 25/25 folds, **real gain** | **kept** → new current best | `8285397` |
| E03b | 2026-11-18 | +11 morphology features (template correlation, QRS width, P wave, QRST-cancelled atrial activity) | macro-F1 0.719 (sd 0.059, range 0.62–0.83 across 25 record-grouped folds); κ 0.605; F1 N/A/O/~ 0.85/0.64/0.59/0.79 | yes — vs E02: Δ +0.051, 22/25 folds, **real gain** | not kept on its own: E03a gained twice as much; morphology re-tested on top of E03a as E04 | `8285397` |
| E03c | 2026-11-18 | +9 signal-quality indices (bSQI detector agreement, spectral entropy, clipping, RMS bursts) | macro-F1 0.677 (sd 0.043, range 0.60–0.79 across 25 record-grouped folds); κ 0.567; F1 N/A/O/~ 0.84/0.58/0.57/0.72 | no — vs E02: Δ +0.009, 12/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `8285397` |
| E03d | 2026-11-18 | +7 db4 wavelet sub-band energies (second feature domain) | macro-F1 0.646 (sd 0.046, range 0.55–0.74 across 25 record-grouped folds); κ 0.529; F1 N/A/O/~ 0.83/0.56/0.52/0.67 | no — vs E02: Δ -0.023, 9/25 folds, **real loss** | not kept: real loss — reverted | `8285397` |
| E03e | 2026-11-18 | +3 Hilbert-envelope periodicity features (rhythm regularity without a beat detector) | macro-F1 0.669 (sd 0.050, range 0.57–0.78 across 25 record-grouped folds); κ 0.553; F1 N/A/O/~ 0.84/0.60/0.53/0.71 | no — vs E02: Δ +0.001, 11/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `8285397` |
| E04 | 2026-11-18 | morphology on top of the rhythm features | macro-F1 0.777 (sd 0.046, range 0.68–0.85 across 25 record-grouped folds); κ 0.684; F1 N/A/O/~ 0.87/0.75/0.70/0.79 | no — vs E03a: Δ +0.008, 13/25 folds, no detectable difference | not kept on 431 records: within the spread — reverted; re-tested on 1,999 records and kept there (Revision 2) | `8285397` |
| E05 | 2026-11-18 | every feature group together (62 features) | macro-F1 0.780 (sd 0.045, range 0.69–0.85 across 25 record-grouped folds); κ 0.690; F1 N/A/O/~ 0.88/0.75/0.70/0.80 | no — vs E03a: Δ +0.011, 15/25 folds, no detectable difference | not kept: within the spread, 41 extra features — reverted | `8285397` |
| E06 | 2026-11-18 | parametric AR spectrum instead of Welch for the band-power features | macro-F1 0.766 (sd 0.053, range 0.67–0.87 across 25 record-grouped folds); κ 0.671; F1 N/A/O/~ 0.87/0.78/0.68/0.74 | no — vs E03a: Δ -0.004, 10/25 folds, no detectable difference | not kept: Welch stays — reverted | `8285397` |
| E07a | 2026-11-18 | gradient boosting instead of random forest | macro-F1 0.764 (sd 0.059, range 0.65–0.90 across 25 record-grouped folds); κ 0.664; F1 N/A/O/~ 0.86/0.79/0.68/0.73 | no — vs E03a: Δ -0.006, 12/25 folds, no detectable difference | not kept: random forest stays — reverted (re-tested on 8,408 records, Revision 3) | `8285397` |
| E07b | 2026-11-18 | RBF-SVM (scaled) instead of random forest | macro-F1 0.761 (sd 0.048, range 0.68–0.84 across 25 record-grouped folds); κ 0.676; F1 N/A/O/~ 0.86/0.77/0.72/0.70 | no — vs E03a: Δ -0.009, 10/25 folds, no detectable difference | not kept: random forest stays — reverted | `8285397` |
| E08a | 2026-11-18 | no class weights: does the minority-class handling matter? | macro-F1 0.761 (sd 0.058, range 0.65–0.86 across 25 record-grouped folds); κ 0.665; F1 N/A/O/~ 0.87/0.76/0.68/0.74 | no — vs E03a: Δ -0.008, 9/25 folds, no detectable difference | not kept: class weights stay — reverted | `8285397` |
| E08b | 2026-11-18 | SMOTE inside the fold instead of class weights | macro-F1 0.772 (sd 0.056, range 0.67–0.88 across 25 record-grouped folds); κ 0.684; F1 N/A/O/~ 0.87/0.76/0.71/0.75 | no — vs E03a: Δ +0.002, 13/25 folds, no detectable difference | not kept: class weights stay, no synthetic records — reverted | `8285397` |
| E09 | 2026-11-18 | keep the 25 most informative of 62 features (fit inside each fold) | macro-F1 0.766 (sd 0.044, range 0.67–0.84 across 25 record-grouped folds); κ 0.671; F1 N/A/O/~ 0.87/0.76/0.69/0.75 | no — vs E03a (current best): Δ -0.003, 12/25 folds, no detectable difference (vs E05, the 62 features it selects from: Δ -0.014, 7/25) | not kept: no selection stage — reverted | `8285397` |
| E10 | 2026-11-18 | REVISIT E01c: is denoising still harmful once the detector is robust? | macro-F1 0.766 (sd 0.058, range 0.65–0.86 across 25 record-grouped folds); κ 0.672; F1 N/A/O/~ 0.87/0.77/0.68/0.75 | no — vs E03a: Δ -0.003, 13/25 folds, no detectable difference | not kept: preprocessing stays off — but E01c's "real loss" disappears (Revision 1) | `8285397` |
| E11 | 2026-11-18 | REVISIT: denoise for rhythm, but quality features from the raw strip | macro-F1 0.774 (sd 0.052, range 0.69–0.87 across 25 record-grouped folds); κ 0.680; F1 N/A/O/~ 0.87/0.78/0.68/0.77 | no — vs E03a (current best): Δ +0.005, 16/25 folds, no detectable difference (vs E10: Δ +0.008, 15/25) | not kept: no improvement, within the spread — reverted | `8285397` |
| E12 | 2026-11-18 | REVISIT E02: the rhythm features with the supplied detector — how much rests on R-peaks? | macro-F1 0.650 (sd 0.069, range 0.50–0.75 across 25 record-grouped folds); κ 0.531; F1 N/A/O/~ 0.81/0.69/0.57/0.52 | no — vs E03a: Δ -0.119, 2/25 folds, **real loss** | not kept: diagnostic run — shows the rhythm features depend on our detector (confirms E02) | `8285397` |

**Kept after the development set** (later revised on the full data, see Revision 2)**:** E02 (our Pan–Tompkins) and E03a (rhythm features). Everything else
was *no detectable difference* or a *real loss* on 431 records, so we kept the simpler pipeline
`{qrs: pt, feature_set: base+rr, clf: rf, imbalance: balanced, preprocess: none}`.
E04/E05 (morphology, all groups) were the closest calls (+0.008/+0.011) and are re-tested on the large set.

## Iteration log — final comparison on the large training set

Records used: **1,999** (N 1200 · A 173 · O 567 · ~ 59), downloaded with `get_data.py --subset 2000`
into `C:/cm2013_data/ecg/train`, hold-out excluded. Predictions for every run were written before running (`PREDICTIONS_full2000.md`). Predictions were written before each run (18–19 Nov), but the prediction files only reached git on 25 Nov, so the git history does not itself prove the order. Same harness, same rule.
Note: numbers are not comparable with the dev-set rows (different data; Noisy falls from 9 % to 3 %).

| # | Date | What changed & why | Primary metric with spread | Better than current best? | Kept? If not better: why kept, or "reverted" | Commit |
|---|---|---|---|---|---|---|
| E00 | 2026-11-18 | supplied baseline unchanged — the floor on the large set | macro-F1 0.590 (sd 0.041 across 25 record-grouped folds); κ 0.484; F1(N,A,O) 0.662; F1 N/A/O/~ 0.83/0.60/0.56/0.37 | — (baseline) | — (the floor) | `07f7809` |
| E02 | 2026-11-18 | our Pan–Tompkins detector | macro-F1 0.650 (sd 0.040); κ 0.557; F1(N,A,O) 0.701; F1 N/A/O/~ 0.86/0.64/0.60/0.50 | **yes** — vs E00: Δ +0.061, 24/25 folds, **real gain** | **kept** → new current best | `07f7809` |
| E03a | 2026-11-18 | +21 rhythm features | macro-F1 0.707 (sd 0.041); κ 0.647; F1(N,A,O) 0.784; F1 N/A/O/~ 0.88/0.78/0.69/0.48 | **yes** — vs E02: Δ +0.057, 22/25 folds, **real gain** | **kept** → new current best | `07f7809` |
| E04 | 2026-11-18 | +11 morphology features on top of the rhythm features | macro-F1 0.747 (sd 0.031); κ 0.671; F1(N,A,O) 0.802; F1 N/A/O/~ 0.89/0.81/0.71/0.58 | **yes** — vs E03a: Δ +0.040, 21/25 folds, **real gain** | **kept** → new current best (Revision 2) | `07f7809` |
| E05 | 2026-11-18 | every feature group (62) | macro-F1 0.739 (sd 0.037); κ 0.675; F1(N,A,O) 0.803; F1 N/A/O/~ 0.89/0.80/0.72/0.55 | no — vs E04 (current best): Δ -0.008, 9/25 folds, **real loss** (vs E03a: Δ +0.032, 21/25) | not kept: lower than E04 with 19 more features — reverted | `07f7809` |
| E07a | 2026-11-18 | gradient boosting instead of RF | macro-F1 0.719 (sd 0.032); κ 0.647; F1(N,A,O) 0.783; F1 N/A/O/~ 0.87/0.78/0.70/0.53 | no — vs E03a: Δ +0.012, 13/25 folds, no detectable difference | not kept: random forest stays — reverted | `07f7809` |
| E07b | 2026-11-18 | RBF-SVM instead of RF | macro-F1 0.695 (sd 0.032); κ 0.644; F1(N,A,O) 0.781; F1 N/A/O/~ 0.87/0.76/0.71/0.44 | no — vs E03a: Δ −0.012, 7/25 folds, no detectable difference | not kept: random forest stays — reverted | `07f7809` |
| E10 | 2026-11-18 | REVISIT: denoise (median → high-pass → notch) with the robust detector | macro-F1 0.711 (sd 0.040); κ 0.651; F1(N,A,O) 0.788; F1 N/A/O/~ 0.88/0.79/0.70/0.48 | no — vs E03a: Δ +0.004, 13/25 folds, no detectable difference | not kept: preprocessing stays off (confirms Revision 1 on the large set) — reverted | `07f7809` |

**Round 2 (targeting Noisy, predictions written before running):** neither change helped → pipeline frozen at **E04**.

| # | Date | What changed & why | Primary metric with spread | Better than current best? | Kept? If not better: why kept, or "reverted" | Commit |
|---|---|---|---|---|---|---|
| E13 | 2026-11-18 | +9 signal-quality indices on top of E04, aimed at Noisy | macro-F1 0.742 (sd 0.035); κ 0.679; F1(N,A,O) 0.805; F1 N/A/O/~ 0.89/0.81/0.72/0.55 | no — vs E04: Δ −0.005, 12/25 folds, no detectable difference | not kept: redundant with E04's template correlation — reverted. (Our guess "Noisy is data-limited" was later falsified on 8,408 records) | `3449ce5` |
| E14 | 2026-11-18 | gradient boosting on the E04 features | macro-F1 0.741 (sd 0.034); κ 0.675; F1(N,A,O) 0.803; F1 N/A/O/~ 0.88/0.80/0.72/0.55 | no — vs E04: Δ −0.007, 10/25 folds, no detectable difference | not kept on 1,999 records: random forest stays — reverted; re-tested on 8,408 records and kept there (Revision 3) | `3449ce5` |

## Iteration log — all training records (8,408)

Why: Noisy stayed the weakest class on 1,999 records and two changes aimed at it did nothing, so we
diagnosed it as data-limited and changed one thing: the amount of data. Records used: **8,408**
(N 5046 · A 728 · O 2385 · ~ 249) — every CinC-2017 training record except the 120 hold-out ids,
`get_data.py --subset 8528` into `C:/cm2013_data/ecg/train_full`. Predictions written
before running (`PREDICTIONS_full8400.md`). Same harness, same rule, same 10 configurations.

| # | Date | What changed & why | Primary metric with spread | Better than current best? | Kept? If not better: why kept, or "reverted" | Commit |
|---|---|---|---|---|---|---|
| E00 | 2026-11-19 | supplied baseline unchanged | macro-F1 0.614 (sd 0.020); κ 0.529; F1(N,A,O) 0.695; F1 N/A/O/~ 0.85/0.64/0.59/0.37 | — (baseline) | — (the floor) | `b009d3f` |
| E02 | 2026-11-19 | our Pan–Tompkins detector | macro-F1 0.674 (sd 0.015); κ 0.599; F1(N,A,O) 0.732; F1 N/A/O/~ 0.88/0.68/0.64/0.50 | **yes** — vs E00: Δ +0.061, 25/25 folds, **real gain** | **kept** → new current best | `b009d3f` |
| E03a | 2026-11-19 | +21 rhythm features | macro-F1 0.712 (sd 0.017); κ 0.657; F1(N,A,O) 0.786; F1 N/A/O/~ 0.89/0.77/0.70/0.49 | **yes** — vs E02: Δ +0.037, 25/25 folds, **real gain** | **kept** → new current best | `b009d3f` |
| E04 | 2026-11-19 | +11 morphology features | macro-F1 0.744 (sd 0.017); κ 0.678; F1(N,A,O) 0.801; F1 N/A/O/~ 0.89/0.80/0.71/0.57 | **yes** — vs E03a: Δ +0.032, 25/25 folds, **real gain** | **kept** → new current best | `b009d3f` |
| E05 | 2026-11-19 | every feature group (62) | macro-F1 0.745 (sd 0.019); κ 0.680; F1(N,A,O) 0.803; F1 N/A/O/~ 0.89/0.80/0.71/0.57 | no — vs E04 (current best): Δ +0.001, 12/25 folds, no detectable difference (vs E03a: Δ +0.033, 25/25) | not kept: same score as E04 with 19 more features — reverted | `b009d3f` |
| E07a | 2026-11-19 | gradient boosting on E03a features | macro-F1 0.716 (sd 0.019); κ 0.657; F1(N,A,O) 0.781; F1 N/A/O/~ 0.88/0.76/0.70/0.52 | no — vs E03a: Δ +0.004, 18/25 folds, no detectable difference | not kept on E03a features — boosting re-tested on the E04 features as E14 | `b009d3f` |
| E07b | 2026-11-19 | RBF-SVM on E03a features | macro-F1 0.681 (sd 0.022); κ 0.631; F1(N,A,O) 0.761; F1 N/A/O/~ 0.87/0.72/0.69/0.44 | no — vs E03a: Δ −0.030, 1/25 folds, **real loss** | not kept: real loss — reverted | `b009d3f` |
| E10 | 2026-11-19 | REVISIT: denoise with the robust detector | macro-F1 0.712 (sd 0.019); κ 0.656; F1(N,A,O) 0.785; F1 N/A/O/~ 0.89/0.77/0.70/0.49 | no — vs E03a: Δ +0.000, 12/25 folds, no detectable difference | not kept: preprocessing stays off — reverted | `b009d3f` |
| E13 | 2026-11-19 | E04 + 9 signal-quality indices | macro-F1 0.745 (sd 0.019); κ 0.681; F1(N,A,O) 0.803; F1 N/A/O/~ 0.90/0.80/0.72/0.57 | no — vs E04: Δ +0.001, 17/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `b009d3f` |
| E14 | 2026-11-19 | gradient boosting on the E04 features | macro-F1 **0.756 (sd 0.018)**; κ 0.688; F1(N,A,O) 0.807; F1 N/A/O/~ 0.89/0.80/0.73/0.60 | **yes** — vs E04: Δ +0.012, 20/25 folds, **real gain** | **kept → final pipeline** (Revision 3) | `b009d3f` |
| E15 | 2026-11-25 | +7 beat-by-beat ectopy features (abnormal/premature beats, 2nd template, QRS width, P→R) on top of E14, aimed at Other (literature: Teijeiro 2017 criteria, Andreotti 2017 two-template beat classes) | macro-F1 0.760 (sd 0.020); κ 0.695; F1(N,A,O) 0.812; F1 N/A/O/~ 0.89/0.81/0.74/0.60 | no — vs E14: Δ +0.004, 16/25 folds, no detectable difference | not kept: right direction for Other/AF, but within the spread — reverted; pipeline frozen at E14 | `fa6f47c` |

**Round 2 on all data (2026-11-25):** E15 targeted the largest remaining error (Other → Normal) with beat-level ectopy features: no detectable difference → **frozen at E14**.

**Finding:** Noisy did *not* improve with 4.2× more examples (E04: 0.58 → 0.57), so the data-limited
diagnosis is falsified; the likely limit is label consistency. More data halved the fold SDs, which
made boosting's +0.012 detectable.

## Decision log

| Pipeline module | Option chosen | Alternative(s) considered | Why this one | Iteration | Revised later? |
|---|---|---|---|---|---|
| 1. Data loading | 431-record dev set → 1,999 records → **all 8,408 training records** | stopping at 1,999 | course minimum is ~2,000; we went further to test whether Noisy was data-limited (it wasn't) — but the larger set halves the spread and is what the final model is trained on | E00 → full8400 | yes, twice (more data) |
| 2. Preprocessing | none | band-pass + notch (E01a), wavelet (E01b), denoise (E01c) | no detectable gain; the spectrum (fig 2) has no 50/60 Hz line and almost nothing above 40 Hz, so there is no hum to remove | E01 | **yes, E10** — see revisions |
| 3a. QRS detection | Pan–Tompkins with adaptive thresholds + search-back | supplied single 30 %-threshold detector | +0.035 macro-F1; agrees with wfdb XQRS on 96–99 % of beats vs 82–89 % (qrs_agreement.md) | E02 | confirmed by E12 |
| 3b. Features | base + rhythm + morphology (43) | rhythm only; + SQI, wavelet, envelope; all 62 | dev: rhythm +0.101 (25/25), morphology below the noise. Full data: morphology +0.040 (21/25), all-62 lower than 43 | E03–E05 | **yes, full data** — see Revision 2 |
| 3c. Spectral estimator | Welch | AR (E06) | no detectable difference; Welch is the non-parametric default with no model order to justify | E06 | — |
| 4. Feature selection | none | mutual information top-25 (E09) | −0.014, worse in 18/25 folds (not detectable) — no reason to add a stage; the forest handles 62 features itself. MI scoring seeded so the run is reproducible | E09 | — |
| 5. Classifier | **gradient boosting** (HistGradientBoosting, settings fixed in code, class weights) | random forest (supplied), RBF-SVM | RF vs boosting: no detectable difference on 431 or 1,999 records; on 8,408 boosting is a real gain (+0.012, 20/25). SVM a real loss on 8,408 | E07, E14 | **yes, Revision 3** |
| 5. Imbalance | class weights (`balanced`) | none (E08a), SMOTE (E08b) | no detectable difference on macro-F1; weights keep AF/Noisy recall up without inventing records | E08 | — |
| 6. Inference | `write_submission()` with the frozen `FittedModel` | — | course requirement; cfg parity is enforced by the scaffold | final | — |
| 7. Reporting | macro-F1 ± SD + range over 25 folds, κ, per-class F1/recall, confusion, F1(N,A,O) | pooled number only | rubric criteria 3, 7, 8 | all | — |

## Revisions — decisions we went back and changed

| # | The downstream result that triggered it | Which earlier decision it indicted | What we changed | What happened to the metric |
|---|---|---|---|---|
| 1 | E12: our rhythm features with the **supplied** detector lose −0.119 (2/25 folds better), and the XQRS check shows that detector fails on 21 % of Normal records | E01c's conclusion "denoising hurts" (−0.029, a *real loss*) — it was measured with the fragile detector, which breaks when the filtered signal changes its global threshold | re-ran denoising with the robust detector (E10), and with quality features on the raw strip (E11) | loss disappears: −0.029 → −0.003 (no detectable difference). Preprocessing stays "none", but now because there is nothing in the spectrum to remove — not because filtering is harmful |
| 2 | Full data (1,999 records): E04 is a **real gain** over E03a, +0.040 in 21/25 folds; Noisy F1 0.48 → 0.58 | dev-set decision (E04) to leave morphology out — it was +0.008, below the noise, on only 431 records | `feature_set` → `base+rr+morph`; `FINAL_CFG` in `experiments/final.py` updated | macro-F1 0.707 → **0.747 ± 0.031**, F1(N,A,O) 0.784 → 0.802 — kept |
| 3 | All 8,408 records: E14 (boosting on E04 features) is a **real gain** over E04, +0.012 in 20/25 folds; fold SD halved to ≈ 0.018 so the comparison became sensitive enough | E07/E14 on 1,999 records: keep the random forest (differences within the noise) | `clf` → `hgb`; `FINAL_CFG` updated; final model trained on 8,408 records | macro-F1 0.744 → **0.756 ± 0.018**, F1(N,A,O) 0.807, Noisy F1 0.57 → 0.60 — kept |

## Teammate investigations after the freeze (1–3 Dec 2026)

Run after `EXPECTED_SCORE.md` was registered and the model frozen at E14, on **training records only**
(every script refuses hold-out ids). None of these changes the submitted model or `predictions.csv`.
Each one is a change against the frozen E14 pipeline (or its reference) under the same 25 record-grouped
folds and the same verdict rule. Files copied here are only the result tables needed for the report;
the full work is in each teammate's own repository, at the commit named below.

**Miguela Berjame Ursaiz** — independent feature investigation
(branch `miguela-independent-investigation` of `github.com/gueyaB/ECG_CinC2017_standalone`, commit
`a677bf2`; write-up in `docs/ECG_Independent_RESULTS_addendum.md`, scripts
`experiments/feature_improvements_v11.py` and `experiments/qrs_detector_audit.py`).

| # | Date | What changed & why | Primary metric with spread | Better than current best? | Kept? If not better: why kept, or "reverted" | Commit |
|---|---|---|---|---|---|---|
| E14 (repro) | 2026-12-02 | not a change: E14 re-run on a second machine (macOS, same pinned versions), 8,408 records — `results/miguela_improvements8400_v11/` | macro-F1 0.756 (sd 0.018); identical to ours in all 25 folds | — (reproduction check) | — | `a677bf2` (her branch) |
| M01 | 2026-12-01 | one-to-one beat matching in the detector-agreement index (bSQI) — a correctness fix; 431 records, vs E13 — `results/miguela_improvements431/` | macro-F1 0.771 (sd 0.052) | no — vs E13: Δ +0.000, identical folds | not kept: no change in score; bSQI is not an E14 feature (recommended if quality indices are used again) | `a677bf2` (her branch) |
| M02 | 2026-12-01 | QRS width from bounded derivative energy; 431 records, vs E14 | macro-F1 0.766 (sd 0.047) | no — vs E14: Δ −0.005, 6/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `a677bf2` (her branch) |
| M03 | 2026-12-01 | template correlation on the QRS only, not the whole beat; 431 records, vs E14 | macro-F1 0.756 (sd 0.065) | no — vs E14: Δ −0.015, 8/25 folds, **real loss** | not kept: real loss — reverted (the whole-beat correlation carries the Noisy evidence) | `a677bf2` (her branch) |
| M04 | 2026-12-01 | leave-one-out beat-to-template correlation; 431 records, vs E14 | macro-F1 0.762 (sd 0.058) | no — vs E14: Δ −0.009, 8/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `a677bf2` (her branch) |
| M05 | 2026-12-02 | keep genuine RR adjacency across invalid intervals; 431 and 1,999 records, vs E14 — `…431_v11/`, `…2000_v11/` | macro-F1 0.765 (sd 0.059) / 0.747 (sd 0.031) | no — vs E14: Δ −0.006 (8/25) / +0.006 (16/25), no detectable difference | not kept: no improvement, within the spread — reverted | `a677bf2` (her branch) |
| M06 | 2026-12-02 | regularised sample entropy and COSEn for short records; 431, 1,999 and 8,408 records, vs E14 — `…2000_v11/`, `…8400_v11/` | macro-F1 0.766 (sd 0.052) / 0.748 (sd 0.031) / 0.756 (sd 0.021) | no — on 1,999 a real gain (Δ +0.008, 20/25), but on all 8,408: Δ −0.000, 11/25 folds, no detectable difference | not kept: the 1,999-record gain did not hold on all records — reverted (the opposite of Revision 2) | `a677bf2` (her branch) |
| M07 | 2026-12-01 | SD2 and SD1/SD2 from the Poincaré coordinates directly; 431 and 1,999 records, vs E14 | macro-F1 0.763 (sd 0.060) / 0.743 (sd 0.031) | no — vs E14: Δ −0.007 (7/25) / +0.003 (15/25), no detectable difference | not kept: no improvement, within the spread — reverted | `a677bf2` (her branch) |
| E01a–E12 (8,408) | 2026-12-02 | not new changes: the preprocessing runs, until now only on 431/1,999 records, repeated on all 8,408 — `results/miguela_preprocessing8400/` | E01a 0.613 · E01b 0.611 · E01c 0.604 · E10 0.712 · E11 0.715 · E12 0.636 (sd 0.016–0.021) | E01c vs E00: Δ −0.009 (8/25) **real loss**; E10 vs E03a: Δ −0.003, no detectable difference; E12 vs E03a: Δ −0.078 (0/25) real loss | — (confirms Revision 1 and E02 at full scale; preprocessing stays none) | `a677bf2` (her branch) |
| QRS audit | 2026-12-02 | not a change: our Pan–Tompkins and the supplied detector vs wfdb XQRS on 8,408 records, at 50/100/150 ms — `results/miguela_qrs_audit8400/` | records with agreement F1 < 0.8 at 50 ms — supplied: N 18 % · A 18 % · O 24 % · ~ 89 %; ours: 3 % · 4 % · 5 % · 45 % | — (check) | — (confirms the detector check) | `a677bf2` (her branch) |

**Manfred Engström** — window-level signal quality (E16)
(`github.com/manfredengstroom-the-Third/ECG_CinC2017_standalone`, commit `b04de59`; predictions and
table in `results/manfred_dev431_window/`; the code stays in his repository and is not part of ours).

| # | Date | What changed & why | Primary metric with spread | Better than current best? | Kept? If not better: why kept, or "reverted" | Commit |
|---|---|---|---|---|---|---|
| E16a | 2026-12-02 | E14 + 3 window-quality summaries (fraction of strip in bad 5-s windows, longest clean run, kept-RR fraction): noise in part of a strip contaminates whole-record RR features; 431 records | macro-F1 0.770 (sd 0.053) | no — vs E14 (0.771 on his machine): Δ −0.001, 9/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `b04de59` (his repository) |
| E16b | 2026-12-02 | E16a + RR features only from intervals inside good windows; 431 records | macro-F1 0.758 (sd 0.068) | no — vs E16a: Δ −0.012, 8/25 folds, no detectable difference | not kept: no improvement, within the spread — reverted | `b04de59` (his repository) |

Caveats, stated so the log stays honest:
- Miguela's addendum was written up afterwards from her dated investigation log and committed in one
  commit on 3 Dec, not row by row.
- E16 was run on the 431-record development set only (noise floor ≈ 0.01), although its predictions
  file was written for 8,408 records; its commit-hash placeholders were not filled in, and the
  predictions and results are in the same commit.
- On macOS the random-forest runs on the 431-record set come out up to 0.006 different from ours
  (e.g. E00 0.640 vs 0.634), and E02 vs E00 there is +0.030, below that machine's noise, instead of our
  +0.035 "real gain". On 1,999 and 8,408 records the differences are ≤ 0.003, and the final E14
  (gradient boosting) is identical to 6 decimals. Small-set verdicts close to the threshold are
  therefore machine-sensitive; the decisions we kept were all confirmed on the larger sets.

## Who did what

| Iteration | Who | Modules / tasks owned | Reviewed by |
|---|---|---|---|
| dev set | Shakeel | harness, classifier/imbalance/selection experiments (E06–E09) — the ML stage; reproduced all 21 dev runs on own PC |  |
| full data | Shakeel | download (1,999 records), final comparison (8 runs), predictions + reflection, round 2 (E13–E14) |  |
| all data | Shakeel | download (8,408 records), all-data comparison (10 runs), predictions + reflection, Revision 3 (switch to gradient boosting) and the final model; E15 (ectopy features, from literature/GitHub review) |  |
| after freeze | Shakeel | coordinated the follow-up work: told Miguela and Manfred which parts of the pipeline to test and what to compare against E14; reviewed their results and brought them into this log |  |
| dev set | Shakeel | preprocessing + QRS detection runs on the dev set (E01, E02, E10–E12) |  |
| dev set | Shakeel | features (E03–E05) |  |
| after freeze | Miguela | preprocessing + QRS detection on all 8,408 records: re-ran E01a/b/c, E06, E10–E12 at full scale (Revision 1 holds), and the QRS detector audit against XQRS; independent feature investigation M01–M07; second-machine reproduction of E14 | Shakeel (set the questions to test; reviewed the results) |
| after freeze | Manfred | window-level signal-quality experiment E16a/E16b (431 records); re-ran the dev and 1,999-record plans on a second machine | Shakeel (set the question to test; reviewed the results) |

## Final numbers

Final pipeline = **E14** (`FINAL_CFG` in `experiments/final.py`, final-model commit `ebc203d`), trained
on all 8,408 training records. Reproduce the row with
`python experiments/run_experiments.py --data C:/cm2013_data/ecg/train_full --tag full8400 --only E14`.

| | Value | Under what split |
|---|---|---|
| Primary metric, development (mean + spread) | macro-F1 **0.756** (sd 0.018) | record, 5-fold StratifiedGroupKFold × 5 seeds = 25 folds, 8,408 records |
| Secondary metrics (κ / per-class F1 / F1(N,A,O)) | κ 0.688 ± 0.016 · F1 N/A/O/~ 0.89 / 0.80 / 0.73 / 0.60 · F1(N,A,O) 0.807 ± 0.013 · course `evaluate()` 0.758 ± 0.016 | same |
| Held-out set — **scored once, never tuned against** | macro-F1 **0.749** (95 % bootstrap CI 0.667–0.823; expected 0.756 ± 0.018, within 1 SD) · κ 0.667 · F1(N,A,O) 0.757 · balanced accuracy 0.750 — `HOLDOUT_SCORE.md` | 120 hold-out records, 30 per class; predictions from the frozen E14 model (`predictions.csv`, commit `4dd8588`), expected score registered first (commit `30f0bb4`) |
| Supplied baseline, same harness | macro-F1 0.614 (sd 0.020) · κ 0.529 · F1(N,A,O) 0.695 | same 25 folds, 8,408 records |
| Yardstick | CinC-2017 winners F1(N,A,O) ≈ 0.83 (Clifford et al. 2017) | hidden test set, 3-class score |
| **Configurations compared** | 21 on the dev set (431) + 10 on 1,999 records + 11 on 8,408 records = 42 before the freeze; + 9 after the freeze (M01–M07, E16a/b), none better than E14 | dev set / short lists on the larger sets |
| How option comparison was kept separate from final reporting | comparison budget and verdict rule fixed in advance; predictions written before each large run; the hold-out was never used to choose between models | |
