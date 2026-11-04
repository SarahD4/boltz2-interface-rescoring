# boltz2-interface-rescoring

Interface re-scoring of **Boltz-2** structure predictions for protein–protein interaction (PPI) classification.
**pDockQ**, **pDockQ2**, **LIS** and **ipSAE** are computed per diffusion sample from the predicted structures and PAE
matrices, summarised over the 5 samples, and added to the 25 Boltz confidence features (companion repository
`boltz2-xgb-ppi`). The question is whether these interface features improve XGBoost PPI classification: in yeast (YeRI)
internal cross-validation, in MED4 internal cross-validation, and in yeast → MED4 transfer.

## Classifier attribution

The XGBoost classifier is **`af2-3_pair_classifier_w_shap_c.py` from Kourosh Salehi-Ashtiani's repository
https://github.com/kouroshSA/AF3-QuantumTunneling-XGB, commit `c2241ed`** (MIT licence). It is **used unmodified**
(sha256 `8c878e4137e4277cce56a11544ef23bb92ed8a46b048b485cf25c399889be19c`) and included as a git submodule pinned to
that commit (`external/AF3-QuantumTunneling-XGB`). Everything the classifier computes per run is the repo script's own
output.

**This repository adds only** the Boltz-2 feature inputs (including the interface-feature computation below), the run
scripts, the multi-seed aggregation, the results and the figures.

```
git clone --recurse-submodules <this repo>      # or: git submodule update --init
```

## How each interface feature was computed

All features are computed **per Boltz-2 diffusion sample** (model_0 … model_4) and then summarised per pair.

| Feature | Tool | Inputs per sample | Settings |
|---|---|---|---|
| **pDockQ** | `scripts/yeri_pdockq_20260930/pdockq_folddock.py` (ours, see below) | CIF (coordinates + pLDDT in the B-factor, 0–100) | CB (CA for Gly); inter-chain contacts ≤ 8 Å; x = mean interface pLDDT × log10(n_contacts); pDockQ = 0.724 / (1 + e^(−0.052 (x − 152.611))) + 0.018; 0 if no contact |
| **pDockQ2** | Dunbrack `ipsae.py` (`reference/`) | PAE npz + CIF + pLDDT npz | `python ipsae.py <pae.npz> <cif> 10 10`: PAE cutoff 10 Å, distance cutoff 10 Å; the chain-pair `max` row |
| **LIS** | Dunbrack `ipsae.py` | same | same |
| **ipSAE** | Dunbrack `ipsae.py` | same | same (`ipSAE`, `ipSAE_d0chn`, `ipSAE_d0dom` are all in the per-sample tables) |

**Per-pair summaries** over the 5 samples: `Best` (max), `Avg` (mean), `SD` (ddof = 1) and `Low` (min), 4 decimals.
`High` is dropped because it equals `Best` by construction.

### Third-party code
- **`reference/ipsae_DunbrackLab_6174cf9.py`**: Roland Dunbrack's `ipsae.py` (DunbrackLab/IPSAE, commit `6174cf9`),
  included **unchanged with its MIT header**. sha256 `10cf9b08c68c91e06cb28526cf2026f47a3980c9048fd3226d13e3304eaf1c27`.
- **FoldDock pDockQ** (Bryant et al. 2022) is **not included**. The reference is
  https://github.com/ElofssonLab/FoldDock, `src/pdockq.py` at commit `9a1a26ced4f6b8b9bc65a7ac76999118c292b80d`;
  the copy used for comparison had sha256 `f2f396da82bb6c9266d26324eb82b96f5bb49889d6ee07ced0cc207442440e0a`.
  `pdockq_folddock.py` is our reimplementation of it with an mmCIF reader (gemmi) instead of FoldDock's fixed-column
  PDB reader. Its header lists the reference line for each step. Its sha256, as used, is
  `595553dad9d89ca56f97f7fbe0d20e854a37c83910f3b3fde29d01ef05deaa65`.

### Method notes and checks (details in `docs/`)
- **pLDDT for the YeRI ipsae.py runs.** The YeRI PAE export has no `plddt_*.npz`, and in that case `ipsae.py` silently
  uses pLDDT = 0. Every sample then gets pDockQ = 0.0183 and pDockQ2 = 0.0073 (ipSAE and LIS are unaffected).
  `run_ipsae_yeri.py` therefore writes `plddt_<pair>_model_k.npz` from the CIF CA B-factors (÷ 100). On 40 MED4 samples
  that have the native file, this gives byte-identical `ipsae.py` summaries (`med4_plddt_equivalence.py`).
- **Path guard.** `ipsae.py` finds the pLDDT and confidence files with `str.replace("pae", …)` on the *whole* path, so
  any folder name containing "pae" breaks it silently. The runners assert that "pae" occurs exactly once in the path.
- **Agreement.**
  - `ipsae.py`'s pDockQ equals our FoldDock pDockQ for every sample (max |diff| 5e-5).
  - ipSAE = 0 exactly when n0res = 0.
  - For YeRI, model_0 values equal the earlier single-sample `summary_ipsae.csv` in 3,740 of 3,746 pairs. The 6 that
    differ are the recovery-pass pairs with 10 or 15 samples (`check_50.py`, `build_inputs.py`).
- **Model index.** PAE npz k and confidence JSON k are the same sample (`model_alignment.py`).
- **pLDDT scale (MED4).** CB/CA B-factor = 100 × Boltz pLDDT npz to ≤ 5e-4 (`check_bfactor_plddt.py`).
- **Not on this machine / not included:** structures, PAE matrices, CIF files, and the `ipsae.py` per-sample output folders.

**ipSAE is computed for every sample but is not a classifier feature in any analysis in this repository.** The feature
sets below use pDockQ, pDockQ2 and LIS.

## Feature sets

| Set | Columns |
|---|---|
| **A** | the 25 Boltz confidence features (Best/Avg/SD/High/Low of ipTM, pTM, Ranking, pLDDT, PAE) |
| **P** | A + Best/Avg/SD/Low pDockQ (29) |
| **I** | A + Best/Avg/SD/Low of pDockQ, pDockQ2, LIS (37) |
| **Q** | I without pDockQ (33) |

## Analyses in this repository (the "complete" set)

All analyses: unmodified classifier, 100 seeds per condition plus one seed-42 `--shap` run, deltas paired by seed.
"TP at FP ≤ x %" is the number of true positives at the score cut-off that admits x % of the negatives.

### 1. YeRI B internal CV (1,880 positives + 1,866 RRS_train negatives; seeds 7400–7499)
Runs: `results/yeri_5sample_interface_20261006/runs/` (Y_I, Y_Q). Tables: `results/yeri_5sample_interface_20261006/results/cv_*.csv`.

| Features | AUC ± SD | TP at FP ≤ 5 / 10 / 20 % |
|---|---|---|
| A (25) | 0.7057 ± 0.0035 | 484 / 629 / 875 |
| I (37) | 0.7365 ± 0.0031 | 524 / 680 / 957 |
| Q (33) | 0.7263 ± 0.0033 | 496 / 647 / 929 |

I − A: +0.0307 ± 0.0029 AUC, higher in 100 of 100 seeds.

### 2. MED4 internal CV on the complete sets (seeds 7000–7099)
- T1 = 1,084 positives + 1,084 random pairs.
- T3 = 813 heterodimer positives + 1,081 clean heterodimer random pairs.
- Runs: `results/med4_complete_20261008/runs/seed42_cv_*`.
- Tables: `results/med4_complete_20261008/results/`.

| Set | A | P | I | Q | I − A (seeds +) |
|---|---|---|---|---|---|
| T3 | 0.6697 ± 0.0067 | 0.6791 ± 0.0068 | 0.7021 ± 0.0063 | 0.6946 ± 0.0062 | +0.0324 ± 0.0051 (100) |
| T1 | 0.7116 ± 0.0044 | 0.7193 ± 0.0049 | 0.7344 ± 0.0045 | 0.7265 ± 0.0046 | +0.0228 ± 0.0036 (100) |

### 3. YeRI B → MED4 transfer on the complete sets (seeds 3700–3799)
Runs: `results/med4_complete_20261008/runs/seed42_Y2M_*`.

| Test | A | P | I | Q | I − A (seeds +) |
|---|---|---|---|---|---|
| T1 | 0.6554 ± 0.0014 | 0.6579 ± 0.0017 | 0.6648 ± 0.0017 | 0.6611 ± 0.0017 | +0.0094 ± 0.0022 (100) |
| T3 | 0.6117 ± 0.0015 | 0.6097 ± 0.0018 | 0.6201 ± 0.0019 | 0.6198 ± 0.0018 | +0.0085 ± 0.0025 (100) |

Y2M_A uses the same model and the same 25 feature values as condition 09 in `boltz2-xgb-ppi`, and it gives identical
probabilities in 100 of 100 seeds.

### Out of scope, even though the copied tables contain it
The result tables were **copied unchanged**, so a few rows and sections fall outside this repository's scope:
- **`results/med4_complete_20261008/results/`**: `conditions.csv`, `per_seed.csv`, `paired.csv`, `importance_*.csv`,
  `shap_values_seed42.npz` and `SUMMARY.md` (section "AtTFIN1 -> MED4") contain the **A2M** (AtTFIN1 → MED4) rows.
  The A2M runs, inputs and figures are not included. `figures/med4_complete_20261008/README.md` also lists the A2M figures.
- **`results/yeri_5sample_interface_20261006/results/SUMMARY.md`**:
  - **Section 2** (YeRI → MED4 on 1,980 pairs) and **Section 3** (MED4-internal CV) use the superseded MED4 set with 896
    negatives. Use analyses 2 and 3 above instead. The transfer tables of that folder are not included.
  - The **C28 / C32 / Q27** rows in `cv_*.csv` and the SUMMARY are earlier yeast sets built on Ashish's single-sample
    (model_0) pDockQ2/LIS. They are kept only for the comparison with the 5-sample I and Q sets.
- **`docs/med4_transfer_pdockq_20261002__README.md`**: its MED4 results (896 negatives) are superseded. That folder is
  included only for the MED4 PRS scoring scripts and per-sample scores, and for the Y2M_P training tables.

## Run order

The scripts are copied **unchanged** from the analysis folders on the lab machine, so they contain the absolute paths
used there (`/share/work/sarah/...`). Each subfolder of `scripts/` is the original folder name. Environments:
`requirements-structure.txt` (qt_env) for structure work and `requirements.txt` (xgb_env_repo_c) for classifier runs
and analysis.

1. **YeRI pDockQ, per sample.** `scripts/yeri_pdockq_20260930/pdockq_folddock.py --models 0 1 2 3 4`, then
   `summarise_pdockq.py`. Output: `data/per_sample/yeri_pdockq_20260930/phase2/pdockq_{per_sample,summaries}.csv`.
   Checks: `compare_pdockq_ashish.py`, `check_summary_definitions.py`.
2. **YeRI pDockQ2 / LIS / ipSAE.**
   - `scripts/yeri_5sample_interface_20261006/run_stage2_ipsae.sh` runs `run_ipsae_yeri.py` (`ipsae.py` per sample).
     Output: `data/per_sample/yeri_5sample_interface_20261006/ipsae/`.
   - Checks: `coverage_format.py`, `pae_vs_summary.py`, `model_alignment.py`, `check_50.py`, `duplicate_pairs.py`,
     `med4_plddt_equivalence.py`.
   - `build_inputs.py` writes `data/inputs/yeri_5sample_interface_20261006/Y_{I,Q}_{PRS,RRS}.csv`.
3. **MED4 positives (and the first 896 random pairs).** `scripts/med4_transfer_pdockq_20261002/run_pdockq_med4.py`,
   `run_ipsae_med4.py` and `build_med4_inputs.py` write `data/per_sample/med4_transfer_pdockq_20261002/`.
   `build_transfer_inputs.py` writes the Y2M_P training tables (`data/inputs/med4_transfer_pdockq_20261002/transfer_P_*.csv`).
   Check: `check_bfactor_plddt.py`.
4. **MED4 random pairs, complete 1,084.** `scripts/med4_complete_20261008/copy_and_verify.sh` copies the recovered
   structures from the external drive. `score_rrs.py` writes `data/per_sample/med4_complete_20261008/scores/` (for the 896
   pairs scored before, the values are identical). `build_tables.py` writes `data/inputs/med4_complete_20261008/`.
5. **Classifier runs.**
   - YeRI CV: `scripts/yeri_5sample_interface_20261006/run_stage3.sh`, which calls `run_seed_loop.sh`. The same script
     also launches the superseded T_I/T_Q transfer runs, which are not included.
   - MED4 CV and Y2M: `scripts/med4_complete_20261008/run_all.sh`, which calls `run_seed_loop.sh` and
     `run_transfer_loop.sh`. Its A2M lines are outside scope.
6. **Analysis and figures.** `scripts/yeri_5sample_interface_20261006/analyse_stage3.py` for the YeRI CV tables;
   `scripts/med4_complete_20261008/analyse.py`, then `make_figures.py`, for the MED4 tables and figures.

The per-seed run folders are **not included**: 100 seeds per condition with models, several GB in total.
Their per-seed metrics are in `cv_per_seed.csv` / `per_seed.csv`. The seed-42 runs are included, with `model.joblib`.

## Where the figures came from

`figures/med4_complete_20261008/` was made by `scripts/med4_complete_20261008/make_figures.py` from the saved runs
(no retraining). Its `README.md` describes every figure.

| Pattern | Content |
|---|---|
| `{cv_T1,cv_T3,Y2M}_roc_all_conditions.png` | mean ROC over 100 seeds, A/P/I/Q on one axes |
| `{…}_paired_differences_vs_A.png` | per-seed paired AUC difference against A |
| `{…}_shap_bars_all_conditions*_seed42.png` | seed-42 SHAP mean \|SHAP\| for all feature sets |
| `<run>_{roc,perm_importance,shap_bar_seed42,shap_beeswarm*_seed42}.png` | per-condition ROC, permutation importance, SHAP |

There are no figures for the YeRI internal CV in this repository. Its results are the tables in
`results/yeri_5sample_interface_20261006/results/`.

## Layout

```
external/    classifier submodule (kouroshSA/AF3-QuantumTunneling-XGB @ c2241ed)
reference/   ipsae.py (Dunbrack lab, MIT, unchanged)
scripts/     one subfolder per original analysis folder (see Run order)
data/        per_sample/ interface scores; inputs/ classifier tables
results/     seed-42 runs, per-seed and ensemble tables, summaries
figures/     PNG figures (kept apart from data/ and results/)
docs/        method / provenance READMEs from the original analysis folders
```

## Data status

The repository is private. The MED4 tables belong to a manuscript that is not yet published.
