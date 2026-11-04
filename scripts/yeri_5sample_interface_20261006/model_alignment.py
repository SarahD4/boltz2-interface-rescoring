#!/usr/bin/env python
"""
model_alignment.py  --  ADDED BY US, NOT IN ANY REPO.  Stage 1: is exported pae_*_model_k the sample of CIF/JSON model k?
Within each pair, compare across the 5 models: whole-matrix mean PAE of npz k (stage1/format_per_sample.csv) against
complex_pde of confidence JSON k (PDE and PAE come from the same sample and track each other closely).
Reports within-pair Pearson/Spearman, the share of pairs where the two give the same model ordering, and the same
statistics after shifting the npz index by one (model k -> k+1) as the misaligned reference.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

N = Path("/share/work/sarah/yeri_5sample_interface_20261006")
S = Path("/share/work/sarah/yeast_boltz_complete_20260918(1)/yeast_handover_20260918/yeast_boltz_20260918/structures")
f = pd.read_csv(N / "stage1/format_per_sample.csv")
f["pde"] = [json.loads((S / f"confidence_{p}_model_{m}.json").read_text())["complex_pde"] for p, m in zip(f.Interaction, f.model)]
f = f.sort_values(["Interaction", "model"])
P = f.all_mean.values.reshape(-1, 5); D = f.pde.values.reshape(-1, 5)


def stats(P, D, tag):
    pr = np.array([np.corrcoef(a, b)[0, 1] for a, b in zip(P, D)])
    same = np.array([(np.argsort(a) == np.argsort(b)).all() for a, b in zip(P, D)])
    amin = (P.argmin(1) == D.argmin(1)); amax = (P.argmax(1) == D.argmax(1))
    print(f"{tag}: within-pair Pearson median {np.nanmedian(pr):.4f}, 5th pct {np.nanpercentile(pr, 5):.4f}, < 0.9 in {int((pr < 0.9).sum())} pairs; "
          f"identical ordering {same.mean():.3f}; same lowest {amin.mean():.3f}; same highest {amax.mean():.3f}")
    return pr


pr = stats(P, D, "aligned (npz k vs json k)   ")
stats(np.roll(P, 1, axis=1), D, "shifted (npz k-1 vs json k) ")
pd.DataFrame({"Interaction": f.Interaction.values[::5], "pearson_meanPAE_vs_pde": pr, "sd_meanPAE": P.std(1, ddof=1)}).sort_values(
    "pearson_meanPAE_vs_pde").to_csv(N / "stage1/model_alignment_3746.csv", index=False)
low = pr < 0.9
print("pairs with Pearson < 0.9: SD of mean PAE across models, median", np.round(np.median(P.std(1, ddof=1)[low]), 3) if low.any() else None,
      "vs all pairs", np.round(np.median(P.std(1, ddof=1)), 3))
