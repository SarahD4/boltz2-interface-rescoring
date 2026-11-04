#!/bin/bash
# run_stage3.sh  --  ADDED BY US, NOT IN ANY REPO.  Stage 3 runs, cores 16-23 only (two loops of 50 seeds on 16-19 / 20-23,
# 4 threads each; UNMODIFIED repo script af2-3_pair_classifier_w_shap_c.py via the existing loop runners, copied here).
#   Y_I, Y_Q         YeRI B internal 5-fold CV, seeds 7400-7499 (paired with condA/C28/C32/Q27 of yeri_pdockq_20260930)
#   T_I, T_Q         train YeRI B, score the 1,980 MED4 pairs, seeds 3700-3799 (paired with transfer_A / transfer_P)
#   seed42 --shap    Y_I, Y_Q (the final model of a seed is the same in CV and transfer; it is trained on YeRI only)
set -e
N=/share/work/sarah/yeri_5sample_interface_20261006; cd $N
for C in Y_I Y_Q; do
  echo "$(date +%T) start $C"
  scripts/run_seed_loop.sh $N/runs/$C/hundred_seed_loop   inputs/${C}_PRS.csv inputs/${C}_RRS.csv 7400 50 16-19 > logs/${C}_first50.log 2>&1 & p1=$!
  scripts/run_seed_loop.sh $N/runs/$C/hundred_seed_loop_b inputs/${C}_PRS.csv inputs/${C}_RRS.csv 7450 50 20-23 > logs/${C}_second50.log 2>&1 & p2=$!
  wait $p1; wait $p2
  echo "$(date +%T) done $C: $(cat runs/$C/hundred_seed_loop*/seed_times.txt | wc -l) seeds, $(grep -l -i -E 'error|traceback' runs/$C/hundred_seed_loop*/seed_*.log 2>/dev/null | wc -l) with errors"
done
for F in I Q; do
  C=T_$F
  echo "$(date +%T) start $C"
  scripts/run_transfer_loop.sh $N/runs/$C/hundred_seed_loop   inputs/Y_${F}_PRS.csv inputs/Y_${F}_RRS.csv inputs/MED4_1980_$F.csv 3700 50 16-19 > logs/${C}_first50.log 2>&1 & p1=$!
  scripts/run_transfer_loop.sh $N/runs/$C/hundred_seed_loop_b inputs/Y_${F}_PRS.csv inputs/Y_${F}_RRS.csv inputs/MED4_1980_$F.csv 3750 50 20-23 > logs/${C}_second50.log 2>&1 & p2=$!
  wait $p1; wait $p2
  echo "$(date +%T) done $C: $(cat runs/$C/hundred_seed_loop*/seed_times.txt | wc -l) seeds, $(grep -l -i -E 'error|traceback' runs/$C/hundred_seed_loop*/seed_*.log 2>/dev/null | wc -l) with errors"
done
QP=/share/work/sarah/envs/xgb_env_repo_c/bin/python
CLS=/share/work/sarah/repos/AF3-QuantumTunneling-XGB/af2-3_pair_classifier_w_shap_c.py
shap() { OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 taskset -c $2 $QP $CLS --prs_csv inputs/Y_$1_PRS.csv --rrs_csv inputs/Y_$1_RRS.csv \
  --pred_csv inputs/MED4_1980_$1.csv --output_dir runs/seed42_Y_$1 --feature_mode intersection --seed 42 --shap > logs/seed42_Y_$1.log 2>&1; }
shap I 16-19 & shap Q 20-23 & wait
echo "$(date +%T) ALL_STAGE3_DONE"
