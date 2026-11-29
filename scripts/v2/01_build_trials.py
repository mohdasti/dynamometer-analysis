"""
Phase 3, step 01: rebuild the grip trials from the raw files (analysis_plan_v2.md, section 4).

What it does
  * Reads in-scanner oddball grip files only (sessions 2-3, *InsideScanner* folders). No allowlist:
    BAP166/BAP171 practice files under OutsideScanner are never read.
  * Groups samples by SOURCE FILE and COLUMN-4 TRIAL NUMBER (never by a counted index).
  * Chooses one file per subject x session x run x task: the file whose column-4 trial set covers
    the v3 behavioral trials of that run; if several qualify, the latest timestamp; if none, the run is excluded.
  * Reads the matching <baseName>_logP.txt: run MVC (header) and per-trial log rows.
  * Asserts log 'Hi Grip?' == v3 grip level for every kept trial (aborts on any mismatch).
  * Target force per run = 0.40 x (log-header MVC of that run) for high grip, 0.05 x for low grip.
  * Asserts exactly one gauge segment (the first segment, >= 200 samples) per kept trial.

Outputs
  outputs/v2/private/trials_high.csv      one row per kept HIGH-grip trial, grip + log fields, NO outcomes
  outputs/v2/private/gauge_samples.csv.gz high-grip gauge samples (trial key, col2 time, force)
  outputs/v2/private/file_selection.csv   every candidate file and the decision taken
  outputs/v2/flow.csv                     aggregate counts per step (no participant IDs)

Usage (repo root): python3 scripts/v2/01_build_trials.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "outputs" / "v2"
PRIV = OUT / "private"
PRIV.mkdir(parents=True, exist_ok=True)

FNAME_RE = re.compile(
    r"subject(?P<subject>BAP\d+)_(?P<task>Aoddball|Voddball)_session(?P<session>\d+)_run(?P<run>\d+)_"
    r"(?P<mo>\d+)_(?P<dd>\d+)_(?P<hh>\d+)_(?P<mi>\d+)_gripforce\.csv$", re.I)
TASK_MAP = {"aoddball": "aud", "voddball": "vis"}
TARGET_PROP = {True: 0.40, False: 0.05}
MIN_GAUGE_ROWS = 200
MVC_RE = re.compile(r"MVC:\s*([-\d.]+)")


def truthy(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.lower().isin(["true", "1", "1.0"])


def read_log(path: Path) -> tuple[float, pd.DataFrame]:
    text = path.read_text(errors="replace")
    m = MVC_RE.search(text)
    mvc = float(m.group(1)) if m else np.nan
    lines = text.splitlines()
    i = next((k for k, ln in enumerate(lines) if ln.strip().startswith("Trial#")), None)
    if i is None:
        return mvc, pd.DataFrame()
    cols = [c.strip() for c in lines[i].split("\t")]
    rows = [[v.strip() for v in ln.split("\t")][:len(cols)] for ln in lines[i + 1:]
            if ln.strip() and not ln.lstrip().startswith("%") and len(ln.split("\t")) >= len(cols)]
    return mvc, pd.DataFrame(rows, columns=cols).apply(pd.to_numeric, errors="coerce")


def main() -> None:
    cfg = REPO / "config" / "paths.local.yaml"
    paths = yaml.safe_load((cfg if cfg.exists() else REPO / "config" / "paths.example.yaml").read_text())
    grip_root, beh_root = Path(paths["gripforce_root"]), Path(paths["behavioral_root"])

    beh = pd.read_csv(beh_root / "bap_beh_trialdata_v3.csv", low_memory=False)
    beh = beh[beh["task_modality"].isin(["aud", "vis"])].copy()
    beh["is_high"] = truthy(beh["is_high_grip"])
    beh_runs = beh.groupby(["subject_id", "session_num", "run_num", "task_modality"])["trial_num"].apply(set)

    flow = [dict(step="v3 behavioral trials (aud+vis)", participants=beh.subject_id.nunique(), trials=len(beh),
                 high=int(beh.is_high.sum()), low=int((~beh.is_high).sum()))]

    files = []
    for p in sorted(grip_root.rglob("*_gripforce.csv")):
        if not any(part.lower() == "insidescanner" for part in p.parts):
            continue
        m = FNAME_RE.search(p.name)
        if not m or int(m["session"]) not in (2, 3):
            continue
        files.append(dict(path=p, subject_id=m["subject"].upper(), task_modality=TASK_MAP[m["task"].lower()],
                          session_num=int(m["session"]), run_num=int(m["run"]),
                          stamp=(int(m["mo"]), int(m["dd"]), int(m["hh"]), int(m["mi"]))))
    if not files:
        sys.exit("ABORT: no in-scanner oddball grip files found under gripforce_root (folder name InsideScanner, sessions 2-3).")
    fdf = pd.DataFrame(files)

    sel_rows, kept_trials, samples = [], [], []
    for key, grp in fdf.groupby(["subject_id", "session_num", "run_num", "task_modality"]):
        want = beh_runs.get(key, set())
        cands = []
        for r in grp.itertuples(index=False):
            raw = pd.read_csv(r.path, header=None, usecols=range(4),
                              names=["force", "t_seg", "t_vpx", "trial"], dtype=float)
            have = set(raw["trial"].round().astype(int).unique())
            cands.append((r, raw, have))
        ok = [c for c in cands if want and want <= c[2]]
        chosen = max(ok, key=lambda c: c[0].stamp) if ok else None
        for r, raw, have in cands:
            sel_rows.append(dict(subject_id=key[0], session_num=key[1], run_num=key[2], task_modality=key[3],
                                 file=r.path.name, n_trials_in_file=len(have), v3_trials=len(want),
                                 covers_v3=bool(want) and want <= have,
                                 decision="kept" if chosen is not None and r is chosen[0] else
                                 ("excluded: no file covers v3 trials" if chosen is None else "excluded: not chosen")))
        if chosen is None:
            continue
        r, raw, _ = chosen
        kept_row = next(x for x in sel_rows[-len(cands):] if x["decision"] == "kept")
        logp = r.path.with_name(r.path.name.replace("_gripforce.csv", "_logP.txt"))
        if not logp.exists():
            kept_row["decision"] = "excluded: log file missing"
            continue
        mvc_log, log = read_log(logp)
        if log.empty or not np.isfinite(mvc_log) or mvc_log <= 0:
            kept_row["decision"] = "excluded: log unreadable or MVC <= 0"
            continue
        log = log.rename(columns={"Trial#": "trial_num", "Hi Grip?": "log_high", "TrialST": "TrialST",
                                  "EoT": "EoT", "isCorrect?": "log_correct"}).set_index("trial_num")
        raw["trial"] = raw["trial"].round().astype(int)
        raw["seg"] = np.r_[1, (np.diff(raw["t_seg"].to_numpy()) < 0).astype(int)].cumsum()
        for tno in sorted(want):
            tr = raw[raw["trial"] == tno]
            segs = tr.groupby("seg", sort=True).size()
            big = segs[segs >= MIN_GAUGE_ROWS]
            if len(big) != 1 or big.index[0] != segs.index[0]:
                raise AssertionError(f"Trial {key}, {tno}: expected exactly one gauge segment first; got {segs.to_dict()}")
            if tno not in log.index:
                raise AssertionError(f"Trial {key}, {tno} missing from log {logp.name}")
            lr = log.loc[tno]
            g = tr[tr["seg"] == segs.index[0]]
            prev = log.loc[tno - 1] if (tno - 1) in log.index else None
            kept_trials.append(dict(
                subject_id=key[0], session_num=key[1], run_num=key[2], task_modality=key[3], trial_num=tno,
                source_file=r.path.name, log_file=logp.name, mvc_log=mvc_log,
                log_high=bool(lr["log_high"] == 1),
                target_force=TARGET_PROP[bool(lr["log_high"] == 1)] * mvc_log,
                n_gauge=len(g),
                prev_high=float(prev["log_high"] == 1) if prev is not None else np.nan,
                prev_correct=float(prev["log_correct"]) if prev is not None and np.isfinite(prev["log_correct"]) else np.nan,
                iti_s=float(lr["TrialST"] - prev["EoT"]) if prev is not None else np.nan))
            if lr["log_high"] == 1:
                samples.append(pd.DataFrame(dict(subject_id=key[0], session_num=key[1], run_num=key[2],
                                                 task_modality=key[3], trial_num=tno,
                                                 t_seg=g["t_seg"].to_numpy(), t_vpx=g["t_vpx"].to_numpy(),
                                                 force=g["force"].to_numpy())))

    sel = pd.DataFrame(sel_rows)
    sel.to_csv(PRIV / "file_selection.csv", index=False)
    trials = pd.DataFrame(kept_trials)
    k = ["subject_id", "session_num", "run_num", "task_modality", "trial_num"]
    chk = trials.merge(beh[k + ["is_high"]], on=k, how="left")
    bad = chk[chk["is_high"] != chk["log_high"]]
    n_matched = len(trials)
    n_hi_matched = int(trials["log_high"].sum())
    n_part_matched = trials["subject_id"].nunique()
    if len(bad):
        bad.to_csv(PRIV / "grip_level_mismatch.csv", index=False)
        sys.exit(f"ABORT: {len(bad)} trials where log 'Hi Grip?' != v3 grip level. See outputs/v2/private/grip_level_mismatch.csv")
    # Responses faster than 200 ms after the response screen are invalid (Sun et al.; author, 2026-11-28).
    rt = beh[k + ["same_diff_resp_secs"]].drop_duplicates(k)
    rt["rt"] = pd.to_numeric(rt["same_diff_resp_secs"], errors="coerce")
    trials = trials.merge(rt[k + ["rt"]], on=k, how="left")
    fast = trials["rt"] < 0.200
    n_fast = int(fast.fillna(False).sum())
    n_fast_hi = int((fast.fillna(False) & trials["log_high"]).sum())
    trials_fast_participants = trials.loc[fast.fillna(False), "subject_id"].nunique()
    fast_keys = set(zip(
        trials.loc[fast.fillna(False), "subject_id"],
        trials.loc[fast.fillna(False), "session_num"].astype(int),
        trials.loc[fast.fillna(False), "run_num"].astype(int),
        trials.loc[fast.fillna(False), "task_modality"],
        trials.loc[fast.fillna(False), "trial_num"].astype(int),
    ))
    trials = trials.loc[~fast.fillna(False)].drop(columns="rt").reset_index(drop=True)
    samples = [s for s in samples if (
        s["subject_id"].iloc[0], int(s["session_num"].iloc[0]), int(s["run_num"].iloc[0]),
        s["task_modality"].iloc[0], int(s["trial_num"].iloc[0]),
    ) not in fast_keys]
    n_all, n_hi_all, n_part_all = len(trials), int(trials["log_high"].sum()), trials["subject_id"].nunique()
    trials = trials[trials["log_high"]].reset_index(drop=True)
    trials.to_csv(PRIV / "trials_high.csv", index=False)
    pd.concat(samples, ignore_index=True).to_csv(PRIV / "gauge_samples.csv.gz", index=False, compression="gzip")

    runs_v3 = beh.groupby(["subject_id", "session_num", "run_num", "task_modality"]).ngroups
    flow += [
        dict(step="runs in v3", participants=np.nan, trials=runs_v3, high=np.nan, low=np.nan),
        dict(step="runs with >1 candidate grip file", participants=np.nan,
             trials=int((sel.groupby(["subject_id", "session_num", "run_num", "task_modality"]).size() > 1).sum()),
             high=np.nan, low=np.nan),
        dict(step="runs kept (file selected and log found)", participants=np.nan,
             trials=int(trials.groupby(["subject_id", "session_num", "run_num", "task_modality"]).ngroups), high=np.nan, low=np.nan),
        dict(step="trials matched (in-scanner grip + log, v3-matched)", participants=n_part_matched,
             trials=n_matched, high=n_hi_matched, low=n_matched - n_hi_matched),
        dict(step="excluded: RT < 0.200 s from response screen", participants=int(trials_fast_participants),
             trials=n_fast, high=n_fast_hi, low=n_fast - n_fast_hi),
        dict(step="trials kept after RT exclusion", participants=n_part_all,
             trials=n_all, high=n_hi_all, low=n_all - n_hi_all),
        dict(step="v3 trials with RT < 0.200 s (includes runs not kept)", participants=np.nan,
             trials=int((pd.to_numeric(beh["same_diff_resp_secs"], errors="coerce") < 0.200).sum()), high=np.nan, low=np.nan),
    ]
    pd.DataFrame(flow).to_csv(OUT / "flow.csv", index=False)
    print(pd.DataFrame(flow).to_string(index=False))
    print("\nFile decisions:\n", sel["decision"].value_counts().to_string())


if __name__ == "__main__":
    main()
