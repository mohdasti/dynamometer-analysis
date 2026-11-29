"""
Diagnostic for 01_build_trials.py exclusions (read-only; changes nothing).
For every v3 run that 01 did not keep, says why, in enough detail to judge whether the rule worked as intended:
  * no grip file at all in an InsideScanner folder for that subject x session x run x task
  * a grip file exists but no file covers all v3 trials: how many v3 trials are missing from the best file,
    and whether they are a block at the end (an aborted run) or scattered
  * log missing: which *_logP.txt files exist in the same folder for the same subject x task x session x run
Output: outputs/v2/private/run_coverage_diag.csv (participant-level; gitignored) and a short summary on screen.
Usage (repo root): python3 scripts/v2/diag_run_coverage.py
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import yaml

REPO = Path(__file__).resolve().parents[2]
PRIV = REPO / "outputs" / "v2" / "private"
KEY = ["subject_id", "session_num", "run_num", "task_modality"]
TAG = {"aud": "Aoddball", "vis": "Voddball"}


def main() -> None:
    cfg = REPO / "config" / "paths.local.yaml"
    paths = yaml.safe_load((cfg if cfg.exists() else REPO / "config" / "paths.example.yaml").read_text())
    grip_root = Path(paths["gripforce_root"])
    beh = pd.read_csv(Path(paths["behavioral_root"]) / "bap_beh_trialdata_v3.csv", low_memory=False,
                      usecols=KEY + ["trial_num"])
    beh = beh[beh["task_modality"].isin(["aud", "vis"])]
    v3 = beh.groupby(KEY)["trial_num"].apply(lambda s: sorted(set(s)))
    sel = pd.read_csv(PRIV / "file_selection.csv")
    kept = set(map(tuple, sel.loc[sel["decision"] == "kept", KEY].itertuples(index=False)))

    rows = []
    for key, want in v3.items():
        if key in kept:
            continue
        sid, ses, run, task = key
        s = sel[(sel[KEY] == pd.Series(key, index=KEY)).all(axis=1)]
        row = dict(zip(KEY, key), v3_trials=len(want))
        if s.empty:
            row["reason"] = "no in-scanner grip file"
        elif s["decision"].str.contains("log").any():
            row["reason"] = "log missing or unreadable"
            gfile = s.loc[s["decision"].str.contains("log"), "file"].iloc[0]
            folder = next((p.parent for p in grip_root.rglob(gfile)), None)
            pat = re.compile(rf"{TAG[task]}_session{ses}_run{run}_.*_logP\.txt$", re.I)
            logs = sorted(p.name for p in folder.iterdir() if pat.search(p.name)) if folder else []
            row["grip_file"] = gfile
            row["logP_files_same_run"] = " | ".join(logs) if logs else "(none)"
        else:
            row["reason"] = "no file covers all v3 trials"
            best = s.sort_values("n_trials_in_file", ascending=False).iloc[0]
            path = next(grip_root.rglob(best["file"]), None)
            have = set(pd.read_csv(path, header=None, usecols=[3])[3].round().astype(int)) if path else set()
            missing = [t for t in want if t not in have]
            row.update(grip_file=best["file"], candidate_files=len(s), trials_in_best=len(have),
                       v3_missing_from_best=len(missing), missing_trials=",".join(map(str, missing[:30])),
                       missing_is_tail_block=bool(missing) and missing == want[-len(missing):])
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(PRIV / "run_coverage_diag.csv", index=False)
    print("Runs in v3 not kept, by reason:\n", out["reason"].value_counts().to_string())
    nc = out[out["reason"] == "no file covers all v3 trials"]
    if len(nc):
        print("\nNo-cover runs: v3 trials missing from the best file (value: number of runs)")
        print(nc["v3_missing_from_best"].value_counts().sort_index().to_string())
        print("missing trials form a tail block:", int(nc["missing_is_tail_block"].sum()), "of", len(nc))
    lm = out[out["reason"] == "log missing or unreadable"]
    if len(lm):
        print("\nLog-missing runs with another _logP.txt for the same run in the folder:",
              int((lm["logP_files_same_run"] != "(none)").sum()), "of", len(lm))
    print("\nParticipants with >= 1 run lost:", out["subject_id"].nunique())
    print("\nPer-run detail (participant-level; paste in chat only, never commit):")
    print(out.to_string(index=False, max_colwidth=90))


if __name__ == "__main__":
    main()
