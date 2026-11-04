# AF2 Pair Classifier — Summary
## Command
```
python /share/work/sarah/repos/AF3-QuantumTunneling-XGB/af2-3_pair_classifier_w_shap_c.py --prs_csv /share/work/sarah/yeri_5sample_interface_20261006/inputs/Y_I_PRS.csv --rrs_csv /share/work/sarah/yeri_5sample_interface_20261006/inputs/Y_I_RRS.csv --pred_csv /share/work/sarah/med4_complete_20261008/inputs/MED4_2168_I.csv --output_dir runs/seed42_Y2M_I --feature_mode intersection --seed 42 --shap
```
## Training set
- Positives (PRS): **1880**
- Negatives (RRS): **1866**
- Feature mode: **intersection**
- #Features used: **37**
## Model params
- n_estimators: **800**
- learning_rate: **0.05**
- max_depth: **4**
- subsample: **0.9**
- colsample_bytree: **0.9**
- early_stopping: **False** (rounds=NA)
- calibrated_final_model: **True**
## Threshold
- Mean CV threshold (F1-opt): **0.4921**
## Metrics — Cross-Validated (OOF)
```json
{
  "roc_auc_mean": 0.7349118536240006,
  "roc_auc_std": 0.0211507056338313,
  "pr_auc_mean": 0.7532320944242319,
  "pr_auc_std": 0.02345469592500309,
  "f1_mean": 0.6794788603258067,
  "f1_std": 0.01899092004421468,
  "acc_mean": 0.6785947485536271,
  "acc_std": 0.02218587529512641,
  "thr_mean": 0.49205516179402675,
  "n_rows": 3746
}
```
## Metrics — Train/Optimistic
```json
{
  "n_rows": 3746,
  "roc_auc_train": 0.9962680440582884,
  "pr_auc_train": 0.9963857266250613,
  "f1_at_cv_thr": 0.9658459094519459,
  "acc_at_cv_thr": 0.9655632674853176,
  "cv_threshold_mean": 0.49205516179402675,
  "final_model_calibrated": true,
  "used_early_stopping": false,
  "early_stopping_rounds": null
}
```
## Files written
- `metrics_oof.json`
- `metrics_train.json`
- `cv_predictions.csv`
- `roc_oof.png`
- `pr_oof.png`
- `roc_train.png`
- `pr_train.png`
- `feature_importance_perm.csv`
- `feature_importance_perm.png`
- `predictions.csv`
- `predictions_bar_graph.png`
- `model.joblib`
- `summary.md`
- `shap_beeswarm.png`
- `shap_mean_abs.csv`

## Glossary of Terms
- **PRS**: Positive Reference Set (true interactions, Label=1)
- **RRS**: Random Reference Set (negatives, Label=0)
- **Fold**: One split in cross-validation (train on K−1 folds, validate on the remaining 1)
- **OOF**: Out-of-Fold predictions (each row predicted when held out)
- **ROC curve**: TPR vs FPR across thresholds
- **ROC-AUC**: Area under ROC (0.5=random, 1.0=perfect)
- **PR curve**: Precision vs Recall across thresholds
- **PR-AUC**: Area under PR (better for imbalanced data)
- **Precision**: TP / (TP + FP)
- **Recall (TPR)**: TP / (TP + FN)
- **FPR**: FP / (FP + TN)
- **F1-score**: Harmonic mean of Precision & Recall
- **Accuracy**: (TP + TN) / all
- **Threshold**: Probability cutoff for classifying positives
- **Permutation importance**: Drop in performance when a feature is shuffled
- **Optimistic (Train)**: Evaluation on same data as training (overestimates)

## Outputs — One-Liners
- metrics_oof.json: Cross-validation metrics and n_rows
- metrics_train.json: Train/optimistic metrics (AUCs, F1/Acc at CV threshold)
- cv_predictions.csv: RowID_train, Label, (Interaction, Category), Fold, OOF_Prob, OOF_Threshold, OOF_Label
- roc_oof.png / pr_oof.png: CV ROC/PR curves
- roc_train.png / pr_train.png: Train ROC/PR curves
- feature_importance_perm.csv/.png: Permutation-based feature importance
- shap_beeswarm.png / shap_mean_abs.csv: (If --shap) Global SHAP attributions
- predictions.csv: Original prediction rows + RowID_pred, Pred_Prob, Pred_Label, Decision_Threshold
- predictions_bar_graph.png: Bar graph of predictions sorted by probability with threshold line (single continuous plot)
- model.joblib: Serialized pipeline + threshold + args
- summary.md: This summary + glossary
