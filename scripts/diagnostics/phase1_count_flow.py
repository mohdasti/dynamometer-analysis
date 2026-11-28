"""
Phase 1 read-only count reconciliation (audit item 25 / M10).

Rebuilds the participant and trial flow from the files the manuscript actually reads,
so every count in the paper can be matched to one table.

Reads:  config/paths.local.yaml -> behavioral_root/bap_beh_trialdata_v3.csv
        reports/analysis_trial_table.csv            (written by analysis/01_ingest.qmd)
        behavioral_root/LC Aging Subject Data master spreadsheet - demographics.csv (optional)
Writes: reports/diagnostics/phase1/flow_counts.md
        reports/diagnostics/phase1/flow_counts.csv

Usage (repo root): python3 scripts/diagnostics/phase1_count_flow.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "diagnostics" / "phase1"
OUT.mkdir(parents=True, exist_ok=True)


def truthy(s: pd.Series) -> pd.Series:
    return s.astype(str).str.lower().isin(["true", "1"])


def main() -> None:
    cfg = REPO / "config" / "paths.local.yaml"
    paths = yaml.safe_load((cfg if cfg.exists() else REPO / "config" / "paths.example.yaml").read_text())
    beh_root = Path(paths["behavioral_root"])
    v3 = pd.read_csv(beh_root / "bap_beh_trialdata_v3.csv")
    v3 = v3[v3["task_modality"].isin(["aud", "vis"])]
    tab = pd.read_csv(REPO / "reports" / "analysis_trial_table.csv")

    rows = []

    def add(stage, df, note=""):
        rows.append(dict(stage=stage, participants=df["subject_id"].nunique(), trials=len(df),
                         high=int(truthy(df["is_high_grip"]).sum()) if "is_high_grip" in df else np.nan,
                         low=int((~truthy(df["is_high_grip"])).sum()) if "is_high_grip" in df else np.nan,
                         note=note))

    add("v3 behavioral trials, aud+vis (after Sun et al. cleaning)", v3)
    add("analysis_trial_table.csv (manuscript 'analysis-ready')", tab, "source of 13,759 and n = 65")
    has_resp = tab[tab["resp_is_correct"].notna()]
    add("... with non-missing response", has_resp)
    has_feat = has_resp[has_resp["pow_05_3hz"].notna() & has_resp["pow_8_12hz"].notna()]
    add("... and non-missing band power", has_feat, "BAP196 (negative MVC) drops here")
    for lvl, name in ((True, "high"), (False, "low")):
        d = has_feat[truthy(has_feat["is_high_grip"]) == lvl].copy()
        z = (d["pow_8_12hz"] - d["pow_8_12hz"].mean()) / d["pow_8_12hz"].std()
        kept = d[z.abs() <= 3.5]
        removed = d[z.abs() > 3.5]
        add(f"{name} grip, before |z|>3.5 screen", d)
        add(f"{name} grip, after screen (modelled)", kept)
        rows.append(dict(stage=f"{name} grip, removed by screen", participants=removed["subject_id"].nunique(),
                         trials=len(removed), high=np.nan, low=np.nan,
                         note="subjects: " + ", ".join(sorted(removed["subject_id"].astype(str).unique()))))
    flow = pd.DataFrame(rows)
    flow.to_csv(OUT / "flow_counts.csv", index=False)

    lines = ["# Participant and trial flow (read-only reconstruction)", "", flow.to_string(index=False), ""]
    lines += ["## Participants in v3 but not in the analysis table",
              ", ".join(sorted(set(v3["subject_id"]) - set(tab["subject_id"]))) or "none", ""]
    lines += ["## Participants in the analysis table with no band power",
              ", ".join(sorted(set(tab["subject_id"]) - set(has_feat["subject_id"]))) or "none", ""]

    demo_path = beh_root / "LC Aging Subject Data master spreadsheet - demographics.csv"
    if demo_path.exists():
        demo = pd.read_csv(demo_path)
        lines += ["## Demographics file columns", ", ".join(map(str, demo.columns)), ""]
        id_col = next((c for c in demo.columns if "subject" in c.lower() or c.lower() in ("id", "sid")), None)
        age_col = next((c for c in demo.columns if c.lower().startswith("age")), None)
        sex_col = next((c for c in demo.columns if c.lower() in ("sex", "gender") or "sex" in c.lower()), None)
        if id_col and (age_col or sex_col):
            demo["_sid"] = demo[id_col].astype(str).str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
            for label, ids in (("analysis table", tab["subject_id"]), ("modelled high-grip", has_feat["subject_id"])):
                ids = set(ids.astype(str).str.upper().str.replace(r"[^A-Z0-9]", "", regex=True))
                sub = demo[demo["_sid"].isin(ids)]
                txt = f"- {label}: matched {len(sub)} of {len(ids)}"
                if age_col:
                    a = pd.to_numeric(sub[age_col], errors="coerce")
                    txt += f"; age M = {a.mean():.1f}, SD = {a.std():.1f}"
                if sex_col:
                    txt += f"; {sex_col} counts = {sub[sex_col].value_counts(dropna=False).to_dict()}"
                lines.append(txt)
        else:
            lines.append("Could not identify id/age/sex columns automatically; see column list above.")
    else:
        lines.append(f"Demographics file not found at {demo_path}")

    (OUT / "flow_counts.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
