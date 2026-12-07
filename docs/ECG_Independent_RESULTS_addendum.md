# Independent feature investigation — RESULTS.md addendum

**Contributor:** Miguela Berjame Ursaiz · **Dates:** 1–2 December 2026 · **Track:** ECG-CinC2017 · **Split unit:** record · **Evaluation:** new-record, training only · **Primary metric:** four-class macro-F1.

Append to the team's existing `RESULTS.md`; do not overwrite official results. This addendum is a retrospective consolidation of the dated investigation log v01–v10, not a claim that these rows were committed contemporaneously. Base team code commit: `9fdadec`; independent scripts are separate and their repository commit status is unverified. Official frozen model remains unchanged.

## Iteration log: 431-record development subset (1–2 Dec 2026)

| ID | Change / hypothesis | Macro-F1 (fold SD) | Reference / paired Δ | Wins | Decision |
|---|---|---:|---|---:|---|
| E00 | Supplied baseline | 0.640 (0.068) | — | — | Reference |
| E02 | Adaptive Pan–Tompkins | 0.670 (0.049) | E00 +0.030 | 18/25 | No detectable difference |
| E03a | 21 RR features | 0.770 (0.059) | E02 +0.099 | 25/25 | Real gain |
| E03b | 11 morphology features alone on baseline | 0.718 (0.060) | E02 +0.048 | 21/25 | Real gain |
| E03c | Nine SQI features | 0.677 (0.044) | E02 +0.007 | 13/25 | No detectable difference |
| E03d | Seven wavelet features | 0.647 (0.048) | E02 −0.023 | 7/25 | Real loss |
| E03e | Three envelope features | 0.670 (0.050) | E02 ≈0 | 10/25 | No detectable difference |
| E04 | Rhythm + morphology | 0.778 (0.045) | E03a +0.008 | 15/25 | No detectable difference; revisit with larger sample |
| E05 | All 62 features | 0.781 (0.043) | E03a +0.011 | 14/25 | No detectable difference |
| E13 | Fresh SQI reference for M01 | 0.771 (0.052) | — | — | Reference |
| E14 | Fresh reference for M02–M07 | 0.771 (0.051) | — | — | Reference |
| M01 | One-to-one bSQI matching | 0.771 (0.052) | E13 0.000 | 0/25 | Identical folds; correctness fix only |
| M02 | Energy-based QRS width | 0.766 (0.047) | E14 −0.005 | 6/25 | No detectable difference; retain original |
| M03 | QRS-only template correlation | 0.756 (0.065) | E14 −0.015 | 8/25 | Real loss; reject |
| M04 | Leave-one-out template correlation | 0.762 (0.058) | E14 −0.009 | 8/25 | No detectable difference; retain original |
| M05 | Preserve genuine RR adjacency | 0.765 (0.059) | E14 −0.006 | 8/25 | No detectable difference |
| M06 | Regularised SampEn and COSEn | 0.766 (0.052) | E14 −0.005 | 7/25 | No detectable difference |
| M07 | Direct Poincaré-coordinate SD2 and ratio | 0.763 (0.060) | E14 −0.007 | 7/25 | No detectable difference |

## Iteration log: 1,999-record subset (2 Dec 2026)

| ID | Change | Macro-F1 (fold SD) | Reference / paired Δ | Wins | F1 N/A/O/~ | Decision |
|---|---|---:|---|---:|---|---|
| E00 | Supplied baseline | 0.590 (0.041) | — | — | 0.834/0.593/0.556/0.375 | Reference |
| E02 | Adaptive detector | 0.652 (0.040) | E00 +0.063 | 24/25 | 0.863/0.644/0.597/0.505 | Real gain |
| E03a | Add rhythm features | 0.706 (0.039) | E02 +0.054 | 24/25 | 0.881/0.775/0.694/0.475 | Real gain |
| E04 | Add morphology | 0.746 (0.030) | E03a +0.040 | 22/25 | 0.887/0.807/0.711/0.580 | Real gain; retain morphology |
| E14 | HGB vs RF | 0.741 (0.034) | E04 −0.006 | 10/25 | 0.884/0.804/0.722/0.552 | No detectable difference |
| M05 | Preserve RR adjacency | 0.747 (0.031) | E14 +0.006 | 16/25 | 0.88/0.81/0.72/0.57 | No detectable difference |
| M06 | Regularised entropy | 0.748 (0.031) | E14 +0.008 | 20/25 | 0.89/0.81/0.72/0.57 | Reported real gain; advance to full data |
| M07 | Direct SD2 | 0.743 (0.031) | E14 +0.003 | 15/25 | 0.88/0.80/0.72/0.57 | No detectable difference |

E00–E14 verified against JSONs. M05–M07 intermediate results are rounded terminal-reported values; exact intermediate JSON/CSV files remain outstanding. Fresh E14 reference in the improvement run matched to displayed precision.

## Iteration log: full 8,408 training records (2 Dec 2026)

| ID | Change | Macro-F1 (fold SD) | Reference / paired Δ | Wins | F1 N/A/O/~ | Decision |
|---|---|---:|---|---:|---|---|
| E14 | Fresh original reference | 0.755883 (0.018176) | — | — | 0.88906/0.80208/0.73039/0.60201 | Reproduces team report |
| M06 | Replace only SampEn and COSEn | 0.755801 (0.020960) | E14 −0.00008235 | 11/25 | 0.88810/0.79920/0.72833/0.60758 | No detectable difference; retain E14 |

Both manifests match (fingerprint `a3570d288c99`, ordered-record hash and source hashes). Paired SE 0.00117154; reference repeat-pooled noise floor 0.00128366; threshold 0.00234308. Full E14 κ=0.688419, F1(N/A/O)=0.807175; M06 κ=0.686284, F1(N/A/O)=0.805209.

## Decision log

| Module | Choice | Rejected/deferred alternatives | Rationale |
|---|---|---|---|
| Feature extraction | 11 baseline + 21 rhythm + 11 morphology | Extra SQI, wavelets, envelope; M02–M07 replacements | Controlled ablations support rhythm and morphology; no tested replacement has confirmed predictive gain. |
| Signal quality | Retain Noisy as fourth class and full-window correlation | QRS-only correlation M03 | M03 reduced macro-F1 by 0.015 on development; full-window correlation strongly separates Noisy descriptively. |
| Feature correctness | Recommend one-to-one bSQI matching for future use | Original unrestricted nearest-neighbour matching | Mathematical correctness; no changed scores on tested E13 subset; bSQI not included in E14. |
| Entropy | Retain original estimator in E14 | M06 regularisation | Intermediate +0.008 did not persist at full scale; retain original for prediction, document estimator limitation. |
| Evaluation | Fixed comparisons, record grouping and same 25 folds per pair | Expanding budget after results, official hold-out reuse | Reduces selection pressure; no hold-out ECGs used in investigation. |

## Revisions

| Downstream symptom | Earlier decision | Revision | Outcome |
|---|---|---|---|
| E04−E03a only +0.008 on 431, below threshold; +0.040 on 1,999 | Rhythm alone appeared sufficient | Re-evaluate adding morphology; retain morphology | 22/25 wins and Noisy F1 0.475→0.580 on 1,999 |
| M06 +0.008, 20/25 wins on 1,999 | Candidate for full-data confirmation | Run M06 alone against fresh E14 on all training records | −0.00008235, 11/25 wins; withdraw candidate for model replacement |

The full dataset contains earlier training subsets. These are scale-up checks, not independent external validation. The empirical threshold is not a formal significance or equivalence test. Development alternatives were exploratory; the intermediate comparison budget and M06-only final check were fixed in the dated investigation log. No per-record out-of-fold predictions were supplied for fallback-specific error attribution. M08 remains deferred.

## Reproducibility / evidence

Python 3.11.18; NumPy 2.2.6; SciPy 1.15.3; scikit-learn 1.7.2; macOS ARM64. Five stratified record-grouped folds × five seeds (0–4); classifier seed 0. Original code commit `9fdadec` (not a claim that independent scripts were committed). Evidence: `ECG_Feature_Investigation_Log_v10.pdf` pp. 2–20, `table.md`, `E00.json`–`E14.json` (1,999), development `comparison*.md`, full `E14_reference(2).json`, `M06(1).json`, `comparison(4).md`, `M06_feature_changes(1).csv`, `M06_entropy_diagnostics(1).csv`. Preserve originals and actual Git history. Do not replace the frozen model or official predictions.
