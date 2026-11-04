#!/bin/bash
# run_transfer_loop.sh  --  ADDED BY US, NOT IN ANY REPO.
# Stage 3 yeast -> MED4 transfer: train on YeRI B, score --pred_csv (MED4). Plain shell loop over --seed only; one
# invocation of the UNMODIFIED repo script per seed (af2-3_pair_classifier_w_shap_c.py @ c2241ed, env xgb_env_repo_c),
# --feature_mode intersection, repo defaults - as run 09 (xgb_shap_rerun_with_PAE_20260923/09_yeriB_to_MED4).
# Usage: run_transfer_loop.sh <outbase> <prs_csv> <rrs_csv> <pred_csv> <seed0> <n_seeds> <cpuset>
set -e
OUTBASE=$1; PRS=$2; RRS=$3; PRED=$4; SEED0=$5; N=$6; CPUSET=$7
QP=/share/work/sarah/envs/xgb_env_repo_c/bin/python
CLS=/share/work/sarah/repos/AF3-QuantumTunneling-XGB/af2-3_pair_classifier_w_shap_c.py
NT=$(taskset -c "$CPUSET" nproc)
export OMP_NUM_THREADS=$NT OPENBLAS_NUM_THREADS=$NT MKL_NUM_THREADS=$NT
mkdir -p "$OUTBASE"
for i in $(seq 0 $((N - 1))); do
  s=$((SEED0 + i))
  /usr/bin/time -f "seed $s wall %e s, max RSS %M kB" -a -o "$OUTBASE/seed_times.txt" \
    taskset -c "$CPUSET" $QP $CLS --prs_csv "$PRS" --rrs_csv "$RRS" --pred_csv "$PRED" \
    --output_dir "$OUTBASE/seed_$s" --feature_mode intersection --seed $s > "$OUTBASE/seed_$s.log" 2>&1
  echo "seed $s done"
done
echo "ALL_${N}_DONE"
