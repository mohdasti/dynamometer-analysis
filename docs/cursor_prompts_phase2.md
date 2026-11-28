# Cursor prompts — Phase 2 (analysis plan; read-only inventory)

Paste one prompt at a time. Nothing here fits a model or changes analysis code.

Before you start, unzip `phase2_plan_bundle.zip` into `~/Downloads/phase2_plan_bundle/`. Delete any older folder with that name first.

---

## PROMPT 2a — Commit the Phase 2 plan and the Vernier inventory script

```text
TASK: Add the Phase 2 analysis plan, the updated decision log, this prompt file, and one read-only inventory script, then commit. Do not change any other file.

REPOSITORY ROOT: dynamometer-analysis
SOURCE FOLDER: ~/Downloads/phase2_plan_bundle/

RULES
- Do NOT edit, reformat, or "improve" any other file.
- Do NOT run any notebook, quarto render, or analysis script in this prompt.
- Do NOT push. Do NOT merge.
- If any step fails, STOP and report the exact error text.

STEPS
1. Run: git branch --show-current          -> must print revision/phase1-audit. Otherwise STOP.
2. Run: git log -1 --format=%h             -> must print a53e747. Otherwise STOP and report.
3. Run: git status --porcelain             -> must print nothing. Otherwise STOP and report.
4. Copy EXACTLY:
   ~/Downloads/phase2_plan_bundle/docs/analysis_plan_v2.md         -> docs/analysis_plan_v2.md          (new)
   ~/Downloads/phase2_plan_bundle/docs/cursor_prompts_phase2.md    -> docs/cursor_prompts_phase2.md     (new)
   ~/Downloads/phase2_plan_bundle/docs/revision_decision_log.md    -> docs/revision_decision_log.md     (overwrite)
   ~/Downloads/phase2_plan_bundle/scripts/diagnostics/phase2_vernier_inventory.py -> scripts/diagnostics/phase2_vernier_inventory.py (new)
5. Run: git add docs/analysis_plan_v2.md docs/cursor_prompts_phase2.md docs/revision_decision_log.md scripts/diagnostics/phase2_vernier_inventory.py
6. Run: git status --porcelain
   Expected exactly 4 lines: three starting with "A " and one "M " (docs/revision_decision_log.md).
   If anything else appears, STOP and report.
7. Run:
   git commit -m "Phase 2: analysis plan v2 (grip vigor and perceptual decisions); Vernier inventory script" -m "Plan committed before any outcome model is fitted (time-stamped analysis plan). Gate 2 opened. No analysis code, notebook, manuscript, or output changed."
8. Run: git log -1 --format=%H   and report the FULL hash. This hash is the time-stamped plan cited in the paper.
```

---

## PROMPT 2b — Locate the Vernier grip-strength values (read-only)

```text
TASK: Run one read-only inventory script and report its output. Do not modify any file in the repository.

PRECONDITION: config/paths.local.yaml points to the real data folders (same as Phase 1).

RULES
- Do NOT edit any file. Do NOT commit anything.
- If the script errors, STOP and paste the full traceback. Do NOT patch the script.
- Do NOT open, copy, or summarise individual participant files beyond what the script prints.

STEPS
1. Run: source .venv/bin/activate
2. Run: python3 -m pip install openpyxl     (only if it is not installed; needed to read .xlsx headers)
3. Run: python3 scripts/diagnostics/phase2_vernier_inventory.py
4. In your reply, paste VERBATIM the full contents of reports/diagnostics/phase2/vernier_inventory.md
```

After Prompt 2b, paste its output here. The full file paths it prints may contain your username, which is fine in this chat.
