# AF2 Pair Classifier — Summary
## Command
```
python /share/work/sarah/repos/AF3-QuantumTunneling-XGB/af2-3_pair_classifier_w_shap_c.py --prs_csv inputs/cv_T3_I_PRS.csv --rrs_csv inputs/cv_T3_I_RRS.csv --pred_csv /share/work/sarah/xgb_runs/yeri_inputs/_dummy_pred.csv --output_dir runs/seed42_cv_T3_I --feature_mode intersection --seed 42 --shap
```
## Training set
- Positives (PRS): **813**
- Negatives (RRS): **1081**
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
- Mean CV threshold (F1-opt): **0.4106**
## Metrics — Cross-Validated (OOF)
```json
{
  "roc_auc_mean": 0.6912135993002877,
  "roc_auc_std": 0.03391597391515291,
  "pr_auc_mean": 0.6077949953787319,
  "pr_auc_std": 0.03427148362288795,
  "f1_mean": 0.6323116829333966,
  "f1_std": 0.037485051193294344,
  "acc_mean": 0.6398975303988497,
  "acc_std": 0.020884622071089536,
  "thr_mean": 0.4105887393156687,
  "n_rows": 1894
}
```
## Metrics — Train/Optimistic
```json
{
  "n_rows": 1894,
  "roc_auc_train": 0.9987335766049612,
  "pr_auc_train": 0.9983228101486611,
  "f1_at_cv_thr": 0.929142857142857,
  "acc_at_cv_thr": 0.9345300950369588,
  "cv_threshold_mean": 0.4105887393156687,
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
