# Independent feature experiments (training only)

Code commit: 9fdadec; records: 431; class counts: {'N': 238, 'A': 40, 'O': 113, '~': 40}.

| ID | Reference | Macro-F1 (SD) | Delta | SE | Noise floor | Wins | F1 N/A/O/~ | Verdict |
|---|---|---:|---:|---:|---:|---:|---|---|
| M01 | E13 0.771 | 0.771 (0.052) | +0.000 | 0.000 | 0.009 | 0/25 | 0.875/0.731/0.690/0.788 | no detectable difference |
| M02 | E14 0.771 | 0.766 (0.047) | -0.005 | 0.003 | 0.011 | 6/25 | 0.869/0.742/0.680/0.774 | no detectable difference |
| M03 | E14 0.771 | 0.756 (0.065) | -0.015 | 0.007 | 0.011 | 8/25 | 0.862/0.732/0.680/0.749 | real loss |
| M04 | E14 0.771 | 0.762 (0.058) | -0.009 | 0.005 | 0.011 | 8/25 | 0.873/0.723/0.693/0.759 | no detectable difference |
| M07 | E14 0.771 | 0.763 (0.060) | -0.007 | 0.005 | 0.011 | 7/25 | 0.868/0.731/0.681/0.773 | no detectable difference |
