# Results change memo (Gate 3)

**Date:** 2026-11-28. **Branch:** `revision/phase1-audit`. **Plan:** `docs/analysis_plan_v2.md`, committed at `60846d7` before any outcome model.
**Sources for every number below:** `outputs/v2/estimates.csv`, `decision.json`, `model_diagnostics.csv`, `pp_change.csv`, `flow*.csv`, `validity.json`, `sensitivity_sim.json` (scripts `scripts/v2/01`–`06`). Nothing here is from the old pipeline unless labelled "old manuscript".

This memo is for sign-off, not for the manuscript. No manuscript text is written until Mohammad approves Gate 3 (section 5).

## 1. What the old manuscript claims, and what replaces it

| Old manuscript | Status after the revision | Evidence |
|---|---|---|
| Spectral 8–12 Hz "tremor" predicts lower accuracy (OR = 0.64) | **Withdrawn.** The feature measures force quantization and grip strength, not tremor (ρ = .61 with one quantization step relative to target). The significant result appeared only after a post hoc ±3.5 screen; before it the model gave LRT *p* = .447 (OR = 0.96). | audit R1, C4 |
| 0.5–3 Hz "tracking" power | **Withdrawn.** It measures the force ramp (ρ = .60 with ramp speed) and did not predict accuracy (OR = 1.03). | audit R2; plan §2 |
| "Event-locked" window at the moment of perceptual challenge | **Withdrawn.** The window was the gauge display, ending about 1.8 s before the probe. | audit C1 |
| Random-forest / ROC prediction; LC exploratory analysis | **Removed** (plan §10–11). | plan |
| Sample of 65 participants | **Replaced:** 53 participants with usable data; 44 auditory, 49 visual, 40 both (section 2). | `flow_model.csv` |
| Question: does grip tremor track perceptual strain? | **Replaced:** on high-grip trials, does trial-to-trial grip vigor (time to 90% of target, T90) predict "different" responses, and through sensitivity (d′), criterion (c), or neither? | plan §1 |

## 2. Sample and measure

- **Flow (high-grip trials):** 6,662 with grip timing (59 participants) → 6,659 after removing 3 trials already at target at gauge onset → **6,427 trials, 53 participants** in cells with ≥ 30 usable trials. Responses < 200 ms after the response screen (204 matched trials) were removed earlier in the build. 168 runs (24 participants) have no usable in-scanner grip data; none is recoverable (decision log I11).
- **T90 is a sound measure** (`validity.json`): median 1.02 s (auditory) and 0.98 s (visual); split-half reliability of participant means 0.98 and 0.99; 56–59% of the variance is within-person; participant means correlate r = .84 across the two task days; weak relation to Vernier grip strength (Spearman −.11 and −.20). The strongest trial-level driver is the previous trial's grip level (about 13–15% faster after a high-grip trial); previous accuracy has no effect.
- **Sensitivity** (`sensitivity_sim.json`): 80% power at Δd′ ≈ 0.24–0.25 and Δc ≈ 0.13 per within-person SD. Equivalence within ±0.05 was unreachable (0 of 200 null simulations), so H3 could not be supported (decision log I13).

## 3. Primary result

**Decision under the plan's rule (§7): Inconclusive.** Neither estimand differs from zero in either task, and the intervals are too wide to claim equivalence.

| Task | Estimand (per within-person SD, faster grip) | Estimate | 95% CI (bootstrap, 2,000) | *p* | Holm *p* | Random effects |
|---|---|---|---|---|---|---|
| Auditory (44; 3,064 trials) | Δd′ | 0.043 | −0.114 to 0.200 | .59 | 1.00 | intercepts only* |
| | Δc | 0.026 | −0.056 to 0.106 | .53 | 1.00 | |
| Visual (49; 3,363 trials) | Δd′ | 0.054 | −0.121 to 0.216 | .52 | .56 | intercept + slope (SD 0.11) |
| | Δc | −0.051 | −0.143 to 0.040 | .28 | .56 | |

\*The random-slope fits were singular; the plan's fallback was applied (`model_diagnostics.csv`).

- **In probability terms** (`pp_change.csv`): a 1-SD faster grip changes P("different") by −2.1 to +0.8 percentage points across levels (auditory) and −0.2 to +3.3 points (visual).
- **Largest effects compatible with the data (95% CI bounds; wording per I13):** Δd′ up to about +0.20 (auditory) and +0.22 (visual) per SD; Δc between −0.06 and +0.11 (auditory) and between −0.14 and +0.04 (visual). Criterion shifts larger than about 0.15 per SD are excluded in both tasks.
- **Direction is not consistent for c:** slightly positive (more conservative with faster grip) in the auditory task, slightly negative in the visual task.
- **Caveat:** the visual task's estimated slope SD (0.11) is larger than the 0.05 assumed in the simulation, so power there was somewhat lower than simulated.

## 4. Robustness and exploratory

- **All nine robustness checks agree** (`estimates.csv`, rows R1–R9): no estimate is significant. Probit Δd′ ranges from 0.01 to 0.12; Δc from −0.09 to 0.06. The smallest *p* is .083 (visual Δc without BAP139; Holm *p* = .17).
- **Pooled model (R7; robustness, not the decision rule):** Δd′ = 0.055 (95% CI −0.053 to 0.163); Δc = −0.011 (−0.068 to 0.046). This is the tightest estimate available: it excludes criterion effects beyond about ±0.07 per SD.
- **Exploratory E1 (Supplement only, per plan §10):** faster grip goes with slightly faster decisions on correct trials, in both tasks: −0.026 log RT per SD (95% CI −0.052 to 0.001, *p* = .062; auditory) and −0.019 (−0.042 to 0.004, *p* = .099; visual), about 2% per SD. Neither is significant; same direction in both tasks. It must not be promoted to a main finding.

## 4b. Secondary analyses added after the results (decision log I14, I15)

These were added after the primary results, at the author's request (I14) and as checks (I15). They are labelled secondary in the manuscript and do not change the primary decision.

- **Why they were added.** The task has a single identical (noise) condition, 6 of 30 trials per run, so every level shares one false-alarm rate. Under single-noise signal detection, the conventional c mixes in sensitivity. The cleaner bias index is the criterion location, Δk = −b₀. Sun et al. summarised the same task as psychometric threshold and slope.
- **S1, criterion location** (`secondary_estimates.csv`; bootstrap, 2,000 draws): Δk = 0.047 (95% CI −0.103 to 0.184; auditory) and −0.024 (−0.190 to 0.123; visual). **Uninformative.** Δk rests only on the false-alarm slope, which comes from about 15 identical high-grip trials per person per task. This is the same precision limit that widens Δd′. S1 reproduces the primary Δd′ and Δc exactly.
- **S2, psychometric threshold and slope per within-person SD of faster grip** (offset z-scored within task; bootstrap):

  | Task | Δthreshold (offset SD units) | Δslope |
  |---|---|---|
  | Auditory | 0.002 (−0.050 to 0.055) | 0.045 (−0.029 to 0.113) |
  | Visual | −0.043 (−0.084 to 0.001), *p* = .055 | −0.023 (−0.124 to 0.073) |

  S2 is stable across three optimizers (`s2_optimizer_check.csv`). The reported fits raise no warnings, so the warnings 07 printed most likely came from individual bootstrap refits.
- **S3, grip-level benchmark (positive control)** (`benchmark_estimates.csv`; the same psychometric model with high vs low grip, all trials of the same participants; Wald/MVN intervals). **High grip raises the threshold in both tasks:**

  | Task | Δthreshold | Δslope |
  |---|---|---|
  | Auditory | +0.083 (0.007 to 0.156), *p* = .032 | +0.117 (0.021 to 0.214), *p* = .017 |
  | Visual | +0.069 (0.017 to 0.120), *p* = .009 | −0.005 (−0.138 to 0.131) |

  This reproduces Sun et al.'s threshold effect in this sample and model, so the design can detect a known effect of this size. The auditory slope increase departs from Sun et al.'s report (unchanged slope). The model here has no guess or lapse terms, and the sample is smaller.
- **What S2 and S3 add together (secondary, worded cautiously).** If trial-to-trial vigor carried the state that makes high grip raise the threshold, faster grips should raise the threshold. They do not:
  - **Auditory:** the upper 95% bound for a 1-SD faster grip (+0.055) is about two thirds of the whole high-vs-low grip effect (+0.083).
  - **Visual:** the estimate points the other way (−0.043; upper bound +0.001), against a grip-level effect of +0.069.

  Caveats: the comparison is between a within-person continuous effect and a between-condition effect; S3 uses Wald intervals and S2 bootstrap intervals; all of this was added after the results.

## 5. Gate 3: decisions for Mohammad

| ID | Decision | Recommendation |
|---|---|---|
| G3-1 | Accept the result as **inconclusive with bounded effects**, worded as in I13 (never "no relation") | Accept |
| G3-2 | Title | Drop "spectral" and "perceptual strain". Options: (a) *Does Grip Vigor Track Perceptual Decisions in Older Adults? A Trial-Level Signal Detection Analysis*; (b) *Trial-to-Trial Grip Vigor and Perceptual Sensitivity and Bias in Older Adults* |
| G3-3 | How the old tremor result appears | One paragraph in Methods (why the spectral features were replaced) plus a Supplement section with the quantization figure and the history of the post hoc screen (C4) |
| G3-4 | Exploratory RT result (E1) | Supplement, with one sentence in Results labelled exploratory |
| G3-5 | Target journal | For a well-powered-for-c, bounded inconclusive result: *eNeuro* (Negative Results), *Royal Society Open Science*, or *Psychology and Aging*. Frontiers stays excluded (G1) |
| G3-6 | Co-author sign-off | Aaron Seitz and Ilana Bennett to confirm the single-story framing (G1b) before the rewrite |

**Optimizer check (closed 2026-11-28, `diag_optimizer_check.R`):** the primary estimates are identical to four decimals with bobyqa and nlminb in both tasks; Nelder–Mead differs by at most 0.002 (visual Δc −0.049 vs −0.051). The pooled R7 model, the only model fitted without the fallback rule, is singular with two of three optimizers but gives the same estimates (Δd′ 0.055, Δc −0.011). The `max|grad| = 0.0147` warning in the model log does not affect any reported number.

**Figure 3 note for the write-up:** in the auditory task, the fastest-grip third gives fewer "different" responses on identical and level-1 trials (8.4% vs 13.2% on identical trials and 12.2% vs 20.5% at level 1, fastest vs slowest third; `tertile_curves.csv`). This is descriptive: the tertiles are not used for inference, the fastest and slowest thirds are about 2.4 within-person SD apart, and the model's Δc for this task (0.026, 95% CI −0.056 to 0.106) does not support a criterion shift. The visual curves overlap. The text must describe it in those terms and not as an effect.
