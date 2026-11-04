#!/usr/bin/env python
"""
make_figures.py  --  ADDED BY US, NOT IN ANY REPO.  Standard figure set (standing convention) for every 100-seed condition on the
complete MED4 sets, style of the YeRI / MED4 / AtTFIN1 sets (Okabe-Ito; families: 25 Boltz blue, pDockQ orange, pDockQ2 bluish
green, LIS reddish purple). No training: reads results/ (analyse.py), the seed-42 runs and the repo's own beeswarms.
T1 = 1,084 + 1,084; T3 = 813 heterodimers + 1,081 clean heterodimers.
MED4 internal CV, per set S and condition C:  cv_<S>_<C>_roc.png, _shap_beeswarm_seed42.png (repo plot), _shap_bar_seed42.png, _perm_importance.png
  comparison per set:                         cv_<S>_roc_all_conditions.png, cv_<S>_shap_bars_all_conditions_seed42.png, cv_<S>_paired_differences_vs_A.png
Transfers (Y2M = YeRI -> MED4, A2M = AtTFIN1 -> MED4), per condition C; SHAP and permutation are measured on the MED4 test rows:
  <org>_<C>_roc.png (T1 and T3), <org>_<C>_shap_beeswarm_{T1,T3}_seed42.png, <org>_<C>_shap_bar_seed42.png, <org>_<C>_perm_importance.png
  comparison per organism: <org>_roc_all_conditions.png, <org>_shap_bars_all_conditions_{T1,T3}_seed42.png, <org>_paired_differences_vs_A.png
Writes results/figures/*.png and results/figures/README.md
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import roc_auc_score, roc_curve

N = Path("/share/work/sarah/med4_complete_20261008"); R = N / "results"; FIG = R / "figures"
COL = {"25": "#0072B2", "pDockQ": "#E69F00", "pDockQ2": "#009E73", "LIS": "#CC79A7"}
FAMLAB = ["25 Boltz features", "pDockQ summaries", "pDockQ2 summaries", "LIS summaries"]
FCOL = {"A": "#0072B2", "P": "#E69F00", "I": "#009E73", "Q": "#D55E00"}
FLAB = {"A": "A: 25", "P": "P: 25 + pDockQ x4", "I": "I: 25 + pDockQ, pDockQ2, LIS x4", "Q": "Q: 25 + pDockQ2, LIS x4 (no pDockQ)"}
TLAB = {"T1": "MED4 all pairs (1,084 PRS incl. 271 homodimers + 1,084 RRS)", "T3": "MED4 heterodimers (813 PRS + 1,081 RRS)"}; TSH = {"T1": "all pairs", "T3": "heterodimers"}
ORG = {"Y2M": "YeRI -> MED4", "A2M": "AtTFIN1 -> MED4"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
LINES = []


def note(name, text):
    LINES.append(f"| {name} | {text} |")


def roc_axes(axf, axz, curves, title):
    top = 0
    for y, p, c, l in curves:
        fpr, tpr, _ = roc_curve(y, p); top = max(top, tpr[fpr <= 0.2].max())
        for ax in (axf, axz):
            ax.plot(fpr, tpr, color=c, lw=1.6, label=f"{l}  (AUC {roc_auc_score(y, p):.3f})")
    for ax in (axf, axz):
        ax.plot([0, 1], [0, 1], ls="--", color="grey", lw=0.8); ax.set(xlabel="False positive rate", ylabel="True positive rate")
    axf.set(xlim=(0, 1), ylim=(0, 1), title=title); axf.legend(loc="lower right", fontsize=7, frameon=False)
    axz.set(xlim=(0, 0.2), ylim=(0, 1.08 * top), title="zoom: FP <= 20 %"); axz.set_xticks([0, 0.05, 0.10, 0.15, 0.20])
    for b in (0.05, 0.10):
        axz.axvline(b, color="grey", lw=0.5, ls=":")


def roc_fig(rows, sup, path):
    fig, axs = plt.subplots(len(rows), 2, figsize=(9.6, 4.2 * len(rows) + 0.2), gridspec_kw=dict(width_ratios=[1.25, 1]), squeeze=False)
    for ax, (curves, title) in zip(axs, rows):
        roc_axes(ax[0], ax[1], curves, title)
    fig.suptitle(sup, fontsize=9.5); fig.tight_layout(rect=(0, 0, 1, 0.96 if len(rows) == 1 else 0.975)); fig.savefig(path, dpi=200); plt.close(fig)


def fam_legend(fig):
    fig.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in COL.values()], FAMLAB, loc="lower center", ncol=4, frameon=False, fontsize=8)


def bars(panels, xlabel, sup, path, xerr=None, xmax=None, zero=False):
    """panels: list of (title, DataFrame[feature, family, value, (sd)])"""
    nb = max(len(d) for _, d in panels); fig, axs = plt.subplots(1, len(panels), figsize=(max(5.6, 4.7 * len(panels)), 0.22 * nb + 2.0), squeeze=False)
    for ax, (title, d) in zip(axs[0], panels):
        d = d.sort_values("value"); ax.barh(d.feature, d.value, xerr=d.sd if xerr else None, color=[COL[k] for k in d.family], error_kw=dict(lw=0.6))
        if xmax:
            ax.set_xlim(0, xmax)
        if zero:
            ax.axvline(0, color="black", lw=0.6)
        ax.set_title(title, fontsize=9.5); ax.tick_params(axis="y", labelsize=7); ax.set_xlabel(xlabel); ax.margins(y=0.01)
    fam_legend(fig); fig.suptitle(sup, fontsize=10); fig.tight_layout(rect=(0, 0.04, 1, 0.96)); fig.savefig(path, dpi=200); plt.close(fig)


def paired_fig(groups, title, path):
    """groups: list of (tick label, colour, array of per-seed differences)"""
    rng = np.random.default_rng(0); fig, ax = plt.subplots(figsize=(1.45 * len(groups) + 1.8, 4.3))
    for i, (lab, c, d) in enumerate(groups):
        ax.scatter(i + rng.uniform(-0.2, 0.2, len(d)), d, s=8, alpha=0.6, color=c, lw=0); ax.plot([i - 0.3, i + 0.3], [d.mean()] * 2, color="black", lw=1.4)
        ax.annotate(f"{d.mean():+.4f}\n{int((d > 0).sum())}/100 > 0", (i, d.max()), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=7)
    ax.axhline(0, color="grey", lw=0.8); lo, hi = ax.get_ylim(); ax.set_ylim(lo, hi + 0.12 * (hi - lo)); ax.set_xlim(-0.6, len(groups) - 0.4)
    ax.set_xticks(range(len(groups))); ax.set_xticklabels([g[0] for g in groups], fontsize=7.5); ax.set_ylabel("per-seed difference in AUC (paired by seed)")
    ax.set_title(title, fontsize=9); fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    ps = pd.read_csv(R / "per_seed.csv"); ic = pd.read_csv(R / "importance_cv.csv"); it = pd.read_csv(R / "importance_on_med4.csv"); SV = np.load(R / "shap_values_seed42.npz", allow_pickle=True)
    auc = lambda b, t, c: ps[(ps.block == b) & (ps.test == t) & (ps.cond == c)].set_index("seed").auc.sort_index()
    # ---------------- MED4 internal CV ----------------
    for t in ["T3", "T1"]:
        E = pd.read_csv(R / f"ensemble_cv_{t}.csv").set_index("Interaction"); conds = [c for c in "APIQ" if c in E]
        LINES.append(""); LINES.append(f"### MED4 internal CV, {TSH[t]} ({TLAB[t]}); seeds 7000-7099"); LINES.append(""); LINES.append("| File | What it shows |"); LINES.append("|---|---|")
        xmax = 1.08 * ic[ic.test == t].shap_seed42.max()
        for c in conds:
            s42 = pd.read_csv(N / f"runs/seed42_cv_{t}_{c}/cv_predictions.csv"); g = ic[(ic.test == t) & (ic.cond == c)]
            roc_fig([([(E.Label.values, E[c].values, FCOL[c], "ensemble of 100 seeds"), (s42.Label.values, s42.OOF_Prob.values, "#999999", "seed 42")], f"{TLAB[t]}\n{FLAB[c]}")],
                    "MED4 internal 5-fold CV, pooled OOF predictions", FIG / f"cv_{t}_{c}_roc.png")
            shutil.copy2(N / f"runs/seed42_cv_{t}_{c}/shap_beeswarm.png", FIG / f"cv_{t}_{c}_shap_beeswarm_seed42.png")
            bars([(f"MED4 {TSH[t]}, {FLAB[c]}", g.assign(value=g.shap_seed42))], "mean |SHAP| (log-odds), seed 42", "SHAP summary bar, seed 42", FIG / f"cv_{t}_{c}_shap_bar_seed42.png")
            bars([(f"MED4 {TSH[t]}, {FLAB[c]}", g.assign(value=g.perm_mean, sd=g.perm_sd))], "AUC drop when permuted (final model, training rows, 15 repeats)",
                 "Permutation importance, mean of 100 seeds (+/- SD)", FIG / f"cv_{t}_{c}_perm_importance.png", xerr=True)
            note(f"cv_{t}_{c}_roc.png", f"{FLAB[c]}: ROC of the 100-seed ensemble (mean OOF probability per pair) and of the seed-42 run, with the zoom at FP <= 20 %.")
            note(f"cv_{t}_{c}_shap_beeswarm_seed42.png", f"{FLAB[c]}: SHAP beeswarm of the seed-42 run (the repo's own plot, top 20 features).")
            note(f"cv_{t}_{c}_shap_bar_seed42.png", f"{FLAB[c]}: mean absolute SHAP per feature, seed 42, family colours.")
            note(f"cv_{t}_{c}_perm_importance.png", f"{FLAB[c]}: permutation importance, mean of the 100 seeds with SD.")
        roc_fig([([(E.Label.values, E[c].values, FCOL[c], FLAB[c]) for c in conds], TLAB[t])], "MED4 internal 5-fold CV, ensemble of 100 seeds (mean OOF probability per pair)", FIG / f"cv_{t}_roc_all_conditions.png")
        bars([(FLAB[c], ic[(ic.test == t) & (ic.cond == c)].assign(value=lambda d: d.shap_seed42)) for c in conds], "mean |SHAP| (log-odds), seed 42",
             f"MED4 internal CV, {TSH[t]}, seed 42: SHAP summary bars, one common scale", FIG / f"cv_{t}_shap_bars_all_conditions_seed42.png", xmax=xmax)
        paired_fig([(f"{c} - A", FCOL[c], (auc("cv", t, c) - auc("cv", t, "A")).values) for c in conds if c != "A"], f"MED4 internal CV, {TSH[t]}: per-seed paired differences against A (bar = mean)",
                   FIG / f"cv_{t}_paired_differences_vs_A.png")
        note(f"cv_{t}_roc_all_conditions.png", "Ensemble ROCs of A, P, I, Q on one axes with the zoom; AUC in the legend.")
        note(f"cv_{t}_shap_bars_all_conditions_seed42.png", "SHAP summary bars (seed 42) for all four conditions on one common scale, family colours.")
        note(f"cv_{t}_paired_differences_vs_A.png", "Per-seed AUC difference of P, I and Q against the baseline A (100 points each; mean and seeds > 0 printed).")
    # ---------------- transfers ----------------
    for org in ["Y2M", "A2M"]:
        E = pd.read_csv(R / f"ensemble_transfer_{org}.csv").set_index("Interaction"); conds = [c for c in "APIQ" if c in E]; idx = {t: E.index[E[t]] for t in ["T1", "T3"]}
        LINES.append(""); LINES.append(f"### {ORG[org]} transfer; seeds 3700-3799; SHAP and permutation importance measured on the MED4 test rows"); LINES.append(""); LINES.append("| File | What it shows |"); LINES.append("|---|---|")
        xmax = 1.08 * it[it.block == org].shap_seed42.max()
        for c in conds:
            s42 = pd.read_csv(N / f"runs/seed42_{org}_{c}/predictions.csv", usecols=["Interaction", "Label", "Pred_Prob"]).set_index("Interaction")
            roc_fig([([(E.Label[idx[t]].values, E[c][idx[t]].values, FCOL[c], "ensemble of 100 seeds"), (s42.Label[idx[t]].values, s42.Pred_Prob[idx[t]].values, "#999999", "seed 42")], TLAB[t]) for t in ["T1", "T3"]],
                    f"{ORG[org]} transfer, {FLAB[c]}: scored on the MED4 test rows", FIG / f"{org}_{c}_roc.png")
            fc = list(SV[f"{org}_{c}_features"])
            for t in ["T1", "T3"]:
                plt.figure(); shap.plots.beeswarm(shap.Explanation(values=SV[f"{org}_{c}_{t}_values"], data=SV[f"{org}_{c}_{t}_data"], feature_names=fc), show=False, max_display=20)
                plt.title(f"{ORG[org]}, {FLAB[c]}, seed 42: SHAP on MED4 {TSH[t]}", fontsize=10); plt.savefig(FIG / f"{org}_{c}_shap_beeswarm_{t}_seed42.png", dpi=200, bbox_inches="tight"); plt.close("all")
                note(f"{org}_{c}_shap_beeswarm_{t}_seed42.png", f"{FLAB[c]}: SHAP beeswarm of the seed-42 model on MED4 {TSH[t]} (top 20 features).")
            g = it[(it.block == org) & (it.cond == c)]
            bars([(f"MED4 {TSH[t]}", g[g.test == t].assign(value=lambda d: d.shap_seed42)) for t in ["T1", "T3"]], "mean |SHAP| (log-odds), seed 42", f"{ORG[org]}, {FLAB[c]}: SHAP summary bars on MED4 rows, seed 42",
                 FIG / f"{org}_{c}_shap_bar_seed42.png")
            bars([(f"MED4 {TSH[t]}", g[g.test == t].assign(value=lambda d: d.perm_mean, sd=lambda d: d.perm_sd)) for t in ["T1", "T3"]], "AUC drop on the MED4 test rows when permuted (5 repeats)",
                 f"{ORG[org]}, {FLAB[c]}: permutation importance on MED4 rows, mean of 100 seeds (+/- SD)", FIG / f"{org}_{c}_perm_importance.png", xerr=True, zero=True)
            note(f"{org}_{c}_roc.png", f"{FLAB[c]}: ROC on MED4 of the 100-seed ensemble and of the seed-42 run, one row per test set, with the zoom at FP <= 20 %.")
            note(f"{org}_{c}_shap_bar_seed42.png", f"{FLAB[c]}: mean absolute SHAP per feature of the seed-42 model on MED4 rows (all pairs, heterodimers).")
            note(f"{org}_{c}_perm_importance.png", f"{FLAB[c]}: permutation importance on the MED4 test rows, mean of the 100 seeds with SD (all pairs, heterodimers).")
        roc_fig([([(E.Label[idx[t]].values, E[c][idx[t]].values, FCOL[c], FLAB[c]) for c in conds], TLAB[t]) for t in ["T1", "T3"]], f"{ORG[org]} transfer: ensemble of 100 seeds, scored on the MED4 test rows",
                FIG / f"{org}_roc_all_conditions.png")
        for t in ["T1", "T3"]:
            bars([(FLAB[c], it[(it.block == org) & (it.cond == c) & (it.test == t)].assign(value=lambda d: d.shap_seed42)) for c in conds], "mean |SHAP| (log-odds), seed 42",
                 f"{ORG[org]}, seed 42: SHAP summary bars on MED4 {TSH[t]}, one common scale", FIG / f"{org}_shap_bars_all_conditions_{t}_seed42.png", xmax=xmax)
            note(f"{org}_shap_bars_all_conditions_{t}_seed42.png", f"SHAP summary bars (seed 42) for all conditions on MED4 {TSH[t]}, one common scale, family colours.")
        paired_fig([(f"{TSH[t]}\n{c} - A", FCOL[c], (auc(org, t, c) - auc(org, t, "A")).values) for t in ["T1", "T3"] for c in conds if c != "A"],
                   f"{ORG[org]}: per-seed paired differences against A on MED4 (bar = mean)", FIG / f"{org}_paired_differences_vs_A.png")
        note(f"{org}_roc_all_conditions.png", "Ensemble ROCs of all conditions on one axes per test set, with the zoom; AUC in the legend.")
        note(f"{org}_paired_differences_vs_A.png", "Per-seed AUC difference of every other condition against the baseline A, both test sets (100 points each; mean and seeds > 0 printed).")
    head = ["# Figures: complete MED4 sets (scripts/make_figures.py; saved outputs only, no training)", "",
            "Test sets: T1 = 1,084 PRS + 1,084 RRS = 2,168; T3 = 813 heterodimer PRS + 1,081 clean heterodimer RRS = 1,894.",
            "Conditions: " + "; ".join(FLAB.values()) + ". 100 seeds each; SHAP from the seed-42 --shap run.",
            "Colours: 25 Boltz blue, pDockQ orange, pDockQ2 bluish green, LIS reddish purple; conditions A blue, P orange, I green, Q vermillion.",
            "Ensemble AUCs printed on the ROC figures are higher than the per-seed means in SUMMARY.md for internal CV; differences between conditions are the same."]
    (FIG / "README.md").write_text("\n".join(head + LINES) + "\n"); print(len(list(FIG.glob("*.png"))), "figures written")


if __name__ == "__main__":
    main()
