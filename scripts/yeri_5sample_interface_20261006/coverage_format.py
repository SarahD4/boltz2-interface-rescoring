#!/usr/bin/env python
"""
coverage_format.py  --  ADDED BY US, NOT IN ANY REPO.  Stage 1 items 1-2 (read-only on the PAE export).
Coverage of the 3,746 labelled YeRI B pairs in /share/work/akj4/yeast_pae_export_20261006 (which run directory,
how many pae_*_model_k.npz), and the npz layout (keys, shape, dtype, range, symmetry) of every labelled sample
against the CIF token count, with a MED4 reference sample for comparison.
    <qt_env python> scripts/coverage_format.py
"""
import zipfile
from multiprocessing import Pool
from pathlib import Path

import gemmi
import numpy as np
import pandas as pd

E = Path("/share/work/akj4/yeast_pae_export_20261006")
S = Path("/share/work/sarah/yeast_boltz_complete_20260918(1)/yeast_handover_20260918/yeast_boltz_20260918/structures")
N = Path("/share/work/sarah/yeri_5sample_interface_20261006")
RUNS = ["yeast_xval", "yeast_allsets", "yeast_short"]


def ncif(pair, m):
    st = gemmi.read_structure(str(S / f"{pair}_model_{m}.cif"))
    return [len(ch) for ch in st[0]]


def check(job):
    pair, run = job
    rows = []
    for m in range(5):
        f = E / run / pair / f"pae_{pair}_model_{m}.npz"
        r = dict(Interaction=pair, run=run, model=m, size=f.stat().st_size, mtime=f.stat().st_mtime)
        try:
            z = np.load(f)
            r["keys"] = ",".join(z.files)
            a = z["pae"]
            L = ncif(pair, m)
            r.update(shape0=a.shape[0], shape1=a.shape[1], ndim=a.ndim, dtype=str(a.dtype), n_cif=sum(L), lenA=L[0],
                     n_chains=len(L), amin=float(a.min()), amax=float(a.max()), diag_max=float(np.abs(np.diag(a)).max()),
                     nan=int(np.isnan(a).sum()), asym=float(np.abs(a - a.T).mean()),
                     inter_mean=float((a[:L[0], L[0]:].mean() + a[L[0]:, :L[0]].mean()) / 2), all_mean=float(a.mean()))
        except Exception as e:
            r["error"] = repr(e)[:200]
        rows.append(r)
    return rows


if __name__ == "__main__":
    pairs = pd.read_csv("/share/work/sarah/yeri_pdockq_20260930/phase2/all_pairs_3746.csv")
    inv = []
    for run in RUNS:
        for d in (E / run).iterdir():
            fs = [x.name for x in d.iterdir()]
            inv.append(dict(Interaction=d.name, run=run, n_pae=sum(f == f"pae_{d.name}_model_{m}.npz" for f in fs for m in range(5)),
                            n_files=len(fs)))
    inv = pd.DataFrame(inv); inv.to_csv(N / "stage1/export_inventory.csv", index=False)
    print("export pair dirs per run:", inv.groupby("run").size().to_dict(), "| files", int(inv.n_files.sum()),
          "| dirs with != 5 pae:", int((inv.n_pae != 5).sum()), "| dirs with extra files:", int((inv.n_files != inv.n_pae).sum()))
    print("pair names in >1 run:", int(inv.Interaction.duplicated().sum()))
    m = pairs.merge(inv, on="Interaction", how="left")
    cov = m.groupby("Interaction").agg(Label=("Label", "first"), n_runs=("run", "count"), runs=("run", lambda s: ";".join(s.dropna())),
                                       n_pae=("n_pae", "max")).reset_index()
    cov.to_csv(N / "stage1/coverage_3746.csv", index=False)
    print("labelled pairs:", len(cov), "| with 5 PAE:", int((cov.n_pae == 5).sum()), "| missing:", int(cov.n_pae.isna().sum()),
          "| fewer than 5:", int((cov.n_pae < 5).sum()), "| in >1 run:", int((cov.n_runs > 1).sum()))
    print(cov.groupby(["runs", "Label"]).size().unstack(fill_value=0))
    print("missing / short:", cov[cov.n_pae.isna() | (cov.n_pae < 5)].to_string() if (cov.n_pae.fillna(0) < 5).any() else "none")
    jobs = [(r.Interaction, r.run) for r in m.dropna(subset=["run"]).itertuples()]
    with Pool(8) as p:
        res = [x for rows in p.map(check, jobs, chunksize=20) for x in rows]
    f = pd.DataFrame(res); f.to_csv(N / "stage1/format_per_sample.csv", index=False)
    print("\nsamples checked:", len(f), "| errors:", int(f.get("error", pd.Series(dtype=object)).notna().sum()))
    print("keys:", f["keys"].value_counts().to_dict(), "| dtype:", f["dtype"].value_counts().to_dict(), "| ndim:", f["ndim"].value_counts().to_dict())
    print("square:", int((f.shape0 == f.shape1).sum()), "| shape == CIF residues:", int((f.shape0 == f.n_cif).sum()),
          "| 2 chains:", int((f.n_chains == 2).sum()), "| NaN samples:", int((f.nan > 0).sum()))
    print(f[["amin", "amax", "diag_max", "asym", "all_mean", "inter_mean"]].describe().loc[["min", "50%", "max"]].round(4))
    bad = f[(f.shape0 != f.n_cif) | (f.shape0 != f.shape1)]
    print("shape mismatches:", bad[["Interaction", "run", "model", "shape0", "shape1", "n_cif"]].to_string() if len(bad) else "none")
    # MED4 reference
    mp = Path("/share/work/sarah/Boltz/MED4_PRS"); d = sorted(mp.iterdir())[10]
    z = np.load(d / f"pae_{d.name}_model_0.npz"); a = z["pae"]
    print(f"\nMED4 ref {d.name}: keys {z.files} shape {a.shape} dtype {a.dtype} min {a.min():.4f} max {a.max():.4f} "
          f"diag max {np.abs(np.diag(a)).max():.4f} zip members {zipfile.ZipFile(d / f'pae_{d.name}_model_0.npz').namelist()}")
    y = jobs[0]; yf = E / y[1] / y[0] / f"pae_{y[0]}_model_0.npz"
    print("YeRI zip members", zipfile.ZipFile(yf).namelist(), [(i.compress_type, i.file_size) for i in zipfile.ZipFile(yf).infolist()])
