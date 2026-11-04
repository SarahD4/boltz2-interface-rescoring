#!/usr/bin/env python
"""
med4_plddt_equivalence.py  --  ADDED BY US, NOT IN ANY REPO.  Does the plddt-from-CIF workaround change ipsae.py's output?
40 MED4 samples (20 PRS + 20 RRS pairs, random_state 20261007, one random model each): ipsae.py (unchanged) run twice in
our own work folders (symlinks to /share/work/sarah/Boltz, nothing written there) - "native": Boltz's plddt npz linked;
"cif": plddt npz written from the CIF CA B-factors / 100 exactly as scripts/run_ipsae_yeri.py does. All three output
files (.txt, _byres.txt, .pml) are compared byte for byte after removing the work-folder path.
"""
import os
import subprocess
import sys
from pathlib import Path

import gemmi
import numpy as np
import pandas as pd

N = Path("/share/work/sarah/yeri_5sample_interface_20261006"); B = Path("/share/work/sarah/Boltz")
IPSAE = Path("/share/work/sarah/yeri_pdockq_20260930/reference/ipsae_DunbrackLab_6174cf9.py")
ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
inv = pd.read_csv("/share/work/sarah/med4_transfer_pdockq_20261002/inventory/med4_pair_inventory.csv")
inv = inv[(inv.cif_ok == 5) & (inv.pae_ok == 5)]
pick = pd.concat([inv[inv.set == s].sample(20, random_state=20261007) for s in ["MED4_PRS", "MED4_RRS"]])
rng = np.random.default_rng(20261007); rows = []
for r in pick.itertuples():
    p, m = r.pair, int(rng.integers(5)); src = B / r.set / p; res = {}
    nat = np.load(src / f"plddt_{p}_model_{m}.npz")["plddt"]
    st = gemmi.read_structure(str(src / f"{p}_model_{m}.cif"))
    cif = np.array([x["CA"][0].b_iso for ch in st[0] for x in ch], dtype=np.float32) / 100.0
    for mode in ["native", "cif"]:
        w = N / "stage2/med4_plddt_test" / mode / p; w.mkdir(parents=True, exist_ok=True)
        for name in [f"{p}_model_{m}.cif", f"pae_{p}_model_{m}.npz", f"confidence_{p}_model_{m}.json"]:
            if not (w / name).exists(): (w / name).symlink_to(src / name)
        pl = w / f"plddt_{p}_model_{m}.npz"
        if not pl.exists():
            pl.symlink_to(src / pl.name) if mode == "native" else np.savez_compressed(pl, plddt=cif)
        pae = str(w / f"pae_{p}_model_{m}.npz")
        assert pae.count("pae") == 1 and os.path.exists(pae.replace("pae", "plddt")), pae
        q = subprocess.run([sys.executable, str(IPSAE), str(w / f"pae_{p}_model_{m}.npz"), str(w / f"{p}_model_{m}.cif"), "10", "10"],
                           capture_output=True, text=True, env=ENV)
        assert q.returncode == 0, q.stderr
        res[mode] = {suf: (w / f"{p}_model_{m}_10_10{suf}").read_text().replace(f"/{mode}/", "/X/") for suf in [".txt", "_byres.txt", ".pml"]}
    mx = lambda t: [l.split() for l in t.splitlines() if l.split()[:1] in (["A"], ["B"]) and l.split()[4] == "max"][0]
    a, b = mx(res["native"][".txt"]), mx(res["cif"][".txt"])
    rows.append(dict(set=r.set, pair=p, model=m, n_res=len(cif), plddt_max_abs_diff=float(np.abs(nat - cif).max()),
                     txt_identical=res["native"][".txt"] == res["cif"][".txt"], byres_identical=res["native"]["_byres.txt"] == res["cif"]["_byres.txt"],
                     pml_identical=res["native"][".pml"] == res["cif"][".pml"], pDockQ_native=float(a[10]), pDockQ_cif=float(b[10]),
                     pDockQ2_native=float(a[11]), pDockQ2_cif=float(b[11]), LIS_native=float(a[12]), LIS_cif=float(b[12]),
                     ipSAE_native=float(a[5]), ipSAE_cif=float(b[5])))
o = pd.DataFrame(rows); o.to_csv(N / "stage2/med4_plddt_equivalence.csv", index=False)
print(f"{len(o)} MED4 samples: native vs CIF-derived plddt array max |diff| {o.plddt_max_abs_diff.max():.2e} (fraction units)")
print("identical output files: .txt", int(o.txt_identical.sum()), "| _byres.txt", int(o.byres_identical.sum()), "| .pml", int(o.pml_identical.sum()), "of", len(o))
for c in ["pDockQ", "pDockQ2", "LIS", "ipSAE"]:
    print(f"  {c}: max |native - cif| {(o[c + '_native'] - o[c + '_cif']).abs().max():.4f}; range {o[c + '_native'].min():.4f}-{o[c + '_native'].max():.4f}")
print(o[~(o.txt_identical & o.byres_identical)][["pair", "model", "plddt_max_abs_diff", "pDockQ_native", "pDockQ_cif", "pDockQ2_native", "pDockQ2_cif"]].to_string())
