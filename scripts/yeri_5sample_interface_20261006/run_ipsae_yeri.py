#!/usr/bin/env python
"""
run_ipsae_yeri.py  --  ADDED BY US, NOT IN ANY REPO.  YeRI counterpart of med4_transfer_pdockq_20261002/scripts/run_ipsae_med4.py.

Dunbrack's ipsae.py (reference copy, UNCHANGED: yeri_pdockq_20260930/reference/ipsae_DunbrackLab_6174cf9.py) on YeRI B
Boltz samples, one process per sample:  python ipsae.py <pae_npz> <cif> 10 10   (PAE 10 A, distance 10 A, as for MED4).
Work folder ipsae_work/<pair>/ holds symlinks to the CIF and confidence JSON (yeast handover) and to the PAE npz
(/share/work/akj4/yeast_pae_export_20261006, read-only; nothing is written there).
DIFFERENCE FROM MED4: the export has no plddt_*.npz. ipsae.py silently uses pLDDT = 0 when that file is absent (its
pDockQ and pDockQ2 are then wrong), so unless --no-plddt is given a plddt_<pair>_model_k.npz is written INTO THE WORK
FOLDER from the CIF B-factors (CA atom per residue, / 100; key "plddt", float32), the same quantity Boltz writes.
Parsing of the chain-pair "max" row is identical to the MED4 runner.
    <qt_env python> scripts/run_ipsae_yeri.py --pairs <csv with Interaction> --models 0 1 2 3 4 --out <csv> --workers N [--work DIR]
Run under taskset; BLAS/OpenMP threads of every ipsae.py process are capped at 1 here.
"""
import argparse
import os
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import gemmi
import numpy as np
import pandas as pd

N = Path("/share/work/sarah/yeri_5sample_interface_20261006")
E = Path("/share/work/akj4/yeast_pae_export_20261006/yeast_allsets")
S = Path("/share/work/sarah/yeast_boltz_complete_20260918(1)/yeast_handover_20260918/yeast_boltz_20260918/structures")
IPSAE = Path("/share/work/sarah/yeri_pdockq_20260930/reference/ipsae_DunbrackLab_6174cf9.py")
COLS = ["ipSAE", "ipSAE_d0chn", "ipSAE_d0dom", "ipTM_af", "ipTM_d0chn", "pDockQ", "pDockQ2", "LIS",
        "n0res", "n0chn", "n0dom", "d0res", "d0chn", "d0dom", "nres1", "nres2", "dist1", "dist2"]
ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1",
           VECLIB_MAXIMUM_THREADS="1")
WORK = None; PLDDT = True


def links(pair):
    w = WORK / pair; w.mkdir(parents=True, exist_ok=True)
    for m in range(5):
        for name, src in [(f"{pair}_model_{m}.cif", S), (f"confidence_{pair}_model_{m}.json", S), (f"pae_{pair}_model_{m}.npz", E / pair)]:
            assert (src / name).is_file(), src / name
            if not (w / name).exists():
                (w / name).symlink_to(src / name)
        pl = w / f"plddt_{pair}_model_{m}.npz"
        if PLDDT and not pl.exists():
            st = gemmi.read_structure(str(S / f"{pair}_model_{m}.cif"))
            b = np.array([res["CA"][0].b_iso for ch in st[0] for res in ch], dtype=np.float32) / 100.0
            np.savez_compressed(pl, plddt=b)


def run(job):
    pair, m = job
    w = WORK / pair
    pae = str(w / f"pae_{pair}_model_{m}.npz")
    # ipsae.py derives the plddt / confidence paths with str.replace("pae", ...) on the WHOLE path: any other "pae" in it
    # (e.g. a folder name) makes it miss both files and silently use pLDDT = 0 and ipTM = 0.
    assert pae.count("pae") == 1, f'"pae" occurs more than once in {pae}'
    assert not PLDDT or os.path.exists(pae.replace("pae", "plddt")), pae
    assert os.path.exists(pae.replace("pae", "confidence").replace(".npz", ".json")), pae
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, str(IPSAE), str(w / f"pae_{pair}_model_{m}.npz"), str(w / f"{pair}_model_{m}.cif"),
                        "10", "10"], capture_output=True, text=True, env=ENV)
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
    global WORK, PLDDT
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", required=True); ap.add_argument("--models", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--out", required=True); ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--work", default=str(N / "ipsae_work")); ap.add_argument("--no-plddt", action="store_true")
    a = ap.parse_args()
    WORK = Path(a.work); PLDDT = not a.no_plddt
    pairs = pd.read_csv(a.pairs).Interaction.tolist()
    t0 = time.perf_counter()
    with Pool(a.workers) as pool:
        pool.map(links, pairs, chunksize=10)
    tl = time.perf_counter() - t0
    jobs = [(p, m) for p in pairs for m in a.models]
    t0 = time.perf_counter()
    with Pool(a.workers) as pool:
        rows = pool.map(run, jobs, chunksize=1)
    wall = time.perf_counter() - t0
    out = pd.DataFrame(rows); out.to_csv(a.out, index=False)
    print(f"links+plddt {tl:.1f} s; {len(out)} samples, {a.workers} worker(s), wall {wall:.1f} s ({wall / len(out):.3f} s/sample); "
          f"per-sample median {out.t_s.median():.2f} s, max {out.t_s.max():.2f} s; failures {int((out.returncode != 0).sum())}, "
          f"samples without a max row {int(out.get('n_max_rows', pd.Series(0)).fillna(0).eq(0).sum())}")


if __name__ == "__main__":
    main()
