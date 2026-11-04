#!/usr/bin/env python
"""
build_tables.py  --  ADDED BY US, NOT IN ANY REPO.  MED4 tables on the COMPLETE sets (1,084 PRS + 1,084 RRS).
 - RRS, 25 features: recomputed from structures/MED4_RRS (confidence JSONs + whole-matrix float32 PAE mean; Best = High = max,
   PAE Best = Low = min, Avg, SD ddof 1, 4 decimals) and compared with the existing 2,168-row table. Run with the qt_env python:
   a float32 mean depends on the numpy build in its last bits; with xgb_env (numpy 2.5) 33 pairs differ by 0.0001 in a PAE column.
   The tables written here always carry the EXISTING 25 values, so this only affects the check.
   (xgb_runs/yeri_inputs/MED4_1084_pred_with_truth.csv) for all 1,084.
 - RRS, pDockQ / pDockQ2 / LIS: Best / Avg / SD / Low over the 5 samples (same function as MED4 before, YeRI and AtTFIN1) from
   scores/{pdockq,ipsae}_per_sample_rrs.csv; the 896 pairs scored before are compared with the earlier per-sample values.
 - PRS: unchanged; 25 from the existing table, added columns from med4_transfer_pdockq_20261002/{pdockq,ipsae}/*_summaries.csv (read only).
 - duplicates / self-pairs on the full sets, and the two test sets:
     T1 = 1,084 PRS + 1,084 RRS = 2,168
     T3 = 813 heterodimer PRS + 1,081 clean heterodimer RRS (1,084 minus the 2 RRS self-pairs and the RRS copy of the pair in both sets)
 Writes inputs/MED4_2168_I.csv (test table, row order of the existing table), inputs/MED4_test_sets.csv,
        inputs/cv_{T1,T3}_{A,P,I,Q}_{PRS,RRS}.csv, scores/*_summaries_rrs.csv, stage/table_checks.json
"""
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

N = Path("/share/work/sarah/med4_complete_20261008"); M = Path("/share/work/sarah/med4_transfer_pdockq_20261002"); SRC = N / "structures/MED4_RRS"
SUMS = ["Best", "Avg", "SD", "Low"]
P4 = [f"{s}_pDockQ" for s in SUMS]; Q8 = [f"{s}_{k}" for k in ["pDockQ2", "LIS"] for s in SUMS]


def summarise(per, col):
    w = per.pivot(index="Interaction", columns="model", values=col)
    assert w.shape[1] == 5 and w.notna().all().all(), col
    return pd.DataFrame({f"Best_{col}": w.max(axis=1), f"Avg_{col}": w.mean(axis=1), f"SD_{col}": w.std(axis=1, ddof=1), f"Low_{col}": w.min(axis=1)}).round(4)


def f25(p):
    v = {k: [] for k in ["ipTM", "pTM", "Ranking", "pLDDT", "PAE"]}; r = dict(Interaction=p)
    for m in range(5):
        j = json.loads((SRC / p / f"confidence_{p}_model_{m}.json").read_text()); a = np.load(SRC / p / f"pae_{p}_model_{m}.npz")["pae"]
        v["ipTM"].append(j["iptm"]); v["pTM"].append(j["ptm"]); v["Ranking"].append(j["confidence_score"]); v["pLDDT"].append(100 * j["complex_plddt"]); v["PAE"].append(float(a.mean()))
    for k, x in v.items():
        x = np.array(x); r[f"Best_{k}"] = x.min() if k == "PAE" else x.max(); r[f"Avg_{k}"] = x.mean(); r[f"SD_{k}"] = x.std(ddof=1); r[f"High_{k}"] = x.max(); r[f"Low_{k}"] = x.min()
    r["n_res"] = a.shape[0]
    return r


def main():
    (N / "stage").mkdir(exist_ok=True); chk = {}
    t = pd.read_csv("/share/work/sarah/xgb_runs/yeri_inputs/MED4_1084_pred_with_truth.csv"); feat = [c for c in t.columns if c not in ("Interaction", "Label")]
    assert len(t) == 2168 and len(feat) == 25 and t.Interaction.is_unique and (t.Label == 1).sum() == 1084
    prs, rrs = t[t.Label == 1].reset_index(drop=True), t[t.Label == 0].reset_index(drop=True)
    pairs = sorted(d.name for d in SRC.iterdir() if d.is_dir()); assert set(pairs) == set(rrs.Interaction)
    with Pool(8) as p:
        new = pd.DataFrame(p.map(f25, pairs, chunksize=10)).set_index("Interaction")
    d = (new[feat].round(4).loc[rrs.Interaction].values - rrs[feat].values); d = pd.DataFrame(np.abs(d), index=rrs.Interaction, columns=feat)
    chk["rrs_25_vs_existing_table"] = dict(pairs=len(d), columns=25, max_abs_diff=float(d.max().max()), pairs_all_25_identical=int((d.max(axis=1) == 0).sum()), pairs_within_1e4=int((d.max(axis=1) <= 1.0001e-4).sum()))
    # added columns
    pq = pd.read_csv(N / "scores/pdockq_per_sample_rrs.csv"); ip = pd.read_csv(N / "scores/ipsae_per_sample_rrs.csv")
    assert len(pq) == len(ip) == 5420 and (ip.returncode == 0).all() and (ip.n_max_rows >= 1).all()
    m = pq.merge(ip, on=["Interaction", "model"], suffixes=("_fd", ""))
    chk["scores"] = dict(samples=len(ip), ipsae_failures=int((ip.returncode != 0).sum()), chains=pq.chains.value_counts().to_dict(), zero_contact_structures=int((pq.n_contacts == 0).sum()),
                         ipsae_pDockQ_vs_folddock_max_abs_diff=float((m.pDockQ - m.pDockQ_fd).abs().max()), residues_equal_pae_side=bool((pq.groupby("Interaction").apply(lambda g: g.len1.iloc[0] + g.len2.iloc[0]) == new.n_res).all()))
    oq = pd.read_csv(M / "pdockq/pdockq_per_sample.csv"); oi = pd.read_csv(M / "ipsae/ipsae_per_sample.csv")
    a = pq.merge(oq, on=["Interaction", "model"], suffixes=("", "_old")); b = ip.merge(oi, on=["Interaction", "model"], suffixes=("", "_old"))
    chk["rrs_896_vs_earlier_per_sample"] = dict(samples=len(a), pDockQ_max_abs_diff=float((a.pDockQ - a.pDockQ_old).abs().max()), pDockQ2_max_abs_diff=float((b.pDockQ2 - b.pDockQ2_old).abs().max()),
                                                LIS_max_abs_diff=float((b.LIS - b.LIS_old).abs().max()), ipSAE_max_abs_diff=float((b.ipSAE - b.ipSAE_old).abs().max()))
    rs = pd.concat([summarise(pq, "pDockQ"), summarise(ip, "pDockQ2"), summarise(ip, "LIS")], axis=1); rs.to_csv(N / "scores/interface_summaries_rrs.csv")
    ps = pd.concat([pd.read_csv(M / "pdockq/pdockq_summaries.csv").set_index("Interaction"), pd.read_csv(M / "ipsae/ipsae_summaries.csv").set_index("Interaction")], axis=1)[P4 + Q8]
    assert prs.Interaction.isin(ps.index).all() and not set(prs.Interaction) & set(rrs.Interaction)
    add = pd.concat([ps.loc[prs.Interaction], rs.loc[rrs.Interaction, P4 + Q8]])
    full = t.join(add, on="Interaction"); assert full.notna().all().all() and len(full) == 2168
    ref = list(pd.read_csv("/share/work/sarah/yeri_5sample_interface_20261006/inputs/MED4_1980_I.csv", nrows=1).columns); assert list(full.columns) == ref
    old = pd.read_csv("/share/work/sarah/yeri_5sample_interface_20261006/inputs/MED4_1980_I.csv").set_index("Interaction")
    chk["rows_shared_with_the_1980_table_identical"] = int((full.set_index("Interaction").loc[old.index, old.columns].values == old.values).all(axis=1).sum())
    full.to_csv(N / "inputs/MED4_2168_I.csv", index=False)
    # sets
    ida = full.Interaction.str.split("_").str[2]; idb = full.Interaction.str.split("_").str[3]; key = pd.Series(["|".join(sorted(x)) for x in zip(ida, idb)], index=full.index)
    homo = (ida == idb); P, R = full.Label == 1, full.Label == 0
    both = set(key[P]) & set(key[R])
    chk["sets"] = dict(prs=int(P.sum()), rrs=int(R.sum()), prs_homodimers=int((homo & P).sum()), rrs_self_pairs=full.Interaction[homo & R].tolist(), pairs_in_both_sets=sorted(both),
                       rrs_copy_of_shared_pair=full.Interaction[R & key.isin(both)].tolist(), duplicate_pairs_within_prs=int(key[P].duplicated().sum()), duplicate_pairs_within_rrs=int(key[R].duplicated().sum()))
    T1 = pd.Series(True, index=full.index); T3 = (P & ~homo) | (R & ~homo & ~key.isin(both))
    chk["T1"] = dict(prs=int((T1 & P).sum()), rrs=int((T1 & R).sum()), total=int(T1.sum())); chk["T3"] = dict(prs=int((T3 & P).sum()), rrs=int((T3 & R).sum()), total=int(T3.sum()))
    assert chk["T1"] == dict(prs=1084, rrs=1084, total=2168) and chk["T3"] == dict(prs=813, rrs=1081, total=1894), chk
    pd.DataFrame({"Interaction": full.Interaction, "Label": full.Label, "T1": T1, "T3": T3, "homodimer": homo}).to_csv(N / "inputs/MED4_test_sets.csv", index=False)
    FS = {"A": [], "P": P4, "I": P4 + Q8, "Q": Q8}
    for tn, mask in [("T1", T1), ("T3", T3)]:
        for f, extra in FS.items():
            for side, lab in [("PRS", 1), ("RRS", 0)]:
                out = full.loc[mask & (full.Label == lab), ["Interaction", "Label"] + feat + extra]; out.to_csv(N / f"inputs/cv_{tn}_{f}_{side}.csv", index=False)
    (N / "stage/table_checks.json").write_text(json.dumps(chk, indent=2)); print(json.dumps(chk, indent=1))
    L = pd.DataFrame({"combined": pq.groupby("Interaction").apply(lambda g: g.len1.iloc[0] + g.len2.iloc[0])}); L.to_csv(N / "stage/rrs_combined_length.csv")


if __name__ == "__main__":
    main()
