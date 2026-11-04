# Yeast -> MED4 transfer test of the pDockQ gain (started 2026-10-02)

Question: does the pDockQ gain seen in YeRI internal CV survive training on YeRI and testing on MED4?
Results folder separate from all source data; nothing is written to /share/work/sarah/Boltz or to akj4's area.

## Stage 1: inventory and feasibility (scripts/inventory_med4.py, check_bfactor_plddt.py; inventory/)
- MED4_PRS (/share/work/sarah/Boltz/MED4_PRS): 1,084 pairs, all with 5 samples (CIF + confidence JSON + pae/pde/plddt npz);
  271 homodimers (25%).
- MED4_RRS (/share/work/sarah/Boltz/MED4_RRS): 1,084 pair dirs, 896 complete with 5 samples; 188 have no usable file at all
  (zero-byte/absent CIFs, JSONs and npz). No other copy on this machine. 2 RRS self-pairs (pair_0408_CAE19815_CAE19815,
  pair_1006_CAX37115_CAX37115); CAE18498-CAP16339 is in both PRS and RRS.
- Existing transfer test table /share/work/sarah/xgb_runs/yeri_inputs/MED4_1084_pred_with_truth.csv: 2,168 rows
  (1,084 + 1,084); 1,980 of them have structures. Reference run: xgb_shap_rerun_with_PAE_20260923/09_yeriB_to_MED4
  (YeRI_PRS + YeRI_RRS_train with PAE, seeds 3700-3799): 0.6554 +/- 0.0014, ensemble 0.6561.
- 17K low-confidence set: only model_0 CIFs on this machine (QT staging copy, Boltz/MED4_lowconf_classifier_20260903/qt_full/staging,
  17,066 CIFs); full archives on HPC. Global screen: no structures here (feature tables only). Neither has labels.
- pLDDT is in the B-factor (0-100) for MED4: 40 random samples, CB/CA B-factor = 100 x Boltz plddt npz to <= 5e-4,
  constant within each residue, identical _atom_site columns to the yeast CIFs, chains A/B.
- pDockQ script: /share/work/sarah/yeri_pdockq_20260930/scripts/pdockq_folddock.py unchanged
  (sha256 595553dad9d89ca56f97f7fbe0d20e854a37c83910f3b3fde29d01ef05deaa65), run through scripts/run_pdockq_med4.py, which
  only redirects its hard-coded structure folder to structures_links/ (9,900 symlinks to the MED4 CIFs).
- Timing (50 structures, 25 PRS + 25 RRS, model_0, 1 core): 9.0 ms/structure, 118 MB peak.
  9,900 structures: ~1.5 min on 1 core, ~25 s on 4, ~15 s on 8.

## PAE availability is asymmetric (decides which feature sets each test can use)
- MED4 Boltz runs (Boltz/MED4_PRS, Boltz/MED4_RRS): every complete sample has pae_/pde_/plddt_*.npz -> pDockQ, pDockQ2,
  LIS and ipSAE can all be computed per sample (Dunbrack's ipsae.py needs the PAE matrix).
- YeRI Boltz run (yeast handover download): CIF + confidence JSON only; the PAE matrices (85 GB) stayed on Ashish's Z8 and
  are not on this machine. Only pDockQ (structure + pLDDT) can be computed per sample; pDockQ2/LIS/ipSAE exist only as
  Ashish's single model_0 values.
- Consequence: MED4-internal CV can test pDockQ + pDockQ2 + LIS (+ ipSAE); any yeast -> MED4 transfer test can use
  pDockQ only, because the training side has no PAE. The 188 MED4 RRS pairs without structures also have no PAE.

## Stage 1b: are the 188 dropped RRS pairs a length bias? (missing_rrs_lengths.py, length_sensitivity.py)
- Protein lengths (no MED4 FASTA here) from chain lengths in any available CIF, plus the global-screen Total_Length
  (= len A + len B, verified exact on 2,825 pairs). Known for 896/896 kept and 172/188 missing RRS pairs; 0 conflicts.
- Missing vs kept, combined length: median 514 vs 477.5, IQR 344-673 vs 312-656 (Mann-Whitney p = 0.11, KS p = 0.08);
  longer partner 362.5 vs 329 (KS p = 0.02). Modestly longer, not "large complexes" (max 1,555 vs 1,867 kept).
  Kept RRS combined-length quintile shares vs full RRS: 20.8/20.8/18.8/19.6/20.1% vs 20% each.
- Length sensitivity (RRS with CIFs): Spearman with combined length pDockQ model_0 +0.33, mean of 5 +0.49;
  Avg_ipTM -0.54, Avg_PAE +0.66. pDockQ is length-sensitive, but no more than ipTM/PAE (opposite sign to ipTM).
- Single-feature AUC, 1,084 PRS vs 896 RRS, unweighted vs RRS reweighted to the full RRS length distribution:
  pDockQ mean of 5 0.5333 -> 0.5311 (-0.002), model_0 -0.001; Avg_ipTM 0.6052 -> 0.6092 (+0.004), Low_ipTM +0.003,
  Avg_PAE -0.003. Measured dropout effect on the existing features (AUC on 2,168 -> 1,980): Avg_ipTM -0.002, Low_ipTM -0.001.
- MED4 positives are much shorter than the negatives (median 401.5 vs 486.5) regardless of the dropout.

## ipsae.py (Dunbrack reference copy, unchanged) on MED4: scripts/run_ipsae_med4.py
- Per-pair symlink folders in ipsae_work/ (ipsae.py writes next to the CIF it is given); cutoffs PAE 10 A, distance 10 A.
- Timing, 50 samples, 1 core: 0.28 s/sample (median 0.22, max 0.89), 173 MB peak, 0 failures, about 170 kB output per sample.
  9,900 samples: ~46 min on 1 core, ~6 min on 8 cores, ~1.7 GB of output.
- Its pDockQ equals ours (pdockq_folddock.py) to its 4-decimal output for all 50; ipSAE = 0 exactly when n0res = 0.

## Stage 2: MED4-internal CV (run 2026-10-05)
- ipsae.py full run: 9,900 samples, 0 failures, 10.6 min on 8 cores (estimate was ~6; numpy threads oversubscribed the
  8 pinned cores), 990 MB in ipsae_work/. Its pDockQ = ours for all 9,900 samples (max |diff| 1e-4 = its rounding);
  ipSAE = 0 exactly when n0res = 0, every LIS zero is an ipSAE zero.
- Summaries (scripts/build_med4_inputs.py): Best = max, Avg, SD (ddof 1), Low = min over the 5 samples, 4 decimals.
  High dropped for pDockQ, pDockQ2 and LIS: it equals Best by construction (max over samples) and the two only split
  one feature's importance. (The existing 25 still contain High_* = Best_* pairs for the higher-is-better scores; untouched.)
- Feature sets A = 25; P = 25 + pDockQ x4 (29); I = 25 + pDockQ, pDockQ2, LIS x4 (37).
  Pair sets S1 = 1,084 PRS + 896 RRS with structures; S2 = S1 minus the RRS copy of CAE18498-CAP16339 (pair_1073) and
  the RRS self-pairs pair_0408, pair_1006 (1,084 + 893), full retrain; S3 = S2 heterodimers only (813 + 893).
  S3 uses all 893 clean heterodimer negatives; the old 0.679 run used 813 subsampled negatives, so its class prior
  differs: precision and raw TP counts are not comparable with it, AUC and matched-FP rows are.
- Drift check (scripts/drift_check.sh): seeds 7000-7002 of the 0.7116 run and 7200-7202 of the 0.6785 (2b) run,
  re-run with their exact inputs: cv_predictions.csv byte-identical for all 6.
- Runs: scripts/run_all_conditions.sh -> runs/<S>_<F>/, seeds 7000-7099; analysis scripts/analyse_med4_cv.py -> results/.

## Known open item: length-matched RRS (later phase)
MED4 positives are systematically shorter than the negatives (median combined length 401.5 vs 486.5 residues), and
most features track length (RRS, Spearman with combined length: Avg_PAE +0.66, Avg_ipTM -0.54, pDockQ +0.33 for
model_0 to +0.49 for the 5-sample mean). Absolute AUCs from MED4 CV therefore partly measure protein size; paired
deltas between feature sets on the same pairs remain interpretable. In addition, the 188 RRS pairs without structures
are modestly longer than the 896 kept (median 514 vs 477.5; reweighting shifts single-feature AUC by -0.002 for pDockQ,
+0.004 for Avg_ipTM), a bias of about +0.002 in pDockQ's favour: any pDockQ gain of 0.005 or less must be read from
the length-reweighted column. A properly length-matched RRS is needed to remove the confound; not done yet.
- Results and reading: results/SUMMARY.md (carries the two length caveats).

## Stage 3 + diagnostics (2026-10-05)
- Transfer (train YeRI B, test MED4; pDockQ only): scripts/build_transfer_inputs.py, run_transfer_all.sh,
  analyse_transfer.py; seeds 3700-3799; A reproduces run 09 exactly (0.6554, byte-identical predictions).
- Diagnostic 1, length-matched negatives: scripts/length_matched.py (fixed draw rng 20261005, 813 + 529),
  run_matched.sh, analyse_matched.py. Diagnostic 2, interface size / sigmoid position: scripts/interface_size.py.
- All results and the reading, with the headline (pDockQ2 + LIS reproduces across organisms; pDockQ does not):
  results/SUMMARY.md.
- Report package (tables, figures, methods): report_package/ (2026-10-05). Cross-organism presentation folder: /share/work/sarah/interface_scores_presentation_20261005/.
- Drop-pDockQ condition, both organisms (2026-10-06): results/no_pdockq/SUMMARY.md (scripts/build_no_pdockq_inputs.py, run_no_pdockq.sh, analyse_no_pdockq.py). YeRI run dir: yeri_pdockq_20260930/condQ27_noPdockq; seed-42 SHAP: yeri phase1/seed42_Q27, runs/seed42_{S3_Q,M_I,M_Q}.
