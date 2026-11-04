#!/usr/bin/env python
"""
compare_pdockq_ashish.py  --  ADDED BY US, NOT IN THE REPO.

Phase 2 timing-check comparison: our FoldDock pDockQ (scripts/pdockq_folddock.py) for the 50 timing pairs
against Ashish's single pDockQ per pair (inputs/summary_ipsae.csv, implementation undocumented; column names
match DunbrackLab ipsae.py). Primary: our model_0 (the 50 timed structures). Because Ashish's value is one
number per pair from an unknown sample, also each of models 1-4 and the across-sample max / mean, to see
which (if any) his value corresponds to.

    <python> scripts/compare_pdockq_ashish.py
Writes: phase2/pdockq_vs_ashish_50_by_source.csv, phase2/pdockq_vs_ashish_50_pairs.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

R = Path("/share/work/sarah/yeri_pdockq_20260930")


def main():
    ours = pd.read_csv(R / "phase2/pdockq_50pairs_5models.csv")
    m0 = pd.read_csv(R / "phase2/timing_50_model0.csv").set_index("Interaction").pDockQ
    w = ours.pivot(index="Interaction", columns="model", values="pDockQ")
    assert np.allclose(w[0].loc[m0.index], m0)  # 5-model run reproduces the timed model_0 values
    w.columns = [f"model_{m}" for m in w.columns]
    w["max_5"], w["mean_5"] = w.max(axis=1), w[[f"model_{m}" for m in range(5)]].mean(axis=1)
    ash = pd.read_csv(R / "inputs/summary_ipsae.csv").set_index("pair_id")
    lab = pd.read_csv(R / "phase2/timing_pairs_50.csv").set_index("Interaction")
    d = w.join(ash[["pDockQ", "n_ipsae"]].rename(columns={"pDockQ": "ashish"})).join(lab)
    assert d.ashish.notna().all() and len(d) == 50

    rows = []
    for c in [f"model_{m}" for m in range(5)] + ["max_5", "mean_5"]:
        diff = d[c] - d.ashish
        rows.append(dict(source=c, spearman=spearmanr(d[c], d.ashish)[0], pearson=pearsonr(d[c], d.ashish)[0],
                         mean_diff=diff.mean(), median_abs_diff=diff.abs().median(), max_abs_diff=diff.abs().max(),
                         n_abs_diff_lt_0001=int((diff.abs() < 1e-3).sum()), n_abs_diff_lt_001=int((diff.abs() < 1e-2).sum())))
    by = pd.DataFrame(rows); by.to_csv(R / "phase2/pdockq_vs_ashish_50_by_source.csv", index=False)
    # which of our 5 samples is closest to Ashish's value, per pair
    mc = [f"model_{m}" for m in range(5)]
    d["closest_model"] = (d[mc].sub(d.ashish, axis=0)).abs().idxmin(axis=1)
    d["closest_abs_diff"] = (d[mc].sub(d.ashish, axis=0)).abs().min(axis=1)
    d["diff_model0"] = d.model_0 - d.ashish
    d.sort_values("diff_model0", key=abs, ascending=False).to_csv(R / "phase2/pdockq_vs_ashish_50_pairs.csv")

    pd.set_option("display.width", 220)
    print(by.round(4).to_string(index=False)); print()
    print("closest of our 5 samples to Ashish's value:", d.closest_model.value_counts().to_dict(),
          "| closest |diff| median", round(d.closest_abs_diff.median(), 5), "max", round(d.closest_abs_diff.max(), 4))
    print(); print("worst model_0 disagreements:")
    print(d.sort_values("diff_model0", key=abs, ascending=False)
          [["Label", "ashish", "model_0", "diff_model0", "max_5", "mean_5", "closest_model", "closest_abs_diff", "n_ipsae"]]
          .head(8).round(3).to_string())


if __name__ == "__main__":
    main()
