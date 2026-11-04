# YeRI 5-sample pDockQ2 / LIS from the exported PAE matrices (started 2026-10-06)

Follows /share/work/sarah/yeri_pdockq_20260930 (yeast phases 1-2) and /share/work/sarah/med4_transfer_pdockq_20261002 (MED4).
PAE source: /share/work/akj4/yeast_pae_export_20261006 (Ashish's export; READ-ONLY, used through symlinks, nothing written there).
All runs on cores 16-23 with BLAS/OpenMP threads capped.

## Stage 1: verification only (2026-10-06) - Stage 2 not started, waiting for go-ahead
- Coverage (scripts/coverage_format.py -> stage1/coverage_3746.csv, export_inventory.csv): all 3,746 labelled YeRI B pairs
  (1,880 pos + 1,866 neg) have 5 PAE files, all in yeast_allsets; none in yeast_xval or yeast_short, none missing or short.
  MANIFEST.txt (11:22) says 33,975 files / 5,639 allsets pairs; the directory now holds 33,855 npz / 5,615 allsets pair dirs:
  24 pair dirs (120 files) were removed after the manifest was written (duplicate-fold reconciliation, files dated 14:56-15:05).
- Format (stage1/format_per_sample.csv, 18,730 samples): key "pae", float32, square, side = CIF residue count, 2 chains,
  0.25-31.65 A, no NaN; same as MED4 (key, dtype, scale, single zip member pae.npy).
- Same samples as our table (scripts/pae_vs_summary.py): Avg/SD/High/Low_PAE rebuilt from the exported matrices (whole-matrix
  mean per sample) equal the 25-feature table for 3,746/3,746 pairs at 4 decimals, including the 9 labelled pairs in
  yeast_allsets_duplicates_20261006.csv. (Best_PAE in the table is the minimum, not model_0's value; unrelated to the export.)
- Model index (scripts/model_alignment.py): within-pair correlation of mean PAE (npz k) with complex_pde (JSON k) median 0.94,
  same-lowest model in 75% of pairs; with the index shifted by one: -0.12 and 7%.
- ipsae.py (unchanged reference copy) reads the npz as is, BUT the export has no plddt_*.npz and ipsae.py then silently uses
  pLDDT = 0: pDockQ = 0.0183 and pDockQ2 = 0.0073 for every sample (ipSAE and LIS unaffected). scripts/run_ipsae_yeri.py
  therefore writes plddt_<pair>_model_k.npz into the work folder from the CIF CA B-factors (/100); with it, ipsae.py's pDockQ
  equals ours (phase2/pdockq_per_sample.csv) for 250/250 samples (max |diff| 5e-5).
- Preview vs Ashish (scripts/check_50.py, 50 pairs, model_0, cutoffs 10/10): ipSAE, ipSAE_d0chn, ipSAE_d0dom, pDockQ, pDockQ2,
  LIS, n0res, n0chn all equal his summary_ipsae.csv values for 50/50.
- Timing (phase2/timing_pairs_50.csv): 0.81 s/sample on 1 core (median 0.64, max 2.7), 462 MB peak; 250 samples with 8 workers
  on cores 16-23: 27.7 s (0.111 s/sample). 18,730 samples: ~35 min on 8 cores, ~2.8 GB of ipsae.py output.

## Folder renamed (2026-10-07)
Was yeri_pae_5sample_20261006. ipsae.py builds the plddt / confidence paths with str.replace("pae", ...) on the WHOLE path, so a
folder name containing "pae" makes it miss both files and silently use pLDDT = 0 (pDockQ 0.0183, pDockQ2 0.0073 everywhere) and
ipTM = 0. Caught in the MED4 equivalence test (absolute paths); Stage 1 runs used relative paths and were not affected.
scripts/run_ipsae_yeri.py now asserts "pae" occurs once in the path and that both derived files exist.

## Stage 2 (2026-10-07)
- Workaround equivalence on MED4 (scripts/med4_plddt_equivalence.py -> stage2/med4_plddt_equivalence.csv): 40 MED4 samples,
  ipsae.py with the native plddt npz vs a CIF-derived one: summary .txt and .pml byte-identical 40/40 (pDockQ, pDockQ2, LIS,
  ipSAE identical); _byres.txt differs only in the printed per-residue pLDDT (0.01 in the last digit, 5 % of lines).
- Duplicate pairs (scripts/duplicate_pairs.py): none among the 3,746, order-independent, by pair-ID ORFs, handover orf_a/orf_b,
  alias lists, or chain sequences from the CIFs; 3,500 ORF names = 3,500 distinct sequences; no homodimers. (1,577 proteins
  occur in more than one pair, up to 54: shared proteins across folds, not duplicate pairs.)
- Export snapshot (scripts/checksum_export.sh -> snapshot/): sha256 + size + mtime of the 18,730 files (52.8 GB) before and after
  the run: identical.
- Full run (scripts/run_stage2_ipsae.sh): 18,730 samples, 0 failures, 30.0 min on cores 16-23 (1 thread per process), 2.9 GB in
  ipsae_work/. ipsae.py pDockQ = our FoldDock pDockQ for all samples (max |diff| 5e-5); ipSAE = 0 iff n0res = 0; every LIS zero
  is an ipSAE zero. -> ipsae/ipsae_per_sample.csv, ipsae/ipsae_summaries.csv (Best/Avg/SD/Low of pDockQ2, LIS; same function
  as MED4's build_med4_inputs.py).
- Validation vs Ashish (scripts/build_inputs.py -> stage2/model0_vs_ashish*.csv): model_0 equals summary_ipsae.csv in 3,740/3,746
  pairs for every column; the 6 differing pairs are the recovery-pass pairs with n_samples 10/15 (same six as for pDockQ).
  Cutoffs agree (PAE 10 A, distance 10 A).
- Tables: inputs/Y_{I,Q}_{PRS,RRS}.csv (YeRI, 37 / 33 features), inputs/MED4_1980_{I,Q}.csv (same columns; values equal MED4's
  S1_I tables).

## Stage 3 (2026-10-07): scripts/run_stage3.sh, scripts/analyse_stage3.py -> results/ (reading: results/SUMMARY.md)
Figures: scripts/make_figures.py -> figures_cross_species/ (README.md there; no training, saved outputs only).
Unmodified repo script; runs/Y_{I,Q} = YeRI CV seeds 7400-7499; runs/T_{I,Q} = YeRI -> MED4 seeds 3700-3799; runs/seed42_Y_{I,Q}
= --shap. 100 seeds each, 0 errors. MED4-internal drop-pDockQ CV (S3_Q, M_Q) was run by another session in
med4_transfer_pdockq_20261002 and is only read here.
