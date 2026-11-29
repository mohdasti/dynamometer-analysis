"""
Diagnostic (read-only): are the 144 runs with "no in-scanner grip file" really missing, or misfiled?
For each such run (from outputs/v2/private/run_coverage_diag.csv), searches EVERY *_gripforce.csv under gripforce_root
(any folder, relaxed file-name pattern) for the same participant (from the sub-BAPxxx folder), task, session and run.
For each candidate it reports: folder (relative to the participant folder), whether its column-4 trials cover the
v3 trials, and the device recorded in its _logP.txt header ("MRICompatible_DYN: 1" = scanner device S/N 4115258;
"MRI Compatible DYN: 0" = outside-scanner Vernier). The device header, not the folder name, says where a run was recorded.
Output: outputs/v2/private/missing_run_search.csv (participant-level; gitignored) and a summary on screen.
Usage (repo root): python3 scripts/v2/diag_find_missing_runs.py
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import yaml

REPO = Path(__file__).resolve().parents[2]
PRIV = REPO / "outputs" / "v2" / "private"
KEY = ["subject_id", "session_num", "run_num", "task_modality"]
TAG = {"aud": "aoddball", "vis": "voddball"}
SUB_RE = re.compile(r"sub-(BAP\d+)", re.I)
NAME_RE = re.compile(r"(?P<task>[AV]oddball)_session(?P<ses>\d+)_run_?(?P<run>\d+)", re.I)


def device(log: Path) -> str:
    if not log.exists():
        return "no log"
    h = log.read_text(errors="replace")[:600]
    if re.search(r"MRICompatible_DYN:\s*1", h):
        sn = re.search(r"DYN_S/N:\s*(\S+)", h)
        return f"scanner device (S/N {sn.group(1) if sn else '?'})"
    if re.search(r"MRI\s*Compatible[_ ]DYN:\s*0", h):
        return "outside-scanner device"
    return "unknown header"


def main() -> None:
    cfg = REPO / "config" / "paths.local.yaml"
    paths = yaml.safe_load((cfg if cfg.exists() else REPO / "config" / "paths.example.yaml").read_text())
    root = Path(paths["gripforce_root"])
    beh = pd.read_csv(Path(paths["behavioral_root"]) / "bap_beh_trialdata_v3.csv", low_memory=False,
                      usecols=KEY + ["trial_num"])
    v3 = beh.groupby(KEY)["trial_num"].apply(set)
    miss = pd.read_csv(PRIV / "run_coverage_diag.csv")
    miss = miss[miss["reason"] == "no in-scanner grip file"]
    want_keys = set(map(tuple, miss[KEY].itertuples(index=False)))

    index = {}
    for p in root.rglob("*_gripforce.csv"):
        s = next((SUB_RE.search(x) for x in p.parts if SUB_RE.search(x)), None)
        m = NAME_RE.search(p.name)
        if not (s and m):
            continue
        task = "aud" if m["task"].lower() == "aoddball" else "vis"
        index.setdefault((s.group(1).upper(), int(m["ses"]), int(m["run"]), task), []).append(p)

    rows = []
    for key in sorted(want_keys):
        want = v3.get(key, set())
        for p in index.get(key, []):
            sub_dir = next(i for i, x in enumerate(p.parts) if SUB_RE.search(x))
            have = set(pd.read_csv(p, header=None, usecols=[3])[3].round().astype(int))
            rows.append(dict(zip(KEY, key), file=p.name, folder="/".join(p.parts[sub_dir + 1:-1]),
                             v3_trials=len(want), trials_in_file=len(have), covers_v3=bool(want) and want <= have,
                             device=device(p.with_name(p.name.replace("_gripforce.csv", "_logP.txt")))))
        if not index.get(key):
            rows.append(dict(zip(KEY, key), file="(none anywhere)", v3_trials=len(want)))
    out = pd.DataFrame(rows)
    out.to_csv(PRIV / "missing_run_search.csv", index=False)
    found = out[out["file"] != "(none anywhere)"]
    print(f"runs searched: {len(want_keys)}; runs with >= 1 candidate file anywhere: {found.groupby(KEY).ngroups}")
    if len(found):
        print("\nCandidates by folder and device (files):")
        print(found.groupby(["folder", "device"]).size().to_string())
        ok = found[found["covers_v3"] & found["device"].str.startswith("scanner")]
        print(f"\nRecoverable under the device rule (scanner device in log header AND covers v3 trials): "
              f"{ok.groupby(KEY).ngroups} runs, {ok['subject_id'].nunique()} participants")
    print("\nPer-run detail (participant-level; paste in chat only, never commit):")
    print(out.to_string(index=False, max_colwidth=70))


if __name__ == "__main__":
    main()
