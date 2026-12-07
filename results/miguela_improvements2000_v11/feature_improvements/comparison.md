# Independent feature experiments (training only)

Code commit: 9fdadec; records: 1999; class counts: {'N': 1200, 'A': 173, 'O': 567, '~': 59}.

| ID | Reference | Macro-F1 (SD) | Delta | SE | Noise floor | Wins | F1 N/A/O/~ | Verdict |
|---|---|---:|---:|---:|---:|---:|---|---|
| M05 | E14 0.741 | 0.747 (0.031) | +0.006 | 0.004 | 0.006 | 16/25 | 0.884/0.811/0.724/0.567 | no detectable difference |
| M06 | E14 0.741 | 0.748 (0.031) | +0.008 | 0.002 | 0.006 | 20/25 | 0.885/0.813/0.723/0.571 | real gain |
| M07 | E14 0.741 | 0.743 (0.031) | +0.003 | 0.003 | 0.006 | 15/25 | 0.884/0.802/0.720/0.568 | no detectable difference |
