# Phase 2: own pDockQ (timing check only so far; full run not started)

Implementation: scripts/pdockq_folddock.py = FoldDock reference (ElofssonLab/FoldDock src/pdockq.py,
commit 9a1a26ced4f6b8b9bc65a7ac76999118c292b80d, copy in ../reference/pdockq_FoldDock_9a1a26c.py, sha256 f2f396da...)
with an mmCIF reader: CB (CA for GLY), pLDDT = B-factor of that atom (0-100 in these CIFs), contacts = inter-chain
pairs <= 8 A, x = mean interface pLDDT * log10(n contacts). Parser gemmi 0.7.5 (env /share/work/sarah/envs/qt_env, Python 3.11.16).

Inventory: 3,746 labelled YeRI B pairs x 5 Boltz samples = 18,730 CIFs, all present, chains A/B
(structures dir holds 28,075 CIFs for 5,615 pairs in total).

Timing (phase2/timing_pairs_50.csv: 25 pos + 25 neg, random_state 20261002; model_0 of each = 50 structures, 1 core):
  0.0070 s/structure first pass, 0.0061 s warm; 88% of it is CIF parsing; peak RSS 131 MB; 2.3 s per process incl. imports.
  Extrapolation to 18,730 structures: ~2 min on 1 core, ~35 s on 4, ~20 s on 8 (+ ~130 MB RAM per worker).

Agreement with Ashish's pDockQ (scripts/compare_pdockq_ashish.py -> pdockq_vs_ashish_50_*.csv):
  our model_0 == Ashish's value for 50/50 pairs (max |diff| 4.9e-5; his CSV is rounded to 4 decimals).
  Spearman/Pearson vs his value: model_0 1.000/1.000; models 1-4 0.74-0.87 / 0.85-0.94; max of 5 0.917/0.947; mean of 5 0.937/0.960.
  => Ashish's pDockQ is the standard FoldDock/Dunbrack pDockQ of Boltz sample model_0 only.

## Full run (2026-10-02)
18,730 structures in 17.7 s on 8 cores (scripts/pdockq_folddock.py, logs/pdockq_full.log), peak 129 MB per worker,
chains AB in all, no missing CB/CA, 70 structures with zero contacts (pDockQ = 0, as in the reference).
Summaries (scripts/summarise_pdockq.py -> pdockq_summaries.csv) built like the 25 features; rules established in
scripts/check_summary_definitions.py against ipTM and Ranking from the confidence JSONs (3,746/3,746 exact):
Best = High = max over the 5 samples (identical columns, as in the 25), Avg = mean, SD = ddof 1, Low = min, 4 decimals.
model_0 is the top-ranked sample (highest confidence_score) in 3,746/3,746 pairs.
Cross-check vs Ashish: our model_0 = his pDockQ in 3,740/3,746 pairs (11 of the 17 flagged are exact rounding ties);
the 6 real differences are recovery-pass pairs he ran with 10-15 samples (n_samples 10/15), whose 5 downloaded
CIFs are not the sample he scored; all 6 are in stage1/shared_value_mismatches.csv.

## Conditions (scripts/run_phase2_conditions.sh, scripts/compare_phase2.py -> conditions_summary.csv, paired_contrasts.csv)
C27 = 25 + pDockQ + pDockQ2; B5 = 25 + 5 pDockQ summaries; C32 (run as "C28_5", renamed) = 25 + 5 pDockQ summaries + pDockQ2 + LIS
(pDockQ2, LIS remain Ashish's model_0 values). Seed-42 --shap runs for C27 and C32 are in ../phase1/seed42_{C27,C32}/
(run_seed42_shap.sh writes there).

## pDockQ2 / LIS per sample: blocked (2026-10-02)
Step 0 inventory: the handover download has, per sample, only <pair>_model_k.cif (28,075; 17.09 GB) and
confidence_<pair>_model_k.json (28,075; 0.018 GB; scalar scores only: confidence_score, ptm, iptm, pair_chains_iptm,
chains_ptm, complex_plddt/iplddt/pde/ipde). No PAE matrices (README: 85.0 GB, left on the Z8 at
/share/work/akj4/boltz_runs/yeast_allsets/04_out/). That path does not exist on this machine (host aduaed16475wklx-rtx5090;
/share/work/akj4/boltz_runs holds only attfin1_neg). pDockQ2, LIS and ipSAE all need PAE -> request to Ashish.
Housekeeping done: C28_5 renamed C32 (all numbers unchanged, checked). High_pDockQ not yet dropped: that needs a
new 100-seed run and is waiting with the pDockQ2/LIS condition.

## Q27: 25 + pDockQ2 + LIS, no pDockQ (2026-10-06)
condQ27_noPdockq/ (seeds 7400-7499, inputs/condQ27_*, phase1/seed42_Q27/), run from med4_transfer_pdockq_20261002/scripts/run_no_pdockq.sh.
Q27 0.7175 +/- 0.0034; Q27 - C32 = -0.0150 (0/100 seeds higher), Q27 - C28 = -0.0105. Full write-up:
/share/work/sarah/med4_transfer_pdockq_20261002/results/no_pdockq/SUMMARY.md
