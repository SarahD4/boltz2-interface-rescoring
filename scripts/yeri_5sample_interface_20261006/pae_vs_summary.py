#!/usr/bin/env python
"""
pae_vs_summary.py  --  ADDED BY US, NOT IN ANY REPO.  Stage 1: are the exported PAE matrices the same Boltz samples as
the ones behind our training table (and hence our CIFs)? Rebuild Best/Avg/SD/High/Low_PAE of the 25 features from the
exported matrices (stage1/format_per_sample.csv: all_mean = whole-matrix mean, inter_mean = inter-chain mean) and
compare with the table. Also lists the pairs Ashish's duplicates file names and the 6 recovery-pass pairs.
"""
import pandas as pd

N = "/share/work/sarah/yeri_5sample_interface_20261006/"; Y = "/share/work/sarah/yeri_pdockq_20260930/"
f = pd.read_csv(N + "stage1/format_per_sample.csv")
t = pd.concat([pd.read_csv(Y + f"inputs/condC32_{s}.csv") for s in ["PRS", "RRS"]]).set_index("Interaction")
for col in ["all_mean", "inter_mean"]:
    g = f.groupby("Interaction")[col]
    m0 = f[f.model == 0].set_index("Interaction")[col]
    s = pd.DataFrame({"Best_PAE": m0, "Avg_PAE": g.mean(), "SD_PAE": g.std(ddof=1), "High_PAE": g.max(), "Low_PAE": g.min()})
    d = (s - t[s.columns]).abs()
    print(col, "max |diff|:", d.max().round(4).to_dict(), "| pairs with all 5 within 6e-5:", int((d.max(axis=1) <= 6e-5).sum()), "/", len(d))
    if col == "all_mean":
        D = d; Sx = s
bad = D[D.max(axis=1) > 6e-5]
out = Sx.loc[bad.index].join(t.loc[bad.index, list(Sx.columns)], rsuffix="_table").join(bad.max(axis=1).rename("max_abs_diff"))
out.sort_values("max_abs_diff", ascending=False).to_csv(N + "stage1/pae_vs_table_mismatches.csv")
print("mismatching pairs:", len(bad)); print(out.sort_values("max_abs_diff", ascending=False).round(4).head(40).to_string())
dup = pd.read_csv("/share/work/akj4/yeast_pae_export_20261006/yeast_allsets_duplicates_20261006.csv")
dp = sorted(set(dup.pair)); lab = [p for p in dp if p in t.index]
print("\nduplicated-fold pairs in Ashish's file:", len(dp), "| labelled:", len(lab), "| of those mismatching the table:", len(set(lab) & set(bad.index)))
print(dup.groupby("pair").parent.apply(lambda s: ";".join(sorted(s))).value_counts().to_string())
rec = pd.read_csv(Y + "stage1/shared_value_mismatches.csv"); print("\nrecovery-pass file columns:", list(rec.columns)[:8], len(rec))
