# 5-sample pDockQ2 / LIS in yeast, and the yeast -> MED4 transfer with identical columns (2026-10-07)

Feature sets (same column definitions in both organisms; Best = max, Avg, SD ddof 1, Low over the 5 Boltz samples):
A = 25; P = 25 + pDockQ x4; I = 25 + pDockQ, pDockQ2, LIS x4 (37); Q = 25 + pDockQ2, LIS x4 (33, "drop pDockQ").
Earlier yeast sets with Ashish's single-sample (model_0) pDockQ2 / LIS: C28 = 25 + pDockQ + pDockQ2 + LIS;
C32 = 25 + pDockQ x5 + pDockQ2 + LIS; Q27 = 25 + pDockQ2 + LIS.
100 seeds per row, 0 errors, unmodified repo script; every delta is paired by seed. Tables: cv_*.csv, transfer_*.csv,
importance_*.csv, transfer_importance_on_med4.csv.

## 1. YeRI B internal CV (1,880 + 1,866; seeds 7400-7499)
| Features | AUC +/- SD | TP at FP <= 5 / 10 / 20 % |
|---|---|---|
| A (25) | 0.7057 +/- 0.0035 | 484 / 629 / 875 |
| C28 | 0.7280 +/- 0.0030 | 515 / 671 / 941 |
| C32 | 0.7325 +/- 0.0033 | 521 / 680 / 954 |
| I (37, all 5-sample) | 0.7365 +/- 0.0031 | 524 / 680 / 957 |
| Q27 | 0.7175 +/- 0.0034 | 490 / 642 / 905 |
| Q (33, all 5-sample) | 0.7263 +/- 0.0033 | 496 / 647 / 929 |

| Contrast | dAUC +/- SD | seeds positive | dTP at FP <= 5 / 10 / 20 % |
|---|---|---|---|
| I - C32 (5-sample pDockQ2 / LIS vs model_0) | +0.0039 +/- 0.0016 | 99 | +3 / 0 / +3 (SD 14-17) |
| I - C28 | +0.0085 +/- 0.0022 | 100 | +9 / +9 / +16 |
| I - A | +0.0307 +/- 0.0029 | 100 | +39 / +50 / +82 |
| Q - Q27 (same, without pDockQ) | +0.0088 +/- 0.0018 | 100 | +6 / +5 / +24 |
| Q - I (drop pDockQ) | -0.0101 +/- 0.0024 | 0 | -28 / -32 / -28 |
| Q - A | +0.0206 +/- 0.0021 | 100 | +11 / +18 / +54 |

## 2. YeRI -> MED4 transfer (seeds 3700-3799; A and P are the earlier runs, reproduced exactly from their predictions)
| Test set | A | P | I | Q | length-reweighted A / I / Q |
|---|---|---|---|---|---|
| T1 all pairs with structures (1,084 + 896) | 0.6512 | 0.6521 | 0.6607 | 0.6591 | 0.6522 / 0.6616 / 0.6603 |
| T3 heterodimers (813 + 893) | 0.6072 | 0.6033 | 0.6157 | 0.6177 | 0.6082 / 0.6167 / 0.6190 |
| M length-matched heterodimers (813 + 529) | 0.5843 | 0.5846 | 0.6004 | 0.5979 | n/a |
(Seed SD 0.0015-0.0021. T2 = T1 minus 3 contaminated RRS: within 0.0005 of T1 everywhere.)

| Test set | Contrast | dAUC +/- SD | seeds positive | length-reweighted dAUC | dTP at FP <= 5 / 10 / 20 % |
|---|---|---|---|---|---|
| T1 | I - A | +0.0095 +/- 0.0023 | 100 | +0.0094 | +29 / +38 / +27 |
| T1 | Q - A | +0.0079 +/- 0.0024 | 100 | +0.0081 | +28 / +23 / +21 |
| T1 | Q - I | -0.0016 +/- 0.0024 | 27 | -0.0013 | 0 / -15 / -6 |
| T3 | I - A | +0.0086 +/- 0.0024 | 100 | +0.0085 | +8 / +24 / +24 |
| T3 | Q - A | +0.0106 +/- 0.0025 | 100 | +0.0108 | +23 / +18 / +28 |
| T3 | Q - I | +0.0020 +/- 0.0026 | 78 | +0.0023 | +14 / -7 / +5 |
| T3 | P - A | -0.0039 +/- 0.0022 | 3 | -0.0042 | -16 / -6 / +9 |
| M | I - A | +0.0161 +/- 0.0026 | 100 | n/a | +9 / +17 / +31 |
| M | Q - A | +0.0137 +/- 0.0027 | 100 | n/a | +21 / +16 / +19 |
| M | Q - I | -0.0024 +/- 0.0026 | 15 | n/a | +12 / -1 / -12 |

## 3. MED4-internal CV (seeds 7000-7099; run by the other session, read from med4_transfer_pdockq_20261002/results/no_pdockq)
| Set | A | I | Q | I - A | Q - I (seeds higher) |
|---|---|---|---|---|---|
| S3 heterodimers | 0.6642 | 0.6837 | 0.6856 | +0.0195 (lenw +0.0200) | +0.0019 +/- 0.0046 (64 %; lenw +0.0015) |
| M length-matched | 0.6193 | 0.6466 | 0.6465 | +0.0273 | -0.0001 +/- 0.0063 (49 %) |

## 4. Importance
Family shares, YeRI training rows (permutation 100-seed mean, negatives clipped / SHAP seed 42):
| Set | 25 | pDockQ | pDockQ2 | LIS |
|---|---|---|---|---|
| C32 | 0.66 / 0.70 | 0.19 / 0.19 | 0.08 / 0.04 | 0.07 / 0.07 |
| I | 0.61 / 0.58 | 0.18 / 0.16 | 0.10 / 0.10 | 0.11 / 0.16 |
| Q | 0.67 / 0.65 | - | 0.19 / 0.16 | 0.14 / 0.18 |
In I, Low_LIS is rank 1 of 37 by both measures, Avg_pDockQ rank 2 (permutation), Low_pDockQ2 rank 7; in Q, Low_LIS and
Low_pDockQ2 are ranks 1 and 2. The "Low" (worst-of-5) summaries carry most of what the 5 samples add.

Transfer models scored on MED4 rows (permutation: 100 seeds x 5 repeats on the test rows; SHAP: seed-42 model on the test rows):
- I on T3: Low_LIS rank 1 (+0.0155, 100/100 seeds), Avg_LIS rank 4; Low_pDockQ is the most harmful feature of all 37
  (-0.0058, 0/100 seeds positive); SD_pDockQ2 also negative (-0.0021, 0/100).
- I on M (length-matched): the 25 dominate (permutation share 0.83); Low_LIS falls to rank 13 (+0.0028), Avg_pDockQ is the
  best added feature (rank 6, +0.0058); Low_pDockQ (-0.0029) and Low_pDockQ2 (-0.0016) are negative in 0/100 seeds.
- SHAP shares on MED4 rows stay near the training-side ones (I: pDockQ 0.15, pDockQ2 0.10, LIS 0.17): the model leans on
  these features as much as in yeast, but on the length-matched set that reliance returns little.

## Reading
1. In yeast the 5-sample pDockQ2 / LIS summaries are worth +0.004 AUC on top of C32 (99/100 seeds; just above the 0.003 rule)
   and nothing at fixed FP rates (TP at FP <= 10 %: 680 vs 680). Without pDockQ in the set they are worth +0.009.
2. Dropping pDockQ still costs yeast 0.010 AUC (0/100 seeds; about 32 true positives at FP <= 10 %), down from 0.015 with the
   single-sample columns: the 5-sample pDockQ2 / LIS absorb about a third of pDockQ's contribution, not all of it.
3. pDockQ2 + LIS transfer from yeast to MED4: I - A = +0.009 on all pairs and heterodimers, +0.016 on the length-matched set,
   100/100 seeds everywhere, unchanged by length reweighting. This is about half of the gain seen inside MED4 (+0.020 / +0.027).
4. In transfer, with pDockQ2 + LIS present, pDockQ neither helps nor hurts beyond the 0.003 rule (Q - I = -0.002, +0.002,
   -0.002 on T1 / T3 / M). The earlier -0.004 for pDockQ alone on heterodimers (P - A) does not carry over as a net loss,
   although Low_pDockQ on its own is still the most harmful single feature on MED4 rows.
5. One set for both organisms: I (keep pDockQ). It is best or tied everywhere; Q costs yeast 0.010 and buys nothing
   measurable in MED4 CV or in transfer.

Caveats: absolute MED4 AUCs partly measure protein length (positives are shorter); M is the length-controlled row.
Six yeast pairs (recovery pass, 10-15 samples at Ashish's end) have model_0 values that differ from his table.
1,577 of the 3,500 yeast proteins occur in more than one pair, so folds share proteins (not pairs).

Figures: ../figures_cross_species/ (README.md lists each figure; YeRI internal CV and YeRI -> MED4 transfer, all pairs and heterodimers only).
