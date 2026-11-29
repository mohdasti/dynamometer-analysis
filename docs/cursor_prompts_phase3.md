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

---

## Prompt 3d — fixes after the first real run (commit, then rerun 02 → 03; no outcome data)

Why: `03_validity.R` stopped because some high-grip trials have T90 = 0 (force already at 90% of target at the first gauge sample), so log(T90) was −∞. These trials are now excluded and counted (decision log I9). The step also adds the outside-scanner strength measure (I10) and a read-only diagnostic for the excluded runs.

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any file content yourself except by copying. Do not push. Do not merge.

STEP 1. Run: git status --short
  The only allowed line is "?? outputs/". If anything else appears, STOP and show me the output.

STEP 2. Copy from BUNDLE (replace BUNDLE with the real path I give you), overwriting:
  BUNDLE/scripts/v2/02_grip_timing.py      -> scripts/v2/02_grip_timing.py
  BUNDLE/scripts/v2/v2_data.R              -> scripts/v2/v2_data.R
  BUNDLE/scripts/v2/03_validity.R          -> scripts/v2/03_validity.R
  BUNDLE/scripts/v2/03a_outside_mvc.py     -> scripts/v2/03a_outside_mvc.py      (new)
  BUNDLE/scripts/v2/diag_run_coverage.py   -> scripts/v2/diag_run_coverage.py   (new)
  BUNDLE/docs/revision_decision_log.md     -> docs/revision_decision_log.md
  BUNDLE/docs/cursor_prompts_phase3.md     -> docs/cursor_prompts_phase3.md

STEP 3. Run: git status --short
  Expected, and nothing else:
   M docs/cursor_prompts_phase3.md
   M docs/revision_decision_log.md
   M scripts/v2/02_grip_timing.py
   M scripts/v2/03_validity.R
   M scripts/v2/v2_data.R
  ?? outputs/
  ?? scripts/v2/03a_outside_mvc.py
  ?? scripts/v2/diag_run_coverage.py
  If anything else appears, STOP and show me the output.

STEP 4. Run exactly:
  git add docs/cursor_prompts_phase3.md docs/revision_decision_log.md scripts/v2/02_grip_timing.py scripts/v2/03_validity.R scripts/v2/v2_data.R scripts/v2/03a_outside_mvc.py scripts/v2/diag_run_coverage.py
  git commit -m "v2: exclude T90 = 0 trials, add outside-scanner MVC and run-coverage diagnostic" -m "Decision log I9, I10, G1d." -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Cwpeoimu8cYFYXvZJ46T3v"
  Then run: git log --oneline -1   and show me the output.

STEP 5. Run: python3 scripts/v2/diag_run_coverage.py
  Show me the FULL output in this chat. It contains participant IDs: show it here only; never write it into any tracked file and never commit it.

STEP 6. Run: python3 scripts/v2/02_grip_timing.py
  Show me the full output. (01_build_trials.py does not need to be rerun.)

STEP 7. Run: python3 scripts/v2/03a_outside_mvc.py
  Show me the full output.

STEP 8. Run: Rscript scripts/v2/03_validity.R
  Show me the full output. If it stops with an error, show me the full error and STOP.

STEP 9. Show me the full contents of outputs/v2/flow_grip.csv and outputs/v2/validity.json.

STEP 10. Run: git status --short
  The only allowed line is "?? outputs/". Nothing under outputs/v2/private/ may appear.

Do not commit anything after Step 4. Do not push. Do not run 04_sensitivity_sim.R. Stop here.
```

Paste the full reply into the chat.

---

## Prompt 3e — commit the RT exclusion, then two read-only checks (no outcome models)

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any file content yourself except by copying. Do not push. Do not merge. Do not run 04_sensitivity_sim.R.

STEP 1. Run: git log --oneline -1
  It must show 435046e. If not, STOP and show me the output.

STEP 2. Run: git status --short
  Expected, and nothing else:
   M docs/revision_decision_log.md
   M scripts/v2/01_build_trials.py
   M scripts/v2/03_validity.R
   M scripts/v2/v2_data.R
  ?? outputs/
  If anything else appears, STOP and show me the output.

STEP 3. Copy from BUNDLE (replace BUNDLE with the real path I give you), overwriting:
  BUNDLE/docs/revision_decision_log.md    -> docs/revision_decision_log.md
  BUNDLE/docs/cursor_prompts_phase3.md    -> docs/cursor_prompts_phase3.md
  BUNDLE/scripts/v2/diag_rt_reference.py  -> scripts/v2/diag_rt_reference.py   (new)
  Do NOT touch scripts/v2/01_build_trials.py, scripts/v2/v2_data.R or scripts/v2/03_validity.R: keep your local versions.

STEP 4. Run exactly:
  git add docs/revision_decision_log.md docs/cursor_prompts_phase3.md scripts/v2/01_build_trials.py scripts/v2/v2_data.R scripts/v2/03_validity.R scripts/v2/diag_rt_reference.py
  git commit -m "v2: exclude responses < 200 ms after the response screen; Vernier confirmed; RT reference check" -m "Decision log I3, G1d (author, 2026-11-28)." -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Cwpeoimu8cYFYXvZJ46T3v"
  Then run: git log --oneline -1   and show me the output.

STEP 5. Run: python3 scripts/v2/diag_rt_reference.py
  Show me the full output.

STEP 6. Run: python3 scripts/v2/diag_run_coverage.py
  Show me the FULL output in this chat. It contains participant IDs: show it here only; never write it into any tracked file and never commit it.

STEP 7. Run: python3 scripts/v2/03a_outside_mvc.py
  Show me the full output.

STEP 8. Run: python3 -c "import json; v=json.load(open('outputs/v2/validity.json')); [print(t, k, {kk: round(vv,4) for kk,vv in d.items()}) for t in ('aud','vis') for k,d in v[t]['drivers'].items()]"
  Show me the full output.

STEP 9. Run: git status --short
  The only allowed line is "?? outputs/".

Stop here.
```

Paste the full reply into the chat.

---

## Prompt 3f — search for the 144 "missing" runs (read-only; no outcome data)

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any file content yourself except by copying. Do not push. Do not merge. Do not run 04_sensitivity_sim.R.

STEP 1. Run: git log --oneline -1
  It must show 762edaf. If not, STOP and show me the output.

STEP 2. Run: git status --short
  The only allowed line is "?? outputs/". Otherwise STOP and show me the output.

STEP 3. Copy from BUNDLE (replace BUNDLE with the real path I give you), overwriting:
  BUNDLE/scripts/v2/diag_find_missing_runs.py -> scripts/v2/diag_find_missing_runs.py   (new)
  BUNDLE/docs/revision_decision_log.md        -> docs/revision_decision_log.md
  BUNDLE/docs/cursor_prompts_phase3.md        -> docs/cursor_prompts_phase3.md

STEP 4. Run exactly:
  git add scripts/v2/diag_find_missing_runs.py docs/revision_decision_log.md docs/cursor_prompts_phase3.md
  git commit -m "v2: search for runs without an in-scanner grip file; close D10" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Cwpeoimu8cYFYXvZJ46T3v"
  Then run: git log --oneline -1   and show me the output.

STEP 5. Run: python3 scripts/v2/diag_find_missing_runs.py
  Show me the FULL output in this chat. It contains participant IDs: show it here only; never write it into any tracked file and never commit it.

STEP 6. Run: git status --short
  The only allowed line is "?? outputs/".

Stop here.
```

Paste the full reply into the chat.

---

# RESUME HERE (from 2026-11-28 evening)

State: branch holds commits up to `ecbf7c3` (not pushed). Build, grip timing and validity checks are finished and reviewed. The sample is final (decision log I11). Next, in order: Prompt 3g (commit the model script and the log, no run) → Prompt 3c (sensitivity simulation, above) → paste its output into the chat → only then Prompt 3h (run the models).

## Prompt 3g — commit 05_models.R and the decision log (do not run anything)

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any file content yourself except by copying. Do not push. Do not merge. Do not run any R or Python script in this prompt.

STEP 1. Run: git log --oneline -1
  It must show ecbf7c3. If not, STOP and show me the output.

STEP 2. Run: git status --short
  The only allowed line is "?? outputs/". Otherwise STOP and show me the output.

STEP 3. Copy from BUNDLE (replace BUNDLE with the real path I give you), overwriting:
  BUNDLE/scripts/v2/05_models.R          -> scripts/v2/05_models.R   (new)
  BUNDLE/docs/revision_decision_log.md   -> docs/revision_decision_log.md
  BUNDLE/docs/cursor_prompts_phase3.md   -> docs/cursor_prompts_phase3.md

STEP 4. Run: git status --short
  Expected, and nothing else:
   M docs/cursor_prompts_phase3.md
   M docs/revision_decision_log.md
  ?? outputs/
  ?? scripts/v2/05_models.R
  If anything else appears, STOP and show me the output.

STEP 5. Run exactly:
  git add scripts/v2/05_models.R docs/revision_decision_log.md docs/cursor_prompts_phase3.md
  git commit -m "v2: primary and robustness model script (not yet run); record final sample" -m "Decision log I11, I12. Models run only after the sensitivity simulation is reviewed." -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Cwpeoimu8cYFYXvZJ46T3v"
  Then run: git log --oneline -1   and show me the output.

Stop here.
```

Then run Prompt 3c (above). Paste its output into the chat and wait.

## Prompt 3h — run the models (ONLY after the sensitivity results have been reviewed in the chat)

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any script. Do not commit. Do not push.

STEP 1. Run: Rscript -e 'cat(parallel::detectCores(), "\n")'   and show me the number.

STEP 2. In a terminal that stays open, run (replace N with that number minus 1, at least 1):
  NBOOT=2000 NCORES=N Rscript scripts/v2/05_models.R 2>&1 | tee outputs/v2/models_console.txt
  This can take several hours (2,000 bootstrap refits per task). Do not stop it early.

STEP 3. Show me the full contents of:
  outputs/v2/decision.json
  outputs/v2/estimates.csv
  outputs/v2/model_diagnostics.csv
  outputs/v2/pp_change.csv
  outputs/v2/flow_model.csv
  and the last 80 lines of outputs/v2/models_console.txt

Stop here. Do not interpret the results.
```

---

## Prompt 3j — figures, optimizer check, results memo (commit and push the branch; never main)

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any file content yourself except by copying. Do not merge. Never push to main.

STEP 1. Run: git log --oneline -1
  It must show f239f7c. If not, STOP and show me the output.

STEP 2. Run: git status --short
  The only allowed line is "?? outputs/". Otherwise STOP and show me the output.

STEP 3. Copy from BUNDLE (replace BUNDLE with the real path I give you), overwriting:
  BUNDLE/scripts/v2/06_figures.R            -> scripts/v2/06_figures.R            (new)
  BUNDLE/scripts/v2/diag_optimizer_check.R  -> scripts/v2/diag_optimizer_check.R  (new)
  BUNDLE/docs/results_change_memo.md        -> docs/results_change_memo.md        (new)
  BUNDLE/docs/cursor_prompts_phase3.md      -> docs/cursor_prompts_phase3.md

STEP 4. Run: head -n 30 outputs/v2/models_console.txt
  Show me the full output.

STEP 5. Run: Rscript -e 'if (!requireNamespace("optimx", quietly=TRUE)) install.packages("optimx", repos="https://cloud.r-project.org")'
  Then run: Rscript scripts/v2/diag_optimizer_check.R
  Show me the full output. (About 5-10 minutes.)

STEP 6. Run: Rscript scripts/v2/06_figures.R
  Show me the full output. If it stops with an error, show me the error and STOP.

STEP 7. Run: ls outputs/v2 outputs/v2/figures
  Show me the output.

STEP 8. Commit the scripts, the memo, and the AGGREGATE outputs only. Run exactly:
  git add scripts/v2/06_figures.R scripts/v2/diag_optimizer_check.R docs/results_change_memo.md docs/cursor_prompts_phase3.md
  git add outputs/v2/flow.csv outputs/v2/flow_grip.csv outputs/v2/flow_model.csv outputs/v2/grip_timing_summary.csv outputs/v2/validity.json outputs/v2/sensitivity_sim.json outputs/v2/estimates.csv outputs/v2/model_diagnostics.csv outputs/v2/pp_change.csv outputs/v2/tertile_curves.csv outputs/v2/decision.json outputs/v2/figures
  Then run: git status --short
  NOTHING under outputs/v2/private/ may be staged. If anything under outputs/v2/private/ appears with A or M, run "git reset" and STOP.

STEP 9. Run exactly:
  git commit -m "v2: figures, optimizer check, results change memo, aggregate outputs (Gate 3)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Cwpeoimu8cYFYXvZJ46T3v"
  git push
  Show me the output of both, then: git log --oneline -1

Stop here. Do not interpret the results.
```

After this prompt: attach the four PNG files from outputs/v2/figures/ to the chat, together with Cursor's reply.

---

## Prompt 3m — secondary SDT/psychometric analyses (I14) and the Gate 3 decisions

```
You are working in the git repository dynamometer-analysis, at the repo root. Do not edit any file content yourself except as stated. Do not merge. Never push to main.

STEP 1. Run: git log --oneline -1
  It must show 12b1afb. If not, STOP and show me the output.

STEP 2. Run: git status --short
  The only allowed line is "?? outputs/". Otherwise STOP and show me the output.

STEP 3. Copy from BUNDLE (replace BUNDLE with the real path I give you):
  BUNDLE/scripts/v2/07_secondary_sdt.R     -> scripts/v2/07_secondary_sdt.R   (new)
  BUNDLE/docs/cursor_prompts_phase3.md     -> docs/cursor_prompts_phase3.md   (overwrite)

STEP 4. Append the full contents of BUNDLE/docs/APPEND_TO_decision_log.md to the END of docs/revision_decision_log.md.
  The first appended line (the one starting "| I14 |") must come directly after the current last line (the "| I13 |" row), with no blank line between them.
  Do not change any existing line. Do NOT copy APPEND_TO_decision_log.md itself into the repo.
  Then run: git diff --stat   It must show only docs/revision_decision_log.md and docs/cursor_prompts_phase3.md as changed.

STEP 5. In a terminal that stays open, run (N = 10):
  NBOOT=2000 NCORES=10 Rscript scripts/v2/07_secondary_sdt.R 2>&1 | tee outputs/v2/secondary_console.txt
  It runs four bootstraps (about 1-1.5 hours). Do not stop it early.
  Show me the last 50 lines of outputs/v2/secondary_console.txt.
  If it printed "S1 does not reproduce the primary estimates", STOP after showing the output.

STEP 6. Run exactly:
  git add scripts/v2/07_secondary_sdt.R docs/revision_decision_log.md docs/cursor_prompts_phase3.md outputs/v2/secondary_estimates.csv
  git status --short
  Nothing under outputs/v2/private/ may be staged. If it is, run "git reset" and STOP.
  git commit -m "v2: secondary single-noise SDT and psychometric analyses (I14); Gate 3 decisions" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Cwpeoimu8cYFYXvZJ46T3v"
  git push
  Show me the output, then: git log --oneline -1

Stop here. Do not interpret the results.
```
