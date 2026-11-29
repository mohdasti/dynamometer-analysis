# Cursor prompts — Phase 3, part 1 (build, grip timing, validity, sensitivity)

Run the prompts in order. Paste each prompt into Cursor as one message. Each prompt says exactly what to do and when to stop. Do not let Cursor "improve" the scripts: they implement `docs/analysis_plan_v2.md` as committed at `60846d7`.

Before you start: unzip `phase3_bundle.zip` somewhere outside the repo, for example `~/Downloads/phase3_bundle/`. Below, that folder is called `BUNDLE`.

---

## Prompt 3a — add the Phase 3 scripts and the updated decision log (commit, no push)

```
You are working in the git repository dynamometer-analysis. Follow these steps exactly. Do not edit any file content yourself except where a step says so. Do not push. Do not merge.

STEP 1. Run: git status --short
  If any line appears that is not "?? manuscript/manuscript.log", STOP and show me the output.

STEP 2. Run: git log --oneline -3
  The output must contain 60846d7. If it does not, STOP and show me the output. Stay on the current branch.

STEP 3. Create the folder scripts/v2/ if it does not exist.

STEP 4. Copy these files from BUNDLE (replace BUNDLE with the real path I give you) into the repo, overwriting nothing else:
  BUNDLE/scripts/v2/01_build_trials.py     -> scripts/v2/01_build_trials.py
  BUNDLE/scripts/v2/02_grip_timing.py      -> scripts/v2/02_grip_timing.py
  BUNDLE/scripts/v2/v2_data.R              -> scripts/v2/v2_data.R
  BUNDLE/scripts/v2/03_validity.R          -> scripts/v2/03_validity.R
  BUNDLE/scripts/v2/04_sensitivity_sim.R   -> scripts/v2/04_sensitivity_sim.R
  BUNDLE/docs/revision_decision_log.md     -> docs/revision_decision_log.md   (this one overwrites)
  BUNDLE/docs/cursor_prompts_phase3.md     -> docs/cursor_prompts_phase3.md

STEP 5. Open .gitignore. Add these two lines at the end, each on its own line, only if they are not already present:
  outputs/v2/private/
  outputs/v2/*.csv.gz

STEP 6. Run: git status --short
  Expected lines (order may differ), and nothing else except "?? manuscript/manuscript.log":
   M .gitignore
   M docs/revision_decision_log.md
  ?? docs/cursor_prompts_phase3.md
  ?? scripts/v2/
  If anything else appears, STOP and show me the output.

STEP 7. Run exactly:
  git add .gitignore docs/revision_decision_log.md docs/cursor_prompts_phase3.md scripts/v2/
  git commit -m "Phase 3 part 1: v2 build, grip timing, validity and sensitivity scripts; record Gate 2 approval" -m "Gate 2 approved 2026-11-28; plan at 60846d7. Implementation notes I1-I8 in docs/revision_decision_log.md." -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Cwpeoimu8cYFYXvZJ46T3v"

STEP 8. Run: git log --oneline -1
  Show me the full output of this step. Do not push.
```

---

## Prompt 3b — run the build, grip timing and validity checks (no outcome models)

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any script. Do not commit anything in this prompt. Do not push.

STEP 1. Check software. Run each command and show me the output:
  python3 -c "import pandas, numpy, yaml; print('python ok')"
  Rscript -e 'for (p in c("data.table","lme4","jsonlite","yaml")) if (!requireNamespace(p, quietly=TRUE)) cat("MISSING", p, "\n"); cat("R ok\n")'
  If R prints MISSING for any package, run: Rscript -e 'install.packages(c("data.table","lme4","jsonlite","yaml"), repos="https://cloud.r-project.org")'
  then run the check again.

STEP 2. Run: python3 scripts/v2/01_build_trials.py
  - If it prints a line starting with "ABORT:" or raises an AssertionError, STOP. Show me ONLY the last 5 lines of the output.
    Do not open or show any file in outputs/v2/private/.
  - Otherwise show me the full printed output (it contains only counts, no participant IDs).

STEP 3. Run: python3 scripts/v2/02_grip_timing.py
  Show me the full printed output.

STEP 4. Run: Rscript scripts/v2/03_validity.R
  Show me the full printed output.

STEP 5. Show me the full contents of these files (they are aggregate only):
  outputs/v2/flow.csv
  outputs/v2/flow_grip.csv
  outputs/v2/grip_timing_summary.csv

STEP 6. Run this command and show me its output (it summarises file choices without participant IDs):
  python3 -c "import pandas as pd; s=pd.read_csv('outputs/v2/private/file_selection.csv'); print(s['decision'].value_counts().to_string()); print('runs with no covering file:', s[s.decision.str.startswith('excluded: no file')].groupby(['subject_id','session_num','run_num','task_modality']).ngroups)"

STEP 7. Run: git status --short
  Nothing under outputs/v2/private/ may appear. If it does, STOP and tell me.

Do not commit. Do not push. Stop here.
```

When Cursor finishes, paste its full reply into the chat. If Step 2 aborted, paste the last 5 lines only.

---

## Prompt 3c — run the sensitivity simulation (long; run after 3b looks right)

This step reads the outcome only through a baseline model with no vigor term (plan §7). It takes roughly 1–2 hours with 4 cores at NSIM = 200. Let it run in a terminal you keep open.

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any script. Do not commit. Do not push.

STEP 1. Run: Rscript -e 'cat(parallel::detectCores(), "\n")'
  Show me the number.

STEP 2. In a terminal that stays open, run (replace N with the number from Step 1 minus 1, but at least 1):
  NSIM=200 NCORES=N Rscript scripts/v2/04_sensitivity_sim.R 2>&1 | tee outputs/v2/sensitivity_sim_console.txt
  Wait until it finishes. Do not stop it early.

STEP 3. Show me the last 60 lines of outputs/v2/sensitivity_sim_console.txt.

Stop here.
```

Paste the output into the chat. Do not run `05_models.R`: it does not exist yet, and it is written only after the validity results are reviewed.

---

## Still open from Phase 2

Prompt 2b (`docs/cursor_prompts_phase2.md`, the Vernier inventory) has not been run. Run it any time; it is independent of 3b and 3c. If it finds Vernier MVIC values, 03_validity.R will use them once they are saved as `outputs/v2/private/mvic_external.csv` (columns `subject_id`, `mvic`). A prompt for that step will follow the inventory.
