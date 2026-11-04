# MED4 on the complete sets: 1,084 PRS + 1,084 RRS (2026-10-08 / 09)

The 188 MED4 RRS pairs that had no structure files locally were recovered from a complete copy on the external drive. Everything
in this folder is computed on the complete sets. The earlier 896-negative results (med4_transfer_pdockq_20261002, the MED4 parts
of yeri_5sample_interface_20261006 and attfin1_boltz_cv_20261007) are left in place but SUPERSEDED: do not carry their MED4
numbers forward. Nothing was written to those folders, to /share/work/sarah/Boltz, to the drive or to akj4's area.

## Test sets
- T1 = 1,084 PRS + 1,084 RRS = 2,168 (271 of the positives are homodimers; class balance is now even)
- T3 = 813 heterodimer PRS + 1,081 clean heterodimer RRS = 1,894 (the 1,084 RRS minus the 2 self-pairs pair_0408_CAE19815_CAE19815
  and pair_1006_CAX37115_CAX37115 and minus pair_1073_CAE18498_CAP16339, whose pair is also a positive; 43 % positives)
Membership: inputs/MED4_test_sets.csv. No other self-pair, duplicate or shared pair exists in the full sets (stage/table_checks.json).

## Step 1: copy (scripts/copy_and_verify.sh, logs/copy_and_verify.log)
Source /media/sarah/Sarah8TB/MED4_YeRI_Boltz_QT_supplement_20260821/structures/MED4_RRS (exFAT; read once, never used again) ->
structures/MED4_RRS (read-only): 27,100 files = 1,084 pairs x 5 samples x (CIF, confidence JSON, pae, pde, plddt npz), 15.4 GB.
sha256 of every file identical on both sides (snapshot/sha256_{drive,local}.txt), no zero-byte files. The PRS side is unchanged
and is still read from /share/work/sarah/Boltz/MED4_PRS.
Run provenance (supplement recipe.md): Boltz 2.2.1, `boltz predict --use_msa_server --diffusion_samples 5`, 2 x RTX 3090; 173
large complexes were re-folded on a DGX Spark (files dated 2026-08-20: 15 PRS, 158 RRS). No hparams or logs are stored with
the structures; the software version on the DGX is not recorded.

## Step 2: features (scripts/score_rrs.py, build_tables.py; logs/build_tables.log; stage/table_checks.json)
- 25 Boltz features of the 1,084 RRS recomputed from the local copy: identical to the existing 2,168-row table
  (xgb_runs/yeri_inputs/MED4_1084_pred_with_truth.csv) in all 25 columns for all 1,084 pairs. (Run the check with the qt_env
  python: the float32 PAE mean depends on the numpy build in its last bits; under xgb_env 33 pairs differ by 0.0001 in a PAE
  column. The tables used for the runs carry the existing values either way.)
- pDockQ (pdockq_folddock.py, unchanged) and pDockQ2 / LIS (Dunbrack ipsae.py, unchanged, PAE 10 A / distance 10 A) for all
  5,420 RRS samples: 0 failures; ipsae.py pDockQ = FoldDock pDockQ (max |diff| 5e-5); for the 896 pairs scored before, every
  per-sample pDockQ, pDockQ2, LIS and ipSAE value is identical to the earlier run. Summaries Best / Avg / SD / Low, 4 decimals.
- PRS columns are taken unchanged from the earlier MED4 tables. inputs/MED4_2168_I.csv is the full table (25 + 12 columns);
  its 1,980 rows shared with the earlier test table are identical to it.

## Step 4: runs (scripts/run_all.sh, logs/run_all.log) - unmodified af2-3_pair_classifier_w_shap_c.py @ c2241ed (sha256 8c878e41...),
env xgb_env_repo_c, repo defaults, 100 seeds per condition, 0 errors; cores 16-23, one seed per core with 1 thread (a 1-thread run
reproduces the earlier 4-thread run byte for byte: stage/thread_test)
- MED4 internal CV, seeds 7000-7099: runs/cv_{T1,T3}_{A,P,I,Q}
- YeRI -> MED4, seeds 3700-3799: runs/Y2M_{A,P,I,Q} (YeRI with the 5-sample pDockQ2 / LIS summaries)
- AtTFIN1 -> MED4, seeds 3700-3799: runs/A2M_{A,I,Q}
- seed-42 --shap reference run for every condition: runs/seed42_<name>
Check: Y2M_A (same model, same 25 feature values as the earlier run on the 2,168-row table) gives identical probabilities in 100/100 seeds.

## No length-reweighted column
It is no longer needed. It existed to correct for the 188 RRS pairs without structures; all 1,084 are now scored. The 188 are
not systematically longer than the 896 (combined length median 502 vs 477.5, Mann-Whitney p 0.48, KS p 0.56); the earlier
"514 vs 477.5" came from estimating lengths for only 172 of them. The length difference between positives and negatives
(positives shorter) is a property of MED4 itself and is unchanged; it is not addressed by any column here.

## Results and figures
scripts/analyse.py -> results/ (SUMMARY.md, conditions.csv, paired.csv, per_seed.csv, importance_*.csv);
scripts/make_figures.py -> results/figures/ (81 figures, README.md there), standing convention.

## Left alone
/share/work/sarah/Boltz/MED4_PRS/pair_0010_CAE19428_CAE19428 contains an empty sub-folder pde_pair_0010_CAE19428_CAE19428_model_0
(created 2026-09-27, not by this work). Its 25 prediction files are intact. It was not touched.
/share/work/sarah/Boltz/MED4_RRS (896 complete + 188 empty pair folders) was not touched either.
