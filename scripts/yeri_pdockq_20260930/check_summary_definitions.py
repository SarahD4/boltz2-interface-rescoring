#!/usr/bin/env python
"""
check_summary_definitions.py  --  ADDED BY US, NOT IN THE REPO.

Phase 2: how were the existing Best/Avg/SD/High/Low summaries of the 25 features built from the 5 Boltz
samples? Recomputes ipTM and Ranking (= confidence_score) per sample from the confidence JSONs and tests,
against the condition-08 table values (rounded to 4 decimals), which rule reproduces each column:
  Best  = max over samples | value of model_0 | value of the sample with the highest confidence_score
  High  = max;  Low = min;  Avg = mean;  SD = std with ddof 0 | ddof 1
so the new pDockQ summaries are built the same way. Read-only on the structures directory.

    <python> scripts/check_summary_definitions.py
Writes: phase2/summary_definition_check.csv
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

R = Path("/share/work/sarah/yeri_pdockq_20260930")
S = Path("/share/work/sarah/yeast_boltz_complete_20260918(1)/yeast_handover_20260918/yeast_boltz_20260918/structures")


def main():
    lab = pd.read_csv(R / "inputs/YeRI_B_with_interface_scores.csv").set_index("Interaction")
    rows = []
    for p in lab.index:
        for m in range(5):
            j = json.load(open(S / f"confidence_{p}_model_{m}.json"))
            rows.append(dict(Interaction=p, model=m, ipTM=j["iptm"], Ranking=j["confidence_score"]))
    per = pd.DataFrame(rows)
    res = []
    for k in ["ipTM", "Ranking"]:
        w = per.pivot(index="Interaction", columns="model", values=k).loc[lab.index]
        rk = per.pivot(index="Interaction", columns="model", values="Ranking").loc[lab.index]
        top = w.values[np.arange(len(w)), rk.values.argmax(1)]
        cands = {"Best": {"max": w.max(1), "model_0": w[0], "top_ranked": pd.Series(top, index=w.index)},
                 "High": {"max": w.max(1)}, "Low": {"min": w.min(1)}, "Avg": {"mean": w.mean(1)},
                 "SD": {"ddof0": w.std(1, ddof=0), "ddof1": w.std(1, ddof=1)}}
        for s, cc in cands.items():
            for nm, v in cc.items():
                diff = (v - lab[f"{s}_{k}"]).abs()
                res.append(dict(feature=f"{s}_{k}", rule=nm, n_match_5e5=int((diff <= 5.01e-5).sum()), of=len(diff),
                                max_abs_diff=diff.max()))
    res = pd.DataFrame(res); res.to_csv(R / "phase2/summary_definition_check.csv", index=False)
    print(res.to_string(index=False))
    print("model_0 is the top-ranked sample in", int((per.pivot(index="Interaction", columns="model", values="Ranking")
                                                      .values.argmax(1) == 0).sum()), "of", lab.shape[0], "pairs")


if __name__ == "__main__":
    main()
