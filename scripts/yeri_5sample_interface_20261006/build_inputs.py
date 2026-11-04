#!/usr/bin/env python
"""
build_inputs.py  --  ADDED BY US, NOT IN ANY REPO.  Stage 2 items 4-5 and the Stage 3 tables.

Per-pair summaries of pDockQ2 and LIS over the 5 Boltz samples from ipsae/ipsae_per_sample.csv (Dunbrack ipsae.py,
chain-pair "max" row, cutoffs PAE 10 A / distance 10 A), built with the SAME function as MED4's build_med4_inputs.py:
Best = max, Avg = mean, SD = ddof 1, Low = min, 4 decimals; High dropped (equals Best by construction).
pDockQ x4 = the existing FoldDock summaries (yeri_pdockq_20260930/phase2/pdockq_summaries.csv), as in transfer_P.
Validation against Ashish's summary_ipsae.csv (single sample): our model_0 vs his value for every shared column.

Tables (25 = xgb_runs/yeri_inputs_with_PAE/YeRI_PRS.csv + YeRI_RRS_train.csv, row order unchanged so that a given seed
gives the same folds as every earlier YeRI run):
  inputs/Y_I_{PRS,RRS}.csv   25 + Best/Avg/SD/Low of pDockQ, pDockQ2, LIS (37)   = MED4's feature set I
  inputs/Y_Q_{PRS,RRS}.csv   25 + Best/Avg/SD/Low of pDockQ2, LIS (33)           = MED4's feature set Q
  inputs/MED4_1980_{I,Q}.csv the 1,980 MED4 pairs with structures, same columns (25 from the run-09 test table, added
                             columns from med4_transfer_pdockq_20261002/{pdockq,ipsae}/*_summaries.csv; read-only)
    <python> scripts/build_inputs.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from sklearn.metrics import roc_auc_score

N = Path("/share/work/sarah/yeri_5sample_interface_20261006"); Y = Path("/share/work/sarah/yeri_pdockq_20260930")
M = Path("/share/work/sarah/med4_transfer_pdockq_20261002"); X = Path("/share/work/sarah/xgb_runs/yeri_inputs_with_PAE")
SUMS = ["Best", "Avg", "SD", "Low"]
P4 = [f"{s}_pDockQ" for s in SUMS]; Q8 = [f"{s}_{k}" for k in ["pDockQ2", "LIS"] for s in SUMS]


def summarise(per, col):
    w = per.pivot(index="Interaction", columns="model", values=col)
    assert w.shape[1] == 5 and w.notna().all().all(), col
    return pd.DataFrame({f"Best_{col}": w.max(axis=1), f"Avg_{col}": w.mean(axis=1),
                         f"SD_{col}": w.std(axis=1, ddof=1), f"Low_{col}": w.min(axis=1)}).round(4)


def main():
    ip = pd.read_csv(N / "ipsae/ipsae_per_sample.csv")
    assert len(ip) == 18730 and (ip.returncode == 0).all() and (ip.n_max_rows >= 1).all() and not ip.duplicated(["Interaction", "model"]).any()
    ours = pd.read_csv(Y / "phase2/pdockq_per_sample.csv").merge(ip, on=["Interaction", "model"], suffixes=("_fd", ""))
    chk = dict(n_samples=len(ip), failures=int((ip.returncode != 0).sum()),
               ipsae_pDockQ_vs_folddock_max_abs_diff=float((ours.pDockQ - ours.pDockQ_fd).abs().max()),
               n_pDockQ_at_zero_plddt_value=int((ip.pDockQ.round(4) == 0.0183).sum()), n_zero_contact_structures=int((ours.n_contacts == 0).sum()),
               ipSAE_zero=int((ip.ipSAE == 0).sum()), LIS_zero=int((ip.LIS == 0).sum()), LIS_zero_and_ipSAE_nonzero=int(((ip.LIS == 0) & (ip.ipSAE > 0)).sum()),
               ipSAE_zero_iff_n0res_zero=bool(((ip.ipSAE == 0) == (ip.n0res == 0)).all()),
               nres_equal_cif=bool(((ours.nres1 + ours.nres2) > 0).all()))
    ips = pd.concat([summarise(ip, "pDockQ2"), summarise(ip, "LIS")], axis=1); ips.to_csv(N / "ipsae/ipsae_summaries.csv")
    m0 = ip[ip.model == 0].set_index("Interaction")
    w2 = ip.pivot(index="Interaction", columns="model", values="pDockQ2")
    chk["pairs_model0_is_max_pDockQ2"] = int((w2[0] >= w2.max(axis=1)).sum())

    # ---- item 5: model_0 vs Ashish ----
    a = pd.read_csv(Y / "inputs/summary_ipsae.csv").set_index("pair_id").loc[m0.index]
    lab = pd.read_csv(Y / "phase2/all_pairs_3746.csv").set_index("Interaction").Label.loc[m0.index]
    rows, worst = [], []
    for mine, his in [("ipSAE", "Best_ipSAE"), ("ipSAE_d0chn", "ipSAE_d0chn"), ("ipSAE_d0dom", "ipSAE_d0dom"), ("pDockQ", "pDockQ"),
                      ("pDockQ2", "pDockQ2"), ("LIS", "LIS"), ("n0res", "n0res"), ("n0chn", "n0chn")]:
        d = (m0[mine] - a[his]).abs()
        rows.append(dict(ours_model0=mine, ashish=his, n=len(d), n_equal_1e4=int((d <= 1.0001e-4).sum()), n_differ=int((d > 1.0001e-4).sum()),
                         max_abs_diff=d.max(), pearson=pearsonr(m0[mine], a[his])[0], spearman=spearmanr(m0[mine], a[his])[0]))
        for p, v in d[d > 1.0001e-4].sort_values(ascending=False).items():
            worst.append(dict(column=mine, Interaction=p, Label=int(lab[p]), ours=m0.loc[p, mine], ashish=a.loc[p, his], abs_diff=v,
                              n_samples_ashish=int(a.loc[p, "n_samples"]), n_ipsae_ashish=int(a.loc[p, "n_ipsae"])))
    va = pd.DataFrame(rows); va.to_csv(N / "stage2/model0_vs_ashish.csv", index=False)
    wd = pd.DataFrame(worst); wd.to_csv(N / "stage2/model0_vs_ashish_differences.csv", index=False)
    chk["ashish_n_samples"] = {str(k): int(v) for k, v in a.n_samples.value_counts().items()}
    chk["pairs_differing_any_column"] = int(wd.Interaction.nunique()) if len(wd) else 0
    chk["differing_pairs_with_ashish_n_samples_gt5"] = int(wd[wd.n_samples_ashish > 5].Interaction.nunique()) if len(wd) else 0

    # ---- tables ----
    pq = pd.read_csv(Y / "phase2/pdockq_summaries.csv").set_index("Interaction")[P4]
    feats = pd.concat([pq, ips], axis=1)
    scr = []
    for c in P4 + Q8 + ["pDockQ2_ashish", "LIS_ashish"]:
        v = a[c.split("_")[0]] if c.endswith("ashish") else feats.loc[lab.index, c]
        scr.append(dict(feature=c, auc=roc_auc_score(lab, v), median=v.median(), frac_zero=float((v == 0).mean())))
    pd.DataFrame(scr).to_csv(N / "stage2/solo_auc_yeri.csv", index=False)
    for side, f in [("PRS", "YeRI_PRS.csv"), ("RRS", "YeRI_RRS_train.csv")]:
        o = pd.read_csv(X / f)
        tp = pd.read_csv(M / f"inputs/transfer_P_{side}.csv")
        i = o.join(feats[P4 + Q8], on="Interaction"); q = o.join(feats[Q8], on="Interaction")
        assert i.notna().all().all() and len(i) == len(o) and (i[tp.columns].values == tp.values).all()
        i.to_csv(N / f"inputs/Y_I_{side}.csv", index=False); q.to_csv(N / f"inputs/Y_Q_{side}.csv", index=False)
        print(side, "Y_I", i.shape, "Y_Q", q.shape)
    t = pd.read_csv(M / "inputs/transfer_P_pred_MED4_1980.csv")
    mi = pd.read_csv(M / "ipsae/ipsae_summaries.csv").set_index("Interaction")[Q8]
    ti = t.join(mi, on="Interaction"); assert ti.notna().all().all() and len(ti) == 1980
    yi = pd.read_csv(N / "inputs/Y_I_PRS.csv"); assert list(ti.columns) == list(yi.columns)
    # same values as the MED4-internal CV tables (S1_I)
    s1 = pd.concat([pd.read_csv(M / f"inputs/S1_I_{s}.csv") for s in ["PRS", "RRS"]]).set_index("Interaction")
    assert (ti.set_index("Interaction").loc[s1.index, s1.columns].values == s1.values).all()
    ti.to_csv(N / "inputs/MED4_1980_I.csv", index=False); ti.drop(columns=P4).to_csv(N / "inputs/MED4_1980_Q.csv", index=False)
    print("MED4 pred I", ti.shape, "Q", ti.drop(columns=P4).shape, ti.Label.value_counts().to_dict())
    (N / "stage2/ipsae_check.json").write_text(json.dumps(chk, indent=2))
    pd.set_option("display.width", 250)
    print(json.dumps(chk, indent=1)); print(va.round(5).to_string(index=False)); print()
    print(wd.sort_values("abs_diff", ascending=False).head(30).round(4).to_string(index=False) if len(wd) else "no differences")
    print(pd.DataFrame(scr).round(4).to_string(index=False))
    # distribution comparison of the added columns, yeast vs MED4 (same definitions both sides)
    cmp = pd.DataFrame({"YeRI_median": feats[P4 + Q8].median(), "MED4_median": ti[P4 + Q8].median(),
                        "YeRI_frac_zero": (feats[P4 + Q8] == 0).mean(), "MED4_frac_zero": (ti[P4 + Q8] == 0).mean()})
    cmp.to_csv(N / "stage2/added_columns_yeri_vs_med4.csv"); print(cmp.round(4).to_string())


if __name__ == "__main__":
    main()
