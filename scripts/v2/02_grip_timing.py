"""
Phase 3, step 02: grip-timing measures for high-grip trials (analysis_plan_v2.md, section 5).

Inputs : outputs/v2/private/trials_high.csv, outputs/v2/private/gauge_samples.csv.gz  (from 01)
Output : outputs/v2/private/grip_timing.csv   one row per high-grip trial; NO outcome columns
         outputs/v2/grip_timing_summary.csv   aggregate descriptives (no participant IDs)

Definitions (time t = VPixx clock, column 3, minus its value at the first gauge sample; seconds):
  T90    first t at which force >= 0.90 x target for 3 consecutive frames
  T50    same with 0.50 x target
  Tgreen same with 1.00 x target (= entry to the green band, 40% MVC)
  F0     force at the first gauge sample / target
  green_share_fb  share of samples with t >= 1.0 s inside 40-55% MVC
  vigor  = -(log T90 - participant x task mean of log T90) / pooled within-person SD   [positive = faster]
  vigor_between = participant x task mean of log T90, grand-mean centred, sign-flipped (positive = faster)
Usage (repo root): python3 scripts/v2/02_grip_timing.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "outputs" / "v2"
PRIV = OUT / "private"
K = ["subject_id", "session_num", "run_num", "task_modality", "trial_num"]
RUN_LEN = 3


def first_sustained(t: np.ndarray, f: np.ndarray, thr: float, n: int = RUN_LEN) -> float:
    above = f >= thr
    if above.size < n:
        return np.nan
    run = np.convolve(above.astype(int), np.ones(n, dtype=int), mode="valid")
    idx = np.flatnonzero(run == n)
    return float(t[idx[0]]) if idx.size else np.nan


def main() -> None:
    hi = pd.read_csv(PRIV / "trials_high.csv")
    smp = pd.read_csv(PRIV / "gauge_samples.csv.gz")
    lookup = hi.set_index(K)[["target_force", "mvc_log"]].to_dict("index")
    rows = []
    for key, g in smp.groupby(K, sort=False):
        if key not in lookup:
            continue
        T, mvc = lookup[key]["target_force"], lookup[key]["mvc_log"]
        tv = g["t_vpx"].to_numpy(float)
        t, f = tv - tv[0], g["force"].to_numpy(float)
        fb = t >= 1.0
        pct = f[fb] / mvc
        rows.append(dict(zip(K, key),
                         T90=first_sustained(t, f, 0.90 * T), T50=first_sustained(t, f, 0.50 * T),
                         Tgreen=first_sustained(t, f, 1.00 * T), F0=f[0] / T,
                         green_share_fb=float(np.mean((pct >= 0.40) & (pct < 0.55))) if fb.any() else np.nan))
    gt = hi[K + ["mvc_log", "prev_high", "prev_correct", "iti_s"]].merge(pd.DataFrame(rows), on=K, how="left")
    gt["first_trial"] = gt["trial_num"].eq(1).astype(int)
    gt["no_T90"] = gt["T90"].isna().astype(int)
    # T90 == 0: force was already >= 90% of target at the first gauge sample (squeezing before the cue).
    # Vigor is not measurable on these trials; they are excluded downstream (decision log I9) and counted here.
    gt["T90_zero"] = (gt["T90"] <= 0).astype(int)
    gt["log_T90"] = np.log(gt["T90"].where(gt["T90"] > 0))
    grp = gt.groupby(["subject_id", "task_modality"])["log_T90"]
    gt["log_T90_pmean"] = grp.transform("mean")
    dev = gt["log_T90"] - gt["log_T90_pmean"]
    sd_w = dev.groupby(gt["task_modality"]).transform("std")
    gt["vigor"] = -dev / sd_w
    gt["vigor_between"] = -(gt["log_T90_pmean"] - gt.groupby("task_modality")["log_T90_pmean"].transform("mean"))
    for c, base in (("log_iti", "iti_s"),):
        gt[c] = np.log(gt[base].where(gt[base] > 0))
        gt[c] = gt[c].fillna(gt.groupby(["subject_id", "task_modality"])[c].transform("mean"))
    gt["prev_correct_missing"] = gt["prev_correct"].isna().astype(int)
    gt["prev_correct"] = gt["prev_correct"].fillna(0)
    gt["prev_high"] = gt["prev_high"].fillna(0)
    gt.to_csv(PRIV / "grip_timing.csv", index=False)

    summ = gt.groupby("task_modality").agg(
        trials=("T90", "size"), participants=("subject_id", "nunique"), no_T90=("no_T90", "sum"),
        T90_zero=("T90_zero", "sum"),
        T90_median=("T90", "median"), T90_q25=("T90", lambda s: s.quantile(.25)), T90_q75=("T90", lambda s: s.quantile(.75)),
        T50_median=("T50", "median"), Tgreen_median=("Tgreen", "median"), Tgreen_missing=("Tgreen", lambda s: s.isna().sum()),
        F0_ge_010=("F0", lambda s: float((s >= 0.10).mean())), green_share_fb_median=("green_share_fb", "median"))
    summ.to_csv(OUT / "grip_timing_summary.csv")
    print(summ.T.to_string())


if __name__ == "__main__":
    main()
