#!/usr/bin/env python
"""
score_rrs.py  --  ADDED BY US, NOT IN ANY REPO.  pDockQ, pDockQ2 and LIS per sample for ALL 1,084 MED4 RRS pairs, from the verified
local copy structures/MED4_RRS (never from the external drive). Same tools and settings as every other set, both UNCHANGED:
  pDockQ         yeri_pdockq_20260930/scripts/pdockq_folddock.py (sha256 595553da...), structure folder redirected to structures_links/
  pDockQ2, LIS   Dunbrack ipsae.py (yeri_pdockq_20260930/reference/ipsae_DunbrackLab_6174cf9.py, sha256 10cf9b08...),
                 python ipsae.py <pae_npz> <cif> 10 10 (PAE 10 A, distance 10 A), chain-pair "max" row, one process per sample, 1 thread.
ipsae.py writes next to its CIF, so each pair gets ipsae_work/<pair>/ with symlinks to the CIF, pae npz, native plddt npz and
confidence JSON. Guard: ipsae.py finds plddt / confidence by str.replace("pae", ...) on the whole path (asserted).
    <qt_env python> scripts/score_rrs.py --what {links,pdockq,ipsae} --out csv --workers N
"""
import argparse
import importlib.util
import os
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import pandas as pd

N = Path("/share/work/sarah/med4_complete_20261008"); SRC = N / "structures/MED4_RRS"
IPSAE = Path("/share/work/sarah/yeri_pdockq_20260930/reference/ipsae_DunbrackLab_6174cf9.py")
FOLDDOCK = Path("/share/work/sarah/yeri_pdockq_20260930/scripts/pdockq_folddock.py")
LINKS = N / "structures_links"; WORK = N / "ipsae_work"
COLS = ["ipSAE", "ipSAE_d0chn", "ipSAE_d0dom", "ipTM_af", "ipTM_d0chn", "pDockQ", "pDockQ2", "LIS",
        "n0res", "n0chn", "n0dom", "d0res", "d0chn", "d0dom", "nres1", "nres2", "dist1", "dist2"]
ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")


def links(p):
    w = WORK / p; w.mkdir(parents=True, exist_ok=True)
    for m in range(5):
        for pre, ext in [("", "cif"), ("pae_", "npz"), ("plddt_", "npz"), ("confidence_", "json")]:
            name = f"{pre}{p}_model_{m}.{ext}"
            assert (SRC / p / name).stat().st_size > 0
            if not (w / name).exists():
                (w / name).symlink_to(SRC / p / name)
        f = LINKS / f"{p}_model_{m}.cif"
        if not f.exists():
            f.symlink_to(SRC / p / f"{p}_model_{m}.cif")


def run(job):
    p, m = job
    w = WORK / p; pae = str(w / f"pae_{p}_model_{m}.npz")
    assert pae.count("pae") == 1 and os.path.exists(pae.replace("pae", "plddt")) and os.path.exists(pae.replace("pae", "confidence").replace(".npz", ".json")), pae
    t0 = time.perf_counter()
    q = subprocess.run([sys.executable, str(IPSAE), pae, str(w / f"{p}_model_{m}.cif"), "10", "10"], capture_output=True, text=True, env=ENV)
    out = dict(Interaction=p, model=m, returncode=q.returncode, t_s=time.perf_counter() - t0, stderr=q.stderr.strip()[-300:])
    txt = w / f"{p}_model_{m}_10_10.txt"
    if q.returncode == 0 and txt.exists():
        rows = [l.split() for l in txt.read_text().splitlines() if l.split()[:1] in (["A"], ["B"])]
        mx = [r for r in rows if r[4] == "max"]
        out["n_max_rows"] = len(mx)
        if mx:
            out.update({c: float(v) for c, v in zip(COLS, mx[0][5:5 + len(COLS)])})
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--what", required=True, choices=["links", "pdockq", "ipsae"]); ap.add_argument("--out"); ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args(); pairs = sorted(d.name for d in SRC.iterdir() if d.is_dir()); assert len(pairs) == 1084
    t0 = time.perf_counter()
    if a.what == "links":
        LINKS.mkdir(exist_ok=True)
        with Pool(a.workers) as pool:
            pool.map(links, pairs, chunksize=20)
        print(f"links for {len(pairs)} pairs in {time.perf_counter() - t0:.1f} s")
    elif a.what == "pdockq":
        spec = importlib.util.spec_from_file_location("pdockq_folddock", FOLDDOCK); mod = importlib.util.module_from_spec(spec)
        sys.modules["pdockq_folddock"] = mod; spec.loader.exec_module(mod); mod.S = LINKS
        tmp = Path(a.out).with_suffix(".pairs.csv"); pd.DataFrame({"Interaction": pairs}).to_csv(tmp, index=False)
        sys.argv = [str(FOLDDOCK), "--pairs", str(tmp), "--models", "0", "1", "2", "3", "4", "--out", a.out, "--workers", str(a.workers)]; mod.main(); tmp.unlink()
    else:
        with Pool(a.workers) as pool:
            rows = pool.map(run, [(p, m) for p in pairs for m in range(5)], chunksize=1)
        wall = time.perf_counter() - t0; out = pd.DataFrame(rows); out.to_csv(a.out, index=False)
        print(f"{len(out)} samples, {a.workers} worker(s), wall {wall:.1f} s ({wall / len(out):.3f} s/sample); failures {int((out.returncode != 0).sum())}, "
              f"samples without a max row {int(out.get('n_max_rows', pd.Series(0)).fillna(0).eq(0).sum())}")


if __name__ == "__main__":
    main()
