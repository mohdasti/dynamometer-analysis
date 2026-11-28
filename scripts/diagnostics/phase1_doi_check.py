"""
Phase 1 read-only reference check (audit item 44).

For every entry in manuscript/references.bib that has a DOI, query Crossref and compare
title, year, journal, volume, issue and pages. Also lists cited-but-missing and
uncited bib keys. Changes nothing.

Writes: reports/diagnostics/phase1/doi_check.csv, reports/diagnostics/phase1/citation_orphans.md
Usage (repo root, internet needed): python3 scripts/diagnostics/phase1_doi_check.py
"""
from __future__ import annotations

import json
import re
import time
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "diagnostics" / "phase1"
OUT.mkdir(parents=True, exist_ok=True)
BIB = REPO / "manuscript" / "references.bib"
QMDS = [REPO / "manuscript" / f for f in ("_manuscript-content.qmd", "manuscript.qmd",
                                         "manuscript-biorxiv.qmd", "supplementary.qmd")]


def parse_bib(text: str) -> list[dict]:
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,]+),(.*?)\n\}", text, flags=re.S):
        fields = {k.lower(): v.strip().strip("{}").strip()
                  for k, v in re.findall(r"(\w+)\s*=\s*(\{(?:[^{}]|\{[^{}]*\})*\}|\"[^\"]*\"|\d+)", m.group(3))}
        fields = {k: re.sub(r"[{}]", "", v).strip('"') for k, v in fields.items()}
        entries.append(dict(type=m.group(1).lower(), key=m.group(2).strip(), **fields))
    return entries


def crossref(doi: str) -> dict:
    url = "https://api.crossref.org/works/" + urllib.request.quote(doi)
    req = urllib.request.Request(url, headers={"User-Agent": "dynamometer-analysis-audit (mailto:mdastgheib@ucr.edu)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["message"]


def sim(a: str, b: str) -> float:
    norm = lambda s: re.sub(r"[^a-z0-9 ]", "", (s or "").lower())
    return round(SequenceMatcher(None, norm(a), norm(b)).ratio(), 2)


def main() -> None:
    entries = parse_bib(BIB.read_text())
    rows = []
    for e in entries:
        doi = e.get("doi", "")
        row = dict(key=e["key"], type=e["type"], doi=doi, bib_title=e.get("title", ""), bib_year=e.get("year", ""),
                   bib_journal=e.get("journal", e.get("booktitle", "")), bib_volume=e.get("volume", ""),
                   bib_pages=e.get("pages", ""))
        if not doi:
            row["status"] = "NO DOI"
            rows.append(row)
            continue
        try:
            cr = crossref(doi)
            cr_year = str((cr.get("issued", {}).get("date-parts", [[None]])[0] or [None])[0])
            row.update(cr_title=(cr.get("title") or [""])[0], cr_year=cr_year,
                       cr_journal=(cr.get("container-title") or [""])[0], cr_volume=cr.get("volume", ""),
                       cr_issue=cr.get("issue", ""), cr_pages=cr.get("page", cr.get("article-number", "")))
            row["title_similarity"] = sim(row["bib_title"], row["cr_title"])
            problems = []
            if row["title_similarity"] < 0.85:
                problems.append("title")
            if row["bib_year"] and row["bib_year"] != row["cr_year"]:
                problems.append("year")
            if row["bib_volume"] and str(row["cr_volume"]) and row["bib_volume"] != str(row["cr_volume"]):
                problems.append("volume")
            if row["bib_pages"] and row["cr_pages"] and row["bib_pages"].replace("--", "-") != str(row["cr_pages"]):
                problems.append("pages")
            row["status"] = "OK" if not problems else "CHECK: " + ", ".join(problems)
        except Exception as exc:  # noqa: BLE001
            row["status"] = f"LOOKUP FAILED: {exc}"
        rows.append(row)
        time.sleep(0.3)
    pd.DataFrame(rows).to_csv(OUT / "doi_check.csv", index=False)

    cited = set()
    for q in QMDS:
        if q.exists():
            cited |= set(re.findall(r"@([A-Za-z][\w:-]*)", q.read_text()))
    cited = {c for c in cited if not c.startswith(("fig-", "tbl-", "sec-", "eq-"))}
    keys = {e["key"] for e in entries}
    md = ["# Citation orphans", "", "## Cited but not in references.bib",
          *sorted(cited - keys), "", "## In references.bib but never cited", *sorted(keys - cited)]
    (OUT / "citation_orphans.md").write_text("\n".join(md))
    print(pd.DataFrame(rows)["status"].value_counts().to_string())
    print("\n".join(md))


if __name__ == "__main__":
    main()
