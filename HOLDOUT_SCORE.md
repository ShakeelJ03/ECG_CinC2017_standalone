# Hold-out score (scored once)

Computed with `experiments/score_holdout.py` from the single, unchanged set of hold-out predictions. Nothing was retrained, tuned or changed before or after: the model and `predictions.csv` are exactly as submitted, and the hold-out was never used to choose anything.

- Predictions: `predictions.csv`, committed 4dd8588 (2026-12-01), written by the frozen E14 model (final-model commit `ebc203d`).
- Expected score registered in `EXPECTED_SCORE.md` (commit `30f0bb4`, 25 Nov 2026), before the hold-out was downloaded.
- Hold-out: 120 records, split unit = record (N 30, A 30, O 30, ~ 30).

| Metric | Hold-out (95 % bootstrap CI) | Registered expectation (25-fold CV, 8,408 records) | Expectation inside hold-out CI? |
|---|---|---|---|
| **Macro-F1** (primary) | **0.749** (0.667–0.823) | 0.756 ± 0.018 | yes |
| Cohen's κ | 0.667 (0.556–0.765) | 0.688 ± 0.016 | yes |
| F1(N,A,O) | 0.757 (0.668–0.832) | 0.807 ± 0.013 | yes |
| Balanced accuracy | 0.750 | 0.770 (CV) | |
| Accuracy | 0.750 | — | not a target metric |

| Class | Recall hold-out | Recall CV | Precision hold-out | F1 hold-out | F1 CV |
|---|---|---|---|---|---|
| N | 0.87 | 0.89 | 0.72 | 0.79 | 0.89 |
| A | 0.77 | 0.81 | 0.82 | 0.79 | 0.80 |
| O | 0.70 | 0.71 | 0.68 | 0.69 | 0.73 |
| ~ | 0.67 | 0.66 | 0.80 | 0.73 | 0.60 |

Confusion matrix (rows = true class, columns = predicted):

| true \ predicted | N | A | O | ~ |
|---|---|---|---|---|
| N | 26 | 1 | 3 | 0 |
| A | 0 | 23 | 3 | 4 |
| O | 7 | 1 | 21 | 1 |
| ~ | 3 | 3 | 4 | 20 |

Reading: per-class recall transferred from cross-validation, as `EXPECTED_SCORE.md` anticipated. Precision did not, because the hold-out has 30 records per class instead of 60/9/28/3 %: Normal precision falls (fewer Normal records, the same rate of other classes called Normal) and Noisy precision rises, so F1(N,A,O) is lower and Noisy F1 higher than in cross-validation. With 120 records the hold-out macro-F1 itself is uncertain by about ±0.08 (bootstrap CI above).

Corrected 9 Dec: the first version compared against the cross-validation fold SD, which is not the right yardstick for a single 120-record score; the numbers themselves are unchanged.
