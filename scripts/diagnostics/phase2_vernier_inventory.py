"""
Phase 2 read-only inventory: where are the outside-scanner (Vernier) MVIC values?

Ghaffari et al. (2025) measured MVIC with a Vernier hand dynamometer outside the scanner
(three squeezes per session, averaged) and used it to compare grip strength across people,
because the in-scanner Current Designs device was not linear. This script looks for those
values without changing anything.

It reports:
  1. every file under any *OutsideScanner* folder, grouped by extension and name pattern;
  2. files whose name or header suggests Vernier / MVIC / grip-strength data;
  3. columns in the behavioral_root spreadsheets whose names mention mvc/mvic/grip/strength/vernier/dynamometer;
  4. the MVC values in OutsideScanner _logP.txt headers (session-1 / practice MVC from the task code).

Writes: reports/diagnostics/phase2/vernier_inventory.md (gitignored folder)
Usage (repo root): python3 scripts/diagnostics/phase2_vernier_inventory.py
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import pandas as pd
import yaml

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "diagnostics" / "phase2"
OUT.mkdir(parents=True, exist_ok=True)
KEY = re.compile(r"vernier|mvic|mvc|grip|strength|dynamom|squeeze|force", re.I)
MVC_RE = re.compile(r"MVC:\s*([-\d.]+)")
NAME_RE = re.compile(r"subject(BAP\d+)_([A-Za-z]+)_session(\d+)_run(\d+)_", re.I)


def main() -> None:
    cfg = REPO / "config" / "paths.local.yaml"
    paths = yaml.safe_load((cfg if cfg.exists() else REPO / "config" / "paths.example.yaml").read_text())
    grip_root, beh_root = Path(paths["gripforce_root"]), Path(paths["behavioral_root"])
    L = ["# Vernier / outside-scanner MVIC inventory (read-only)", ""]

    outside = [p for p in grip_root.rglob("*") if p.is_file() and any("outsidescanner" in part.lower() for part in p.parts)]
    L += [f"## 1. Files under *OutsideScanner* folders: {len(outside)}",
          "By extension:", pd.Series(Counter(p.suffix.lower() for p in outside)).sort_values(ascending=False).to_string(), "",
          "By name pattern (digits replaced by #):",
          pd.Series(Counter(re.sub(r"\d+", "#", p.name) for p in outside)).sort_values(ascending=False).head(40).to_string(), ""]

    # Also look anywhere under both roots for non-gripforce files that look like Vernier exports
    cands = []
    for root in (grip_root, beh_root):
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if not p.is_file() or p.name.endswith("_gripforce.csv") or p.name.endswith("_logP.txt"):
                continue
            if p.suffix.lower() in {".cmbl", ".gmbl", ".qmbl", ".ga3"} or KEY.search(p.name):
                cands.append(p)
    L += [f"## 2. Candidate Vernier/MVIC files anywhere under the data roots: {len(cands)}"]
    for p in cands[:200]:
        line = f"- {p}"
        if p.suffix.lower() in {".csv", ".txt"}:
            try:
                head = p.read_text(errors="replace").splitlines()[:2]
                line += "  | header: " + " / ".join(h[:150] for h in head)
            except OSError:
                pass
        L.append(line)
    L.append("")

    L += ["## 3. Spreadsheet columns mentioning grip/MVC/strength in behavioral_root"]
    for p in sorted(beh_root.glob("*")):
        if p.suffix.lower() == ".csv":
            try:
                for hdr_row in (0, 1, 2):
                    cols = pd.read_csv(p, nrows=0, header=hdr_row).columns.astype(str)
                    hits = [c for c in cols if KEY.search(c)]
                    if hits:
                        L.append(f"- {p.name} (header row {hdr_row}): {hits}")
                        break
            except Exception as exc:  # noqa: BLE001
                L.append(f"- {p.name}: could not read ({exc})")
        elif p.suffix.lower() in {".xlsx", ".xls"}:
            try:
                xl = pd.ExcelFile(p)
                for sh in xl.sheet_names:
                    cols = xl.parse(sh, nrows=0).columns.astype(str)
                    hits = [c for c in cols if KEY.search(c)]
                    if hits:
                        L.append(f"- {p.name} [{sh}]: {hits}")
            except Exception as exc:  # noqa: BLE001
                L.append(f"- {p.name}: could not read ({exc})")
    L.append("")

    rows = []
    for p in outside:
        if p.name.endswith("_logP.txt"):
            m = MVC_RE.search(p.read_text(errors="replace"))
            n = NAME_RE.search(p.name)
            if m and n:
                rows.append(dict(subject_id=n.group(1).upper(), task=n.group(2), session=int(n.group(3)), mvc_log=float(m.group(1))))
    if rows:
        d = pd.DataFrame(rows)
        L += ["## 4. MVC in OutsideScanner task logs (Current Designs, outside scanner)",
              f"participants: {d.subject_id.nunique()}; logs: {len(d)}",
              d.groupby("session").mvc_log.describe().to_string(), ""]
    (OUT / "vernier_inventory.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
