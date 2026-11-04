#!/usr/bin/env python
"""
build_med4_inputs.py  --  ADDED BY US, NOT IN ANY REPO.

Stage 2 (MED4-internal CV) training tables. Source tables are read, never modified; output goes to inputs/.
Per-pair summaries over the 5 Boltz samples, built like the 25 features (Best = max for these higher-is-better
scores, Avg = mean, SD = ddof 1, Low = min; High dropped because it equals Best by construction), 4 decimals:
  pDockQ            our FoldDock pDockQ (pdockq/pdockq_per_sample.csv, pdockq_folddock.py unchanged)
  pDockQ2, LIS      Dunbrack ipsae.py, chain-pair "max" row (ipsae/ipsae_per_sample.csv)
25 Boltz features: /share/work/sarah/xgb_runs/med4_inputs/MED4_{PRS,RRS}_train.csv (the tables of the 0.7116 run).

Feature sets   A  the 25
               P  25 + Best/Avg/SD/Low_pDockQ                                         (29)
               I  25 + Best/Avg/SD/Low of pDockQ, pDockQ2, LIS                         (37)
Pair sets      S1 1,084 PRS + the 896 RRS with structures                              (1,980)
               S2 S1 minus the RRS copy of CAE18498-CAP16339 (pair_1073; the pair is also PRS pair_0846, kept as a
                  positive) and the two RRS self-pairs pair_0408_CAE19815_CAE19815, pair_1006_CAX37115_CAX37115 (1,977)
               S3 S2 heterodimers only: 813 PRS + 893 RRS                               (1,706)

    <python> scripts/build_med4_inputs.py
Writes: pdockq/pdockq_summaries.csv, ipsae/ipsae_summaries.csv, inputs/S{1,2,3}_{A,P,I}_{PRS,RRS}.csv,
        inputs/pair_sets.csv (every MED4 pair with its membership in S1/S2/S3)
"""
from pathlib import Path

import pandas as pd

R = Path("/share/work/sarah/med4_transfer_pdockq_20261002")
SRC = Path("/share/work/sarah/xgb_runs/med4_inputs")
CONTAM_RRS = ["pair_1073_CAE18498_CAP16339", "pair_0408_CAE19815_CAE19815", "pair_1006_CAX37115_CAX37115"]
SUMS = ["Best", "Avg", "SD", "Low"]


def summarise(per, col):
    w = per.pivot(index="Interaction", columns="model", values=col)
    assert w.shape[1] == 5 and w.notna().all().all(), col
    return pd.DataFrame({f"Best_{col}": w.max(axis=1), f"Avg_{col}": w.mean(axis=1),
                         f"SD_{col}": w.std(axis=1, ddof=1), f"Low_{col}": w.min(axis=1)}).round(4)


def main():
    pq = summarise(pd.read_csv(R / "pdockq/pdockq_per_sample.csv"), "pDockQ"); pq.to_csv(R / "pdockq/pdockq_summaries.csv")
    ip = pd.read_csv(R / "ipsae/ipsae_per_sample.csv")
    assert (ip.returncode == 0).all() and (ip.n_max_rows >= 1).all() and len(ip) == 9900
    ips = pd.concat([summarise(ip, "pDockQ2"), summarise(ip, "LIS")], axis=1); ips.to_csv(R / "ipsae/ipsae_summaries.csv")
    feats = pd.concat([pq, ips], axis=1)
    P4 = [f"{s}_pDockQ" for s in SUMS]
    I12 = P4 + [f"{s}_{k}" for k in ["pDockQ2", "LIS"] for s in SUMS]
    FS = {"A": [], "P": P4, "I": I12}

    prs, rrs = pd.read_csv(SRC / "MED4_PRS_train.csv"), pd.read_csv(SRC / "MED4_RRS_train.csv")
    f25 = [c for c in prs.columns if c not in ("Interaction", "Label")]
    assert len(f25) == 25 and list(rrs.columns) == list(prs.columns)
    homo = lambda s: s.str.split("_").str[2] == s.str.split("_").str[3]
    has = set(feats.index)
    sets = {
        "S1": (prs.Interaction.isin(has), rrs.Interaction.isin(has)),
        "S2": (prs.Interaction.isin(has), rrs.Interaction.isin(has) & ~rrs.Interaction.isin(CONTAM_RRS)),
        "S3": (prs.Interaction.isin(has) & ~homo(prs.Interaction),
               rrs.Interaction.isin(has) & ~rrs.Interaction.isin(CONTAM_RRS) & ~homo(rrs.Interaction)),
    }
    memb = pd.concat([prs[["Interaction", "Label"]], rrs[["Interaction", "Label"]]], ignore_index=True)
    for s, (mp, mr) in sets.items():
        memb[s] = pd.concat([mp, mr], ignore_index=True).values
        for f, extra in FS.items():
            for side, d, m in [("PRS", prs, mp), ("RRS", rrs, mr)]:
                out = d.loc[m, ["Interaction", "Label"] + f25].join(feats[extra], on="Interaction")
                assert out.notna().all().all()
                out.to_csv(R / f"inputs/{s}_{f}_{side}.csv", index=False)
        print(f"{s}: PRS {int(mp.sum())}, RRS {int(mr.sum())}; features A 25, P {25 + len(P4)}, I {25 + len(I12)}")
    memb.to_csv(R / "inputs/pair_sets.csv", index=False)


if __name__ == "__main__":
    main()
