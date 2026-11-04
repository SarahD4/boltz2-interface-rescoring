#!/usr/bin/env python
"""
analyse_stage3.py  --  ADDED BY US, NOT IN ANY REPO.  Stage 3 analysis (run with the xgb_env_repo_c python: it unpickles model.joblib).

YeRI B internal CV, seeds 7400-7499, paired by seed (same rows, same folds):
  A 25 | C28 25 + pDockQ, pDockQ2, LIS (Ashish, model_0) | C32 25 + pDockQ x5 + pDockQ2 + LIS (model_0) | Q27 25 + pDockQ2 + LIS (model_0)
  I 25 + pDockQ, pDockQ2, LIS x4 (37; this folder) | Q 25 + pDockQ2, LIS x4 (33; this folder)
YeRI -> MED4 transfer, seeds 3700-3799, paired by seed: A, P (med4_transfer_pdockq_20261002/runs/transfer_{A,P}), I, Q (this folder).
  Test sets: T1 1,084 + 896 (all pairs with structures), T2 = T1 minus 3 contaminated RRS, T3 heterodimers (813 + 893),
  M length-matched heterodimers (813 + 529; MED4 inputs/M_A_*). Length-reweighted AUC for T1-T3 as analyse_transfer.py.
MED4-internal CV rows (A, P, I, Q on S3 and M) are read from med4_transfer_pdockq_20261002/results/no_pdockq/ (not re-run).
Per seed: AUC, TP at FP <= 5/10/20 %; paired deltas mean +/- SD, seeds positive; ensemble AUC (mean probability over seeds).
Importance: permutation (repo feature_importance_perm.csv = on the YeRI training rows, 100-seed mean) and SHAP (seed-42 --shap
run, YeRI training rows), by feature and by family; and for the transfer models ON THE MED4 TEST ROWS (T3 and M): permutation
importance (sklearn, roc_auc, 5 repeats, saved model of each of the 100 seeds) and mean |SHAP| (seed-42 model, first calibrated
sub-model, as the repo does).
Writes results/{cv,transfer}_{per_seed,conditions,paired}.csv, importance_by_feature.csv, importance_shares.csv,
       transfer_importance_on_med4.csv
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score, roc_curve

N = Path("/share/work/sarah/yeri_5sample_interface_20261006"); Y = Path("/share/work/sarah/yeri_pdockq_20260930")
M = Path("/share/work/sarah/med4_transfer_pdockq_20261002"); OUT = N / "results"
sys.path.insert(0, str(M / "scripts"))
from analyse_med4_cv import length_weights  # noqa: E402

FPR = [0.05, 0.10, 0.20]; MET = ["auc", "auc_lenw", "TP_at_FPR5", "TP_at_FPR10", "TP_at_FPR20"]
CV = {"A": Y / "condA_25feat", "C28": Y / "condC28_lean", "C32": Y / "condC32_summaries", "Q27": Y / "condQ27_noPdockq",
      "I": N / "runs/Y_I", "Q": N / "runs/Y_Q"}
TR = {"A": M / "runs/transfer_A", "P": M / "runs/transfer_P", "I": N / "runs/T_I", "Q": N / "runs/T_Q"}
SHAP = {"A": Y / "phase1/seed42_A", "C28": Y / "phase1/seed42_C28", "C32": Y / "phase1/seed42_C32", "Q27": Y / "phase1/seed42_Q27",
        "I": N / "runs/seed42_Y_I", "Q": N / "runs/seed42_Y_Q"}
CV_CONTRASTS = [("I", "C32"), ("I", "C28"), ("I", "A"), ("Q", "I"), ("Q", "C32"), ("Q", "Q27"), ("Q", "A"), ("C32", "A"), ("C28", "A"), ("Q27", "A"), ("Q27", "C32")]
TR_CONTRASTS = [("I", "A"), ("I", "P"), ("Q", "A"), ("Q", "I"), ("Q", "P"), ("P", "A")]


def family(f):
    return "pDockQ2" if f.endswith("pDockQ2") else "LIS" if f.endswith("LIS") else "pDockQ" if f.endswith("pDockQ") else "25"


def seed_dirs(base, s0):
    ds = [d for l in ["hundred_seed_loop", "hundred_seed_loop_b"] for d in (base / l).glob("seed_*") if d.is_dir()]
    ds = sorted(ds, key=lambda d: int(d.name.split("_")[1]))
    assert [int(d.name.split("_")[1]) for d in ds] == list(range(s0, s0 + 100)), (base, len(ds))
    return ds


def score(y, p, sw=None):
    fpr, tpr, _ = roc_curve(y, p); npos = int(np.sum(y))
    r = dict(n=len(y), n_pos=npos, auc=roc_auc_score(y, p), auc_lenw=np.nan if sw is None else roc_auc_score(y, p, sample_weight=sw))
    r.update({f"TP_at_FPR{int(100 * b)}": tpr[fpr <= b].max() * npos for b in FPR})
    return r


def paired(ps, keys, contrasts, ens):
    pr = []
    for k in ps[keys].drop_duplicates().itertuples(index=False):
        sub = ps[(ps[keys] == pd.Series(k._asdict())).all(axis=1)]
        for a, b in contrasts:
            x, y = (sub[sub.feat == f].set_index("seed").sort_index() for f in [a, b])
            assert len(x) == 100 and list(x.index) == list(y.index)
            r = dict(**k._asdict(), contrast=f"{a} - {b}", ensemble_delta=ens[tuple(k) + (a,)] - ens[tuple(k) + (b,)])
            for m in MET:
                d = x[m] - y[m]; r[f"d_{m}_mean"], r[f"d_{m}_sd"] = d.mean(), d.std(ddof=1)
                if m.startswith("auc"):
                    r[f"{m}_seeds_positive"] = int((d > 0).sum()) if d.notna().all() else np.nan
            pr.append(r)
    return pd.DataFrame(pr)


def main():
    OUT.mkdir(exist_ok=True)
    pd.set_option("display.width", 280); pd.set_option("display.max_columns", 40)
    # ---------------- YeRI CV ----------------
    rows, ens, imp_rows = [], {}, []
    for f, base in CV.items():
        pp, im = [], []
        for d in seed_dirs(base, 7400):
            cv = pd.read_csv(d / "cv_predictions.csv").sort_values("RowID_train")
            rows.append(dict(org="YeRI", feat=f, seed=int(d.name.split("_")[1]), **score(cv.Label.values, cv.OOF_Prob.values)))
            pp.append(cv.set_index("Interaction").OOF_Prob)
            im.append(pd.read_csv(d / "feature_importance_perm.csv").set_index("feature")["importance_mean"])
        e = pd.concat(pp, axis=1).mean(axis=1); ens[("YeRI", f)] = roc_auc_score(cv.set_index("Interaction").Label.loc[e.index], e)
        m = pd.concat(im, axis=1).mean(axis=1)
        sh = pd.read_csv(SHAP[f] / "shap_mean_abs.csv").set_index("feature").mean_abs_shap if (SHAP[f] / "shap_mean_abs.csv").exists() else pd.Series(dtype=float)
        for ft, v in m.sort_values(ascending=False).items():
            imp_rows.append(dict(feat=f, feature=ft, family=family(ft), perm_mean=v, shap_seed42=sh.get(ft, np.nan)))
    ps = pd.DataFrame(rows); ps.to_csv(OUT / "cv_per_seed.csv", index=False)
    cond = ps.groupby(["org", "feat"], sort=False).agg(n=("n", "first"), n_pos=("n_pos", "first"), auc_mean=("auc", "mean"), auc_sd=("auc", "std"),
                                                       **{f"{m}_mean": (m, "mean") for m in MET[2:]})
    cond["ensemble_auc"] = pd.Series(ens); cond.to_csv(OUT / "cv_conditions.csv")
    pr = paired(ps, ["org"], CV_CONTRASTS, ens).drop(columns=["d_auc_lenw_mean", "d_auc_lenw_sd", "auc_lenw_seeds_positive"]); pr.to_csv(OUT / "cv_paired.csv", index=False)
    print("=== YeRI B internal CV (seeds 7400-7499) ==="); print(cond.round(4).to_string()); print(); print(pr.round(4).to_string(index=False)); print()
    imp = pd.DataFrame(imp_rows)
    imp["perm_rank"] = imp.groupby("feat").perm_mean.rank(ascending=False).astype(int)
    imp["shap_rank"] = imp.groupby("feat").shap_seed42.rank(ascending=False)
    imp.to_csv(OUT / "importance_by_feature.csv", index=False)
    sh_rows = []
    for f, g in imp.groupby("feat", sort=False):
        pm = g.perm_mean.clip(lower=0); r = dict(feat=f, n_features=len(g))
        for fam in ["25", "pDockQ", "pDockQ2", "LIS"]:
            r[f"perm_{fam}"] = pm[g.family == fam].sum() / pm.sum()
            r[f"shap_{fam}"] = g.shap_seed42[g.family == fam].sum() / g.shap_seed42.sum() if g.shap_seed42.notna().any() else np.nan
        sh_rows.append(r)
    shares = pd.DataFrame(sh_rows); shares.to_csv(OUT / "importance_shares.csv", index=False)
    print("importance shares by family (YeRI training rows)"); print(shares.round(3).to_string(index=False)); print()
    for f in ["I", "Q"]:
        g = imp[(imp.feat == f) & (imp.family != "25")].sort_values("perm_rank")
        print(f"added features in {f} (rank of {int((imp.feat == f).sum())}):"); print(g[["feature", "perm_mean", "perm_rank", "shap_seed42", "shap_rank"]].round(4).to_string(index=False))
        print("top 8:", imp[imp.feat == f].sort_values("perm_rank").head(8)[["feature", "perm_mean"]].round(4).values.tolist()); print()

    # ---------------- transfer ----------------
    sets = pd.read_csv(M / "inputs/pair_sets.csv").set_index("Interaction")
    T = {"T1": sets.index[sets.S1], "T2": sets.index[sets.S2], "T3": sets.index[sets.S3],
         "M": pd.Index(pd.concat([pd.read_csv(M / f"inputs/M_A_{s}.csv", usecols=["Interaction"]) for s in ["PRS", "RRS"]]).Interaction)}
    assert [len(T[t]) for t in T] == [1980, 1977, 1706, 1342] and T["M"].isin(T["T3"]).all()
    W = {}
    for t, s in [("T1", "S1"), ("T2", "S2"), ("T3", "S3")]:
        W[t], _ = length_weights(s, set(T[t][sets.loc[T[t], "Label"] == 0]))
    rows, ens = [], {}
    for f, base in TR.items():
        pp = []
        for d in seed_dirs(base, 3700):
            p = pd.read_csv(d / "predictions.csv", usecols=["Interaction", "Label", "Pred_Prob"]).set_index("Interaction")
            for t, idx in T.items():
                q = p.loc[idx]
                sw = np.where(q.Label == 0, q.index.map(W[t]), 1.0) if t in W else None
                rows.append(dict(test=t, feat=f, seed=int(d.name.split("_")[1]), **score(q.Label.values, q.Pred_Prob.values, sw)))
            pp.append(p.Pred_Prob)
        e = pd.concat(pp, axis=1).mean(axis=1)
        for t, idx in T.items():
            ens[(t, f)] = roc_auc_score(sets.Label.loc[idx], e.loc[idx])
    ts = pd.DataFrame(rows); ts.to_csv(OUT / "transfer_per_seed.csv", index=False)
    tc = ts.groupby(["test", "feat"], sort=False).agg(n=("n", "first"), n_pos=("n_pos", "first"), auc_mean=("auc", "mean"), auc_sd=("auc", "std"),
                                                      **{f"{m}_mean": (m, "mean") for m in MET[1:]})
    tc["ensemble_auc"] = pd.Series(ens); tc = tc.sort_index(level=0, sort_remaining=False); tc.to_csv(OUT / "transfer_conditions.csv")
    tp = paired(ts, ["test"], TR_CONTRASTS, ens); tp.to_csv(OUT / "transfer_paired.csv", index=False)
    print("=== YeRI -> MED4 transfer (seeds 3700-3799) ==="); print(tc.round(4).to_string()); print(); print(tp.round(4).to_string(index=False)); print()

    # ---------------- transfer models on the MED4 test rows ----------------
    ti_rows = []
    for f in ["I", "Q"]:
        X = pd.read_csv(N / f"inputs/MED4_1980_{f}.csv").set_index("Interaction")
        for t in ["T3", "M"]:
            Xt = X.loc[T[t]]; acc = []
            for d in seed_dirs(TR[f], 3700):
                mdl = joblib.load(d / "model.joblib"); fc = mdl["feature_cols"]
                r = permutation_importance(mdl["pipeline"], Xt[fc], Xt.Label.values, n_repeats=5, random_state=0, scoring="roc_auc")
                acc.append(pd.Series(r.importances_mean, index=fc))
            pm = pd.concat(acc, axis=1)
            mdl = joblib.load(N / f"runs/seed42_Y_{f}/model.joblib"); pipe = mdl["pipeline"]; fc = mdl["feature_cols"]
            import shap
            xgb = pipe.named_steps["clf"].calibrated_classifiers_[0].base_estimator
            sv = shap.TreeExplainer(xgb)(pipe.named_steps["pre"].transform(Xt[fc]))
            sh = pd.Series(np.abs(sv.values).mean(axis=0), index=fc)
            for ft in fc:
                ti_rows.append(dict(feat=f, test=t, feature=ft, family=family(ft), perm_on_med4_mean=pm.loc[ft].mean(), perm_on_med4_sd=pm.loc[ft].std(ddof=1),
                                    perm_seeds_positive=int((pm.loc[ft] > 0).sum()), shap_on_med4_seed42=sh[ft]))
    ti = pd.DataFrame(ti_rows)
    ti["perm_rank"] = ti.groupby(["feat", "test"]).perm_on_med4_mean.rank(ascending=False).astype(int)
    ti["shap_rank"] = ti.groupby(["feat", "test"]).shap_on_med4_seed42.rank(ascending=False).astype(int)
    ti.to_csv(OUT / "transfer_importance_on_med4.csv", index=False)
    print("=== transfer models evaluated on MED4 rows: importance ===")
    for (f, t), g in ti.groupby(["feat", "test"], sort=False):
        pm = g.perm_on_med4_mean.clip(lower=0)
        print(f"{f} on {t}: family shares perm", {k: round(float(pm[g.family == k].sum() / pm.sum()), 3) for k in ["25", "pDockQ", "pDockQ2", "LIS"] if (g.family == k).any()},
              "| SHAP", {k: round(float(g.shap_on_med4_seed42[g.family == k].sum() / g.shap_on_med4_seed42.sum()), 3) for k in ["25", "pDockQ", "pDockQ2", "LIS"] if (g.family == k).any()})
        print(g[g.family != "25"].sort_values("perm_rank")[["feature", "perm_on_med4_mean", "perm_on_med4_sd", "perm_seeds_positive", "perm_rank", "shap_on_med4_seed42", "shap_rank"]].round(4).to_string(index=False))
        print("top 6 by permutation:", g.sort_values("perm_rank").head(6)[["feature", "perm_on_med4_mean"]].round(4).values.tolist()); print()

    # ---------------- MED4-internal CV (other session's results, read only) ----------------
    np_dir = M / "results/no_pdockq"
    print("=== MED4-internal CV (read from med4_transfer_pdockq_20261002/results/no_pdockq; not re-run) ===")
    c = pd.read_csv(np_dir / "conditions.csv"); print(c[c.org == "MED4"].round(4).to_string(index=False)); print()
    p = pd.read_csv(np_dir / "paired.csv"); print(p[p.org == "MED4"].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
