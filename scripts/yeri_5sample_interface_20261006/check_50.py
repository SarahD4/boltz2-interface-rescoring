#!/usr/bin/env python
"""
check_50.py  --  ADDED BY US, NOT IN ANY REPO.  Stage 1 checks on the 50 timing pairs:
(a) ipsae.py with the export as delivered (no plddt npz) vs with plddt rebuilt from the CIF; (b) its pDockQ vs ours
(phase2/pdockq_per_sample.csv); (c) model_0 vs Ashish's summary_ipsae.csv (preview of Stage 2 item 5);
(d) is exported PAE model k the sample of CIF model k? PAE vs CA-distance correlation for all 5x5 (pae k, cif j) combinations.
"""
from pathlib import Path

import gemmi
import numpy as np
import pandas as pd

N = Path("/share/work/sarah/yeri_5sample_interface_20261006"); Y = Path("/share/work/sarah/yeri_pdockq_20260930")
a = pd.read_csv(N / "stage1/ipsae_50_model0_noplddt.csv").set_index("Interaction")
b = pd.read_csv(N / "stage1/ipsae_50_model0.csv").set_index("Interaction")
print("(a) no-plddt vs plddt-from-CIF, max |diff| per column (model_0, 50 pairs):")
print((a[["ipSAE", "ipSAE_d0chn", "ipSAE_d0dom", "LIS", "pDockQ", "pDockQ2"]] - b[a.columns][["ipSAE", "ipSAE_d0chn", "ipSAE_d0dom", "LIS", "pDockQ", "pDockQ2"]]).abs().max().to_dict())
print("    no-plddt pDockQ range", a.pDockQ.min(), a.pDockQ.max(), "| pDockQ2 range", a.pDockQ2.min(), a.pDockQ2.max())
f = pd.read_csv(N / "stage1/ipsae_50_5models_8w.csv")
o = pd.read_csv(Y / "phase2/pdockq_per_sample.csv")
m = f.merge(o[["Interaction", "model", "pDockQ"]], on=["Interaction", "model"], suffixes=("", "_ours"))
print(f"(b) ipsae.py pDockQ vs ours, {len(m)} samples: max |diff| {(m.pDockQ - m.pDockQ_ours).abs().max():.2e}")
s = pd.read_csv(Y / "inputs/summary_ipsae.csv").set_index("pair_id")
print("(c) model_0 vs Ashish (50 pairs); his n_ipsae values:", s.loc[b.index, "n_ipsae"].value_counts().to_dict(), "n_samples:", s.loc[b.index, "n_samples"].value_counts().to_dict())
for mine, his in [("ipSAE", "Best_ipSAE"), ("ipSAE", "Avg_ipSAE"), ("ipSAE_d0chn", "ipSAE_d0chn"), ("ipSAE_d0dom", "ipSAE_d0dom"), ("pDockQ", "pDockQ"), ("pDockQ2", "pDockQ2"),
                  ("LIS", "LIS"), ("n0res", "n0res"), ("n0chn", "n0chn")]:
    d = (b[mine] - s.loc[b.index, his]).abs()
    print(f"    {mine:12s} vs {his:12s} max |diff| {d.max():.4f}  exact (<=1e-4) {int((d <= 1.0001e-4).sum())}/50  Pearson {np.corrcoef(b[mine], s.loc[b.index, his])[0, 1]:.4f}")
E = Path("/share/work/akj4/yeast_pae_export_20261006/yeast_allsets")
S = Path("/share/work/sarah/yeast_boltz_complete_20260918(1)/yeast_handover_20260918/yeast_boltz_20260918/structures")
win = 0; margins = []; rows = []
for p in b.index:
    D = []
    for j in range(5):
        st = gemmi.read_structure(str(S / f"{p}_model_{j}.cif"))
        x = np.array([r["CA"][0].pos.tolist() for ch in st[0] for r in ch])
        D.append(np.linalg.norm(x[:, None] - x[None], axis=-1).ravel())
    C = np.zeros((5, 5))
    for k in range(5):
        pae = np.load(E / p / f"pae_{p}_model_{k}.npz")["pae"]; pae = ((pae + pae.T) / 2).ravel()
        for j in range(5):
            C[k, j] = np.corrcoef(pae, D[j])[0, 1]
    ok = int((C.argmax(axis=1) == np.arange(5)).sum()); win += ok
    off = C.copy(); np.fill_diagonal(off, -9); margins.append((np.diag(C) - off.max(axis=1)).min())
    rows.append(dict(Interaction=p, n_diag_best=ok, min_margin=margins[-1], mean_diag=np.diag(C).mean()))
pd.DataFrame(rows).to_csv(N / "stage1/pae_cif_model_alignment_50.csv", index=False)
print(f"(d) PAE k best-correlated with CIF k: {win}/250 samples; pairs with all 5 aligned {sum(r['n_diag_best'] == 5 for r in rows)}/50; "
      f"median min-margin {np.median(margins):.4f}")
