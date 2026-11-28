"""
Phase 1 read-only check of the per-run task logs (audit item D7; feeds C2, C4, M2, M12).

The task code (cogdisc_task_v11c_1_eyetrack_AS.m) writes, for every run, a text log
<baseName>_logP.txt next to <baseName>_gripforce.csv. Its header records:
  MVC (AU), MRICompatible_DYN (0/1), DYN_S/N, GripBaseln
and one row per trial with event onsets (s, from run start), the grip level, correctness,
and Trial_RT (RT measured from the response-screen onset).

The task code accepts three dynamometer serial numbers:
  MR-compatible: 4115258, 4113735      non-MR: 4115263

This script:
  1. finds every *_logP.txt under gripforce_root (and behavioral_root, if given),
  2. parses device S/N, MR flag, MVC and grip baseline per run  -> device_by_run.csv
  3. measures the real event intervals per trial                 -> event_intervals.csv
  4. summarizes intervals and devices                            -> device_and_timing.md
  5. if reports/diagnostics/phase1/outlier_trials.csv and feature_variants.csv exist
     (from phase1_epoch_diagnostics.py), cross-tabulates outliers and update rate by device.

Changes nothing. Usage (repo root): python3 scripts/diagnostics/phase1_device_log_check.py
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "diagnostics" / "phase1"
OUT.mkdir(parents=True, exist_ok=True)

HEADER_RE = re.compile(
    r"MVC:\s*(?P<mvc>[-\d.]+)\s*AU"
    r"(?:\s*MRICompatible_DYN:\s*(?P<mr>-?\d+))?"
    r"(?:\s*DYN_S/N:\s*(?P<sn>[^\s]*))?"
    r"(?:\s*GripBaseln:\s*(?P<base>[-\d.]+))?"
)
NAME_RE = re.compile(r"subject(?P<subject>BAP\d+)_(?P<task>[A-Za-z]+)_session(?P<session>\d+)_run(?P<run>\d+)_", re.I)
KNOWN_SN = {"4115258": "MR-compatible", "4113735": "MR-compatible", "4115263": "non-MR"}
INTERVALS = {  # (later column, earlier column, nominal seconds from task code)
    "gauge (blankST - TrialST)": ("blankST", "TrialST", 3.00),
    "blank (fixST - blankST)": ("fixST", "blankST", 0.25),
    "fixation (A/V_ST - fixST)": ("A/V_ST", "fixST", 0.50),
    "stimuli (relaxST - A/V_ST)": ("relaxST", "A/V_ST", 0.70),
    "relax (Resp1ST - relaxST)": ("Resp1ST", "relaxST", 0.25),
}


def parse_log(path: Path) -> tuple[dict, pd.DataFrame]:
    text = path.read_text(errors="replace")
    meta = {"log_file": path.name, "folder": "OutsideScanner" if "OutsideScanner" in path.parts else
            ("InsideScanner" if "InsideScanner" in path.parts else "other")}
    m = NAME_RE.search(path.name)
    if m:
        meta.update(subject_id=m["subject"].upper(), task=m["task"], session_num=int(m["session"]), run_num=int(m["run"]))
    h = HEADER_RE.search(text)
    if h:
        meta.update(mvc_log=float(h["mvc"]), mr_compatible=h["mr"], dyn_sn=h["sn"] or "",
                    grip_baseline=float(h["base"]) if h["base"] else np.nan)
    lines = text.splitlines()
    hdr_i = next((i for i, ln in enumerate(lines) if ln.strip().startswith("Trial#")), None)
    if hdr_i is None:
        return meta, pd.DataFrame()
    cols = [c.strip() for c in lines[hdr_i].split("\t")]
    rows = []
    for ln in lines[hdr_i + 1:]:
        if not ln.strip() or ln.lstrip().startswith("%"):
            continue
        vals = [v.strip() for v in ln.split("\t")]
        if len(vals) >= len(cols):
            rows.append(vals[:len(cols)])
    df = pd.DataFrame(rows, columns=cols).apply(pd.to_numeric, errors="coerce")
    for k in ("subject_id", "task", "session_num", "run_num"):
        if k in meta:
            df[k] = meta[k]
    return meta, df


def main() -> None:
    cfg = REPO / "config" / "paths.local.yaml"
    paths = yaml.safe_load((cfg if cfg.exists() else REPO / "config" / "paths.example.yaml").read_text())
    roots = [Path(paths["gripforce_root"]), Path(paths["behavioral_root"])]
    logs = sorted({p for r in roots if r.exists() for p in r.rglob("*_logP.txt")})
    lines = ["# Device and event-timing check from *_logP.txt", "",
             f"Log files found: {len(logs)} (searched: {', '.join(str(r) for r in roots)})", ""]
    if not logs:
        lines.append("NO *_logP.txt files found. Ask where the per-run task logs / .mat files are stored.")
        (OUT / "device_and_timing.md").write_text("\n".join(lines)); print("\n".join(lines)); return

    metas, trials = [], []
    for p in logs:
        meta, df = parse_log(p)
        metas.append(meta)
        if not df.empty:
            trials.append(df)
    dev = pd.DataFrame(metas)
    # Older logs have no S/N field (NaN) or an empty one (""); treat both as "not recorded".
    dev["dyn_sn"] = dev.get("dyn_sn", pd.Series(index=dev.index, dtype=object)).fillna("").astype(str).str.strip()
    dev.loc[dev["dyn_sn"] == "", "dyn_sn"] = "not recorded"
    dev["device_class"] = dev["dyn_sn"].map(KNOWN_SN).fillna("not recorded / unknown")
    dev["is_task"] = dev.get("task", pd.Series(index=dev.index, dtype=object)).astype(str).str.contains("oddball", case=False)
    dev.to_csv(OUT / "device_by_run.csv", index=False)
    lines += ["## Runs per device serial number and MR flag",
              dev.groupby(["dyn_sn", "mr_compatible", "device_class", "folder"], dropna=False).size().to_string(), "",
              "## Participants per device serial number",
              dev.groupby("dyn_sn", dropna=False)["subject_id"].nunique().to_string(), "",
              "## In-scanner task runs only: runs per S/N",
              dev[(dev["folder"] == "InsideScanner") & dev["is_task"]].groupby("dyn_sn").size().to_string(), "",
              "## Participants with more than one RECORDED S/N (in-scanner task runs)",
              (dev[(dev["folder"] == "InsideScanner") & dev["is_task"] & (dev["dyn_sn"] != "not recorded")]
               .groupby("subject_id")["dyn_sn"].nunique().loc[lambda s: s > 1].to_string() or "none"), "",
              "## Grip baseline (raw units) by device", dev.groupby("dyn_sn", dropna=False)["grip_baseline"].describe().to_string(), ""]

    if trials:
        tr = pd.concat(trials, ignore_index=True)
        out = tr[[c for c in ("subject_id", "task", "session_num", "run_num", "Trial#", "Hi Grip?", "isCorrect?", "Trial_RT") if c in tr]].copy()
        lines.append("## Event intervals (s): measured vs nominal")
        for name, (a, b, nom) in INTERVALS.items():
            if a in tr and b in tr:
                out[name] = tr[a] - tr[b]
                d = out[name].describe(percentiles=[.01, .5, .99])
                lines.append(f"- {name}: nominal {nom:.2f}; median {d['50%']:.3f}; 1–99% [{d['1%']:.3f}, {d['99%']:.3f}]; n = {int(d['count'])}")
        if "Trial_RT" in out:
            rt = out.loc[out["Trial_RT"] > 0, "Trial_RT"]
            lines.append(f"- Trial_RT (from response-screen onset): median {rt.median():.3f}; share < 0.200 s: {np.mean(rt < 0.2):.4f}")
        out.to_csv(OUT / "event_intervals.csv", index=False)
        lines.append("")

    ol, fx = OUT / "outlier_trials.csv", OUT / "feature_variants.csv"
    if ol.exists() and fx.exists():
        o = pd.read_csv(ol); f = pd.read_csv(fx)
        key = ["subject_id", "session_num", "run_num"]
        dk = dev[key + ["dyn_sn", "device_class"]].drop_duplicates(key)
        o = o.merge(dk, on=key, how="left"); f = f.merge(dk, on=key, how="left")
        lines += ["## |z_raw| > 3.5 trials by device", o.groupby(["dyn_sn", "is_high"], dropna=False).size().to_string(), "",
                  "## Effective update rate and smallest force step by device (from feature_variants.csv)",
                  f.groupby("dyn_sn", dropna=False)[["effective_update_hz", "min_step_au", "frac_dt_gt_1p5x"]].median().to_string(), "",
                  "## Published tremor power (median) by device and grip",
                  f.groupby(["dyn_sn", "is_high"], dropna=False)["tremor_published"].median().to_string(), ""]
    else:
        lines.append("Run phase1_epoch_diagnostics.py first to get the outlier and update-rate cross-tabs by device.")

    (OUT / "device_and_timing.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
