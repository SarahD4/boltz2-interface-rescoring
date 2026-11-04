#!/usr/bin/env python
"""
duplicate_pairs.py  --  ADDED BY US, NOT IN ANY REPO.  Leakage check on the 3,746 labelled YeRI B pairs.
Duplicate protein pairs, order-independent (A-B == B-A), by (1) the ORF names in the pair ID, (2) the handover's
orf_a/orf_b and orf_a_all/orf_b_all (aliases), (3) the actual sequences: chain sequences read from each pair's
model_0 CIF, so the same protein under a different ID is caught. Also reports duplicates between the 3,746 and nothing else.
"""
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

import gemmi
import pandas as pd

N = Path("/share/work/sarah/yeri_5sample_interface_20261006"); Y = Path("/share/work/sarah/yeri_pdockq_20260930")
H = Path("/share/work/sarah/yeast_boltz_complete_20260918(1)/yeast_handover_20260918/yeast_boltz_20260918")


def seqs(p):
    st = gemmi.read_structure(str(H / "structures" / f"{p}_model_0.cif"))
    return [gemmi.one_letter_code([r.name for r in ch]) for ch in st[0]]


if __name__ == "__main__":
    d = pd.read_csv(Y / "phase2/all_pairs_3746.csv")
    s = pd.read_csv(H / "results/summary_ipsae.csv").set_index("pair_id")
    assert d.Interaction.is_unique and d.Interaction.isin(s.index).all()
    d["id_a"] = d.Interaction.str.split("_").str[2]; d["id_b"] = d.Interaction.str.split("_").str[3]
    for c in ["orf_a", "orf_b", "orf_a_all", "orf_b_all", "id_ambiguous", "is_homo", "set_name", "label", "len_a", "len_b"]:
        d[c] = s.loc[d.Interaction, c].values
    with Pool(8) as p:
        sq = p.map(seqs, d.Interaction, chunksize=50)
    d["seq_a"] = [x[0] for x in sq]; d["seq_b"] = [x[1] for x in sq]
    print("rows", len(d), "| label == handover label:", int((d.Label == d.label).sum()), "| set_name:", d.set_name.value_counts().to_dict())
    print("ID in pair name == orf_a/orf_b:", int(((d.id_a == d.orf_a) & (d.id_b == d.orf_b)).sum()),
          "| CIF chain lengths == len_a/len_b:", int(((d.seq_a.str.len() == d.len_a) & (d.seq_b.str.len() == d.len_b)).sum()),
          "| id_ambiguous:", int(d.id_ambiguous.sum()), "| homodimers by ID:", int((d.orf_a == d.orf_b).sum()), "by sequence:", int((d.seq_a == d.seq_b).sum()))
    key = lambda a, b: ["|".join(sorted(t)) for t in zip(a, b)]
    d["k_id"] = key(d.id_a, d.id_b); d["k_orf"] = key(d.orf_a, d.orf_b); d["k_seq"] = key(d.seq_a, d.seq_b)
    for k, name in [("k_id", "ORF names in the pair ID"), ("k_orf", "handover orf_a/orf_b"), ("k_seq", "chain sequences")]:
        g = d[d.duplicated(k, keep=False)]
        print(f"duplicate unordered pairs by {name}: {g[k].nunique()} groups, {len(g)} rows"
              + (f" | groups with both labels: {int((g.groupby(k).Label.nunique() > 1).sum())}" if len(g) else ""))
    # alias-level: any shared alias on both sides
    al = lambda x: set(str(x).replace(",", ";").replace("|", ";").split(";"))
    A = [(al(a), al(b)) for a, b in zip(d.orf_a_all, d.orf_b_all)]
    idx = {}
    for i, (a, b) in enumerate(A):
        for x in a:
            for y in b:
                idx.setdefault("|".join(sorted((x, y))), set()).add(i)
    ag = {k: v for k, v in idx.items() if len(v) > 1}
    print("duplicate unordered pairs by any alias combination (orf_a_all x orf_b_all):", len({frozenset(v) for v in ag.values()}), "groups")
    g = d[d.duplicated("k_seq", keep=False)].sort_values("k_seq")
    g.drop(columns=["seq_a", "seq_b", "k_seq"]).to_csv(N / "stage2/duplicate_pairs_by_sequence.csv", index=False)
    if len(g):
        print(g[["Interaction", "Label", "set_name", "orf_a", "orf_b", "len_a", "len_b"]].to_string())
    # same protein under different IDs (identical sequence, different ORF name), anywhere in the set
    pr = pd.concat([d[["orf_a", "seq_a"]].set_axis(["orf", "seq"], axis=1), d[["orf_b", "seq_b"]].set_axis(["orf", "seq"], axis=1)]).drop_duplicates()
    print("distinct ORF names:", pr.orf.nunique(), "| distinct sequences:", pr.seq.nunique(),
          "| sequences carried by >1 ORF name:", int((pr.groupby("seq").orf.nunique() > 1).sum()),
          "| ORF names with >1 sequence:", int((pr.groupby("orf").seq.nunique() > 1).sum()))
    m = pr.groupby("seq").orf.apply(lambda x: ";".join(sorted(x)))
    m = m[m.str.contains(";")]
    print("identical-sequence ORF groups:", m.tolist()[:40])
