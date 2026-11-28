# Analysis plan v2: grip vigor and perceptual decisions in older adults

**Status:** Phase 2 draft, 2026-11-28. **Gate 2:** Mohammad approves or edits this plan before any outcome model is fitted.
**Supersedes:** the spectral/tremor analysis in the current manuscript (see `docs/audit_report.md`, sections R and C1–C7).
**Preregistration:** none, by the author's decision. As a lighter safeguard, this file is committed to git before any outcome model runs. The commit hash is quoted in the paper as the time-stamped analysis plan, and any later change is logged with a reason in `docs/revision_decision_log.md`.

---

## 1. Primary question

On high-effort trials, does the vigor with which an older adult brings their grip to the target predict how they judge the stimuli about 3 s later, and does it act through response bias, through perceptual sensitivity, or neither?

## 2. Why this question, in one paragraph

Handgrip-effort studies treat the motor act as a condition label (5% vs. 40% MVC). The in-scanner force record cannot support amplitude or spectral claims:
- 64-AU quantization;
- values repeat on 78–90% of frames;
- a dynamometer reported as nonlinear (Ghaffari et al., 2025).

It does record *when* each person reaches the instructed force on every trial. Movement vigor is treated in motor-control research as a readout of motivational or arousal state [CITATION NEEDED: verify, e.g., Shadmehr and colleagues on movement vigor]. Sun et al. (2026) showed in these same trials that high grip shifts the psychometric function's threshold but not its slope, which they read as a more conservative "different" criterion. This paper asks whether trial-to-trial vigor *within* high-effort trials carries information about the decision that follows. The cohort's other reports (Sun et al., 2026; Ghaffari et al., 2025; the dissertation's pupil and DDM chapters) do not use the grip trace.

## 3. Hypotheses and predictions

The vigor measure is T90 (section 5). Lower T90 means more vigorous. Effects are scaled per within-person SD of log T90, with the sign such that a positive effect means *faster* grip.

| Account | Δd′ (sensitivity) | Δc (criterion) | Rationale |
|---|---|---|---|
| **H1 Readiness / attention** | Faster grip → higher d′ | ≈ 0 | Vigor indexes readiness; slow trials are partial lapses |
| **H2 Arousal / criterion** | ≈ 0 | Faster grip → more conservative (higher c, fewer "different") | Extends Sun et al.'s effort-related criterion shift to trial-level vigor |
| **H3 Separate systems** | ≈ 0 (equivalent) | ≈ 0 (equivalent) | Grip execution and perceptual decisions do not share trial-level state |

The H2 direction follows Sun et al. (more effort, more conservative). An effect in the opposite direction is reported as such and not reinterpreted.

**Disclosure (goes in the paper).** The superseded analysis included a 0.5–3 Hz "tracking" feature, which correlates ρ = .60 with ramp speed. It did not predict *accuracy* in high-grip trials (OR = 1.03, *p* = .452). That is prior partial information about a related variable. It does not test H2, because a pure criterion shift moves catch-trial and signal-trial accuracy in opposite directions and can cancel out in accuracy.

## 4. Data and sample

**Trials:** high-grip trials of both tasks from the in-scanner runs. Low-grip trials are excluded from the primary analysis, because the 5% target is about one quantization step and cannot be timed (audit R1; 63% of low-grip trials already exceed 10% of target at the first sample).

**Rebuild of the grip data (fixes audit C7, M2):**
1. Read the in-scanner grip CSVs. Remove the `OUTSIDE_SCANNER_SUBJECTS` allowlist, so BAP166 and BAP171 have no grip data and are excluded.
2. Group samples by **source file and column-4 trial number**; never by a counted index.
3. **One file per subject × session × run.** Use the file whose column-4 trial set covers the v3 behavioral trials for that run. If several qualify, use the latest timestamp. If none qualifies, exclude the run.
   - Each choice is logged in `outputs/v2/file_selection.csv`.
   - Affected: BAP176 session 2, runs 1–2.
4. Assert exactly one gauge segment per trial.
5. Join to the run's `_logP.txt` by trial number. Assert that `Hi Grip?` in the log equals the v3 grip level for every trial; abort on any mismatch.
6. **Target force for each run = 0.40 × the MVC in that run's log header.** That is the value the gauge used. It replaces the v3 `mvc` column, because 16 participants have different MVC values across runs (audit R9).
   - BAP196 (negative MVC in v3) is kept if its log MVC is positive. Otherwise it is excluded.

**Exclusions** (decided now, reported in the flow table):
- v3 behavioral exclusions, as in Sun et al.
- Trials that never reach the T90 threshold within the gauge segment (counted and reported).
- Participant × task cells with fewer than 30 usable high-grip trials.

**Expected size:** about 60 participants per task and about 2,600–2,800 high-grip trials per task (from the Phase 1 diagnostics). Exact counts come from the rebuild.

## 5. Measures

**Primary predictor: time to target (T90).**
- The time from the gauge segment's first sample to the first sample of **3 consecutive frames** with force ≥ 0.90 × target.
- Times come from the VPixx clock (column 3).
- The 3-frame rule prevents a single-step toggle from counting.
- T90 is analysed on the log scale. It is decomposed into:
  - a **within** part: log T90 minus the participant × task mean (tasks ran on different days);
  - a **between** part: the participant × task mean, grand-mean-centred.
- The within part is scaled by its pooled within-person SD.

**Covariates** (all from the grip file or the log; none from the outcome of the current trial):
- `F0`: force at the gauge's first sample, as a fraction of target. It captures anticipatory squeezing, which occurs on 21% of high-grip trials.
- `trial_in_run` (1–30) and `run` (1–5): time on task.
- `prev_correct`: accuracy on the previous trial in the same run. Missing for trial 1, which gets a dummy indicator.
- `prev_high`: grip level on the previous trial.
- `iti`: interval from the previous trial's end to this trial's gauge onset (from the log), log-transformed.

**Outcome:** `resp_is_diff` (1 = "different"), with stimulus level 0–4 (0 = identical/catch) as a factor within task.

## 6. Primary model and estimands

Fitted **separately in each task**. The two tasks are the replication.

```r
glmer(resp_is_diff ~ 0 + level + level:T90_within + T90_between + F0 + trial_in_run +
        run + prev_correct + prev_high + log_iti + (1 + T90_within | participant),
      family = binomial(link = "probit"), control = glmerControl(optimizer = "bobyqa"))
```

- `level:T90_within` gives a separate vigor slope **b_L** for each stimulus level L = 0…4, in probit units.
- With equal-variance SDT, d′_L = z(H_L) − z(FA) and c_L = −[z(H_L) + z(FA)] / 2. The estimands, per within-person SD of log T90, sign-flipped so that positive means faster grip, are:
  - **Δd′ = mean over L = 1…4 of (b_L − b_0)**: the sensitivity effect.
  - **Δc = −mean over L = 1…4 of (b_L + b_0) / 2**: the criterion effect.
- 95% CIs come from 2,000 participant-level parametric bootstrap draws. *p*-values are two-sided Wald tests on the linear contrasts.
- **Random-effects fallback, decided now:**
  1. If the fit is singular or fails to converge, drop the random-slope correlation.
  2. If it still fails, drop the random slope.

  Every step is reported.
- **Also reported:** percentage-point change in P("different") at each level for a 1-SD within-person change, and the psychometric functions by within-person T90 tertile (figure only; tertiles are not used for inference).

## 7. Inference and decision rules

**Smallest effect of interest (SESOI; Gate 2 choice):** |Δ| = 0.05 probit units per SD. At the steepest point of the psychometric function that is about 2 percentage points. Alternative for Mohammad to consider: 0.025 (about 1 point).

| Conclusion | Rule |
|---|---|
| H1 supported | Δd′ > 0 with *p* < .05 **in both tasks**, and Δc not significant in either |
| H2 supported | Δc > 0 with *p* < .05 **in both tasks**, and Δd′ not significant in either |
| H3 supported | Both Δd′ and Δc inside ±SESOI (90% CI, TOST) **in both tasks** |
| Not replicated | An effect in one task only: reported as task-specific, not as support |
| Inconclusive | Anything else: reported with estimates and CIs |

- **Multiplicity:** two estimands per task, Holm-adjusted within task. Requiring both tasks to agree controls false positives across tasks.
- **Sensitivity check, before any outcome model:** simulate the design (trial counts, T90 distribution, and the random-effects variances of a baseline psychometric model *without* T90) to estimate the smallest Δd′ and Δc detectable with 80% power in each task. Reported as a sensitivity analysis, not as a power justification.

## 8. Robustness (all reported; none changes the decision rule)

1. Threshold: T50 (50% of target) and time to enter the green band (≥ 40% MVC), in place of T90.
2. Trials with anticipatory force excluded (F0 ≥ 0.10).
3. Trials where the feedback-hold force was outside the green band on more than 50% of samples excluded.
4. Covariates removed (the vigor term only).
5. Random intercepts only.
6. Logit link.
7. Both tasks pooled, with task × level × T90 interactions.
8. BAP139 excluded (lowest MVC; one quantization step = 4.5% of target).
9. Participants with fewer than 40 usable trials per task excluded.

## 9. Validity checks (do not involve the outcome)

- Split-half reliability of participant-mean T90. Phase 1 gave odd/even r = .98.
- Within-person variance share. Phase 1 gave 66%.
- T90 vs. grip strength, between participants:
  - **Vernier MVIC** (outside scanner; Ghaffari et al., 2025), if located (Phase 2 inventory, `phase2_vernier_inventory.py`);
  - otherwise the in-scanner log MVC, with the nonlinearity caveat.

  Expectation: stronger participants reach a fixed relative target at least as fast. This is reported descriptively.
- T90 vs. trial_in_run, run, prev_high, and F0: describes what drives vigor.

## 10. Exploratory (labelled as exploratory; Supplement only)

- **E1:** the same model with decision RT on correct trials as the outcome (log RT from response-screen onset). Does vigor relate to decision speed?

Nothing else. Confidence, pupil, LC, low-grip trials, and spectral features are out of scope.

## 11. Predictive validation

None. The replication across tasks plays the out-of-sample role. The superseded random-forest/ROC analysis is not reported.

## 12. Outputs (every number in the text comes from these)

| Script (new, `scripts/v2/`) | Output (`outputs/v2/`) |
|---|---|
| `01_build_trials.py`: rebuild, file selection, log join, assertions | `trials_high.csv`, `file_selection.csv`, `flow.csv` |
| `02_grip_timing.py`: T90, T50, green-band entry, F0, covariates | `grip_timing.csv` |
| `03_validity.R`: reliability, strength, drivers of T90 | `validity.json` |
| `04_sensitivity_sim.R`: detectable effects | `sensitivity_sim.json` |
| `05_models.R`: primary and robustness models | `estimates.csv`, `model_diagnostics.csv` |
| `06_figures.R`: Figures 1–4 | `figures/` |

- Participant-level outputs stay gitignored.
- Only aggregate estimates and figures are committed.
- `docs/number_provenance.csv` is rebuilt from `estimates.csv` and `validity.json`.

## 13. Figures

1. Trial schematic (from task-code timings) with an example high-grip trace and T90 marked.
2. T90 distribution: within-person spread and split-half reliability.
3. Psychometric functions by within-person T90 tertile, one panel per task.
4. Δd′ and Δc with 95% CIs and the SESOI band, per task.

Supplement: the measurement figure (quantization vs. the published "tremor"); the file-selection and flow table; robustness estimates.

## 14. Gate 2: decisions for Mohammad

1. Approve the question, predictions, and decision rules (sections 1, 3, 7).
2. SESOI: 0.05 (recommended) or 0.025 probit units per SD.
3. Primary threshold T90 (recommended) vs. T50.
4. Covariate set as listed? `prev_correct` uses the previous trial's outcome. That is legitimate, but say if you prefer it only in a robustness model.
5. Order of work: build and validity checks first (scripts 01–04), then outcome models (05), with a results memo before any prose.
