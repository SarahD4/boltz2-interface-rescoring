#!/usr/bin/env python
"""
summarise_pdockq.py  --  ADDED BY US, NOT IN THE REPO.

Phase 2: per-pair summaries of our per-sample pDockQ (phase2/pdockq_per_sample.csv, scripts/pdockq_folddock.py),
built exactly like the existing 25 features (rules established in check_summary_definitions.py against ipTM and
Ranking): Best = max over the 5 samples (identical to High), High = max, Low = min, Avg = mean,
SD = sample standard deviation (ddof = 1); rounded to 4 decimals as in the condition-08 table.
Also keeps our model_0 value (pDockQ_model0; model_0 = top-ranked sample in all 3,746 pairs).

Checks: 5 samples per pair, chains AB, representative atoms missing, zero-contact structures;
cross-check of our model_0 against Ashish's pDockQ for all 3,746 pairs; single-feature AUC of each summary;
Spearman with the ipTM summaries.

    <python> scripts/summarise_pdockq.py
Writes: phase2/pdockq_summaries.csv, phase2/pdockq_summary_screen.csv, phase2/pdockq_check.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

R = Path("/share/work/sarah/yeri_pdockq_20260930")
SUMS = ["Best", "Avg", "SD", "High", "Low"]


def main():
    per = pd.read_csv(R / "phase2/pdockq_per_sample.csv")
    lab = pd.read_csv(R / "inputs/YeRI_B_with_interface_scores.csv").set_index("Interaction")
    w = per.pivot(index="Interaction", columns="model", values="pDockQ").loc[lab.index]
    assert w.shape == (3746, 5) and w.notna().all().all()
    chk = dict(n_structures=len(per), chains=per.chains.value_counts().to_dict(),
               n_missing_rep_total=int(per.n_missing_rep.sum()), n_zero_contact=int((per.n_contacts == 0).sum()))
    s = pd.DataFrame({"Best_pDockQ": w.max(axis=1), "Avg_pDockQ": w.mean(axis=1), "SD_pDockQ": w.std(axis=1, ddof=1),
                      "High_pDockQ": w.max(axis=1), "Low_pDockQ": w.min(axis=1)}).round(4)
    s["pDockQ_model0"] = w[0].round(4)
    s.index.name = "Interaction"; s.to_csv(R / "phase2/pdockq_summaries.csv")

    d = (w[0] - lab.pDockQ).abs()
    chk["vs_ashish_model0"] = dict(n=len(d), n_within_5e5=int((d <= 5.01e-5).sum()), max_abs_diff=float(d.max()),
                                   spearman=float(spearmanr(w[0], lab.pDockQ)[0]))
    chk["vs_ashish_worst5"] = d.sort_values(ascending=False).head(5).round(6).to_dict()
    chk["n_pairs_model0_is_max"] = int((w[0] >= w.max(axis=1) - 1e-12).sum())
    (R / "phase2/pdockq_check.json").write_text(json.dumps(chk, indent=2))

    rows = []
    for c in list(s.columns) + ["pDockQ_ashish"]:
        v = lab.pDockQ if c == "pDockQ_ashish" else s[c]
        rows.append(dict(feature=c, auc=roc_auc_score(lab.Label, v), median=v.median(),
                         rho_Best_ipTM=spearmanr(v, lab.Best_ipTM)[0], rho_Avg_ipTM=spearmanr(v, lab.Avg_ipTM)[0],
                         rho_SD_ipTM=spearmanr(v, lab.SD_ipTM)[0], rho_pDockQ_ashish=spearmanr(v, lab.pDockQ)[0]))
    scr = pd.DataFrame(rows); scr.to_csv(R / "phase2/pdockq_summary_screen.csv", index=False)
    pd.set_option("display.width", 200)
    print(json.dumps(chk, indent=1)); print(scr.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
