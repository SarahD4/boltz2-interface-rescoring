# AF2 Pair Classifier — Summary
## Command
```
python /share/work/sarah/repos/AF3-QuantumTunneling-XGB/af2-3_pair_classifier_w_shap_c.py --prs_csv inputs/cv_T3_Q_PRS.csv --rrs_csv inputs/cv_T3_Q_RRS.csv --pred_csv /share/work/sarah/xgb_runs/yeri_inputs/_dummy_pred.csv --output_dir runs/seed42_cv_T3_Q --feature_mode intersection --seed 42 --shap
```
## Training set
- Positives (PRS): **813**
- Negatives (RRS): **1081**
- Feature mode: **intersection**
- #Features used: **33**
## Model params
- n_estimators: **800**
- learning_rate: **0.05**
- max_depth: **4**
- subsample: **0.9**
- colsample_bytree: **0.9**
- early_stopping: **False** (rounds=NA)
- calibrated_final_model: **True**
## Threshold
- Mean CV threshold (F1-opt): **0.4470**
## Metrics — Cross-Validated (OOF)
```json
{
  "roc_auc_mean": 0.6928070813735239,
  "roc_auc_std": 0.03499171618484408,
  "pr_auc_mean": 0.6098674446680132,
  "pr_auc_std": 0.031634907062424195,
  "f1_mean": 0.6013502978181025,
  "f1_std": 0.06688196609185372,
  "acc_mean": 0.6589102483561586,
  "acc_std": 0.031471103272200394,
  "thr_mean": 0.447043792406718,
  "n_rows": 1894
}
```
## Metrics — Train/Optimistic
```json
{
  "n_rows": 1894,
  "roc_auc_train": 0.9991534420432087,
  "pr_auc_train": 0.9988819600417129,
  "f1_at_cv_thr": 0.9794685990338164,
  "acc_at_cv_thr": 0.9820485744456178,
  "cv_threshold_mean": 0.447043792406718,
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
