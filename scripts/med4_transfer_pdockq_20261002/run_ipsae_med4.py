#!/usr/bin/env python
"""
run_ipsae_med4.py  --  ADDED BY US, NOT IN ANY REPO.

Stage 2 item 1: Dunbrack's ipsae.py (reference copy, UNCHANGED:
/share/work/sarah/yeri_pdockq_20260930/reference/ipsae_DunbrackLab_6174cf9.py, DunbrackLab/IPSAE commit 6174cf9e)
on every MED4 Boltz sample: one process per sample,
    python ipsae.py <pae_npz> <cif> 10 10
ipsae.py writes its outputs next to the CIF it is given and finds plddt_*.npz / confidence_*.json by replacing
"pae" in the PAE path, so each pair gets a work folder ipsae_work/<pair>/ of symlinks to the four source files
(nothing is written to /share/work/sarah/Boltz). Cutoffs: PAE 10 A, distance 10 A (Dunbrack's standard). Only the
ipSAE variants depend on them: LIS uses its own fixed PAE < 12 A, pDockQ / pDockQ2 a fixed 8 A distance.
Parsed: the chain-pair "max" row of <cif stem>_10_10.txt (symmetric value; LIS there is the mean of the two
directions, pDockQ2 the max, pDockQ the A->B value): ipSAE, ipSAE_d0chn, ipSAE_d0dom, ipTM_af, pDockQ, pDockQ2, LIS,
n0res, n0chn, n0dom, nres1, nres2.

    <qt_env python> scripts/run_ipsae_med4.py --pairs <csv with Interaction> --models 0 1 2 3 4 --out <csv> --workers N
"""
import argparse
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import pandas as pd

R = Path("/share/work/sarah/med4_transfer_pdockq_20261002")
B = Path("/share/work/sarah/Boltz")
IPSAE = Path("/share/work/sarah/yeri_pdockq_20260930/reference/ipsae_DunbrackLab_6174cf9.py")
WORK = R / "ipsae_work"
COLS = ["ipSAE", "ipSAE_d0chn", "ipSAE_d0dom", "ipTM_af", "ipTM_d0chn", "pDockQ", "pDockQ2", "LIS",
        "n0res", "n0chn", "n0dom", "d0res", "d0chn", "d0dom", "nres1", "nres2", "dist1", "dist2"]


def links(setname, pair):
    w = WORK / pair; w.mkdir(parents=True, exist_ok=True)
    for m in range(5):
        for pre, ext in [("", "cif"), ("pae_", "npz"), ("plddt_", "npz"), ("confidence_", "json")]:
            name = f"{pre}{pair}_model_{m}.{ext}"
            if not (w / name).exists():
                (w / name).symlink_to(B / setname / pair / name)


def run(job):
    pair, m = job
    w = WORK / pair
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, str(IPSAE), str(w / f"pae_{pair}_model_{m}.npz"), str(w / f"{pair}_model_{m}.cif"),
                        "10", "10"], capture_output=True, text=True)
    dt = time.perf_counter() - t0
    out = dict(Interaction=pair, model=m, returncode=p.returncode, t_s=dt, stderr=p.stderr.strip()[-300:])
    txt = w / f"{pair}_model_{m}_10_10.txt"
    if p.returncode == 0 and txt.exists():
        rows = [l.split() for l in txt.read_text().splitlines() if l.split()[:1] in (["A"], ["B"])]
        mx = [r for r in rows if r[4] == "max"]
        out["n_max_rows"] = len(mx)
        if mx:
            out.update({c: float(v) for c, v in zip(COLS, mx[0][5:5 + len(COLS)])})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", required=True); ap.add_argument("--models", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--out", required=True); ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    inv = pd.read_csv(R / "inventory/med4_pair_inventory.csv").set_index("pair")
    pairs = pd.read_csv(a.pairs).Interaction.tolist()
    assert (inv.loc[pairs, "cif_ok"] == 5).all() and (inv.loc[pairs, "pae_ok"] == 5).all()
    for p in pairs:
        links(inv.loc[p, "set"], p)
    jobs = [(p, m) for p in pairs for m in a.models]
    t0 = time.perf_counter()
    with Pool(a.workers) as pool:
        rows = pool.map(run, jobs, chunksize=1)
    wall = time.perf_counter() - t0
    out = pd.DataFrame(rows); out.to_csv(a.out, index=False)
    print(f"{len(out)} samples, {a.workers} worker(s), wall {wall:.1f} s ({wall / len(out):.3f} s/sample); "
          f"per-sample median {out.t_s.median():.2f} s, max {out.t_s.max():.2f} s; failures {int((out.returncode != 0).sum())}, "
          f"samples without a max row {int(out.get('n_max_rows', pd.Series(0)).fillna(0).eq(0).sum())}")


if __name__ == "__main__":
    main()
