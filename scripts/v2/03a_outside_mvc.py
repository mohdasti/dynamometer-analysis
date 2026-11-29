"""
Phase 3, step 03a: external grip-strength measure for the validity check (plan section 9; decision log G1d, I10).
No file named "Vernier" exists. The independent strength measure available is the MVC calibration recorded
OUTSIDE the scanner on the non-MRI dynamometer (log header "MRI Compatible DYN: 0"), in *_MVCnPRAC_*_mvc.txt files.
Rule (fixed before looking at any association): per participant, the MEDIAN of all such MVC values
(robust to a single aborted calibration). The participant ID comes from the sub-BAPxxx folder, because some
file names carry typos. Units are device AU; only rank correlations are used.
Output: outputs/v2/private/mvic_external.csv (subject_id, mvic, n_files)  -> read by 03_validity.R
Usage (repo root): python3 scripts/v2/03a_outside_mvc.py
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import yaml

REPO = Path(__file__).resolve().parents[2]
PRIV = REPO / "outputs" / "v2" / "private"
PRIV.mkdir(parents=True, exist_ok=True)
MVC_RE = re.compile(r"MVC:\s*([-\d.]+)")
SUB_RE = re.compile(r"sub-(BAP\d+)", re.I)


def main() -> None:
    cfg = REPO / "config" / "paths.local.yaml"
    paths = yaml.safe_load((cfg if cfg.exists() else REPO / "config" / "paths.example.yaml").read_text())
    rows = []
    for p in Path(paths["gripforce_root"]).rglob("*_mvc.txt"):
        if "mvcnprac" not in p.name.lower():
            continue
        head = p.read_text(errors="replace")[:400]
        if not re.search(r"MRI\s*Compatible[_ ]DYN:\s*0", head):
            continue
        m, s = MVC_RE.search(head), next((SUB_RE.search(part) for part in p.parts if SUB_RE.search(part)), None)
        if m and s:
            rows.append(dict(subject_id=s.group(1).upper(), mvc=float(m.group(1))))
    df = pd.DataFrame(rows)
    out = df.groupby("subject_id")["mvc"].agg(mvic="median", n_files="size").reset_index()
    out.to_csv(PRIV / "mvic_external.csv", index=False)
    print(f"files used: {len(df)}; participants: {len(out)}")
    print(out[["mvic", "n_files"]].describe().round(1).to_string())


if __name__ == "__main__":
    main()
