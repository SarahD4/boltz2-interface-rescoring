# Figures: complete MED4 sets (scripts/make_figures.py; saved outputs only, no training)

Test sets: T1 = 1,084 PRS + 1,084 RRS = 2,168; T3 = 813 heterodimer PRS + 1,081 clean heterodimer RRS = 1,894.
Conditions: A: 25; P: 25 + pDockQ x4; I: 25 + pDockQ, pDockQ2, LIS x4; Q: 25 + pDockQ2, LIS x4 (no pDockQ). 100 seeds each; SHAP from the seed-42 --shap run.
Colours: 25 Boltz blue, pDockQ orange, pDockQ2 bluish green, LIS reddish purple; conditions A blue, P orange, I green, Q vermillion.
Ensemble AUCs printed on the ROC figures are higher than the per-seed means in SUMMARY.md for internal CV; differences between conditions are the same.

### MED4 internal CV, heterodimers (MED4 heterodimers (813 PRS + 1,081 RRS)); seeds 7000-7099

| File | What it shows |
|---|---|
| cv_T3_A_roc.png | A: 25: ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %. |
| cv_T3_A_shap_beeswarm_seed42.png | A: 25: SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features). |
| cv_T3_A_shap_bar_seed42.png | A: 25: mean absolute SHAP per feature, seed 42, family colours. |
| cv_T3_A_perm_importance.png | A: 25: permutation importance, mean of the 100 seeds with SD. |
| cv_T3_P_roc.png | P: 25 + pDockQ x4: ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %. |
| cv_T3_P_shap_beeswarm_seed42.png | P: 25 + pDockQ x4: SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features). |
| cv_T3_P_shap_bar_seed42.png | P: 25 + pDockQ x4: mean absolute SHAP per feature, seed 42, family colours. |
| cv_T3_P_perm_importance.png | P: 25 + pDockQ x4: permutation importance, mean of the 100 seeds with SD. |
| cv_T3_I_roc.png | I: 25 + pDockQ, pDockQ2, LIS x4: ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %. |
| cv_T3_I_shap_beeswarm_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features). |
| cv_T3_I_shap_bar_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: mean absolute SHAP per feature, seed 42, family colours. |
| cv_T3_I_perm_importance.png | I: 25 + pDockQ, pDockQ2, LIS x4: permutation importance, mean of the 100 seeds with SD. |
| cv_T3_Q_roc.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %. |
| cv_T3_Q_shap_beeswarm_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features). |
| cv_T3_Q_shap_bar_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): mean absolute SHAP per feature, seed 42, family colours. |
| cv_T3_Q_perm_importance.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): permutation importance, mean of the 100 seeds with SD. |
| cv_T3_roc_all_conditions.png | Ensemble ROCs of A, P, I, Q on one axes with the zoom; AUC in the legend. |
| cv_T3_shap_bars_all_conditions_seed42.png | SHAP summary bars (seed 42) for all four conditions on one common scale, family colours. |
| cv_T3_paired_differences_vs_A.png | Per-seed AUC difference of P, I and Q against the baseline A (100 points each; mean and seeds > 0 printed). |

### MED4 internal CV, all pairs (MED4 all pairs (1,084 PRS incl. 271 homodimers + 1,084 RRS)); seeds 7000-7099

| File | What it shows |
|---|---|
| cv_T1_A_roc.png | A: 25: ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %. |
| cv_T1_A_shap_beeswarm_seed42.png | A: 25: SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features). |
| cv_T1_A_shap_bar_seed42.png | A: 25: mean absolute SHAP per feature, seed 42, family colours. |
| cv_T1_A_perm_importance.png | A: 25: permutation importance, mean of the 100 seeds with SD. |
| cv_T1_P_roc.png | P: 25 + pDockQ x4: ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %. |
| cv_T1_P_shap_beeswarm_seed42.png | P: 25 + pDockQ x4: SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features). |
| cv_T1_P_shap_bar_seed42.png | P: 25 + pDockQ x4: mean absolute SHAP per feature, seed 42, family colours. |
| cv_T1_P_perm_importance.png | P: 25 + pDockQ x4: permutation importance, mean of the 100 seeds with SD. |
| cv_T1_I_roc.png | I: 25 + pDockQ, pDockQ2, LIS x4: ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %. |
| cv_T1_I_shap_beeswarm_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features). |
| cv_T1_I_shap_bar_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: mean absolute SHAP per feature, seed 42, family colours. |
| cv_T1_I_perm_importance.png | I: 25 + pDockQ, pDockQ2, LIS x4: permutation importance, mean of the 100 seeds with SD. |
| cv_T1_Q_roc.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %. |
| cv_T1_Q_shap_beeswarm_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features). |
| cv_T1_Q_shap_bar_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): mean absolute SHAP per feature, seed 42, family colours. |
| cv_T1_Q_perm_importance.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): permutation importance, mean of the 100 seeds with SD. |
| cv_T1_roc_all_conditions.png | Ensemble ROCs of A, P, I, Q on one axes with the zoom; AUC in the legend. |
| cv_T1_shap_bars_all_conditions_seed42.png | SHAP summary bars (seed 42) for all four conditions on one common scale, family colours. |
| cv_T1_paired_differences_vs_A.png | Per-seed AUC difference of P, I and Q against the baseline A (100 points each; mean and seeds > 0 printed). |

### YeRI -> MED4 transfer; seeds 3700-3799; SHAP and permutation importance measured on the MED4 test rows

| File | What it shows |
|---|---|
| Y2M_A_shap_beeswarm_T1_seed42.png | A: 25: SHAP beeswarm of the seed-42 model on MED4 all pairs (top 20 features). |
| Y2M_A_shap_beeswarm_T3_seed42.png | A: 25: SHAP beeswarm of the seed-42 model on MED4 heterodimers (top 20 features). |
| Y2M_A_roc.png | A: 25: ROC on MED4 of the 100-seed ensemble and of the seed-42 run, one row per test set, with the zoom at FP <= 20 %. |
| Y2M_A_shap_bar_seed42.png | A: 25: mean absolute SHAP per feature of the seed-42 model on MED4 rows (all pairs, heterodimers). |
| Y2M_A_perm_importance.png | A: 25: permutation importance on the MED4 test rows, mean of the 100 seeds with SD (all pairs, heterodimers). |
| Y2M_P_shap_beeswarm_T1_seed42.png | P: 25 + pDockQ x4: SHAP beeswarm of the seed-42 model on MED4 all pairs (top 20 features). |
| Y2M_P_shap_beeswarm_T3_seed42.png | P: 25 + pDockQ x4: SHAP beeswarm of the seed-42 model on MED4 heterodimers (top 20 features). |
| Y2M_P_roc.png | P: 25 + pDockQ x4: ROC on MED4 of the 100-seed ensemble and of the seed-42 run, one row per test set, with the zoom at FP <= 20 %. |
| Y2M_P_shap_bar_seed42.png | P: 25 + pDockQ x4: mean absolute SHAP per feature of the seed-42 model on MED4 rows (all pairs, heterodimers). |
| Y2M_P_perm_importance.png | P: 25 + pDockQ x4: permutation importance on the MED4 test rows, mean of the 100 seeds with SD (all pairs, heterodimers). |
| Y2M_I_shap_beeswarm_T1_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: SHAP beeswarm of the seed-42 model on MED4 all pairs (top 20 features). |
| Y2M_I_shap_beeswarm_T3_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: SHAP beeswarm of the seed-42 model on MED4 heterodimers (top 20 features). |
| Y2M_I_roc.png | I: 25 + pDockQ, pDockQ2, LIS x4: ROC on MED4 of the 100-seed ensemble and of the seed-42 run, one row per test set, with the zoom at FP <= 20 %. |
| Y2M_I_shap_bar_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: mean absolute SHAP per feature of the seed-42 model on MED4 rows (all pairs, heterodimers). |
| Y2M_I_perm_importance.png | I: 25 + pDockQ, pDockQ2, LIS x4: permutation importance on the MED4 test rows, mean of the 100 seeds with SD (all pairs, heterodimers). |
| Y2M_Q_shap_beeswarm_T1_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): SHAP beeswarm of the seed-42 model on MED4 all pairs (top 20 features). |
| Y2M_Q_shap_beeswarm_T3_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): SHAP beeswarm of the seed-42 model on MED4 heterodimers (top 20 features). |
| Y2M_Q_roc.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): ROC on MED4 of the 100-seed ensemble and of the seed-42 run, one row per test set, with the zoom at FP <= 20 %. |
| Y2M_Q_shap_bar_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): mean absolute SHAP per feature of the seed-42 model on MED4 rows (all pairs, heterodimers). |
| Y2M_Q_perm_importance.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): permutation importance on the MED4 test rows, mean of the 100 seeds with SD (all pairs, heterodimers). |
| Y2M_shap_bars_all_conditions_T1_seed42.png | SHAP summary bars (seed 42) for all conditions on MED4 all pairs, one common scale, family colours. |
| Y2M_shap_bars_all_conditions_T3_seed42.png | SHAP summary bars (seed 42) for all conditions on MED4 heterodimers, one common scale, family colours. |
| Y2M_roc_all_conditions.png | Ensemble ROCs of all conditions on one axes per test set, with the zoom; AUC in the legend. |
| Y2M_paired_differences_vs_A.png | Per-seed AUC difference of every other condition against the baseline A, both test sets (100 points each; mean and seeds > 0 printed). |

### AtTFIN1 -> MED4 transfer; seeds 3700-3799; SHAP and permutation importance measured on the MED4 test rows

| File | What it shows |
|---|---|
| A2M_A_shap_beeswarm_T1_seed42.png | A: 25: SHAP beeswarm of the seed-42 model on MED4 all pairs (top 20 features). |
| A2M_A_shap_beeswarm_T3_seed42.png | A: 25: SHAP beeswarm of the seed-42 model on MED4 heterodimers (top 20 features). |
| A2M_A_roc.png | A: 25: ROC on MED4 of the 100-seed ensemble and of the seed-42 run, one row per test set, with the zoom at FP <= 20 %. |
| A2M_A_shap_bar_seed42.png | A: 25: mean absolute SHAP per feature of the seed-42 model on MED4 rows (all pairs, heterodimers). |
| A2M_A_perm_importance.png | A: 25: permutation importance on the MED4 test rows, mean of the 100 seeds with SD (all pairs, heterodimers). |
| A2M_I_shap_beeswarm_T1_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: SHAP beeswarm of the seed-42 model on MED4 all pairs (top 20 features). |
| A2M_I_shap_beeswarm_T3_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: SHAP beeswarm of the seed-42 model on MED4 heterodimers (top 20 features). |
| A2M_I_roc.png | I: 25 + pDockQ, pDockQ2, LIS x4: ROC on MED4 of the 100-seed ensemble and of the seed-42 run, one row per test set, with the zoom at FP <= 20 %. |
| A2M_I_shap_bar_seed42.png | I: 25 + pDockQ, pDockQ2, LIS x4: mean absolute SHAP per feature of the seed-42 model on MED4 rows (all pairs, heterodimers). |
| A2M_I_perm_importance.png | I: 25 + pDockQ, pDockQ2, LIS x4: permutation importance on the MED4 test rows, mean of the 100 seeds with SD (all pairs, heterodimers). |
| A2M_Q_shap_beeswarm_T1_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): SHAP beeswarm of the seed-42 model on MED4 all pairs (top 20 features). |
| A2M_Q_shap_beeswarm_T3_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): SHAP beeswarm of the seed-42 model on MED4 heterodimers (top 20 features). |
| A2M_Q_roc.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): ROC on MED4 of the 100-seed ensemble and of the seed-42 run, one row per test set, with the zoom at FP <= 20 %. |
| A2M_Q_shap_bar_seed42.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): mean absolute SHAP per feature of the seed-42 model on MED4 rows (all pairs, heterodimers). |
| A2M_Q_perm_importance.png | Q: 25 + pDockQ2, LIS x4 (no pDockQ): permutation importance on the MED4 test rows, mean of the 100 seeds with SD (all pairs, heterodimers). |
| A2M_shap_bars_all_conditions_T1_seed42.png | SHAP summary bars (seed 42) for all conditions on MED4 all pairs, one common scale, family colours. |
| A2M_shap_bars_all_conditions_T3_seed42.png | SHAP summary bars (seed 42) for all conditions on MED4 heterodimers, one common scale, family colours. |
| A2M_roc_all_conditions.png | Ensemble ROCs of all conditions on one axes per test set, with the zoom; AUC in the legend. |
| A2M_paired_differences_vs_A.png | Per-seed AUC difference of every other condition against the baseline A, both test sets (100 points each; mean and seeds > 0 printed). |
