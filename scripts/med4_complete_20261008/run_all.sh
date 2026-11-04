#!/bin/bash
# run_all.sh  --  ADDED BY US, NOT IN ANY REPO.  All runs on the COMPLETE MED4 sets (1,084 PRS + 1,084 RRS), cores 16-23.
# UNMODIFIED repo script af2-3_pair_classifier_w_shap_c.py @ c2241ed, env xgb_env_repo_c, --feature_mode intersection, repo
# defaults, via the existing loop runner (run_transfer_loop.sh, copied). Each condition: 100 seeds split into 8 chunks, one chunk
# per core with 1 thread (a 1-thread run of seed 3700 reproduced the earlier 4-thread run byte for byte: stage/thread_test).
#   MED4 internal CV, seeds 7000-7099:  cv_{T1,T3}_{A,P,I,Q}      (T1 = 1,084 + 1,084; T3 = 813 + 1,081)   dummy --pred_csv
#   YeRI -> MED4, seeds 3700-3799:      Y2M_{A,P,I,Q}             --pred_csv inputs/MED4_2168_I.csv (all 2,168 rows)
#   AtTFIN1 -> MED4, seeds 3700-3799:   A2M_{A,I,Q}
#   then a seed-42 --shap run for every condition (runs/seed42_<name>)
set -e
N=/share/work/sarah/med4_complete_20261008; cd $N
QP=/share/work/sarah/envs/xgb_env_repo_c/bin/python
CLS=/share/work/sarah/repos/AF3-QuantumTunneling-XGB/af2-3_pair_classifier_w_shap_c.py
DUMMY=/share/work/sarah/xgb_runs/yeri_inputs/_dummy_pred.csv; MED4=$N/inputs/MED4_2168_I.csv
YA=/share/work/sarah/xgb_runs/yeri_inputs_with_PAE; YP=/share/work/sarah/med4_transfer_pdockq_20261002/inputs; Y5=/share/work/sarah/yeri_5sample_interface_20261006/inputs; AT=/share/work/sarah/attfin1_boltz_cv_20261007/inputs
echo "classifier sha256 $(sha256sum $CLS | cut -d' ' -f1), repo HEAD $(git -C $(dirname $CLS) rev-parse HEAD), dirty: $(git -C $(dirname $CLS) status --porcelain -- $(basename $CLS) | wc -l)"
CONDS=(
 "cv_T3_A inputs/cv_T3_A_PRS.csv inputs/cv_T3_A_RRS.csv $DUMMY 7000" "cv_T3_P inputs/cv_T3_P_PRS.csv inputs/cv_T3_P_RRS.csv $DUMMY 7000"
 "cv_T3_I inputs/cv_T3_I_PRS.csv inputs/cv_T3_I_RRS.csv $DUMMY 7000" "cv_T3_Q inputs/cv_T3_Q_PRS.csv inputs/cv_T3_Q_RRS.csv $DUMMY 7000"
 "cv_T1_A inputs/cv_T1_A_PRS.csv inputs/cv_T1_A_RRS.csv $DUMMY 7000" "cv_T1_P inputs/cv_T1_P_PRS.csv inputs/cv_T1_P_RRS.csv $DUMMY 7000"
 "cv_T1_I inputs/cv_T1_I_PRS.csv inputs/cv_T1_I_RRS.csv $DUMMY 7000" "cv_T1_Q inputs/cv_T1_Q_PRS.csv inputs/cv_T1_Q_RRS.csv $DUMMY 7000"
 "Y2M_A $YA/YeRI_PRS.csv $YA/YeRI_RRS_train.csv $MED4 3700" "Y2M_P $YP/transfer_P_PRS.csv $YP/transfer_P_RRS.csv $MED4 3700"
 "Y2M_I $Y5/Y_I_PRS.csv $Y5/Y_I_RRS.csv $MED4 3700" "Y2M_Q $Y5/Y_Q_PRS.csv $Y5/Y_Q_RRS.csv $MED4 3700"
 "A2M_A $AT/AtTFIN1_PRS.csv $AT/AtTFIN1_NEG.csv $MED4 3700" "A2M_I $AT/AtTFIN1_I_PRS.csv $AT/AtTFIN1_I_NEG.csv $MED4 3700" "A2M_Q $AT/AtTFIN1_Q_PRS.csv $AT/AtTFIN1_Q_NEG.csv $MED4 3700" )
for spec in "${CONDS[@]}"; do
  set -- $spec; C=$1
  if [ "$(cat runs/$C/loop_*/seed_times.txt 2>/dev/null | wc -l)" = "100" ]; then echo "$(date +%T) $C already complete"; continue; fi
  echo "$(date +%T) start $C"; pids=""; s=$5
  for k in 0 1 2 3 4 5 6 7; do
    n=$(( k < 4 ? 13 : 12 ))
    scripts/run_transfer_loop.sh $N/runs/$C/loop_$k $2 $3 $4 $s $n $((16 + k)) > logs/${C}_loop_$k.log 2>&1 & pids="$pids $!"; s=$((s + n))
  done
  for p in $pids; do wait $p; done
  echo "$(date +%T) done $C: $(cat runs/$C/loop_*/seed_times.txt | wc -l) seeds, $(grep -l -i -E 'error|traceback' runs/$C/loop_*/seed_*.log 2>/dev/null | wc -l) with errors"
done
echo "$(date +%T) start seed-42 --shap runs"; i=0; pids=""
for spec in "${CONDS[@]}"; do
  set -- $spec
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 taskset -c $((16 + i % 8)) $QP $CLS --prs_csv $2 --rrs_csv $3 --pred_csv $4 --output_dir runs/seed42_$1 --feature_mode intersection --seed 42 --shap > logs/seed42_$1.log 2>&1 & pids="$pids $!"
  i=$((i + 1)); if [ $((i % 8)) = 0 ]; then for p in $pids; do wait $p; done; pids=""; fi
done
for p in $pids; do wait $p; done
echo "$(date +%T) seed-42 runs: $(ls runs/seed42_*/shap_mean_abs.csv | wc -l) of 15 with SHAP output"
echo "$(date +%T) ALL_RUNS_DONE"
