Data: `/Users/gueyaberjame/cm2013_data/ecg/train2000` — {'N': 1200, 'A': 173, 'O': 567, '~': 59} (1999 records). Split unit: record. Configurations compared: 5.

| # | Date | What changed & why | Primary metric with spread | Better than reference? | If not — why kept | Commit |
|---|---|---|---|---|---|---|
| E00 | 2026-12-02 | supplied baseline unchanged (11 features, RF, class weights) — the floor | macro-F1 0.590 (sd 0.041, range 0.50–0.66 across 25 record-grouped folds); κ 0.483; F1 N/A/O/~ 0.83/0.59/0.56/0.38 | — (baseline) |  | `9fdadec` |
| E02 | 2026-12-02 | Pan–Tompkins with adaptive thresholds + search-back instead of one global 30 % threshold | macro-F1 0.652 (sd 0.040, range 0.57–0.73 across 25 record-grouped folds); κ 0.557; F1 N/A/O/~ 0.86/0.64/0.60/0.51 | vs E00: Δ +0.063, 24/25 folds — **real gain** |  | `9fdadec` |
| E03a | 2026-12-02 | +21 rhythm features (Poincaré, sample entropy/COSEn, Lorenz plot, ΔRR autocorrelation) | macro-F1 0.706 (sd 0.039, range 0.60–0.77 across 25 record-grouped folds); κ 0.646; F1 N/A/O/~ 0.88/0.77/0.69/0.47 | vs E02: Δ +0.054, 24/25 folds — **real gain** |  | `9fdadec` |
| E04 | 2026-12-02 | morphology on top of the rhythm features | macro-F1 0.746 (sd 0.030, range 0.68–0.82 across 25 record-grouped folds); κ 0.672; F1 N/A/O/~ 0.89/0.81/0.71/0.58 | vs E03a: Δ +0.040, 22/25 folds — **real gain** |  | `9fdadec` |
| E14 | 2026-12-02 | gradient boosting on the E04 features instead of random forest | macro-F1 0.741 (sd 0.034, range 0.68–0.81 across 25 record-grouped folds); κ 0.675; F1 N/A/O/~ 0.88/0.80/0.72/0.55 | vs E04: Δ -0.006, 10/25 folds — **no detectable difference** |  | `9fdadec` |
