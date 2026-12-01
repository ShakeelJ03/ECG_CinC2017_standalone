# Project status — 1 Dec 2026

ECG CinC-2017 track: classify each single-lead ECG strip (300 Hz, 9–60 s) as **Normal (N), AF (A),
Other rhythm (O) or Noisy (~)**. Primary metric: macro-F1 over the 4 classes. Split unit: record.

| Deadline | What |
|---|---|
| Wed 9 Dec, 15:00 | Slides (.pptx, 16:9, 6–8 slides) uploaded to Canvas "Capstone presentation slides" |
| Thu 10 Dec, 08:15–12:15 | Showcase in T53 (Hertzsalen): 8 min talk + 5 min Q&A; whole team attends the whole session |
| Thu 10 Dec | Report PDF (≤ 20 pages) + `predictions.csv` on Canvas "Capstone Project Report & Predictions" |

## In one paragraph

Modelling is finished and the model is frozen at **E14**. Replacing the supplied R-peak detector
with Pan–Tompkins, adding 21 rhythm features and 11 beat-shape features, then switching to gradient
boosting took macro-F1 from **0.614 ± 0.020** (supplied baseline) to **0.756 ± 0.018** on all 8,408
training records, 25 record-grouped folds (κ 0.688, F1(N,A,O) 0.807; the 2017 winners got 0.83 on a
hidden test set). 42 configurations were compared, with three revisions and two falsified hypotheses
(`RESULTS.md`).

## Final pipeline (E14, commit `ebc203d`)

No preprocessing (the spectrum has nothing to remove) · our Pan–Tompkins detector · 43 features
(11 base + 21 rhythm + 11 beat shape) · `HistGradientBoostingClassifier` with balanced class weights.
Reproduce: `python experiments/run_experiments.py --data C:/cm2013_data/ecg/train_full --tag full8400 --only E14`.

## How we tested every change

- One change at a time against the **current best** pipeline.
- Same 25 folds for every run: 5-fold `StratifiedGroupKFold` grouped by record × 5 seeds, compared fold by fold.
- A change is a **real gain** only if it beats the noise floor and twice its standard error.
- Scaler, selector and classifier fitted inside each training fold; the 120 hold-out records never used.
- Predictions written before each big run (`PREDICTIONS_*.md`).

## Hold-out

- Expected score registered in `EXPECTED_SCORE.md` (commit `30f0bb4`) **before** the hold-out was downloaded.
- 25 Nov: the hold-out download was cut off by a PhysioNet error after 46 of 120 records, so the
  prediction step did not run then. Predicting it **once** with the frozen E14 model
  (`python experiments/final.py predict --holdout C:/cm2013_data/ecg/holdout`), then committing
  `predictions.csv`, is the next step. Nothing is changed or tuned afterwards.

## Still to do

1. `predictions.csv`: predict once, commit, push.
2. Slides: 6–8 slides in the course structure (lesson, what we changed, key decisions, results with
   spread + confusion matrix, the revisited decision, leakage + class imbalance, limitations).
3. Report (≤ 20 p): Introduction, Methods, Results, Discussion, References, Contributions.
4. "Who did what" in `RESULTS.md`: Manfred and Miguela add their parts.
5. Individual: critical-comparison essay vs T7, peer evaluation, reflection.

## Where things are

| File | What |
|---|---|
| `RESULTS.md` | the graded log: every run, decisions, the three revisions, final numbers |
| `EXPECTED_SCORE.md` | registered expected score (before the hold-out) |
| `PREDICTIONS_full2000.md`, `PREDICTIONS_full8400.md` | predictions before each big run + reflection |
| `README.md` | install, the one command for the final numbers, where each stage lives |
| `tracks/ecg_team.py` | our detector, features and classifiers |
| `experiments/` | harness, experiment plan, figures, final model + hold-out |
| `results/full8400/` | final results and report figures |
| `presentation/ecg_explainer.mp4` | explainer video |
| `walkthrough/ecg_walkthrough.html` | each step with its reasoning, code and figures |
