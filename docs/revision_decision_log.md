# Revision decision log

Each row: issue → evidence (see `docs/audit_report.md`) → options → author decision → files changed.

Status key:
- **PENDING:** awaiting the author.
- **WORKING DEFAULT:** the recommended option, carried into the Phase 2 plan; becomes DECIDED only when Mohammad approves the plan at Gate 2.
- **DECIDED:** decided, not yet implemented.
- **DONE:** implemented and committed.

## Gate 1 (opened and answered 2026-11-28)

| ID | Issue | Severity | Evidence | Option taken / recommended | Alternatives | Status | Files changed |
|---|---|---|---|---|---|---|---|
| G1 | Target journal | — | audit "Candidate journals" | Choose after Phase 3. Lead candidates: *CR:PI* (scenarios A/B), *eNeuro* Negative Results (null). Frontiers excluded unless nothing else fits. | *Psychology and Aging*, *ANC*, *Exp Brain Res*, *RSOS* | DECIDED (defer choice) | — |
| G2 | Preprint | — | — | Keep `manuscript-biorxiv.qmd` in sync with `manuscript.qmd` throughout. Preprint-first vs. direct submission decided later. | — | DECIDED | — |
| G3 | Authorship | — | Sun et al. CRediT | Dastgheib (first), Seitz, Bennett. Further authors pending Seitz and Bennett. | — | DECIDED (placeholder for additions) | — |
| G5 | Device | — | Author; Sun et al.; task code; R8 | **v5:** in-scanner logs record only S/N 4115258 (560/584 runs; the other 24 runs predate S/N logging). The author's "same device" answer holds for the scanner. | — | DECIDED (fact) | — |
| C1 | Epoch is the pre-stimulus gauge segment | Critical | audit §C1, D2–D3 | (v3) Spectral feedback hold, 1.00 s to gauge end; time-domain no-feedback hold, 3.0–4.35 s; trials rebuilt from col4. The single 1.00–4.35 s spectral window is withdrawn (gaps). | Published epoch as robustness only | WORKING DEFAULT | — |
| C2 | Ramp dominates; 8–12 Hz validity | Critical | audit §C2, R1–R2 | **Resolved (v5):** 8–12 Hz is quantization- and MVC-dominated (ρ = .61 with step/target); not tremor. Drop the tremor construct. | — | DECIDED by data | — |
| C3 | Raw power z-scored; MVC and green-band level in normalization | Critical | audit §C3, D3 | (v3) Normalize by held force (CV spectrum); log; within/between split; robust z; held force % MVC as a covariate | Target-normalized; absolute units plus log MVC | WORKING DEFAULT | — |
| C4 | Post hoc ±3.5 screen | Critical | audit §C4, R6 | Report the original null and the screen's history. The four excluded participants are explained by data errors (BAP166/171 practice files; BAP176 spliced restarts) and quantization (BAP139). | — | DECIDED by data (reporting: WORKING DEFAULT) | — |
| C5 | Accuracy confounds bias and sensitivity | Critical | audit §C5; Sun et al. criterion result | P("different") primary | Accuracy primary with categorical difficulty | WORKING DEFAULT | — |
| C6 | Within/between not separated | Critical | audit §C6 | Decomposition plus random slope | — | WORKING DEFAULT | — |
| M1 | Visual probe timing uses contrast as seconds | Major | audit §M1 | Remove windowed outputs and Supp S2; rebuild timing from the task code | — | WORKING DEFAULT | — |
| M2 | Trial index counted, not read from col4 | Major | audit §M2, R7 | Misalignment confined to BAP166/171 (32 trials, 4 runs). Fix: key by source file and col4. | — | DECIDED | — |
| M3–M5 | Hypothesis–test alignment; grip framing; no primary test | Major | audit §M3–M5 | Settle in the Phase 2 plan | — | PENDING (Phase 2) | — |
| M6 | Methods describe analyses not run (incl. the adherence metric from Sun et al.) | Major | audit §M6 | Rewrite the Methods to match the code after Phase 3; compute adherence here or cite Sun et al. | — | PENDING | — |
| M8 | ML comparability and baseline | Major | audit §M8 | Rebuild per the plan | Drop ML from the main text | PENDING (Phase 2) | — |
| M9 | Outputs with no generating code | Major | audit §M9 | Recreate code in the repo or drop the numbers | — | PENDING | — |
| M10–M11 | Counts and cohort flow vs. Sun et al. (70 → 68; 66 per task; 64 both) | Major | audit §M10–M11 | One flow from code, anchored to Sun et al. | — | PENDING (needs diagnostic) | — |
| M12 | 450 ms is the RT cutoff, not the prompt time | Major (wording) | task code; Sun et al. | Reword (prompt at 250 ms) | — | DECIDED | — |
| M13 | Power analysis copied from the parent study | Major | Sun et al. | Remove; state the sample was fixed by the parent study | Simulation sensitivity | WORKING DEFAULT | — |
| M14 | Overlap statement; wrong `sun2026modulation` entry; text recycled from Sun et al. | Major | audit §M14 | Overlap statement; cite the preprint (https://doi.org/10.31234/osf.io/wjerv_v1); condense the shared Methods | — | DECIDED | — |
| M18 | LC exploratory analysis | Major | audit §M18 | Cut | Supplement with definitions | WORKING DEFAULT | — |
| M19 | Pupil arousal check | Opportunity | audit §M19 | Remove arousal language | Pupil covariate (needs approval) | WORKING DEFAULT | — |
| M22 | README/portfolio claims | Major | audit §M22 | Align, or remove from the archived release | — | PENDING | — |
| m-hand | Grip hand (left, non-dominant) not reported | Minor | Sun et al. Task | Add to Methods | — | DECIDED | — |
| D3 | Low-grip "precision noise" / "overshoot" claims refuted by the green-band feedback design | Major | audit D3 | Delete the claims; describe the gauge bands in the Methods | — | DECIDED | — |
| D1–D2 | Frame-locked sampling; ~70-ms gaps between segments | Major | audit D1–D2 | Describe as "sampled once per video frame (~100 Hz)"; no spectra across segment gaps | — | DECIDED | — |
| D4 | Floor clipping at zero | Minor | audit D4 | Report the share of zero samples; exclude windows touching the floor | — | PENDING (needs diagnostic) | — |
| D7 | Multiple dynamometers accepted by the code | Minor (v5) | audit D7, R8 | Only one device recorded in the scanner; report the S/N in the Methods | — | DECIDED | — |
| D8 | Response prompt was "Different?" Y/N | Minor (feeds C5) | audit D8 | Describe exactly in the Methods | — | DECIDED | — |
| D9 | 6 identical + 24 offset trials per run; TR-locked jitter | Minor | audit D9 | Describe design and jitter from the code and logs | — | DECIDED | — |
| D10 | RT timed from response-screen onset | Major (feeds M12) | audit D10; `diag_rt_reference.py` | v3 RT = log Trial_RT (response-screen onset). Correct "locked to probe onset" in the Methods. | — | DECIDED (checked 2026-11-28) | — |
| C7 | Practice files (BAP166/171) and duplicate restart files (BAP166/171/176) enter the pipeline | Critical | audit §C7, R6 | Remove the allowlist; key by source file and col4; one-file-per-run rule; assert one gauge segment per trial | — | DECIDED | — |
| R9-MVC | 16 of 69 participants have more than one MVC across in-scanner runs, against "Session 2 MVC used for both sessions" | Major | audit R9 | Check v3 `mvc`; correct the text or the data | — | PENDING | — |
| R10 | Wrong DOIs (plummer2011, chainani2016, virtanen2020scipy), 3 DOIs not found, chong2024 article number | Minor | audit R10 | Fix in Phase 4 from publisher pages | — | DECIDED | — |
| G1b | What this paper is, now that the tremor construct is gone | — | audit Gate 1b; chat 2026-11-28 | **One story: grip vigor.** Does time-to-target on high-grip trials predict P("different"), and through bias or sensitivity? Measurement limits go in Methods and the Supplement. (B) and (C) rejected by the author. | — | DECIDED (Mohammad, 2026-11-28; Aaron/Ilana to confirm) | `docs/analysis_plan_v2.md` |
| G1c | Preregistration | — | chat 2026-11-28 | Not preregistered (author's decision). Safeguards instead: analysis plan committed before any outcome model; cross-task replication; deviations logged here. | OSF preregistration | DECIDED | `docs/analysis_plan_v2.md` |
| G1d | Grip-strength validity check | — | Ghaffari et al. (2025); inventory 2026-11-28; author 2026-11-28 | The non-MRI device (`MRI Compatible DYN: 0`) is the Vernier dynamometer in Ghaffari et al. Strength is the per-participant median of the outside-scanner MVC calibrations (`*_MVCnPRAC_*_mvc.txt`). | In-scanner log MVC (nonlinear device) | DECIDED (Mohammad, 2026-11-28) | `scripts/v2/03a_outside_mvc.py` |

## Gate 2 (opened and approved 2026-11-28)

Approved by Mohammad in chat on 2026-11-28 ("i approve all of the gate 2 decisions"). The plan was committed before any outcome model, at `60846d737343145a52f868166a15c22ffa6399fb` (`docs/analysis_plan_v2.md`).

| ID | Decision | Option taken | Status |
|---|---|---|---|
| P2-1 | Question, predictions, decision rules (plan §1, §3, §7) | As drafted | DECIDED |
| P2-2 | SESOI | 0.05 probit units per SD (≈ 2 pp) | DECIDED |
| P2-3 | Primary threshold | T90 | DECIDED |
| P2-4 | Covariates incl. `prev_correct` | As drafted | DECIDED |
| P2-5 | Order of work | Build and validity checks first, then models, then results memo | DECIDED |

## Phase 3 implementation notes (where the plan was silent or a detail had to be fixed)

None of these changes a hypothesis, estimand, or decision rule. Each is visible in the code named.

| ID | Point | What the code does | Why | Script |
|---|---|---|---|---|
| I1 | Location of participant-level outputs | `trials_high.csv`, `file_selection.csv`, `gauge_samples.csv.gz`, `grip_timing.csv` go to `outputs/v2/private/` (gitignored). Aggregates (`flow.csv`, `grip_timing_summary.csv`, `flow_grip.csv`, `validity.json`, `sensitivity_sim.json`) go to `outputs/v2/`. | Plan §12: participant-level files stay out of the public repo. | 01, 02 |
| I2 | Gauge segment | The first segment of each trial (a reset of the column-2 clock starts a segment) must be the only one with ≥ 200 samples; otherwise the run aborts. | Plan §4 step 4 ("exactly one gauge segment"). | 01 |
| I3 | v3 behavioral exclusions | Trials with RT < 0.200 s from the response screen are removed. No other Sun et al. exclusion was added, because the list was not specified. | Author, 2026-11-28: those responses are invalid. Checked 2026-11-28 (`diag_rt_reference.py`): v3 RT equals the task log's Trial_RT on all 13,321 compared trials, so it is timed from the response screen and 0.200 s is the correct cutoff. Closes audit D10. | 01, `v2_data.R` |
| I4 | Missing values for trial 1 | `prev_correct` = 0 with `prev_correct_missing` = 1 (plan); `prev_high` = 0; `log_iti` = participant × task mean. | Plan specifies only the `prev_correct` dummy. | 02 |
| I5 | Scaling | Vigor = −(log T90 − participant × task mean) / pooled within-person SD per task, recomputed after exclusions (positive = faster). Between part sign-flipped and scaled by its between-person SD. F0, trial_in_run and log ITI z-scored within task; run centred. | Plan §5–6. Scaling the covariates changes no estimand. | `v2_data.R` |
| I6 | Feedback-hold window | `green_share_fb` uses samples at t ≥ 1.0 s on the VPixx clock. | Needed for robustness check 3 (plan §8). | 02 |
| I7 | Sensitivity simulation details | Baseline model with random intercepts only; injected random vigor slope SD 0.05 (assumed); simulated fits use `(1 + vigor || subject_id)`; Wald z; effect grid 0–0.30; NSIM = 200. | Plan §7 gives the aim, not the settings. Bootstrap is kept for the primary model. | 04 |
| I8 | Validity: extra descriptive | Cross-task correlation of participant-mean log T90 (auditory vs visual days) added. No pass/fail thresholds are applied. | Outcome-blind; plan §9 is descriptive. | 03 |
| I9 | Trials already at target at gauge onset | Trials with T90 = 0 (force ≥ 90% of target at the first gauge sample, i.e. squeezing before the cue) are excluded and counted in `flow_grip.csv`. log(0) is undefined, and no reaction is measurable on these trials. Found when `03_validity.R` stopped on the real data (2026-11-28). | Plan §5 assumes T90 > 0. The broader anticipatory-force exclusion (F0 ≥ 0.10) stays a robustness check. | 02, `v2_data.R` |
| I10 | External strength measure | Per participant, the median of all outside-scanner MVC calibrations (non-MRI dynamometer). Participant ID from the `sub-BAPxxx` folder (some file names have typos). Rank correlation only, because the units are device AU. Rule fixed before any association was computed. | Plan §9 and G1d. | 03a, 03 |
| I11 | Runs without data | 168 v3 runs (24 participants) have no usable in-scanner grip data: 144 have no in-scanner grip file anywhere (`diag_find_missing_runs.py`: the 10 candidates found are 5–10-trial outside-scanner files, none with the scanner device header), and 24 have a grip file but no `_logP.txt` for that run. None is recoverable under the device rule. Final sample after the 30-trial rule: 44 participants (auditory), 49 (visual), 40 in both. | Checked 2026-11-28. The `.mat` files of the 24 log-less runs were not searched; only worth doing if the sensitivity simulation shows the sample is borderline. | 01, diag scripts |
| I12 | Model script details | Primary CIs from `lme4::bootMer` (parametric, new random effects each draw, `use.u = FALSE`); 90% CI for TOST from the same draws. Wald p, Holm within task. Robustness models report Wald CIs. R7 pooled: task-specific level and vigor slopes, reporting the mean of the two task contrasts. Figure 3 data = participant-averaged P("different") by within-person vigor tertile (descriptive). The plan's decision rule is applied in code and written to `decision.json`. | Plan §6–8, §13. Tested on synthetic data with a planted effect (sign and size recovered). | 05 |
| I13 | Sensitivity, and how a null is worded (fixed before any outcome model was fitted) | `04_sensitivity_sim.R` (NSIM = 200): 80% power at Δd′ = 0.25 (auditory) and 0.24 (visual), and at Δc = 0.13 (both tasks), per within-person SD; false-positive rate 4.5–5.5% at zero. Equivalence within ±0.05 was reached in 0 of 200 null simulations in either task, so H3 cannot be supported with this sample. The plan §7 rules and the SESOI (0.05) are unchanged. If neither H1 nor H2 is supported, the result is reported as inconclusive, with the 95% CI bounds stated as the largest effects compatible with the data, and never as evidence of no relation. | Applies the plan's "Inconclusive" row; recorded 2026-11-28 before Prompt 3h. The simulation assumes a vigor-slope SD of 0.05; larger between-person variation would lower power. | 04 |
| I14 | Secondary analyses added AFTER the primary results | `07_secondary_sdt.R`: (S1) criterion location Δk = −b₀ from the primary model, with Δd′ and Δc recomputed from the same bootstrap draws as a consistency check; (S2) psychometric threshold and slope as functions of within-person vigor (probit GLMM, stimulus offset z-scored within task, no guess/lapse parameters). Labelled secondary everywhere; the primary decision (`decision.json`, Inconclusive) is unchanged. | Raised by the author on 2026-11-28 after the results: the task has one identical (noise) condition (6 of 30 trials per run), so all levels share one false-alarm rate. Under single-noise SDT the conventional c mixes in sensitivity; Δk is the cleaner bias index, and Sun et al. summarised the same data as psychometric threshold and slope. The Methods must state the single-noise structure and the catch proportion; the Discussion must name the precision limit on Δd′. | 07 |
| I15 | Checks on S2, and a grip-level benchmark (added after results) | `08_checks_benchmark.R`: (a) S2 refitted with three optimizers, because 07 printed convergence warnings without naming the fit; (b) S3: the S2 psychometric model with grip level (high vs low) in place of vigor, on all trials of the same participants (RT ≥ 0.200 s), with Wald/MVN intervals, as a positive control for Sun et al.'s grip-level effect and as a common scale for the vigor effects. Secondary; the primary decision is unchanged. | Visual S2 Δthreshold was borderline (−0.043, 95% CI −0.084 to 0.001, p = .055), and the design's ability to detect a known effect had not been shown. | 08 |

## Gate 3 (opened and answered 2026-11-28)

Source: `docs/results_change_memo.md`. Decisions by Mohammad in chat on 2026-11-28 unless marked otherwise.

| ID | Decision | Option taken | Status |
|---|---|---|---|
| G3-1 | Primary result | Inconclusive with bounded effects, worded as in I13 | DECIDED (recommendation accepted without objection) |
| G3-2 | Title | *Does Grip Vigor Track Perceptual Decisions in Older Adults? A Trial-Level Signal Detection Analysis* | DECIDED |
| G3-3 | Old tremor result | One Methods paragraph plus a Supplement section (quantization figure; history of the post hoc screen, C4) | DECIDED (recommendation accepted without objection) |
| G3-4 | Exploratory RT result (E1) | Supplement, with one sentence in Results labelled exploratory | DECIDED (recommendation accepted without objection) |
| G3-5 | Target journal | *Royal Society Open Science*. Fallback: *Collabra: Psychology*. *eNeuro* dropped: its Negative Results type requires several experimental approaches and controls. | DECIDED |
| G3-6 | Co-authors | Memo shared with Aaron Seitz and Ilana Bennett; their comments do not block drafting | DECIDED |
| G3-7 | Data accessibility | *RSOS* makes public data, code and materials (CC0 or CC-BY) a condition of publication; sensitive human data must be stated explicitly. Mohammad to check what the consent forms and IRB allow (trial-level de-identified data on Dryad or OSF vs. restricted access). | PENDING (Mohammad) |
