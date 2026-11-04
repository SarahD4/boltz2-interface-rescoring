#!/usr/bin/env python
"""
build_transfer_inputs.py  --  ADDED BY US, NOT IN ANY REPO.

Stage 3: train on YeRI B (YeRI_PRS + YeRI_RRS_train, with PAE; 3,746 pairs), test on MED4. pDockQ only, because the
YeRI side has no PAE (README). Feature sets:
  A  the 25: training = the original condition-08/09 tables (no copy); test = the original MED4 table of run 09
     (xgb_runs/yeri_inputs/MED4_1084_pred_with_truth.csv, 2,168 rows) so that run 09 (0.6554) can be checked exactly
  P  25 + Best/Avg/SD/Low_pDockQ (High dropped: equals Best by construction). YeRI values: our FoldDock summaries
     (yeri_pdockq_20260930/phase2/pdockq_summaries.csv); MED4 values: pdockq/pdockq_summaries.csv. Test = the 1,980
     MED4 pairs with structures.
A's predictions for the 1,980 are a subset of its 2,168 predictions (the final model is trained on YeRI only and scores
each test row independently), so A and P are compared on the same 1,980 pairs.

    <python> scripts/build_transfer_inputs.py
Writes: inputs/transfer_P_{PRS,RRS}.csv, inputs/transfer_P_pred_MED4_1980.csv
"""
from pathlib import Path

import pandas as pd

R = Path("/share/work/sarah/med4_transfer_pdockq_20261002")
Y = Path("/share/work/sarah/xgb_runs/yeri_inputs_with_PAE")
P4 = [f"{s}_pDockQ" for s in ["Best", "Avg", "SD", "Low"]]


def main():
    ys = pd.read_csv("/share/work/sarah/yeri_pdockq_20260930/phase2/pdockq_summaries.csv").set_index("Interaction")[P4]
    for side, f in [("PRS", "YeRI_PRS.csv"), ("RRS", "YeRI_RRS_train.csv")]:
        o = pd.read_csv(Y / f)
        out = o.join(ys, on="Interaction"); assert out[P4].notna().all().all() and len(out) == len(o)
        out.to_csv(R / f"inputs/transfer_P_{side}.csv", index=False)
        print(side, out.shape)
    t = pd.read_csv("/share/work/sarah/xgb_runs/yeri_inputs/MED4_1084_pred_with_truth.csv")
    ms = pd.read_csv(R / "pdockq/pdockq_summaries.csv").set_index("Interaction")[P4]
    # the 25 in the test table must equal the MED4 training tables used for the internal CV
    src = pd.concat([pd.read_csv(f"/share/work/sarah/xgb_runs/med4_inputs/MED4_{s}_train.csv") for s in ["PRS", "RRS"]]).set_index("Interaction")
    f25 = [c for c in src.columns if c != "Label"]
    assert (t.set_index("Interaction").loc[src.index, f25].values == src[f25].values).all()
    p = t[t.Interaction.isin(ms.index)].join(ms, on="Interaction")
    assert len(p) == 1980 and p[P4].notna().all().all()
    p.to_csv(R / "inputs/transfer_P_pred_MED4_1980.csv", index=False)
    print("pred", p.shape, p.Label.value_counts().to_dict())


if __name__ == "__main__":
    main()
