# Training-only QRS detector agreement audit

Processed: 8408; paired valid: 8408; failures: 0.
XQRS is an independent detector, not annotated ground truth. Both-empty F1 = 1 to reproduce the original convention; empty counts reported separately.
All means are per-record unless marked pooled. Unmatched peaks are disagreements, not verified false positives/negatives.

| Class | Tolerance ms | Detector | n | Legacy F1 | Corrected F1 | Fraction < 0.8 | Changed | Legacy > 1 | Unmatched detector | Unmatched XQRS |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Normal | 50 | supplied | 5046 | 0.834532 | 0.834532 | 18.45% | 0 | 0 | 2242 | 35837 |
| Normal | 50 | pan_tompkins | 5046 | 0.960356 | 0.960356 | 3.23% | 0 | 0 | 6421 | 5564 |
| Normal | 100 | supplied | 5046 | 0.839332 | 0.839332 | 18.23% | 0 | 0 | 1619 | 35214 |
| Normal | 100 | pan_tompkins | 5046 | 0.962221 | 0.962221 | 2.89% | 0 | 0 | 6070 | 5213 |
| Normal | 150 | supplied | 5046 | 0.841204 | 0.841204 | 18.15% | 0 | 0 | 1436 | 35031 |
| Normal | 150 | pan_tompkins | 5046 | 0.966185 | 0.966096 | 2.66% | 16 | 4 | 5478 | 4621 |
| AF | 50 | supplied | 728 | 0.851009 | 0.851009 | 18.13% | 0 | 0 | 420 | 6942 |
| AF | 50 | pan_tompkins | 728 | 0.960925 | 0.960925 | 3.71% | 0 | 0 | 945 | 1311 |
| AF | 100 | supplied | 728 | 0.856217 | 0.856217 | 17.86% | 0 | 0 | 238 | 6760 |
| AF | 100 | pan_tompkins | 728 | 0.965070 | 0.965070 | 2.75% | 0 | 0 | 692 | 1058 |
| AF | 150 | supplied | 728 | 0.858100 | 0.858100 | 17.45% | 0 | 0 | 185 | 6707 |
| AF | 150 | pan_tompkins | 728 | 0.968176 | 0.968119 | 2.47% | 2 | 1 | 592 | 958 |
| Other | 50 | supplied | 2385 | 0.807144 | 0.807144 | 23.52% | 0 | 0 | 1966 | 24089 |
| Other | 50 | pan_tompkins | 2385 | 0.952053 | 0.952053 | 5.37% | 0 | 0 | 4461 | 4213 |
| Other | 100 | supplied | 2385 | 0.817203 | 0.817203 | 22.43% | 0 | 0 | 907 | 23030 |
| Other | 100 | pan_tompkins | 2385 | 0.959630 | 0.959630 | 4.03% | 0 | 0 | 3570 | 3322 |
| Other | 150 | supplied | 2385 | 0.819443 | 0.819443 | 22.05% | 0 | 0 | 727 | 22850 |
| Other | 150 | pan_tompkins | 2385 | 0.964880 | 0.964808 | 3.40% | 6 | 0 | 3026 | 2778 |
| Noisy | 50 | supplied | 249 | 0.330307 | 0.330307 | 88.76% | 0 | 0 | 468 | 7073 |
| Noisy | 50 | pan_tompkins | 249 | 0.766099 | 0.766099 | 45.38% | 0 | 0 | 1755 | 2213 |
| Noisy | 100 | supplied | 249 | 0.360219 | 0.360219 | 87.15% | 0 | 0 | 272 | 6877 |
| Noisy | 100 | pan_tompkins | 249 | 0.792490 | 0.792490 | 38.15% | 0 | 0 | 1474 | 1932 |
| Noisy | 150 | supplied | 249 | 0.377354 | 0.377354 | 86.35% | 0 | 0 | 181 | 6786 |
| Noisy | 150 | pan_tompkins | 249 | 0.830772 | 0.829866 | 25.30% | 10 | 0 | 1158 | 1616 |
| ALL | 50 | supplied | 8408 | 0.813257 | 0.813257 | 21.94% | 0 | 0 | 5096 | 73941 |
| ALL | 50 | pan_tompkins | 8408 | 0.952297 | 0.952297 | 5.13% | 0 | 0 | 13582 | 13301 |
| ALL | 100 | supplied | 8408 | 0.820328 | 0.820328 | 21.43% | 0 | 0 | 3036 | 71881 |
| ALL | 100 | pan_tompkins | 8408 | 0.956706 | 0.956706 | 4.25% | 0 | 0 | 11806 | 11525 |
| ALL | 150 | supplied | 8408 | 0.822757 | 0.822757 | 21.22% | 0 | 0 | 2529 | 71374 |
| ALL | 150 | pan_tompkins | 8408 | 0.961977 | 0.961871 | 3.52% | 34 | 5 | 10254 | 9973 |
