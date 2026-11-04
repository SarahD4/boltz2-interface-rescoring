#!/usr/bin/env python
"""
run_pdockq_med4.py  --  ADDED BY US, NOT IN ANY REPO.

Runs /share/work/sarah/yeri_pdockq_20260930/scripts/pdockq_folddock.py UNCHANGED (sha256 recorded in the README)
on the MED4 Boltz structures. That script reads <S>/<pair>_model_k.cif with S hard-coded to the yeast download;
MED4 stores <set>/<pair>/<pair>_model_k.cif. This wrapper only points the module-level S at
structures_links/ (symlinks to the MED4 CIFs, made by make_links below; nothing written to the source dirs)
and then calls the script's own main() with the same command-line arguments.

    <qt_env python> scripts/run_pdockq_med4.py --make_links            # build structures_links/
    <qt_env python> scripts/run_pdockq_med4.py --pairs .. --models 0 1 2 3 4 --out .. --workers N
"""
import importlib.util
import sys
from pathlib import Path

import pandas as pd

R = Path("/share/work/sarah/med4_transfer_pdockq_20261002")
B = Path("/share/work/sarah/Boltz")
LINKS = R / "structures_links"
SCRIPT = Path("/share/work/sarah/yeri_pdockq_20260930/scripts/pdockq_folddock.py")


def make_links():
    inv = pd.read_csv(R / "inventory/med4_pair_inventory.csv")
    ok = inv[inv.cif_ok == 5]
    assert ok.pair.is_unique, "pair ids repeat across PRS/RRS"
    LINKS.mkdir(exist_ok=True)
    n = 0
    for s, p in zip(ok.set, ok.pair):
        for m in range(5):
            dst = LINKS / f"{p}_model_{m}.cif"
            if not dst.exists():
                dst.symlink_to(B / s / p / f"{p}_model_{m}.cif")
            n += 1
    print(f"{n} links for {len(ok)} pairs ({ok.groupby('set').size().to_dict()})")


def main():
    if "--make_links" in sys.argv:
        return make_links()
    spec = importlib.util.spec_from_file_location("pdockq_folddock", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["pdockq_folddock"] = mod  # so multiprocessing can pickle mod.score by name (--workers > 1)
    spec.loader.exec_module(mod)
    mod.S = LINKS  # the only change: where the CIFs are read from (forked workers inherit it)
    mod.main()


if __name__ == "__main__":
    main()
