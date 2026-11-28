"""
Phase 1 read-only diagnostics on the REAL grip-force data.
Audit items A1-A6, B9-B10, and the trial-alignment check (new item N2).

Does not change any analysis output. Writes only to reports/diagnostics/phase1/.

Facts this script relies on (from the task code
mohdasti/modeling-pupil-DDM/02_pupillometry_analysis/cogdisc_task_v11c_1_eyetrack_AS.m):
  * Each trial is written as consecutive SEGMENTS, each from its own
    HandgripDisplayCurrentDesign_windows9() call: gauge (3 s), blank (0.25 s),
    fixation (0.5 s), stimulus segment(s) (aud: one 0.7 s segment; vis: 0.1 + 0.5 + 0.1 s),
    relax (GripRelaxTime = 0*TR + 0.25 s, blue frame = release cue).
    Each segment is recorded for (duration - noIfi*FlipInt), noIfi = 5.
  * CSV columns: [AllMeasure (force), TimeStmp, TimeStmpVpx, trial number].
    i.e. col1 = force, col2 = time within segment, col3 = VPixx clock, col4 = TRIAL NUMBER.
  * From HandgripDisplayCurrentDesign_windows9.m: force is read ONCE PER DISPLAY FLIP
    (WinJoystickMex inside the flip loop), so the sample clock is the screen refresh;
    col2 = flip time - segment start + ifi. Each segment records floor(dur/ifi) - 2 samples
    of a (dur - 5*ifi) request, leaving ~70-80 ms UNRECORDED between segments.
    Force = run baseline - joystick axis, and negative values are set to 0 (floor clipping).
    Visual feedback (gauge) is shown ONLY during the 3-s gauge segment; its green band is
    40-55% MVC (high) and 5-15% MVC (low), with the target line drawn at 40% / 5%.
  * The pipeline (gripforce_io._segment_run) splits on col2 resets and drops segments
    with < 100 rows, so only the 3-s gauge segment survives, and trial_idx is assigned
    by COUNTING surviving segments rather than read from col4.

Outputs
  epoch_segments.csv            one row per (file, trial): segment count, gauge length, col4 vs counted idx
  trial_alignment_check.csv     rows where the pipeline's counted trial_idx != col4 trial number
  epoch_duration_hist.png       A1: gauge-segment length vs task events
  grand_average_force_full.png  A1/A2: force/target from cue to response cue, all segments, events marked
  single_trials_high.png        40 random high-grip trials, full 0-4.7 s
  update_rate_by_source.png     A5: effective update rate of the logged force
  feature_variants.csv          A2-A3, A5: published features vs feedback-window features (target- and
                                CV-normalized), no-feedback CV, gaps, quantization, clipping, green-band use
  outlier_trials.csv            B9-B10: who the |z|>3.5 trials are; raw vs log vs robust z
  zscore_raw_vs_log.png         B10
  SUMMARY.md                    all key numbers

Usage (repo root, venv active):
    python3 scripts/diagnostics/phase1_epoch_diagnostics.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
import warnings
import matplotlib

warnings.filterwarnings("ignore", category=RuntimeWarning)

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

from gripforce_io import (  # noqa: E402
    _assign_trial_idx, _attach_force_column, _load_raw_gripforce_csv,
    filter_behavioral_trials, find_gripforce_files, parse_gripforce_filename,
)
from gripforce_features import TRACKING_BAND_HZ, TREMOR_BAND_HZ, _summarize_trial_signal  # noqa: E402
from scipy.signal import detrend as signal_detrend  # noqa: E402

FS = 100.0
MIN_ROWS = 100  # pipeline default (load_gripforce_long)
OUT = REPO / "reports" / "diagnostics" / "phase1"
OUT.mkdir(parents=True, exist_ok=True)

# Event times from grip-cue onset (s), read from the task code (nominal; each segment is
# shortened by noIfi*FlipInt at recording, so measured times may be a few tens of ms earlier).
EVENTS = {
    "gauge off / blank": 3.00,
    "fixation": 3.25,
    "standard on": 3.75,
    "probe on": 4.35,
    "probe off = release cue (blue frame)": 4.45,
    "response cue": 4.70,
}
FB_START_S = 1.0     # feedback-hold window: 1.0 s to end of gauge segment (contiguous; spectra allowed)
PROBE_S = 4.35       # no-feedback hold: segments after the gauge that start before probe onset (time-domain only)
GREEN = {True: (0.40, 0.55), False: (0.05, 0.15)}  # gauge green band (fraction of MVC) from the task code


def load_beh() -> tuple[pd.DataFrame, dict]:
    cfg = REPO / "config" / "paths.local.yaml"
    if not cfg.exists():
        cfg = REPO / "config" / "paths.example.yaml"
    paths = yaml.safe_load(cfg.read_text())
    beh = filter_behavioral_trials(pd.read_csv(Path(paths["behavioral_root"]) / "bap_beh_trialdata_v3.csv"))
    return beh, paths


def run_lengths(x: np.ndarray) -> np.ndarray:
    if x.size == 0:
        return np.array([], dtype=int)
    change = np.flatnonzero(np.diff(x) != 0)
    return np.diff(np.concatenate(([-1], change, [x.size - 1])))


def feats(e: np.ndarray) -> dict[str, float]:
    if e.size < 50:
        return {"pow_05_3hz": np.nan, "pow_8_12hz": np.nan}
    return _summarize_trial_signal(e, fs=FS, tracking_band=TRACKING_BAND_HZ,
                                   tremor_band=TREMOR_BAND_HZ, welch_nperseg=None)


def main() -> None:
    beh, paths = load_beh()
    keys = ["subject_id", "session_num", "run_num", "trial_num"]
    tgt = beh[keys + ["grip_targ_prop_mvc", "mvc", "is_high_grip", "resp_is_correct",
                      "stim_level_index", "task_modality"]].drop_duplicates(keys).copy()
    tgt["target_force"] = tgt["grip_targ_prop_mvc"] * tgt["mvc"]
    tgt["is_high"] = tgt["is_high_grip"].astype(str).str.lower().isin(["true", "1"])
    tgt_idx = tgt.set_index(keys)

    seg_rows, feat_rows, traces = [], [], {}
    files = find_gripforce_files(paths["gripforce_root"], sessions=(2, 3))
    for path in files:
        meta = parse_gripforce_filename(path)
        raw = _attach_force_column(_load_raw_gripforce_csv(path), task=meta["task"])
        if raw.empty:
            continue
        raw["segment"] = _assign_trial_idx(raw["elapsed_time"].to_numpy())  # 1 per col2 reset
        seg_len = raw.groupby("segment").size()
        kept = seg_len[seg_len >= MIN_ROWS].index
        counted = {s: i for i, s in enumerate(sorted(kept), start=1)}       # pipeline's trial_idx
        raw["trial_col4"] = raw["raw_force"].round().astype(int)
        folder = "OutsideScanner" if "OutsideScanner" in path.parts else "InsideScanner"
        for trial_no, tr in raw.groupby("trial_col4", sort=True):
            segs = tr["segment"].unique()
            gauge_seg = segs[0]
            g = tr[tr["segment"] == gauge_seg]
            seg_rows.append(dict(
                subject_id=meta["subject_id"], session_num=meta["session_num"], run_num=meta["run_num"],
                task=meta["task"], scanner_folder=folder, source_file=path.name,
                trial_col4=int(trial_no), n_segments=len(segs),
                segment_rows=";".join(str(int(seg_len[s])) for s in segs),
                gauge_rows=len(g), gauge_span_s=float(g["elapsed_time"].max() - g["elapsed_time"].min()),
                pipeline_trial_idx=counted.get(gauge_seg, np.nan),
                n_kept_segments_in_trial=int(sum(s in counted for s in segs)),
            ))
            # Full-trial time base from the VPixx clock (col3), which does not reset
            t = tr["abs_time"].to_numpy(float)
            t = t - t[0]
            f = tr["grip_force_au"].to_numpy(float)
            sg = tr["segment"].to_numpy()
            key = (meta["subject_id"], meta["session_num"], meta["run_num"], int(trial_no))
            traces[key] = (t, f, len(g), sg)

    seg = pd.DataFrame(seg_rows)
    seg.to_csv(OUT / "epoch_segments.csv", index=False)
    mis = seg[seg["pipeline_trial_idx"].notna() & (seg["pipeline_trial_idx"] != seg["trial_col4"])]
    mis.to_csv(OUT / "trial_alignment_check.csv", index=False)

    # Features per trial
    for (sid, ses, run, tno), (t, f, n_gauge, sg) in traces.items():
        try:
            tg = tgt_idx.loc[(sid, ses, run, tno)]
        except KeyError:
            continue
        T = float(tg["target_force"]); mvc = float(tg["mvc"]); hi = bool(tg["is_high"])
        if not np.isfinite(T) or T <= 0:
            continue
        e = (f - T) / T
        tgau, fgau = t[:n_gauge], f[:n_gauge]
        dt_g = np.diff(tgau)
        rl = run_lengths(fgau)
        steps = np.abs(np.diff(fgau)); steps = steps[steps > 0]
        onset = np.flatnonzero(f >= 0.1 * T)
        reach = np.flatnonzero(f >= 0.9 * T)
        fb = (tgau >= FB_START_S)
        f_fb = fgau[fb]
        mean_fb = float(np.mean(f_fb)) if f_fb.size else np.nan
        row = dict(subject_id=sid, session_num=ses, run_num=run, trial_num=tno,
                   is_high=hi, task_modality=tg["task_modality"],
                   resp_is_correct=tg["resp_is_correct"], stim_level_index=tg["stim_level_index"],
                   trial_span_s=float(t[-1]),
                   median_dt_s=float(np.median(dt_g)) if dt_g.size else np.nan,
                   frac_dt_gt_1p5x=float(np.mean(dt_g > 1.5 * np.median(dt_g))) if dt_g.size else np.nan,
                   max_gap_between_segments_s=float(np.max(np.diff(t)[np.diff(sg) != 0])) if np.any(np.diff(sg) != 0) else np.nan,
                   effective_update_hz=float(FS / np.mean(rl)) if rl.size else np.nan,
                   frac_repeated=float(np.mean(np.diff(fgau) == 0)) if n_gauge > 1 else np.nan,
                   min_step_au=float(steps.min()) if steps.size else np.nan,
                   median_step_au=float(np.median(steps)) if steps.size else np.nan,
                   min_step_over_target=float(steps.min() / T) if steps.size else np.nan,
                   frac_zero_in_fb_window=float(np.mean(f_fb == 0)) if f_fb.size else np.nan,
                   t_onset_s=float(t[onset[0]]) if onset.size else np.nan,
                   t_reach90_s=float(t[reach[0]]) if reach.size else np.nan,
                   fb_mean_over_target=mean_fb / T,
                   fb_mean_pct_mvc=mean_fb / mvc if mvc > 0 else np.nan,
                   fb_frac_in_green=float(np.mean((f_fb / mvc >= GREEN[hi][0]) & (f_fb / mvc < GREEN[hi][1]))) if f_fb.size and mvc > 0 else np.nan)
        pub = feats(e[:n_gauge])
        row["tremor_published"], row["tracking_published"] = pub["pow_8_12hz"], pub["pow_05_3hz"]
        ft = feats(e[:n_gauge][fb])                                     # target-normalized, feedback window
        row["tremor_fb_target"], row["tracking_fb_target"] = ft["pow_8_12hz"], ft["pow_05_3hz"]
        if np.isfinite(mean_fb) and mean_fb > 0:
            fc = feats((f_fb - mean_fb) / mean_fb)                      # CV-normalized (by held force)
            row["tremor_fb_cv"], row["tracking_fb_cv"] = fc["pow_8_12hz"], fc["pow_05_3hz"]
            row["cv_fb_detrended"] = float(np.std(signal_detrend(f_fb)) / mean_fb)
        # No-feedback hold: segments after the gauge that start before probe onset; time domain only
        sds, ns, means = [], [], []
        for s_id in np.unique(sg)[1:]:
            m = sg == s_id
            if t[m][0] >= PROBE_S or m.sum() < 10:
                continue
            fs_ = f[m]
            if np.mean(fs_) > 0:
                sds.append(np.std(signal_detrend(fs_)) / np.mean(fs_)); ns.append(m.sum()); means.append(np.mean(fs_))
        if ns:
            row["cv_nofb_detrended"] = float(np.average(sds, weights=ns))
            row["nofb_mean_over_target"] = float(np.average(means, weights=ns) / T)
            row["nofb_minus_fb_mean_over_target"] = row["nofb_mean_over_target"] - mean_fb / T
            row["nofb_samples"] = int(sum(ns))
        feat_rows.append(row)
    fx = pd.DataFrame(feat_rows)
    fx["ramp_s"] = fx["t_reach90_s"] - fx["t_onset_s"]
    fx.to_csv(OUT / "feature_variants.csv", index=False)

    L = ["# Phase 1 diagnostics on real data", ""]
    L += ["## Segmentation and trial alignment",
          f"Files: {seg['source_file'].nunique()}; trials (col4): {len(seg)}",
          "Segments per trial:", seg["n_segments"].value_counts().sort_index().to_string(),
          f"Trials whose gauge segment has < {MIN_ROWS} rows (dropped by pipeline): {int((seg['gauge_rows'] < MIN_ROWS).sum())}",
          f"Trials with >1 segment kept by the pipeline (would double-count): {int((seg['n_kept_segments_in_trial'] > 1).sum())}",
          f"Trials where pipeline trial_idx != col4 trial number: {len(mis)} "
          f"(subject-runs affected: {mis[['subject_id','session_num','run_num']].drop_duplicates().shape[0]})", ""]
    L += ["## Gauge-segment length (s) — the published analysis epoch",
          seg["gauge_span_s"].describe(percentiles=[.01, .5, .99]).to_string(),
          "## Full trial span from col3 (s)", fx["trial_span_s"].describe(percentiles=[.01, .5, .99]).to_string(), ""]

    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.hist(seg["gauge_span_s"], bins=80, color="#0072B2", label="Gauge segment (published epoch)")
    ax.hist(fx["trial_span_s"], bins=80, color="#E69F00", alpha=0.6, label="All segments of the trial (col4)")
    for name, s in EVENTS.items():
        ax.axvline(s, ls="--", lw=0.7, color="grey")
    ax.set(xlabel="Seconds from grip-cue onset", ylabel="Trials", title="A1. Published epoch vs task events")
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(OUT / "epoch_duration_hist.png", dpi=150); plt.close(fig)

    # Grand average, subject-level means, full trial
    grid = np.arange(0, 4.75, 0.01)
    fig, ax = plt.subplots(figsize=(9, 4))
    for lvl, col in ((True, "#CC79A7"), (False, "#56B4E9")):
        sub = fx[fx["is_high"] == lvl]
        subj_means = []
        for sid, g in sub.groupby("subject_id"):
            ys = []
            for r in g.itertuples(index=False):
                t, f, _, _ = traces[(r.subject_id, r.session_num, r.run_num, r.trial_num)]
                T = float(tgt_idx.loc[(r.subject_id, r.session_num, r.run_num, r.trial_num), "target_force"])
                ys.append(np.interp(grid, t, f / T, right=np.nan))
            subj_means.append(np.nanmean(ys, axis=0))
        if not subj_means:
            continue
        m = np.nanmean(subj_means, axis=0)
        se = np.nanstd(subj_means, axis=0) / np.sqrt(len(subj_means))
        ax.plot(grid, m, color=col, label=f"{'High 40%' if lvl else 'Low 5%'} MVC (N = {len(subj_means)})")
        ax.fill_between(grid, m - 1.96 * se, m + 1.96 * se, color=col, alpha=0.25)
    ax.axvspan(0, 2.56, color="#E69F00", alpha=0.12, label="Samples the published Welch estimate used")
    ax.axvspan(1.0, 2.93, color="#009E73", alpha=0.10, label="Feedback hold 1.00 s to gauge end (spectra)")
    ax.axvspan(3.0, 4.35, color="#CC79A7", alpha=0.08, label="No-feedback hold to probe (time domain; gapped)")
    for name, s in EVENTS.items():
        ax.axvline(s, ls="--", lw=0.7, color="grey")
        ax.text(s, ax.get_ylim()[1], name, rotation=90, va="top", ha="right", fontsize=6)
    ax.axhline(1, color="grey", ls=":")
    ax.set(xlabel="Seconds from grip-cue onset", ylabel="Force / target (subject means, 95% CI)",
           title="Grand-average force across the whole recorded trial")
    ax.legend(fontsize=7, loc="lower right"); fig.tight_layout()
    fig.savefig(OUT / "grand_average_force_full.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4))
    hi = fx[fx["is_high"]]
    for r in hi.sample(min(40, len(hi)), random_state=1).itertuples(index=False):
        t, f, _, _ = traces[(r.subject_id, r.session_num, r.run_num, r.trial_num)]
        T = float(tgt_idx.loc[(r.subject_id, r.session_num, r.run_num, r.trial_num), "target_force"])
        ax.plot(t, f / T, lw=0.6, alpha=0.6)
    for s in EVENTS.values():
        ax.axvline(s, ls="--", lw=0.7, color="grey")
    ax.set(xlabel="Seconds from grip-cue onset", ylabel="Force / target", title="40 random high-grip trials (full trial)")
    fig.tight_layout(); fig.savefig(OUT / "single_trials_high.png", dpi=150); plt.close(fig)

    # Update rate
    fig, ax = plt.subplots(figsize=(8, 3.5))
    srcmap = seg.drop_duplicates(["subject_id", "session_num", "run_num"]).set_index(
        ["subject_id", "session_num", "run_num"])["scanner_folder"]
    fx["scanner_folder"] = [srcmap.get((a, b, c), "?") for a, b, c in zip(fx.subject_id, fx.session_num, fx.run_num)]
    for src, g in fx.groupby("scanner_folder"):
        ax.hist(g["effective_update_hz"].dropna(), bins=60, alpha=0.6, label=f"{src} (n = {len(g)})")
    ax.set(xlabel="Effective force-update rate in gauge segment (Hz) = 100 / mean run of identical samples",
           ylabel="Trials", title="A5. Is the logged force a 100-Hz signal?")
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT / "update_rate_by_source.png", dpi=150); plt.close(fig)
    L += ["## Sampling", f"median dt from col3 (s): {fx['median_dt_s'].median():.4f}",
          "Effective update rate (Hz) by folder:",
          fx.groupby("scanner_folder")["effective_update_hz"].describe().to_string(),
          "Effective update rate by subject (lowest 10):",
          fx.groupby("subject_id")["effective_update_hz"].median().sort_values().head(10).to_string(), ""]

    L += ["## Sampling clock, gaps, quantization, clipping (from the polling function)",
          f"median dt in gauge (s): {fx['median_dt_s'].median():.4f}; "
          f"median share of dt > 1.5x median (missed flips): {fx['frac_dt_gt_1p5x'].median():.4f}; "
          f"95th pct: {fx['frac_dt_gt_1p5x'].quantile(.95):.4f}",
          "Unrecorded gap between consecutive segments (s):", fx["max_gap_between_segments_s"].describe().to_string(),
          "Smallest nonzero force step (AU) and as a fraction of target, by grip:",
          fx.groupby("is_high")[["min_step_au", "median_step_au", "min_step_over_target"]].median().to_string(),
          "Share of feedback-window samples clipped to 0, by grip:",
          fx.groupby("is_high")["frac_zero_in_fb_window"].describe().to_string(), "",
          "## Held force vs the gauge's green band (feedback window 1.0 s to gauge end)",
          fx.groupby("is_high")[["fb_mean_pct_mvc", "fb_mean_over_target", "fb_frac_in_green"]].describe().T.to_string(),
          "## After feedback ends (no-feedback hold up to probe onset)",
          fx.groupby("is_high")[["nofb_mean_over_target", "nofb_minus_fb_mean_over_target",
                                 "cv_fb_detrended", "cv_nofb_detrended", "nofb_samples"]].median().to_string(), ""]

    # Feature agreement
    def rho(a, b):
        ok = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
        return np.corrcoef(pd.Series(a[ok]).rank(), pd.Series(b[ok]).rank())[0, 1], int(ok.sum())
    L += ["## Published features vs alternative windows (Spearman rho; within grip level)"]
    for lvl in (True, False):
        g = fx[fx["is_high"] == lvl]
        for band in ("tremor", "tracking"):
            for name in ("fb_target", "fb_cv"):
                r_, n_ = rho(g[f"{band}_published"].to_numpy(), g[f"{band}_{name}"].to_numpy())
                L.append(f"- {'high' if lvl else 'low'}, {band}: published vs {name}: rho = {r_:.3f} (n = {n_})")
            r_, n_ = rho(g[f"{band}_published"].to_numpy(), 1 / g["ramp_s"].to_numpy())
            L.append(f"- {'high' if lvl else 'low'}, {band}: published vs ramp speed (1/ramp_s): rho = {r_:.3f}")
            r_, n_ = rho(g[f"{band}_published"].to_numpy(), g["effective_update_hz"].to_numpy())
            L.append(f"- {'high' if lvl else 'low'}, {band}: published vs effective update rate: rho = {r_:.3f}")
    L.append("")

    # Outlier screen as published (within-arm z of RAW tremor power)
    m = fx.dropna(subset=["tremor_published"]).copy()
    m["z_raw"] = m.groupby("is_high")["tremor_published"].transform(lambda x: (x - x.mean()) / x.std())
    lg = np.log(m["tremor_published"].clip(lower=np.finfo(float).tiny))
    m["z_log"] = lg.groupby(m["is_high"]).transform(lambda x: (x - x.mean()) / x.std())
    med = lg.groupby(m["is_high"]).transform("median")
    mad = lg.groupby(m["is_high"]).transform(lambda x: 1.4826 * np.median(np.abs(x - np.median(x))))
    m["z_log_robust"] = (lg - med) / mad
    m["subj_med_log"] = lg.groupby([m["is_high"], m["subject_id"]]).transform("median")
    cols = ["subject_id", "session_num", "run_num", "trial_num", "task_modality", "is_high", "scanner_folder",
            "z_raw", "z_log", "z_log_robust", "subj_med_log", "effective_update_hz", "frac_repeated",
            "ramp_s", "fb_mean_over_target", "min_step_au", "frac_dt_gt_1p5x", "resp_is_correct"]
    out = m.loc[m["z_raw"].abs() > 3.5, cols].sort_values("z_raw", ascending=False)
    out.to_csv(OUT / "outlier_trials.csv", index=False)
    L += ["## |z_raw| > 3.5 trials (published rule, recomputed on this extraction)",
          out.groupby(["is_high", "subject_id", "scanner_folder"]).size().to_string() if len(out) else "none",
          f"max z_raw = {m['z_raw'].max():.1f}; max z_log = {m['z_log'].max():.2f}; "
          f"max robust z_log = {m['z_log_robust'].max():.2f}",
          f"Trials with |robust z_log| > 3.5: {int((m['z_log_robust'].abs() > 3.5).sum())}", "",
          "Subject-level median log tremor (high grip): outlier subjects vs rest",
          m[m["is_high"]].groupby(m["subject_id"].isin(out["subject_id"]))["subj_med_log"].describe().to_string(), ""]
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.5))
    axs[0].hist(m.loc[m["is_high"], "z_raw"], bins=100); axs[0].set(title="High grip: z of RAW power (published)", yscale="log")
    axs[1].hist(m.loc[m["is_high"], "z_log"], bins=100); axs[1].set(title="High grip: z of LOG power", yscale="log")
    fig.tight_layout(); fig.savefig(OUT / "zscore_raw_vs_log.png", dpi=150); plt.close(fig)

    (OUT / "SUMMARY.md").write_text("\n".join(L))
    print("\n".join(L))
    print(f"\nWrote outputs to {OUT}")


if __name__ == "__main__":
    main()
