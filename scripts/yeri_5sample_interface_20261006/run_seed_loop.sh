#!/bin/bash
# run_seed_loop.sh  --  ADDED BY US, NOT IN THE REPO. (copy of yeri_pdockq_20260930/scripts/run_seed_loop.sh)
# Stage 2 XGBoost screen (YeRI B internal 5-fold CV, as condition 08). Plain shell loop over --seed only;
# one invocation of the UNMODIFIED repo script per seed (af2-3_pair_classifier_w_shap_c.py @ c2241ed,
# env xgb_env_repo_c). --pred_csv = condition 08's dummy prediction file (CV-only condition; its
# predictions are not used). --feature_mode intersection; all other options = repo defaults.
# CPU only (xgboost tree_method="auto"), OMP threads = number of cores in CPUSET.
# Usage: run_seed_loop.sh <outbase> <prs_csv> <rrs_csv> <seed0> <n_seeds> <cpuset>
set -e
OUTBASE=$1; PRS=$2; RRS=$3; SEED0=$4; N=$5; CPUSET=$6
QP=/share/work/sarah/envs/xgb_env_repo_c/bin/python
CLS=/share/work/sarah/repos/AF3-QuantumTunneling-XGB/af2-3_pair_classifier_w_shap_c.py
PRED=/share/work/sarah/xgb_runs/yeri_inputs/_dummy_pred.csv
NT=$(taskset -c "$CPUSET" nproc)
export OMP_NUM_THREADS=$NT OPENBLAS_NUM_THREADS=$NT MKL_NUM_THREADS=$NT
mkdir -p "$OUTBASE"
for i in $(seq 0 $((N - 1))); do
  s=$((SEED0 + i))
  /usr/bin/time -f "seed $s wall %e s, max RSS %M kB" -a -o "$OUTBASE/seed_times.txt" \
    taskset -c "$CPUSET" $QP $CLS --prs_csv "$PRS" --rrs_csv "$RRS" --pred_csv "$PRED" \
    --output_dir "$OUTBASE/seed_$s" --feature_mode intersection --seed $s \
    > "$OUTBASE/seed_$s.log" 2>&1
  echo "seed $s done"
done
echo "ALL_${N}_DONE"
