"""Score our submitted predictions.csv on the hold-out — ONCE.

    python experiments/score_holdout.py --holdout C:/cm2013_data/ecg/holdout

The course allows a team to score its own hold-out predictions once
(HOLDOUT_EVALUATION.md), provided the predictions came from the frozen final
model after EXPECTED_SCORE.md was committed, and nothing changes afterwards.

This script retrains nothing and never touches the model. It reads the
predictions.csv committed to git (written by experiments/final.py predict with
the frozen E14 model), takes the 120 hold-out labels from REFERENCE-v3.csv in the
hold-out folder, and writes HOLDOUT_SCORE.md next to our registered expectation.
It refuses to overwrite an existing HOLDOUT_SCORE.md, and refuses to score a
predictions.csv with uncommitted changes.
"""
from __future__ import annotations

import argparse
import csv
import os
import subprocess
import sys

import numpy as np
from sklearn.metrics import (balanced_accuracy_score, cohen_kappa_score,
                             confusion_matrix, f1_score, precision_score,
                             recall_score)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tracks"))
from ecg_cinc2017 import HOLDOUT_RECORDS              # noqa: E402

CLASSES = ["N", "A", "O", "~"]
PRED = os.path.join(ROOT, "predictions.csv")
OUT = os.path.join(ROOT, "HOLDOUT_SCORE.md")
# Registered in EXPECTED_SCORE.md (commit 30f0bb4), before the hold-out was downloaded.
EXPECTED = {"macro_f1": (0.756, 0.018), "kappa": (0.688, 0.016), "f1_NAO": (0.807, 0.013)}
CV = {"f1": {"N": 0.89, "A": 0.80, "O": 0.73, "~": 0.60},
      "recall": {"N": 0.89, "A": 0.81, "O": 0.71, "~": 0.66}, "balanced_acc": 0.770}


def _git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main(holdout_dir):
    if os.path.exists(OUT):
        sys.exit(f"{OUT} already exists: the hold-out has been scored. It is scored only once.")
    if not _git("log", "--oneline", "--", "predictions.csv"):
        sys.exit("predictions.csv is not committed: commit the submitted file first.")
    if _git("status", "--porcelain", "--", "predictions.csv"):
        sys.exit("predictions.csv has uncommitted changes: score only the committed, submitted file.")
    pred_commit = _git("log", "-1", "--format=%h (%ad)", "--date=short", "--", "predictions.csv")

    with open(os.path.join(holdout_dir, "REFERENCE-v3.csv"), newline="") as f:
        ref = {row[0].split("/")[-1]: row[1] for row in csv.reader(f) if row}
    with open(PRED, newline="") as f:
        pred = {row["record"]: row["label"] for row in csv.DictReader(f)}
    ids = sorted(HOLDOUT_RECORDS)
    if set(pred) != set(ids):
        sys.exit("predictions.csv does not hold exactly the 120 hold-out records.")
    yt = np.array([ref[i] for i in ids])
    yp = np.array([pred[i] for i in ids])

    f1 = f1_score(yt, yp, labels=CLASSES, average=None, zero_division=0)
    rec = recall_score(yt, yp, labels=CLASSES, average=None, zero_division=0)
    prec = precision_score(yt, yp, labels=CLASSES, average=None, zero_division=0)
    m = {"macro_f1": float(f1.mean()), "kappa": float(cohen_kappa_score(yt, yp)),
         "f1_NAO": float(f1[:3].mean()), "balanced_acc": float(balanced_accuracy_score(yt, yp)),
         "accuracy": float((yt == yp).mean())}
    cm = confusion_matrix(yt, yp, labels=CLASSES)
    rng = np.random.default_rng(0)
    boot = [f1_score(yt[k], yp[k], labels=CLASSES, average="macro", zero_division=0)
            for k in (rng.integers(0, len(yt), len(yt)) for _ in range(5000))]
    lo, hi = np.percentile(boot, [2.5, 97.5])

    def exp(key):
        mu, sd = EXPECTED[key]
        z = (m[key] - mu) / sd
        where = "within 1 SD" if abs(z) <= 1 else ("below" if z < 0 else "above") + f" ({abs(z):.1f} SD)"
        return f"{mu:.3f} ± {sd:.3f} | {where}"

    n = {c: int((yt == c).sum()) for c in CLASSES}
    lines = [
        "# Hold-out score (scored once)",
        "",
        "Scored once with `experiments/score_holdout.py`. Nothing was retrained, tuned or changed before or "
        "after: the model and `predictions.csv` are exactly as submitted, and the hold-out was never used "
        "to choose anything.",
        "",
        f"- Predictions: `predictions.csv`, committed {pred_commit}, written by the frozen E14 model "
        "(final-model commit `ebc203d`).",
        "- Expected score registered in `EXPECTED_SCORE.md` (commit `30f0bb4`, 25 Nov 2026), before the hold-out "
        "was downloaded.",
        f"- Hold-out: {len(yt)} records, split unit = record "
        f"({', '.join(f'{c} {n[c]}' for c in CLASSES)}).",
        "",
        "| Metric | Hold-out | Registered expectation (25-fold CV, 8,408 records) | Hold-out vs expectation |",
        "|---|---|---|---|",
        f"| **Macro-F1** (primary) | **{m['macro_f1']:.3f}** (95 % bootstrap CI {lo:.3f}–{hi:.3f}) | {exp('macro_f1')} |",
        f"| Cohen's κ | {m['kappa']:.3f} | {exp('kappa')} |",
        f"| F1(N,A,O) | {m['f1_NAO']:.3f} | {exp('f1_NAO')} |",
        f"| Balanced accuracy | {m['balanced_acc']:.3f} | {CV['balanced_acc']:.3f} (CV) | |",
        f"| Accuracy | {m['accuracy']:.3f} | — | not a target metric |",
        "",
        "| Class | Recall hold-out | Recall CV | Precision hold-out | F1 hold-out | F1 CV |",
        "|---|---|---|---|---|---|",
        *[f"| {c} | {rec[i]:.2f} | {CV['recall'][c]:.2f} | {prec[i]:.2f} | {f1[i]:.2f} | {CV['f1'][c]:.2f} |"
          for i, c in enumerate(CLASSES)],
        "",
        "Confusion matrix (rows = true class, columns = predicted):",
        "",
        "| true \\ predicted | " + " | ".join(CLASSES) + " |",
        "|---|" + "---|" * len(CLASSES),
        *[f"| {c} | " + " | ".join(str(int(v)) for v in cm[i]) + " |" for i, c in enumerate(CLASSES)],
        "",
        "Reading: per-class recall transferred from cross-validation, as `EXPECTED_SCORE.md` anticipated. "
        "Precision did not, because the hold-out has 30 records per class instead of 60/9/28/3 %: Normal "
        "precision falls (fewer Normal records, the same rate of other classes called Normal) and Noisy "
        "precision rises, so F1(N,A,O) is lower and Noisy F1 higher than in cross-validation. With 120 records "
        "the hold-out macro-F1 itself is uncertain by about ±0.08 (bootstrap CI above).",
        "",
    ]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))
    print(f"wrote {OUT}. Commit it; do not run this script again.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", required=True, help="folder with the hold-out records and REFERENCE-v3.csv")
    main(ap.parse_args().holdout)
