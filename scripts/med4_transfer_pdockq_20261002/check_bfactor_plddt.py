#!/usr/bin/env python
"""
check_bfactor_plddt.py  --  ADDED BY US, NOT IN ANY REPO.

Stage 1 item 2: is per-residue pLDDT in the CIF B-factor column for the MED4 Boltz structures, as for yeast?
Independent reference: Boltz's own plddt_<pair>_model_k.npz (per-token pLDDT, 0-1). For 40 random samples
(20 PRS, 20 complete RRS; random_state 20261002), per residue: B-factor of the CB (CA for GLY) atom = the value
pdockq_folddock.py reads, the spread of B-factors within the residue, and |B - 100 * npz pLDDT|.
Also compares the atom_site column layout and chain naming with a yeast CIF.

    <qt_env python> scripts/check_bfactor_plddt.py
Writes: inventory/bfactor_plddt_check.csv, inventory/bfactor_plddt_check.json
"""
import json
from pathlib import Path

import gemmi
import numpy as np
import pandas as pd

B = Path("/share/work/sarah/Boltz")
OUT = Path("/share/work/sarah/med4_transfer_pdockq_20261002/inventory")
YEAST = Path("/share/work/sarah/yeast_boltz_complete_20260918(1)/yeast_handover_20260918/yeast_boltz_20260918/structures/"
             "pair_0002_YGR113W_YOR158W_model_0.cif")


def atom_site_cols(path):
    return [t for t in gemmi.cif.read(str(path)).sole_block().find_mmcif_category("_atom_site.").tags]


def main():
    inv = pd.read_csv(OUT / "med4_pair_inventory.csv")
    ok = inv[inv.cif_ok == 5]
    pick = pd.concat([g.sample(20, random_state=20261002) for _, g in ok.groupby("set")])
    rng = np.random.default_rng(20261002)
    rows = []
    for s, p in zip(pick.set, pick.pair):
        m = int(rng.integers(0, 5))
        cif = B / s / p / f"{p}_model_{m}.cif"
        st = gemmi.read_structure(str(cif))
        rep, spread = [], []
        for ch in st[0]:
            for res in ch:
                a = res.find_atom("CA" if res.name == "GLY" else "CB", "*") or res.find_atom("CA", "*")
                rep.append(a.b_iso)
                bs = [x.b_iso for x in res]
                spread.append(max(bs) - min(bs))
        npz = np.load(B / s / p / f"plddt_{p}_model_{m}.npz")
        ref = 100 * np.asarray(npz[npz.files[0]], dtype=float).ravel()
        rep = np.array(rep)
        n_ok = len(ref) == len(rep)
        rows.append(dict(set=s, pair=p, model=m, chains="".join(c.name for c in st[0]), n_res=len(rep), n_npz=len(ref),
                         lengths_match=n_ok, b_min=rep.min(), b_max=rep.max(),
                         max_within_residue_spread=max(spread),
                         max_abs_diff_vs_npz=float(np.abs(rep - ref).max()) if n_ok else np.nan,
                         same_atom_site_cols_as_yeast=atom_site_cols(cif) == atom_site_cols(YEAST)))
    t = pd.DataFrame(rows); t.to_csv(OUT / "bfactor_plddt_check.csv", index=False)
    summ = dict(n=len(t), chains=t.chains.value_counts().to_dict(), lengths_match=int(t.lengths_match.sum()),
                b_range=[float(t.b_min.min()), float(t.b_max.max())],
                max_within_residue_spread=float(t.max_within_residue_spread.max()),
                max_abs_diff_vs_npz=float(t.max_abs_diff_vs_npz.max()),
                same_atom_site_cols_as_yeast=int(t.same_atom_site_cols_as_yeast.sum()))
    (OUT / "bfactor_plddt_check.json").write_text(json.dumps(summ, indent=2))
    print(json.dumps(summ, indent=1)); print(t.describe().round(3).to_string())


if __name__ == "__main__":
    main()
