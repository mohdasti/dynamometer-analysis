# Cursor prompts — Phase 1 (audit, read-only)

Paste one prompt at a time into Cursor's agent, in order. Each prompt is self-contained. None of them changes analysis code, notebooks, manuscript files, or existing outputs. Phase 2 prompts come after the Gate 1 decisions.

Before you start, unzip `phase1_audit_bundle.zip` into `~/Downloads/phase1_audit_bundle/`. You should see `docs/` and `scripts/` inside it. If an older `phase1_audit_bundle` folder exists there, delete that folder first, so that no v1/v2 files get mixed in.

If an earlier run of Prompt 1 stopped at step 1, nothing was changed. Just paste the prompt again.

---

## PROMPT 1 — Create the revision branch and add the audit files

```text
TASK: Add Phase 1 audit files to the repository on a new branch. Do not change any existing file except .gitignore.

REPOSITORY ROOT: the folder that contains scripts/gripforce_io.py (dynamometer-analysis).
SOURCE FOLDER: ~/Downloads/phase1_audit_bundle/

RULES
- Do NOT edit, reformat, or "improve" any existing file other than .gitignore.
- Do NOT run any notebook, quarto render, or analysis script in this prompt.
- Do NOT push. Do NOT merge.
- If any step fails, STOP and report the exact error text. Do not try alternatives.

STEPS
1. Run: git status --porcelain
   ALLOWED output: nothing at all, OR exactly this one line:
   ?? manuscript/manuscript.log
   (That file is a Quarto/Typst render log. Do NOT delete it, do NOT add it to git.)
   If ANY other line appears, STOP and report the full output.
2. Run: git checkout main && git pull --ff-only
3. Run: git checkout -b revision/phase1-audit
4. Create these folders if they do not exist: docs/diagnostics/  scripts/diagnostics/
5. Copy these files EXACTLY (same names) from the source folder into the repository:
   ~/Downloads/phase1_audit_bundle/docs/audit_report.md                      -> docs/audit_report.md
   ~/Downloads/phase1_audit_bundle/docs/number_provenance.csv                -> docs/number_provenance.csv
   ~/Downloads/phase1_audit_bundle/docs/revision_decision_log.md             -> docs/revision_decision_log.md
   ~/Downloads/phase1_audit_bundle/docs/cursor_prompts_phase1.md             -> docs/cursor_prompts_phase1.md
   ~/Downloads/phase1_audit_bundle/docs/diagnostics/diag_A1-A4_simulation.png -> docs/diagnostics/diag_A1-A4_simulation.png
   ~/Downloads/phase1_audit_bundle/docs/diagnostics/sim_key_numbers.txt      -> docs/diagnostics/sim_key_numbers.txt
   ~/Downloads/phase1_audit_bundle/docs/diagnostics/sim_zoh_ratio.csv        -> docs/diagnostics/sim_zoh_ratio.csv
   ~/Downloads/phase1_audit_bundle/docs/diagnostics/sim_band_power_summary.csv -> docs/diagnostics/sim_band_power_summary.csv
   ~/Downloads/phase1_audit_bundle/docs/diagnostics/welch_segmentation.csv   -> docs/diagnostics/welch_segmentation.csv
   ~/Downloads/phase1_audit_bundle/scripts/diagnostics/phase1_epoch_diagnostics.py -> scripts/diagnostics/phase1_epoch_diagnostics.py
   ~/Downloads/phase1_audit_bundle/scripts/diagnostics/phase1_count_flow.py  -> scripts/diagnostics/phase1_count_flow.py
   ~/Downloads/phase1_audit_bundle/scripts/diagnostics/phase1_doi_check.py   -> scripts/diagnostics/phase1_doi_check.py
   ~/Downloads/phase1_audit_bundle/scripts/diagnostics/sim_dsp_diagnostics.py -> scripts/diagnostics/sim_dsp_diagnostics.py
6. Open .gitignore. Append these four lines at the very end of the file (nothing else):
   # Phase 1 diagnostics contain participant-level rows; never commit them (public repo)
   reports/diagnostics/
   # Quarto/Typst render logs
   manuscript/*.log
7. Run: git add docs/audit_report.md docs/number_provenance.csv docs/revision_decision_log.md docs/cursor_prompts_phase1.md docs/diagnostics scripts/diagnostics .gitignore
8. Run: git status --porcelain
   Every listed line must start with "A " or "M " and refer only to the paths in step 7.
   manuscript/manuscript.log must NOT appear any more (step 6 ignores it).
   If any other file appears, STOP and report.
9. Run:
   git commit -m "Phase 1 audit (v3): report, number provenance, decision log, read-only diagnostics" -m "No analysis code, notebook, manuscript, or output was changed. Gate 1 answers recorded; C1-C6 working defaults await Gate 2."
10. Run: git show --stat HEAD
    Report the output. It must list exactly 14 files (13 added + .gitignore modified).
```

---

## PROMPT 1b — Add the v4 audit update (run after Prompt 1; Prompt 1 is already done at a1ad7d2)

```text
TASK: Replace four audit files with their v4 versions and add one new read-only script, then commit. Do not change any other file.

REPOSITORY ROOT: dynamometer-analysis
SOURCE FOLDER: ~/Downloads/phase1_audit_bundle_v4/   (unzip phase1_audit_bundle_v4.zip there first)

RULES
- Do NOT edit, reformat, or "improve" any other file.
- Do NOT run any notebook, quarto render, or analysis script in this prompt.
- Do NOT push. Do NOT merge.
- If any step fails, STOP and report the exact error text.

STEPS
1. Run: git branch --show-current
   It must print: revision/phase1-audit   Otherwise STOP and report.
2. Run: git log -1 --format=%h
   It must print: a1ad7d2   Otherwise STOP and report.
3. Run: git status --porcelain
   It must print nothing. Otherwise STOP and report.
4. Copy (overwrite) these files EXACTLY from the source folder:
   ~/Downloads/phase1_audit_bundle_v4/docs/audit_report.md            -> docs/audit_report.md
   ~/Downloads/phase1_audit_bundle_v4/docs/number_provenance.csv      -> docs/number_provenance.csv
   ~/Downloads/phase1_audit_bundle_v4/docs/revision_decision_log.md   -> docs/revision_decision_log.md
   ~/Downloads/phase1_audit_bundle_v4/docs/cursor_prompts_phase1.md   -> docs/cursor_prompts_phase1.md
5. Copy (new file):
   ~/Downloads/phase1_audit_bundle_v4/scripts/diagnostics/phase1_device_log_check.py -> scripts/diagnostics/phase1_device_log_check.py
6. Run: git add docs/audit_report.md docs/number_provenance.csv docs/revision_decision_log.md docs/cursor_prompts_phase1.md scripts/diagnostics/phase1_device_log_check.py
7. Run: git status --porcelain
   Expected exactly 5 lines: four starting with "M " (the docs files) and one starting with "A " (phase1_device_log_check.py).
   If anything else appears, STOP and report.
8. Run:
   git commit -m "Phase 1 audit v4: task-code evidence (devices, response prompt, RT reference), device-log diagnostic" -m "Read-only. No analysis code, notebook, manuscript, or output changed."
9. Run: git show --stat HEAD   and report the output (5 files).
```

---

## PROMPT 1c — Add the v5 audit update (real-data results)

```text
TASK: Replace four audit files and one diagnostic script with their v5 versions, then commit. Do not change any other file.

REPOSITORY ROOT: dynamometer-analysis
SOURCE FOLDER: ~/Downloads/phase1_audit_bundle_v5/   (unzip phase1_audit_bundle_v5.zip there first)

RULES
- Do NOT edit, reformat, or "improve" any other file.
- Do NOT run any notebook, quarto render, or analysis script.
- Do NOT copy anything from reports/diagnostics/ into the repository (participant-level data; public repo).
- Do NOT push. Do NOT merge.
- If any step fails, STOP and report the exact error text.

STEPS
1. Run: git branch --show-current          -> must print revision/phase1-audit. Otherwise STOP.
2. Run: git log -1 --format=%s             -> must start with "Phase 1 audit v4". Otherwise STOP and report.
3. Run: git status --porcelain             -> must print nothing. Otherwise STOP and report.
4. Copy (overwrite) EXACTLY:
   ~/Downloads/phase1_audit_bundle_v5/docs/audit_report.md          -> docs/audit_report.md
   ~/Downloads/phase1_audit_bundle_v5/docs/number_provenance.csv    -> docs/number_provenance.csv
   ~/Downloads/phase1_audit_bundle_v5/docs/revision_decision_log.md -> docs/revision_decision_log.md
   ~/Downloads/phase1_audit_bundle_v5/docs/cursor_prompts_phase1.md -> docs/cursor_prompts_phase1.md
   ~/Downloads/phase1_audit_bundle_v5/scripts/diagnostics/phase1_device_log_check.py -> scripts/diagnostics/phase1_device_log_check.py
5. Run: git add docs/audit_report.md docs/number_provenance.csv docs/revision_decision_log.md docs/cursor_prompts_phase1.md scripts/diagnostics/phase1_device_log_check.py
6. Run: git status --porcelain
   Expected exactly 5 lines, all starting with "M ". If anything else appears, STOP and report.
7. Run:
   git commit -m "Phase 1 audit v5: real-data diagnostic results; Gate 1b opened" -m "Read-only. 8-12 Hz feature shown to be quantization/MVC-dominated; outlier participants explained; device-script S/N bug fixed. No analysis code, notebook, manuscript, or output changed."
8. Run: git show --stat HEAD   and report the output (5 files).
```

---

## PROMPT 2 — Run the read-only diagnostics on the real data

```text
TASK: Run four read-only diagnostic scripts and collect their outputs. Do not modify any file in the repository.

REPOSITORY ROOT: dynamometer-analysis (branch revision/phase1-audit).
PRECONDITION: config/paths.local.yaml exists and points to the real data folders
  gripforce_root: ".../LC-BAP/BAP/BAP data"
  behavioral_root: ".../LC-BAP/BAP/Nov2025"
PRECONDITION: reports/analysis_trial_table.csv exists (made by analysis/01_ingest.qmd). If it is missing, STOP and report; do NOT re-render 01_ingest.qmd.

RULES
- Do NOT edit any .py, .qmd, .R, .yaml, .bib, or .csv file in the repository.
- If a script raises an error, STOP, and report the full traceback. Do NOT patch the script.
- Do NOT commit anything in this prompt. Outputs go to reports/diagnostics/phase1/, which is gitignored.

STEPS
1. Run: git branch --show-current     -> must print revision/phase1-audit. If not, STOP.
2. Run: source .venv/bin/activate
3. Run: python3 -m pip install scipy matplotlib pyyaml pandas numpy
   (This installs into the local virtual environment only. Do NOT edit requirements.txt.)
4. Run: python3 scripts/diagnostics/phase1_epoch_diagnostics.py
   This can take several minutes. Wait for "Wrote outputs to".
5. Run: python3 scripts/diagnostics/phase1_count_flow.py
6. Run: python3 scripts/diagnostics/phase1_doi_check.py
   (Needs internet. If it fails with a network error, report it and continue.)
6b. Run: python3 scripts/diagnostics/phase1_device_log_check.py
   (Must run AFTER step 4, because it reads step 4's outputs.)
   If it prints "NO *_logP.txt files found", do NOT search the disk yourself; report that line and continue.
7. Run: ls -la reports/diagnostics/phase1/
8. Create a zip for upload:
   cd reports/diagnostics && zip -r ~/Desktop/phase1_diagnostics_results.zip phase1 && cd ../..
9. In your reply, paste VERBATIM (no summarising):
   a. the full contents of reports/diagnostics/phase1/SUMMARY.md
   b. the full contents of reports/diagnostics/phase1/flow_counts.md
   c. the status counts printed by phase1_doi_check.py
   d. the full contents of reports/diagnostics/phase1/device_and_timing.md
   e. the output of step 7
```

After this prompt, upload `~/Desktop/phase1_diagnostics_results.zip` here. It holds participant-level rows (pseudonymous BAP IDs), so share it only here and keep it out of the public repo. I'll update the audit's OPEN items (C2, M2, M10, M11, D7, and item 44) from it.

---

## What comes next

Once the Gate 1 decisions are in `docs/revision_decision_log.md`, I'll write `docs/analysis_plan_v2.md` (Phase 2) and the Phase 2 Cursor prompts. Nothing gets refit before you approve that plan (Gate 2).
