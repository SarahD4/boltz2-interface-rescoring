# MED4 on the complete sets (2026-10-09)

T1 = 1,084 PRS + 1,084 RRS = 2,168 (271 homodimer positives). T3 = 813 heterodimer PRS + 1,081 clean heterodimer RRS = 1,894.
A = 25; P = 25 + pDockQ x4; I = 25 + pDockQ, pDockQ2, LIS x4 (37); Q = I without pDockQ (33). 100 seeds per condition, 0 errors,
unmodified script @ c2241ed. Differences are paired by seed. TP = true positives at FP <= 5 / 10 / 20 % (of 813 on T3, 1,084 on T1).
These replace every earlier MED4 number (those used 896 negatives).

## MED4 internal CV (seeds 7000-7099)
| Set | Features | AUC +/- SD (range) | Ensemble | TP at FP <= 5 / 10 / 20 % |
|---|---|---|---|---|
| T3 | A | 0.6697 +/- 0.0067 (0.6524-0.6847) | 0.6828 | 116 / 197 / 321 |
| T3 | P | 0.6791 +/- 0.0068 (0.6634-0.6975) | 0.6944 | 114 / 196 / 335 |
| T3 | I | 0.7021 +/- 0.0063 (0.6888-0.7146) | 0.7168 | 129 / 223 / 367 |
| T3 | Q | 0.6946 +/- 0.0062 (0.6791-0.7080) | 0.7084 | 128 / 218 / 349 |
| T1 | A | 0.7116 +/- 0.0044 (0.7024-0.7244) | 0.7228 | 220 / 337 / 512 |
| T1 | P | 0.7193 +/- 0.0049 (0.7092-0.7311) | 0.7315 | 237 / 351 / 531 |
| T1 | I | 0.7344 +/- 0.0045 (0.7235-0.7442) | 0.7461 | 244 / 361 / 543 |
| T1 | Q | 0.7265 +/- 0.0046 (0.7144-0.7403) | 0.7378 | 225 / 348 / 522 |

| Set | Contrast | dAUC +/- SD | seeds positive | dTP at FP <= 5 / 10 / 20 % |
|---|---|---|---|---|
| T3 | P - A | +0.0094 +/- 0.0045 | 98 | -2 / 0 / +14 |
| T3 | I - A | +0.0324 +/- 0.0051 | 100 | +13 / +27 / +46 |
| T3 | Q - A | +0.0249 +/- 0.0040 | 100 | +12 / +21 / +28 |
| T3 | I - P | +0.0230 +/- 0.0036 | 100 | +16 / +27 / +32 |
| T3 | Q - I | -0.0075 +/- 0.0039 | 5 | -1 / -6 / -18 |
| T1 | P - A | +0.0077 +/- 0.0033 | 98 | +18 / +15 / +19 |
| T1 | I - A | +0.0228 +/- 0.0036 | 100 | +24 / +24 / +31 |
| T1 | Q - A | +0.0150 +/- 0.0030 | 100 | +5 / +11 / +10 |
| T1 | I - P | +0.0151 +/- 0.0029 | 100 | +6 / +9 / +12 |
| T1 | Q - I | -0.0078 +/- 0.0034 | 1 | -19 / -13 / -21 |

## YeRI -> MED4 (seeds 3700-3799)
| Test | Features | AUC +/- SD (range) | Ensemble | TP at FP <= 5 / 10 / 20 % |
|---|---|---|---|---|
| T1 | A | 0.6554 +/- 0.0014 (0.6521-0.6583) | 0.6561 | 169 / 256 / 392 |
| T1 | P | 0.6579 +/- 0.0017 (0.6538-0.6613) | 0.6588 | 162 / 261 / 409 |
| T1 | I | 0.6648 +/- 0.0017 (0.6615-0.6690) | 0.6660 | 196 / 287 / 420 |
| T1 | Q | 0.6611 +/- 0.0017 (0.6564-0.6648) | 0.6618 | 197 / 275 / 409 |
| T3 | A | 0.6117 +/- 0.0015 (0.6082-0.6151) | 0.6123 | 77 / 138 / 235 |
| T3 | P | 0.6097 +/- 0.0018 (0.6057-0.6138) | 0.6104 | 60 / 130 / 247 |
| T3 | I | 0.6201 +/- 0.0019 (0.6160-0.6252) | 0.6212 | 84 / 157 / 260 |
| T3 | Q | 0.6198 +/- 0.0018 (0.6154-0.6246) | 0.6204 | 99 / 153 / 260 |

| Test | Contrast | dAUC +/- SD | seeds positive | dTP at FP <= 5 / 10 / 20 % |
|---|---|---|---|---|
| T1 | P - A | +0.0025 +/- 0.0020 | 89 | -8 / +5 / +17 |
| T1 | I - A | +0.0094 +/- 0.0022 | 100 | +26 / +31 / +28 |
| T1 | Q - A | +0.0057 +/- 0.0022 | 100 | +28 / +19 / +17 |
| T1 | Q - I | -0.0036 +/- 0.0024 | 7 | +1 / -12 / -11 |
| T3 | P - A | -0.0020 +/- 0.0022 | 20 | -17 / -8 / +12 |
| T3 | I - A | +0.0085 +/- 0.0025 | 100 | +7 / +19 / +25 |
| T3 | Q - A | +0.0082 +/- 0.0025 | 100 | +22 / +15 / +26 |
| T3 | Q - I | -0.0003 +/- 0.0025 | 46 | +16 / -4 / +1 |

## AtTFIN1 -> MED4 (seeds 3700-3799)
| Test | Features | AUC +/- SD (range) | Ensemble | TP at FP <= 5 / 10 / 20 % |
|---|---|---|---|---|
| T1 | A | 0.5345 +/- 0.0059 (0.5199-0.5491) | 0.5346 | 129 / 183 / 273 |
| T1 | I | 0.5423 +/- 0.0056 (0.5281-0.5601) | 0.5422 | 153 / 207 / 290 |
| T1 | Q | 0.5370 +/- 0.0070 (0.5196-0.5519) | 0.5368 | 151 / 192 / 284 |
| T3 | A | 0.5142 +/- 0.0060 (0.4978-0.5282) | 0.5145 | 57 / 95 / 172 |
| T3 | I | 0.5005 +/- 0.0056 (0.4884-0.5160) | 0.5002 | 63 / 97 / 163 |
| T3 | Q | 0.5158 +/- 0.0070 (0.4983-0.5322) | 0.5157 | 71 / 103 / 182 |

| Test | Contrast | dAUC +/- SD | seeds positive | dTP at FP <= 5 / 10 / 20 % |
|---|---|---|---|---|
| T1 | I - A | +0.0078 +/- 0.0081 | 85 | +23 / +24 / +17 |
| T1 | Q - A | +0.0025 +/- 0.0087 | 61 | +22 / +9 / +11 |
| T1 | Q - I | -0.0053 +/- 0.0093 | 25 | -2 / -15 / -6 |
| T3 | I - A | -0.0138 +/- 0.0080 | 5 | +6 / +3 / -8 |
| T3 | Q - A | +0.0015 +/- 0.0089 | 55 | +15 / +9 / +11 |
| T3 | Q - I | +0.0153 +/- 0.0093 | 97 | +8 / +6 / +19 |

## Reading
- MED4 internal: the interface scores add +0.032 on heterodimers and +0.023 on all pairs (100/100 seeds). pDockQ now
  contributes inside MED4: alone it adds +0.009 / +0.008 (98/100 seeds on both sets), and dropping it from I costs 0.0075 /
  0.0078 (5 and 1 of 100 seeds higher). pDockQ2 + LIS on top of pDockQ add +0.023 / +0.015 (100/100).
- YeRI -> MED4: I - A is +0.009 on both test sets (100/100). pDockQ alone does not transfer on heterodimers (P - A -0.002,
  20/100) and is small on all pairs (+0.0025, 89/100). With pDockQ2 + LIS present, dropping pDockQ is neutral on heterodimers
  (-0.0003, 46/100) and costs 0.0036 on all pairs (7/100).
- AtTFIN1 -> MED4: near chance (0.50-0.54), about 0.10-0.12 below the yeast-trained models on the same rows. I is worse than A
  on heterodimers (-0.014, 5/100); Q recovers that (+0.015 over I, 97/100) but is no better than A.
- Importance (results/importance_*.csv): in MED4 internal CV no feature dominates (largest permutation drop 0.008-0.010);
  in I the pDockQ summaries hold 14-17 % of permutation importance, pDockQ2 7-9 %, LIS 4-5 %. For both transfers Low_LIS is the
  most useful feature on MED4 rows (+0.019 to +0.025, 100/100 seeds); Low_pDockQ is harmful for the yeast-trained I model
  (-0.003 / -0.006) and SD_pLDDT is the most harmful feature for the Arabidopsis-trained one (-0.021 / -0.024).

Caveats that remain: MED4 positives are shorter than its negatives (a property of the sets; absolute AUCs partly reflect
length); 271 of the T1 positives are homodimers and no training set outside MED4 contains any; AtTFIN1 caveats as in
attfin1_boltz_cv_20261007 (hub imbalance, low structure confidence, MSA settings).

## Figures (results/figures/, README.md there; scripts/make_figures.py) - 81 files
MED4 internal CV, per set S in T3, T1 and condition C in A, P, I, Q: cv_<S>_<C>_roc.png, cv_<S>_<C>_shap_beeswarm_seed42.png,
cv_<S>_<C>_shap_bar_seed42.png, cv_<S>_<C>_perm_importance.png; per set: cv_<S>_roc_all_conditions.png,
cv_<S>_shap_bars_all_conditions_seed42.png, cv_<S>_paired_differences_vs_A.png.
Transfers, per organism O in Y2M (YeRI), A2M (AtTFIN1) and condition C: <O>_<C>_roc.png, <O>_<C>_shap_beeswarm_{T1,T3}_seed42.png,
<O>_<C>_shap_bar_seed42.png, <O>_<C>_perm_importance.png (SHAP and permutation on the MED4 test rows); per organism:
<O>_roc_all_conditions.png, <O>_shap_bars_all_conditions_{T1,T3}_seed42.png, <O>_paired_differences_vs_A.png.
