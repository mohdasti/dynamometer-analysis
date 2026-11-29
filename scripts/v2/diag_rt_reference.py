"""
Diagnostic (read-only): what is v3 `same_diff_resp_secs` measured from? (audit D10; decision log I3)
The 0.200 s exclusion is only correct if v3 RT is timed from the response-screen onset, as the task code times
Trial_RT. If v3 RT were timed from probe offset, the equivalent cutoff would be 0.450 s.
Compares v3 RT with the task log's Trial_RT on every kept run. Prints aggregates only.
Usage (repo root): python3 scripts/v2/diag_rt_reference.py
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

REPO = Path(__file__).resolve().parents[2]
PRIV = REPO / "outputs" / "v2" / "private"
K = ["subject_id", "session_num", "run_num", "task_modality", "trial_num"]

spec = importlib.util.spec_from_file_location("b", REPO / "scripts" / "v2" / "01_build_trials.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)


def main() -> None:
    cfg = REPO / "config" / "paths.local.yaml"
    paths = yaml.safe_load((cfg if cfg.exists() else REPO / "config" / "paths.example.yaml").read_text())
    grip_root = Path(paths["gripforce_root"])
    beh = pd.read_csv(Path(paths["behavioral_root"]) / "bap_beh_trialdata_v3.csv", low_memory=False,
                      usecols=K + ["same_diff_resp_secs"])
    sel = pd.read_csv(PRIV / "file_selection.csv")
    sel = sel[sel["decision"] == "kept"]
    index = {p.name: p for p in grip_root.rglob("*_logP.txt")}
    rows = []
    for r in sel.itertuples(index=False):
        lp = index.get(r.file.replace("_gripforce.csv", "_logP.txt"))
        if lp is None:
            continue
        _, log = b.read_log(lp)
        if log.empty or "Trial_RT" not in log:
            continue
        t = log[["Trial#", "Trial_RT"]].rename(columns={"Trial#": "trial_num", "Trial_RT": "log_rt"})
        for c, v in zip(K[:4], (r.subject_id, r.session_num, r.run_num, r.task_modality)):
            t[c] = v
        rows.append(t)
    lg = pd.concat(rows, ignore_index=True)
    d = lg.merge(beh, on=K, how="inner")
    d["v3_rt"] = pd.to_numeric(d["same_diff_resp_secs"], errors="coerce")
    d = d[np.isfinite(d["v3_rt"]) & np.isfinite(d["log_rt"]) & (d["log_rt"] > 0)]
    diff = d["v3_rt"] - d["log_rt"]
    print(f"trials compared: {len(d)}")
    print(f"v3 RT  quantiles (0, 1, 5, 50%): {np.round(d['v3_rt'].quantile([0, .01, .05, .5]).to_numpy(), 3)}")
    print(f"log RT quantiles (0, 1, 5, 50%): {np.round(d['log_rt'].quantile([0, .01, .05, .5]).to_numpy(), 3)}")
    print(f"v3 - log: median {diff.median():.4f} s; IQR {diff.quantile(.25):.4f} to {diff.quantile(.75):.4f}; "
          f"share within 0.010 s: {(diff.abs() <= 0.010).mean():.3f}; Pearson r: {d['v3_rt'].corr(d['log_rt']):.4f}")
    print(f"v3 RT < 0.200 s: {(d['v3_rt'] < .2).sum()};  log RT < 0.200 s: {(d['log_rt'] < .2).sum()};  "
          f"v3 RT < 0.450 s: {(d['v3_rt'] < .45).sum()}")


if __name__ == "__main__":
    main()
