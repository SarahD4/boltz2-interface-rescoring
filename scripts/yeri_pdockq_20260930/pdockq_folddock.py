#!/usr/bin/env python
"""
pdockq_folddock.py  --  ADDED BY US, NOT IN THE REPO.

Phase 2: our own pDockQ, one value per Boltz diffusion sample (structure), reimplementing the FoldDock
reference (ElofssonLab/FoldDock src/pdockq.py, commit 9a1a26ced4f6b8b9bc65a7ac76999118c292b80d, copied to
reference/pdockq_FoldDock_9a1a26c.py) with an mmCIF reader instead of its fixed-column PDB reader:
  representative atom  CB, CA for GLY                                   (reference line 45)
  pLDDT                B-factor of that atom (Boltz CIFs: 0-100 scale)   (lines 48, 51)
  contacts             all inter-chain atom pairs with distance <= 8 A   (lines 79, 129)
  avg_if_plddt         mean pLDDT over the unique contacting residues of both chains   (line 86)
  x                    avg_if_plddt * log10(n_contacts)                  (line 89)
  pDockQ               0.724 / (1 + exp(-0.052 (x - 152.611))) + 0.018; 0 if no contact   (lines 81-82, 90)
Inter-chain distances via scipy cdist on the chain1 x chain2 block only (the reference builds the full
(L1+L2)^2 matrix; same numbers, less memory). Residues with neither CB nor (GLY) CA are skipped, as in the
reference, and counted (n_missing_rep). Parser: gemmi.read_structure (first model, chains in file order;
exactly 2 chains required). Reads structures only; writes nothing next to them.

    <python> scripts/pdockq_folddock.py --pairs <csv with column Interaction> --models 0 1 2 3 4 \
        --out <csv> [--workers N]
Per-structure output: Interaction, model, chains, len1, len2, n_missing_rep, n_contacts, n_if_res1,
n_if_res2, avg_if_plddt, x, pDockQ, t_parse_s, t_calc_s, t_total_s
"""
import argparse
import math
import time
from multiprocessing import Pool
from pathlib import Path

import gemmi
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

S = Path("/share/work/sarah/yeast_boltz_complete_20260918(1)/yeast_handover_20260918/yeast_boltz_20260918/structures")
T = 8.0


def rep_atoms(chain):
    xyz, pl, miss = [], [], 0
    for res in chain:
        name = "CA" if res.name == "GLY" else "CB"
        a = res.find_atom(name, "*")
        if a is None:
            miss += 1
            continue
        xyz.append((a.pos.x, a.pos.y, a.pos.z)); pl.append(a.b_iso)
    return np.array(xyz), np.array(pl), miss


def score(job):
    pair, model = job
    t0 = time.perf_counter()
    st = gemmi.read_structure(str(S / f"{pair}_model_{model}.cif"))
    chains = list(st[0])
    assert len(chains) == 2, (pair, model, len(chains))
    (c1, p1, m1), (c2, p2, m2) = rep_atoms(chains[0]), rep_atoms(chains[1])
    t1 = time.perf_counter()
    contacts = np.argwhere(cdist(c1, c2) <= T)
    n = contacts.shape[0]
    if n < 1:
        avg, x, pdq, i1, i2 = np.nan, 0.0, 0.0, 0, 0
    else:
        u1, u2 = np.unique(contacts[:, 0]), np.unique(contacts[:, 1])
        i1, i2 = len(u1), len(u2)
        avg = float(np.average(np.concatenate([p1[u1], p2[u2]])))
        x = avg * math.log10(n)
        pdq = 0.724 / (1 + math.exp(-0.052 * (x - 152.611))) + 0.018
    t2 = time.perf_counter()
    return dict(Interaction=pair, model=model, chains="".join(c.name for c in chains), len1=len(c1), len2=len(c2),
                n_missing_rep=m1 + m2, n_contacts=n, n_if_res1=i1, n_if_res2=i2, avg_if_plddt=avg, x=x, pDockQ=pdq,
                t_parse_s=t1 - t0, t_calc_s=t2 - t1, t_total_s=t2 - t0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", required=True); ap.add_argument("--models", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--out", required=True); ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    pairs = pd.read_csv(a.pairs).Interaction.tolist()
    jobs = [(p, m) for p in pairs for m in a.models]
    t0 = time.perf_counter()
    if a.workers == 1:
        rows = [score(j) for j in jobs]
    else:
        with Pool(a.workers) as pool:
            rows = pool.map(score, jobs, chunksize=8)
    wall = time.perf_counter() - t0
    out = pd.DataFrame(rows); out.to_csv(a.out, index=False)
    print(f"gemmi {gemmi.__version__}; {len(out)} structures, {a.workers} worker(s), wall {wall:.2f} s "
          f"({wall / len(out):.4f} s/structure); per-structure t_total median {out.t_total_s.median():.4f} s, "
          f"max {out.t_total_s.max():.4f} s; parse share {out.t_parse_s.sum() / out.t_total_s.sum():.0%}")


if __name__ == "__main__":
    main()
