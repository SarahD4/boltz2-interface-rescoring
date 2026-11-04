#!/usr/bin/env python
"""
analyse.py  --  ADDED BY US, NOT IN ANY REPO.  Results on the COMPLETE MED4 sets. From saved outputs only.
Sets:  T1 = 1,084 PRS + 1,084 RRS = 2,168;  T3 = 813 heterodimer PRS + 1,081 clean heterodimer RRS = 1,894.
Feature sets: A = 25; P = 25 + pDockQ x4; I = 25 + pDockQ, pDockQ2, LIS x4 (37); Q = I without pDockQ (33).
  MED4 internal CV (seeds 7000-7099): cv_{T1,T3}_{A,P,I,Q}; per seed from the pooled OOF predictions
  YeRI -> MED4 (seeds 3700-3799): Y2M_{A,P,I,Q};  AtTFIN1 -> MED4: A2M_{A,I,Q}; per seed from predictions.csv on T1 and T3
Per seed: AUC, TP at FP <= 5 / 10 / 20 %. Per condition: mean, SD, range, ensemble AUC (mean probability per pair over the 100
seeds). Paired by seed within a block: every condition vs A, plus I - P and Q - I. No length reweighting (README).
Importance: internal CV = repo output (permutation on the training rows, 100-seed mean; SHAP of the seed-42 run).
Transfers = measured ON THE MED4 TEST ROWS: permutation (saved model of each of the 100 seeds, 5 repeats) and SHAP (seed-42 model).
Run with the xgb_env_repo_c python.  Writes results/*.csv, results/shap_values_seed42.npz
"""
import sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score, roc_curve

N = Path("/share/work/sarah/med4_complete_20261008"); OUT = N / "results"
FPR = [0.05, 0.10, 0.20]; MET = ["auc", "TP_at_FPR5", "TP_at_FPR10", "TP_at_FPR20"]
CV = {t: ["A", "P", "I", "Q"] for t in ["T3", "T1"]}; TR = {"Y2M": ["A", "P", "I", "Q"], "A2M": ["A", "I", "Q"]}
BLOCK = {"cv": "MED4 internal CV", "Y2M": "YeRI -> MED4", "A2M": "AtTFIN1 -> MED4"}


def family(f):
    for k in ["pDockQ2", "LIS", "pDockQ"]:
        if f.endswith("_" + k):
            return k
    return "25"


def seed_dirs(name, s0):
    ds = sorted([d for d in (N / "runs" / name).glob("loop_*/seed_*") if d.is_dir()], key=lambda d: int(d.name.split("_")[1]))
    assert [int(d.name.split("_")[1]) for d in ds] == list(range(s0, s0 + 100)), (name, len(ds))
    return ds


def score(y, p):
    fpr, tpr, _ = roc_curve(y, p); npos = int(np.sum(y)); r = dict(n=len(y), n_pos=npos, n_neg=int(len(y) - npos), auc=roc_auc_score(y, p))
    r.update({f"TP_at_FPR{int(100 * b)}": tpr[fpr <= b].max() * npos for b in FPR}); return r


def perm_job(job):
    path, fc, Xv, y = job
    m = joblib.load(path); assert list(m["feature_cols"]) == fc
    return permutation_importance(m["pipeline"], pd.DataFrame(Xv, columns=fc), y, n_repeats=5, random_state=0, scoring="roc_auc").importances_mean


def main():
    OUT.mkdir(exist_ok=True); pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
    sets = pd.read_csv(N / "inputs/MED4_test_sets.csv").set_index("Interaction"); T = {"T1": sets.index[sets.T1], "T3": sets.index[sets.T3]}
    assert [len(T[t]) for t in ["T1", "T3"]] == [2168, 1894] and sets.loc[T["T3"], "Label"].sum() == 813
    print("TEST SETS: T1 = 1,084 PRS + 1,084 RRS = 2,168;  T3 = 813 heterodimer PRS + 1,081 clean heterodimer RRS = 1,894"); print()
    rows, ens, imp_cv = [], {}, []
    for t, conds in CV.items():
        E = {}
        for c in conds:
            pp, im = [], []
            for d in seed_dirs(f"cv_{t}_{c}", 7000):
                cv = pd.read_csv(d / "cv_predictions.csv").sort_values("RowID_train")
                rows.append(dict(block="cv", test=t, cond=c, seed=int(d.name.split("_")[1]), **score(cv.Label.values, cv.OOF_Prob.values)))
                pp.append(cv.set_index("Interaction").OOF_Prob); im.append(pd.read_csv(d / "feature_importance_perm.csv").set_index("feature")["importance_mean"])
            lab = cv.set_index("Interaction").Label; assert set(lab.index) == set(T[t])
            E[c] = pd.concat(pp, axis=1).mean(axis=1).loc[lab.index]; ens[("cv", t, c)] = roc_auc_score(lab, E[c])
            I = pd.concat(im, axis=1); sh = pd.read_csv(N / f"runs/seed42_cv_{t}_{c}/shap_mean_abs.csv").set_index("feature").mean_abs_shap; assert sorted(sh.index) == sorted(I.index)
            for ft in I.index:
                imp_cv.append(dict(test=t, cond=c, feature=ft, family=family(ft), perm_mean=I.loc[ft].mean(), perm_sd=I.loc[ft].std(ddof=1), perm_seeds_positive=int((I.loc[ft] > 0).sum()), shap_seed42=sh[ft]))
        pd.DataFrame(E).assign(Label=lab).to_csv(OUT / f"ensemble_cv_{t}.csv")
    X = pd.read_csv(N / "inputs/MED4_2168_I.csv").set_index("Interaction")
    for org, conds in TR.items():
        E = {}
        for c in conds:
            pp = []
            for d in seed_dirs(f"{org}_{c}", 3700):
                p = pd.read_csv(d / "predictions.csv", usecols=["Interaction", "Label", "Pred_Prob"]).set_index("Interaction"); assert len(p) == 2168
                for t, idx in T.items():
                    q = p.loc[idx]; rows.append(dict(block=org, test=t, cond=c, seed=int(d.name.split("_")[1]), **score(q.Label.values, q.Pred_Prob.values)))
                pp.append(p.Pred_Prob)
            E[c] = pd.concat(pp, axis=1).mean(axis=1)
            for t, idx in T.items():
                ens[(org, t, c)] = roc_auc_score(sets.Label.loc[idx], E[c].loc[idx])
        pd.DataFrame(E).join(sets[["Label", "T1", "T3"]]).to_csv(OUT / f"ensemble_transfer_{org}.csv")
    ps = pd.DataFrame(rows); ps.to_csv(OUT / "per_seed.csv", index=False)
    cond = ps.groupby(["block", "test", "cond"], sort=False).agg(n_pos=("n_pos", "first"), n_neg=("n_neg", "first"), auc_mean=("auc", "mean"), auc_sd=("auc", "std"), auc_min=("auc", "min"),
                                                               auc_max=("auc", "max"), **{f"{m}_mean": (m, "mean") for m in MET[1:]})
    cond["ensemble_auc"] = pd.Series(ens); cond.to_csv(OUT / "conditions.csv")
    pr = []
    for (b, t), g in ps.groupby(["block", "test"], sort=False):
        cs = list(g.cond.unique()); x = {c: g[g.cond == c].set_index("seed").sort_index() for c in cs}
        for a, ref in [(c, "A") for c in cs if c != "A"] + [(a, r) for a, r in [("I", "P"), ("Q", "I")] if a in cs and r in cs]:
            assert list(x[a].index) == list(x[ref].index); r = dict(block=b, test=t, contrast=f"{a} - {ref}", ensemble_delta=ens[(b, t, a)] - ens[(b, t, ref)])
            for m in MET:
                d = x[a][m] - x[ref][m]; r[f"d_{m}_mean"], r[f"d_{m}_sd"] = d.mean(), d.std(ddof=1)
            r["seeds_positive"] = int(((x[a].auc - x[ref].auc) > 0).sum()); pr.append(r)
    pr = pd.DataFrame(pr); pr.to_csv(OUT / "paired.csv", index=False)
    for b in ["cv", "Y2M", "A2M"]:
        print(f"=== {BLOCK[b]} ==="); print(cond.loc[b].round(4).to_string()); print(); print(pr[pr.block == b].drop(columns="block").round(4).to_string(index=False)); print()
    # drift check: Y2M_A is the same model + the same feature values as the earlier run on the 2,168-row table
    old = Path("/share/work/sarah/med4_transfer_pdockq_20261002/runs/transfer_A"); same = 0
    for d in seed_dirs("Y2M_A", 3700):
        o = [x for x in old.glob(f"hundred_seed_loop*/{d.name}/predictions.csv")][0]
        a = pd.read_csv(d / "predictions.csv", usecols=["Interaction", "Pred_Prob"]); b2 = pd.read_csv(o, usecols=["Interaction", "Pred_Prob"])
        same += bool((a.Interaction == b2.Interaction).all() and (a.Pred_Prob == b2.Pred_Prob).all())
    print(f"check: Y2M_A probabilities identical to the earlier 25-feature YeRI -> MED4 run on all 2,168 rows in {same} of 100 seeds"); print()
    # importance
    ic = pd.DataFrame(imp_cv); ic["perm_rank"] = ic.groupby(["test", "cond"]).perm_mean.rank(ascending=False).astype(int); ic["shap_rank"] = ic.groupby(["test", "cond"]).shap_seed42.rank(ascending=False).astype(int)
    ic.to_csv(OUT / "importance_cv.csv", index=False)
    import shap
    rows, SV = [], {}
    with Pool(8) as pool:
        for org, conds in TR.items():
            for c in conds:
                m42 = joblib.load(N / f"runs/seed42_{org}_{c}/model.joblib"); fc = list(m42["feature_cols"]); pipe = m42["pipeline"]; assert m42["args"]["seed"] == 42
                xgb = pipe.named_steps["clf"].calibrated_classifiers_[0].base_estimator; paths = [d / "model.joblib" for d in seed_dirs(f"{org}_{c}", 3700)]
                SV[f"{org}_{c}_features"] = np.array(fc)
                for t, idx in T.items():
                    Xt = X.loc[idx]; sv = shap.TreeExplainer(xgb)(pipe.named_steps["pre"].transform(Xt[fc])); SV[f"{org}_{c}_{t}_values"] = sv.values; SV[f"{org}_{c}_{t}_data"] = Xt[fc].values
                    sh = np.abs(sv.values).mean(axis=0)
                    pm = np.array(pool.map(perm_job, [(p, fc, Xt[fc].values, Xt.Label.values) for p in paths], chunksize=4))
                    for i, ft in enumerate(fc):
                        rows.append(dict(block=org, cond=c, test=t, feature=ft, family=family(ft), perm_mean=pm[:, i].mean(), perm_sd=pm[:, i].std(ddof=1), perm_seeds_positive=int((pm[:, i] > 0).sum()), shap_seed42=sh[i]))
    it = pd.DataFrame(rows); it["perm_rank"] = it.groupby(["block", "cond", "test"]).perm_mean.rank(ascending=False).astype(int); it["shap_rank"] = it.groupby(["block", "cond", "test"]).shap_seed42.rank(ascending=False).astype(int)
    it.to_csv(OUT / "importance_on_med4.csv", index=False); np.savez_compressed(OUT / "shap_values_seed42.npz", **SV)
    sh = []
    for (t, c), g in ic.groupby(["test", "cond"], sort=False):
        pm = g.perm_mean.clip(lower=0); sh.append(dict(block="cv", test=t, cond=c, **{f"perm_{k}": pm[g.family == k].sum() / pm.sum() for k in ["25", "pDockQ", "pDockQ2", "LIS"]}, **{f"shap_{k}": g.shap_seed42[g.family == k].sum() / g.shap_seed42.sum() for k in ["25", "pDockQ", "pDockQ2", "LIS"]}))
    for (b, c, t), g in it.groupby(["block", "cond", "test"], sort=False):
        pm = g.perm_mean.clip(lower=0); sh.append(dict(block=b, test=t, cond=c, **{f"perm_{k}": pm[g.family == k].sum() / pm.sum() for k in ["25", "pDockQ", "pDockQ2", "LIS"]}, **{f"shap_{k}": g.shap_seed42[g.family == k].sum() / g.shap_seed42.sum() for k in ["25", "pDockQ", "pDockQ2", "LIS"]}))
    sh = pd.DataFrame(sh); sh.to_csv(OUT / "importance_shares.csv", index=False); print(sh.round(3).to_string(index=False)); print()
    for t in ["T3", "T1"]:
        g = ic[(ic.test == t) & (ic.cond == "I")]; print(f"MED4 CV {t}, I: top 6 by permutation {g.sort_values('perm_rank').head(6)[['feature', 'perm_mean']].round(4).values.tolist()}")
        print(g[g.family != "25"].sort_values("perm_rank")[["feature", "perm_mean", "perm_sd", "perm_seeds_positive", "perm_rank", "shap_seed42", "shap_rank"]].round(4).to_string(index=False))
    for b in ["Y2M", "A2M"]:
        for t in ["T3", "T1"]:
            g = it[(it.block == b) & (it.cond == "I") & (it.test == t)].sort_values("perm_rank")
            print(f"{b} I on {t}: top 5 {g.head(5)[['feature', 'perm_mean']].round(4).values.tolist()} | bottom 3 {g.tail(3)[['feature', 'perm_mean']].round(4).values.tolist()}")


if __name__ == "__main__":
    main()
