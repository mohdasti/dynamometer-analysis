# Phase 1 audit: "Can Grip-Force Dynamics Track Perceptual Strain?"

**Status:** Phase 1 is complete. This is Gate 1. No analysis code or output has been changed.
**Version:** v5 (2026-11-28).
- v2 folded in the author's Gate 1 answers and the parent-study preprint (Sun, Dastgheib, et al., 2026).
- v3 adds the device-polling function `HandgripDisplayCurrentDesign_windows9.m`, which the author supplied. It revises the C1 recommendation and the C3 normalization recommendation.
- **v5 adds the results of the read-only diagnostics on the real data (section R, below). They resolve C2 negatively, explain all four "artifact" participants, and change the recommendation for the paper as a whole.**
- v4 adds the full task-code folder (`lc-aging/aim-1/task-code`). The supplied `cogdisc_task_v11c_1_eyetrack_AS.m` and `HandgripDisplayCurrentDesign_windows9.m` are byte-identical to the copies audited earlier. The folder adds D7–D10: **more than one dynamometer was in use**, and its serial number is logged per run.

The full list of changes is at the end of this file.
**Audited:** `mohdasti/dynamometer-analysis` at `441c609` (2026-06-27). Also audited:
- the manuscript PDF and supplement PDF (rendered 2026-06-26/27);
- the task code `cogdisc_task_v11c_1_eyetrack_AS.m`, which is in `mohdasti/modeling-pupil-DDM/02_pupillometry_analysis/`;
- the parent-study preprint: Sun, Dastgheib, Hu, Bennett, Zhang, Maniscalco, Peters, and Seitz (2026), *Effects of Handgrip Effort on Perceptual Judgments and Metacognitive Performance in Older Adults* (Word-generated PDF dated 2026-10-19; no DOI on the PDF).
**Companion files:** `docs/number_provenance.csv` (62 entries) and `docs/diagnostics/diag_A1-A4_simulation.png` with its CSVs. Also `scripts/diagnostics/phase1_epoch_diagnostics.py`, a read-only diagnostic that runs on the real data.

## How this audit was done, and its limit

I read every script, notebook, and manuscript source file, plus the full git history (41 commits). I also read the task code. The raw grip files and `bap_beh_trialdata_v3.csv` are not in the repository. The test fixtures are synthetic. `reports/analysis_trial_table.csv` is gitignored. This limits what I could check:

- I could verify everything that follows from code, outputs, figures, and git history.
- I could not compute anything new from participant data.

Where a check needs the data, I wrote a read-only script for the author to run. Those items are marked **OPEN (needs data run)**. Where a mechanism could be shown without data, I ran synthetic trials through the repository's own DSP code. Those results are labelled **SIMULATION**.

## Bottom line

The paper's main claim cannot stand as written. Five problems each could change the conclusions on their own, and they stack:

1. **The analysis window is not what the paper says.** The spectral features come from the first 2.56 s of the 3-s grip-gauge display. That window ends about 1.8 s before the probe. It contains no stimulus, and its first ~0.5–1.2 s is zero force plus the ramp up to the target. "Event-locked" and "the motor state at the moment of perceptual challenge" are not true of this analysis.
2. **The "tremor" variable is raw, highly skewed power, not log power as stated.** Z-scoring it produced values up to z ≈ 48.5. The "artifact" screen then removed those values.
3. **The screen that makes the effect significant was added after a null result had been written up.** The git history shows this. The original abstract reported LRT *p* = .447 and tremor OR = 0.96 (*p* = .282). Three of the four affected participants come from special data sources.
4. **Accuracy mixes response bias with sensitivity.** Figure 2 itself suggests that high grip shifts responses toward "same". A significant tremor × difficulty interaction on accuracy is exactly what a bias effect would produce.
5. **The predictor mixes between-participant and within-participant variance,** and target normalization builds MVC into it. The "trial-level" claim is untested.

A sixth problem limits interpretation of the 8–12 Hz band itself. The published single-trial traces look like a sample-and-hold staircase, not a continuous 100-Hz force signal. If that holds across the data, the 8–12 Hz band measures step edges, not physiological tremor.

The device-polling function (v3, D1–D6) adds two facts that reshape the fix. Force is recorded with unrecorded gaps once the gauge ends, so only the 1–2.9 s feedback hold supports spectra. And the "target" participants aimed at was a green band (40–55% and 5–15% MVC), which explains the apparent low-grip "overshoot" and argues for normalizing by the force actually held.

**v5, after the real-data diagnostics (section R):** the published "tremor" feature cannot measure physiological tremor in these recordings. The force is stored in 64-unit steps, and the logged value repeats on most frames. Across participants, the feature mostly tracks one step relative to each person's target, that is, grip strength (ρ = .61). The four "artifact" participants are two practice-block mix-ups, one set of spliced restart files, and one very weak grip. **The paper's central claim is not recoverable in its current form.** What remains measurable is coarser: held force, ramp timing, slow variability, and drift after feedback ends. See Gate 1b.

The defensible outcome may be a careful null, or a small, bias-type association measured in a properly defined steady-state window. Either is publishable if framed honestly. The current framing is not defensible.

---

## R. Real-data diagnostic results (v5)

**Source.** Read-only scripts run by the author on the full data on 2026-11-28 (`reports/diagnostics/phase1/`, gitignored):
- 534 grip files and 15,728 trials;
- 1,286 `_logP.txt` task logs;
- the analysis trial table.

Numbers below are copied from those outputs, or computed from the trial-level CSVs in the results zip.

### R1. The force signal cannot resolve physiological tremor. The 8–12 Hz "tremor" feature mostly measures quantization. (Resolves C2. Critical.)
- **Quantization.** The smallest nonzero step in the logged force is **64 raw units (AU) in every trial**. The median step is 64–65 AU at high grip, and 1,043 high-grip trials have a median step of 128 AU. 64 AU is one step of a 10-bit scale on a 16-bit axis.
  - One step is a median **1.2% of the target at high grip** (participant range up to 4.5%).
  - It is a median **9.3% of the target at low grip** (up to 36%).
- **Repeats.** The logged value is identical to the previous frame in a median **78% of gauge samples at high grip** and **90% at low grip** (`frac_repeated`).
  - The "effective update rate" in the scanner is a median of about 17 Hz (IQR about 10–23 Hz). Outside the scanner it is about 47 Hz.
  - That number mostly reflects how often force crosses a step boundary. It is not necessarily the device's report rate; the two cannot be separated with these data.
- **Consequence.**
  - An oscillation smaller than one step (about 1.2% of target at high grip) leaves no trace except occasional one-step toggles.
  - A force signal that changes value on only about one frame in five carries almost no information at 8–12 Hz.
  - Physiological tremor in steady isometric force is generally reported to be small relative to the force held [CITATION NEEDED], so it is at or below this resolution.
- **The decisive check.** Across participants, the median published "tremor" power rises with the size of one quantization step relative to that participant's target:
  - **Spearman ρ = .61 at high grip** (64 participants, *p* < .001);
  - **ρ = .37 at low grip** (64 participants, *p* = .002);
  - figure `quantization_vs_tremor.png`, local only.

  The step-to-target ratio is fixed by the participant's MVC (one step / [0.40 × MVC]). Most of the between-person variance in the published predictor is therefore **1/MVC²**, which is grip strength, not tremor.
- **What this means for the published result (hypothesis, to be tested in Phase 3).** The tremor z-score was pooled across participants with random intercepts only (C6). The published "higher tremor → lower accuracy" association (OR = 0.64) may largely be a "weaker grip → lower accuracy" association. Adding log MVC, or splitting within- from between-participant variance, tests this directly.
- **Verdict.** The Tremor Instability Hypothesis **cannot be tested with these recordings**. The 8–12 Hz feature must not be called tremor in any version of the paper.

### R2. The published "tracking" feature measures the ramp. (Confirms C2 for 0.5–3 Hz.)
- At high grip, published 0.5–3 Hz power correlates **ρ = .60 with ramp speed** (1 / time from 10% to 90% of target). It correlates **ρ = −.09** with the same band measured in the feedback hold (1.0 s to gauge end).
- Published 8–12 Hz power correlates ρ = .45 with the feedback-hold version, so it is partly ramp-free. But it is quantization-limited (R1).

### R3. The epoch, the gaps, and the task timing match the code. (Confirms C1, D2, D9, D10.)
- **Gauge segment** (the published epoch): median 2.921 s (1st–99th percentile 2.909–2.970).
- **Full recorded trial:** median 4.637 s.
- **Unrecorded gaps** between segments: median 0.104 s (0.075–0.139). That is larger than my code-based estimate of 70–80 ms.
- **Event intervals from 18,862 logged trials** (medians): gauge 3.000 s, blank 0.250, fixation 0.510, stimuli 0.710, relax 0.260.
  - The response prompt is therefore 0.26 s after probe offset (M12).
  - RT measured from response-screen onset: median 0.904 s. 1.29% of RTs are under 200 ms (Sun et al. report removing 1.37% for this rule).
- **Sampling clock:** median frame interval 0.0100 s. Missed flips are rare (median share of long intervals 0; 95th percentile 0.7%).

### R4. The green band, not the drawn line, set the held force. (Confirms D3.)

| | High grip | Low grip |
|---|---|---|
| Mean force in the feedback hold (% MVC) | 42.7 | 10.6 |
| Force as a multiple of the drawn line | 1.07 | 2.13 |
| Median share of samples inside the green band | 92% (mean 84%) | 100% (mean 97%) |

The low-grip "overshoot" is instructed behavior. Remove the "precision noise near 5%" rationale.

### R5. After the feedback disappears, force drifts in opposite directions by grip.
- From the feedback hold to the no-feedback hold before the probe, mean force changes by **−1.9% of target at high grip** and **+8.0% at low grip** (medians).
- This drift is measurable, coarse, and closest in time to the decision. It is a candidate grip-state variable (see Gate 1b).

### R6. All four "artifact" participants are explained, and none is a recording artifact. (Resolves C4; new C7.)

| Participant | What the files show | Why the published pipeline produced extreme "tremor" |
|---|---|---|
| **BAP166**, **BAP171** | Their only "oddball" grip files are in `OutsideScanner` and are **pre-scan practice blocks**, not the scanner task: 5 trials per file, 7 or 9 segments per trial (force also recorded during the two response screens, as in the practice script), and 2–4 restart files per session and run. | `_segment_run` keeps 3 segments per trial (gauge plus two 295-row response segments). Response-screen segments, with the hand relaxed, are counted as "trials". The counted index goes 1, 4, 7, … for real trials; **32 trials in 4 runs are misaligned**, and 40 trials have more than one kept segment. Behavioral trials are then joined to the wrong grip data. Restart files for the same session and run are merged (next row). |
| **BAP176** | Restarted runs. Session 2, run 1 has **3 files** (23, 30, and 30 trials); run 2 has **2 files** (4 and 30 trials). | The pipeline groups samples by subject, session, run, and trial index, **without the source file**. Trial *k* from two or three files is spliced into one signal, and the splice edges create broadband power. |
| **BAP139** | Lowest MVC of all participants: **3,553 AU** (median of 69 participants: 13,577). | One 64-AU step is 4.5% of the high target and 36% of the low target. Its normalized "tremor" is quantization noise scaled by 1/MVC² (R1). Its data are genuine; the feature is invalid for it. |

- With log scaling, the largest within-arm z falls from 38.6 to 5.2. That confirms C3: the "z ≈ 48.5 artifacts" were a scaling effect layered on the data-handling errors above.

### R7. Trial alignment. (Resolves M2.)
- Outside BAP166 and BAP171, every trial's counted index equals its column-4 trial number.
- No gauge segment has fewer than 100 rows, so in-scanner files are aligned.
- The fix is still required: group by column 4 and by source file, and refuse duplicate files for the same run unless one is chosen by an explicit rule.

### R8. Device. (Narrows D7; the author's Gate 1 answer holds for the scanner.)
- In-scanner task logs: **560 of 584 runs record S/N 4115258** (MR-compatible). The other 24 runs, from 7 participants (BAP135, BAP159, BAP176, BAP178, BAP183, BAP186, BAP193), come from an older log version with no S/N field.
- No in-scanner run records a different device.
- The "participants who used more than one device" list printed by the first version of `phase1_device_log_check.py` was a **script bug**: a blank S/N and a missing S/N were counted as two devices. The script is fixed in v5.
- The 677 `OutsideScanner` task logs are practice runs.

### R9. Participant and trial flow, and MVC. (M10, M11.)

| Stage | Participants | Trials (high / low) |
|---|---|---|
| v3 behavioral trials (aud + vis, after Sun et al. cleaning) | 67 | 18,099 (9,210 / 8,889) |
| Analysis table (BAP168 and BAP172 have no grip files) | 65 | 13,759 (7,001 / 6,758) |
| With band power (BAP196, negative MVC, drops) | 64 | 13,582 (6,911 / 6,671) |
| After the ±3.5 screen | 64 | 13,545 (6,888 / 6,657) |

- The screen removed 23 high-grip trials (BAP139, BAP166, BAP171, BAP176) and 14 low-grip trials (BAP139, BAP166, BAP171).
- v3's 67 participants matches the dissertation's "67 retained". Sun et al.'s 68 refers to participants with at least one task after their own cleaning.
- **MVC (new).** 16 of 69 participants have more than one MVC value across their in-scanner runs (log headers). The manuscript and Sun et al. state that the Session 2 MVC was used for both sessions. Either the statement or the data are wrong for those 16. Check which value v3's `mvc` column holds.

### R10. References. (Item 44, machine-checked.)

| Status | Count |
|---|---|
| OK | 35 |
| No DOI | 7 |
| Needs a check | 13 |

The ones needing a check:
- **Wrong DOI:**
  - `plummer2011`: the DOI resolves to a cerebral-palsy gait-scale paper.
  - `chainani2016`: the DOI resolves to a harbor-seal diet paper.
  - `virtanen2020scipy`: the DOI is the *Author Correction*, not the article.
- **Wrong article number:** `chong2024` (157 in the bib; Crossref says 214).
- **DOI not found on Crossref (404):** `doumas2009`, `dudzinska2017`, `morrison2005`. Verify each one by hand.
- **Year mismatches (online vs. print; minor):** `mather2016neural`, `ross2020`, `vangerven2004`, `vandervoort2002`.
- **Title differences only (capitalization or subtitle; minor):** `enoka1988`, `plummer2012effects`.

---

## New evidence (v3): what the device-polling function shows

`HandgripDisplayCurrentDesign_windows9.m` (supplied by the author) is the function every segment of every trial calls to read the dynamometer and draw the gauge. It settles four questions and raises two new ones.

**D1. Force is sampled once per video frame.**
- Inside the display loop, each iteration reads the joystick axis once (`WinJoystickMex`, L91), stores it, draws the gauge, and flips the screen (L159/L161).
- Column 2 is the flip time relative to the segment start, plus one frame (L93). The "100 Hz sampling" in the manuscript and in Sun et al. (2026) is therefore the screen refresh rate. The repository's documented ~0.01-s column-2 step implies a ~100-Hz display mode.
- **Consequences:**
  - The sample clock is only as regular as the flips. A missed flip leaves a 20-ms interval, but the spectral code treats every interval as 10 ms.
  - Whether the force *value* changes on every frame depends on the device's HID update rate, which this code cannot tell us. The staircase traces (C2) remain the key question.
- The diagnostic now reports the share of irregular intervals.

**D2. There are unrecorded gaps between segments.**
- Each segment records `floor(DurationInSecs/ifi) − 2` samples (L87). The caller already passes `duration − 5·ifi`.
- Each segment therefore stops about 7 frames (~70 ms) before the next one starts. Force is never recorded in those gaps:
  - gauge → blank,
  - blank → fixation,
  - fixation → stimulus,
  - between the visual stimulus segments,
  - stimulus → relax.
- **Consequence:**
  - The only contiguous stretch of signal is the gauge segment (0 to ~2.93 s).
  - Any window that runs past 2.93 s is broken into pieces of at most ~0.43 s (fixation or ISI). In those pieces 0.5–3 Hz power cannot be estimated, and 8–12 Hz power only crudely.
  - **This rules out my v1/v2 recommendation of a single 1.00–4.35 s spectral window** (see the revised C1).

**D3. Visual feedback exists only during the gauge, and the "target" was a band.**
- The gauge is drawn only when `ifshow = 1`, which the task code sets only for the 3-s gauge segment. Blank, fixation, and stimulus segments pass `ifshow = 0`.
- So from 3.0 s until release, participants held force **without visual feedback**. These are two motor regimes, which the paper treats as one.
- The gauge turns green for 40–55% MVC (high) and 5–15% MVC (low) (L111–127). The target line is drawn at 40% and 5% (L154).
- **Consequences:**
  - **Compliance.** Holding at the middle of the green band means about 1.19× the drawn line at high grip (47.5/40) and about 2× at low grip (10/5). The manuscript's "compliance = 1.10×" and the notebook's low-grip "overshoot ~94% (actual/target ≈ 1.94)" are therefore participants **following the feedback as designed**, not imprecision.
  - **The low-grip rationale.** The Methods and Introduction claim that "at 5% MVC, target-normalized deviations are dominated by precision noise". That claim rests on this misreading. Remove it.
  - **Normalization.** Because participants chose where to hold within the green band, dividing by the drawn target adds a factor of (held force / target)² to normalized power. That factor varies across trials and participants and is largest at low grip. It is the force-level confound of checklist item 8, built into the predictor.

**D4. Force below the run baseline is clipped to zero.**
- Force = run baseline − axis value (L92). Negative values are set to 0 (L98).
- This explains the perfectly flat zero stretch before the squeeze in the published traces. It is a hard floor, so any segment that touches it is half-wave rectified.
- It should rarely matter in a steady hold, but it matters wherever force is near zero: the pre-squeeze period, and the release inside the relax segment. The diagnostic reports the share of zero samples in the analysis window.

**D5. The run baseline.** One baseline per run comes from the median of dummy reads at run start (task code L425), checked against 40,000–66,000 raw units. Slow sensor drift within a run would appear as a force offset over trials. This is one more reason to include trial number as a covariate (M20).

**D6. Feedback smoothing.** The gauge displays the mean of the last three samples (L100). The visual feedback loop therefore has a lag of about 2–3 frames, which shapes the 0.5–3 Hz corrective dynamics during the gauge. Worth one sentence in the Methods.

**D7 (v4). More than one dynamometer was used, and each run logs which one.**
- The task code's header comment says the S/N "needs to be recorded bc we have multiple devices" (L2–3).
- The setup dialog requires an "MR compatible DYN?" flag and a "DYN S/N" (L24, L45–46). It refuses to run unless they match one of three serial numbers (L48):
  - MR-compatible: **4115258** or **4113735**;
  - non-MR: **4115263**.
- The accepted grip-baseline range also differs: 40,000–60,000 raw units for the MR-compatible unit (commented "FORP", i.e. the fiber-optic interface) and 40,000–66,000 for the non-MR unit (L60–66).
- Every run's `_logP.txt` header records MVC, the MR flag, the S/N, and the grip baseline (L452). The workspace, including `dyn_sn`, is also saved to `<baseName>.mat` (L822).
- **This revises the Gate 1 answer** ("same device for all participants"). At least two MR-compatible units were in use in the scanner, and a separate non-MR unit exists. The out-of-scanner files for BAP166 and BAP171 may well come from the non-MR unit.
- Device is now the leading explanation for the "artifact" participants (C4). It is also a candidate source of between-run differences in scale, update rate, and quantization (C2, C3).
- The new read-only script `phase1_device_log_check.py` reads every `_logP.txt` and tabulates device by run. It cross-tabulates outliers, update rate, and tremor power by device.

**D8 (v4). The response question was "Different?" (Y/N).**
- The first response screen shows the word "Different?" with a red **Y** button and a green **N** button (L674–679). Correct = red when the probe differed, green when it was identical (L704–711).
- The paper describes a "same/different judgment". The literal question was a yes/no detection prompt, which is relevant to response bias (C5). Describe it exactly in the Methods.

**D9 (v4). The trial design and the jitter are TR-locked.**
- Each 30-trial run has 6 identical trials (3 low, 3 high grip) and 24 offset trials. Each of the four offset levels appears 3 times at low and 3 times at high grip (L260–271; the `AVDT_OA_mixtr_explanation.mlx` notes confirm the matrix columns). Identical trials are therefore 20% of trials, balanced across grip.
- The pre-trial wait is set in whole TRs (1.75 s). Column 2 of `mixtr` adds 0, 0, 1, 1, or 2 TRs before each trial, and trials are realigned to the TR grid (L462–474, L785–794).
- The manuscript's "1.5–4.5 s jittered blank" (inherited from Sun et al.) is an approximation. The actual inter-trial gaps take a few discrete values set by the TR grid. The log's `TrialST` column gives the exact values; `phase1_device_log_check.py` reports them.

**D10 (v4). RT is timed from the response-screen onset.**
- `WaitForEvent_Jerry` returns `timestamp − starttime`, with `starttime = Resp1StartTimeD` (the response screen; task code L689; WaitForEvent_Jerry L53).
- This confirms M12: unless `same_diff_resp_secs` in v3 was re-referenced, RT is **not** "locked to probe onset" as the manuscript states. Check the v3 data dictionary.
- The log's `Trial_RT` column lets the diagnostic check the 200-ms cutoff directly.

**Still unknown:** the device's internal resolution and update rate. The axis is read through the Windows joystick interface, and its resolution may be coarser than 16 bits. The diagnostic now reports the smallest nonzero force step in raw units and as a fraction of the target. A coarse step would add quantization noise, which in target-normalized units is about 64 times larger at 5% than at 40%. That alone could produce the low-grip PSD elevation in Figure 3.

---

## CRITICAL issues

### C1. The analysis epoch is the grip-gauge segment (0 to ~2.94 s), not "grip-cue onset to 1 s after probe onset"
*Checklist items 1 and 2. A1 is refuted as stated, but the real problem is larger.*

**Location.** Methods §2.3 "Epoch extraction". Supp §1. Abstract ("event-locked spectral power"). Introduction ¶¶ 15, 17.

**Evidence.**
- **Task code** (`cogdisc_task_v11c_1_eyetrack_AS.m`, L522–660):
  - Each trial is written to the grip CSV as separate segments. Each segment comes from its own `HandgripDisplayCurrentDesign_windows9()` call: gauge 3 s, blank 0.25 s, fixation 0.5 s, stimuli (auditory: one 0.7-s segment; visual: 0.1 + 0.5 + 0.1 s), and relax 0.25 s (`GripRelaxTime = 0*TR + 0.25`).
  - Column 2 (`TimeStmp`) restarts with each segment.
  - Column 4 is the trial number: `zeros(...)+trial`.
- **Pipeline:**
  - `scripts/gripforce_io.py::_segment_run` (L175–199) splits on column-2 resets and drops segments with fewer than 100 rows (`min_rows_per_trial=100`). Only the 3-s gauge segment survives.
  - `analysis/03_hero_visuals.qmd` L81 hard-codes `trial_epoch_s <- 2.94`.
- **The paper's own figures** (Supp Figs S1, S2) show the analysed trace: about 0.5 s at zero force, a ramp to target, a hold, and no release. Both end at about 2.9 s.
- **Welch** (`gripforce_features.py` L92) uses `nperseg = min(n, 256)`. With n ≈ 294 that gives one 256-sample segment. The estimate therefore uses only 0–2.56 s and discards the last 0.38 s.
- **Event times** from the task code, in seconds from cue onset:

  | Event | Time (s) |
  |---|---|
  | Gauge off | 3.00 |
  | Fixation | 3.25 |
  | Standard | 3.75 |
  | Probe | 4.35 |
  | Probe offset and release cue (blue frame) | 4.45 |
  | Response cue | 4.70 |

  The analysed samples end about 1.8 s before probe onset.

**Why it matters.**
- The features describe force before any stimulus is shown and before trial difficulty can be known.
- The Visuomotor Tracking Hypothesis ("reduced tracking power on difficult trials") cannot be tested causally with a pre-stimulus window.
- "Amplified at harder trials" cannot mean that difficulty destabilized the grip. It can only mean that a pre-stimulus state affected responses differently across levels (see C4).
- The whole "online strain at the moment of challenge" framing has no support.
- The release transient (checklist A1) is **not** in the analysed epoch. That item is refuted.

**Partly good news.** The files also contain force for the blank, fixation, standard, ISI, and probe periods. The pipeline currently discards those segments. Column 4 lets every segment be re-joined to its trial, and column 3 (the VPixx clock) gives a common time base. But that later record is broken by ~70-ms gaps and has no visual feedback (D2, D3), so it cannot be analysed the same way as the gauge.

**Options (revised in v3).**
- **(a) Recommended. Two pre-specified windows, each analysed in the way its signal allows.**
  - *Primary, spectral:* the **feedback hold**, from 1.00 s to the end of the gauge segment (~2.93 s; ~193 contiguous samples). It excludes the zero-force stretch and most of the ramp, and it has the gauge on screen. Use Welch with 128-sample segments, 50% overlap (2 segments, 0.78-Hz resolution), or a multitaper estimate.
  - *Secondary, time domain:* the **no-feedback hold**, from 3.0 s to probe onset (4.35 s), covering blank, fixation, standard, and ISI.
    - Per contiguous segment: detrended coefficient of variation (CV) of force.
    - Mean force relative to the feedback-hold mean, i.e. drift after feedback is removed.
    - No spectra in this window.
    - This window is closest in time to the decision.
- (b) The feedback hold only.
- (c) The published gauge epoch, kept only as a robustness check that shows how much the ramp contributes.
- My v1/v2 recommendation of one spectral window from 1.00 to 4.35 s is **withdrawn**: the gaps make it invalid.

In every option, the paper must state plainly that the force features index the grip state **before** the stimuli, not during the decision. No post-probe window is feasible: the release cue comes 0.1 s after probe onset.

### C2. The ramp dominates the epoch, and the 8–12 Hz band may not contain physiological tremor
*Checklist items 2, 3, and 5.*

**Evidence.**
- **Grand-average PSD** (Fig. 3, `reports/population_psd_profile.csv`). It peaks at the 0.78-Hz bin and falls steadily, with no 8–12 Hz peak in either grip condition. A trial that contains a ~1-s ramp produces exactly this shape.
- **Single-trial traces** (Supp Figs S1, S2) are staircases. Flat plateaus last 50–800 ms and are separated by discrete jumps. During the hold at 40% MVC, force is perfectly flat for longer than 0.5 s. Real force at 40% MVC is never flat at 100-Hz resolution. This pattern means sample-and-hold or deadband logging, or a low effective update rate.
- **SIMULATION**, using the repository's own `_summarize_trial_signal`, unchanged (`docs/diagnostics/`):
  - **Tracking band (0.5–3 Hz).** Power over the full epoch is about 1,000–2,600 times the power of the hold alone (same simulated hold). The published "tracking" feature is therefore essentially a ramp-kinetics measure.
  - **8–12 Hz band.** If force is truly updated at 25–100 Hz, a smooth ramp adds almost nothing (ratio ≈ 0.8–0.9). If the logged force is a zero-order hold updated at about 12.5 Hz or slower, the ramp's steps inflate 8–12 Hz power 100–1,000-fold. Band power then tracks ramp speed and step size, not tremor.
- **Filter (item 3).** The 0.5-Hz, 4th-order Butterworth applied with `sosfiltfilt` passes 97% of power at the first tracking bin that is integrated (0.78 Hz) and more than 99.9% above 1.2 Hz. Attenuation is not the problem; non-stationarity is. **Item 3 is refuted as an attenuation problem.**
- **Device (item 5).** The task code reads the grip device through a USB joystick interface (`JoystickId`). The reading happens inside `HandgripDisplayCurrentDesign_windows9`, which is in neither repository. Nothing in either repository documents the transducer's bandwidth, its internal filtering, or the effective update rate.

**Status.** For the tracking band: **CONFIRMED** (code plus simulation). For the tremor band: **OPEN (needs data run)**. `phase1_epoch_diagnostics.py` measures each trial's effective update rate, ramp timing, and how well the published features agree with steady-state windows.

**Options.**
- Use the steady-state window (C1a).
- Define an update-rate or flat-line quality criterion on the raw signal.
- If the update rate is too low for 8–12 Hz in a substantial share of trials:
  - rename the feature "8–12 Hz band power",
  - drop the physiological-tremor interpretation,
  - add a time-domain variability measure (detrended force SD or CV in the steady-state window) as the primary instability index.

**Author's answer (Gate 1).** As far as the author knows, all participants used the same device. Sun et al. (2026, Equipment) describe it as a Current Designs "Grip Force" dynamometer "with 100 Hz sampling rate".

That settles the *logging* rate. It does not settle the *effective* update rate, because a logger can sample at 100 Hz and still repeat a stale value. That is exactly what the staircase traces suggest, so the update-rate diagnostic is still needed.

A single device also makes the out-of-scanner flag (C4) more interesting, not less. If BAP166 and BAP171 used the same hardware outside the scanner, any difference in update rate or scale points to the in-scanner signal path (cable, fiber-optic interface, or USB polling), not to the transducer.

**v3 update.** The polling function confirms that each sample is one read of the joystick axis per video frame (D1). The staircase therefore means the device's reported value did not change between frames. That points to the device or its HID report rate, or to coarse quantization, not to the logging loop.

Whether the 8–12 Hz band is usable now turns on two numbers the diagnostic reports: the effective update rate and the smallest force step relative to target.

### C3. Raw power was z-scored, not log power; the "artifacts" are partly a product of that scaling
*Checklist items 10, 18, and 6.*

**Evidence.**
- `gripforce_features.py` integrates raw PSD (`trapezoid`) and never takes a log.
- `_manuscript-content.qmd` L185–191 and `02_cognitive_motor_model.qmd` L131–134 use `scale(pow_8_12hz)` on raw power.
- Methods ("PSD was log-transformed… average log-power"), Supp §1 ("log-transformed before modeling"), and the Results ("log band-power") all say otherwise.
- Raw band power is strongly right-skewed. Z-scores up to 48.5 are what that skew produces when the scaling SD includes the tail. The same SD then defines what counts as an outlier (item 10, **CONFIRMED**).
- Figure 4 (left) shows this directly. The binned observations sit at about −0.05σ, +0.8σ, and +2.1σ. There are no trials below about 0σ. Yet the fitted line is drawn from −2.5σ to +2.5σ, so most of it is extrapolation. The slope is carried by a few trials in the upper tail.
- **Units (item 18), CONFIRMED and explained.** The primary-model z (OR = 0.64) was computed **before** the screen, using the inflated SD. The stratified models re-scale **after** the screen (OR = 0.90). If both describe the same slope, the unscreened SD is about ln 0.64 / ln 0.90 ≈ 4.2 times the screened SD. Figure 4's forest plot then shows a third pair of values (about 0.65 and 0.56) that matches neither the text nor the caption.
- **Normalization (item 6), CONFIRMED.**
  - Normalized power = absolute power / (p × MVC)².
  - The log of normalized power therefore contains −2·log MVC, a pure between-participant term, in both arms.
  - Because z-scores are pooled across participants, between-participant differences in MVC enter the predictor.
  - Grip strength is a known correlate of cognition in aging, so this is a plausible confound path.

**Options.**
- **Normalize by the force actually held, not by the drawn target (v3).** Compute the spectrum of (F − F̄)/F̄ within the window. This is the spectral counterpart of the coefficient of variation, the standard force-steadiness measure [CITATION NEEDED].
  - It removes the (held/target)² factor (D3) and the 1/MVC² term at the same time.
  - Keep mean held force (as % MVC) as a separate covariate (item 8).
- Log-transform band power.
- Split it into a within-participant deviation and a participant mean (C6).
- Standardize robustly (median/MAD) or use ranks.
- Report effects per IQR of within-participant log power and in percentage points.
- Robustness: target-normalized (published) scaling; absolute force units with log MVC as a covariate.

### C4. The outlier screen was adopted after a null result had been written up
*Checklist items 9 and 11.*

**Evidence (git history).**

| Commit | Date (2026) | What happened |
|---|---|---|
| `b384fc0` | Jun 25, 21:55 | Manuscript states the null result. Abstract: "did not significantly improve model fit (LRT *p* = .447). Tremor-band power … (OR ≈ 0.96, *p* = .282) … nor was a tremor × difficulty interaction [significant]". Discussion: "The primary inferential results were null". |
| `8f430b1` | 22:39 | Screen introduced to fix a figure. Message: "28 high-grip trials with tremor z > 2.5 (max z ≈ 48.5) … fell into an <NA> cut bin". Threshold set to 3.5 for display. |
| `c4884c9` | 22:43 | Same filter applied to all manuscript models. |
| `16fd968` | 23:14 | Abstract and Results rewritten: "LRT χ²(2) = 7.34 p = .025 (significant), tremor OR = 0.64 p = .008, tremor × difficulty p = .005 (significant)". |

- The ±3.5 threshold was therefore chosen after the inferential results were known. It was not pre-specified. Accuracy labels were not used to compute the screen, but the decision to adopt it was made after seeing the outcome.
- **Who was removed.** Supp §5 lists BAP139, BAP166, BAP171, and BAP176.
  - BAP166 and BAP171 are the only participants whose oddball files come from `OutsideScanner` (`OUTSIDE_SCANNER_SUBJECTS`, `gripforce_io.py` L32).
  - BAP139 is one of the re-downloaded files (commit `60fc62e`).
  - That points to a data-source or device difference (scale, units, update rate), not "scattered recording artifacts". **v4:** the task code shows three accepted dynamometers (D7), and each run's log records which one was used. Tabulate the outliers by device S/N before writing any artifact rule.
  - Supp Fig S2, the "representative" probe-locked trace, is BAP171.
- **The sensitivity table** (Supp Table 4; `reports/sensitivity_outlier_screen.csv`) is not independent evidence. The ±3.0, ±3.5, and ±4.0 rules remove 26, 23, and 20 trials: essentially the same handful. Winsorizing at ±3.5 caps those same trials.
- The Supp §5 sentence "significant across all four screening approaches, including no-removal (winsorization)" is false. The no-screen row is the null result.
- No code in any commit produces this CSV (see M9).

**What a reviewer will conclude.** That the significant result exists only after a post hoc, outcome-adjacent exclusion of a few high-leverage trials. Without disclosure of the history this is a serious credibility problem; with it, the result is exploratory at best.

**Options.**
- **(a) Recommended.** Write the artifact rule before refitting, defined on the raw force signal, never on the analysis feature. Candidate criteria: flat-line or dropout runs longer than X ms, physically impossible sample-to-sample jumps, clipping at the device ceiling, an effective update rate below Y Hz, and a documented source flag for OutsideScanner or re-downloaded files.
- Use log power with robust standardization, so that no feature-based threshold is needed.
- Report the original unscreened analysis, and the fact that it was null, in the main text.
- (b) Rank-based or winsorized log predictors as robustness checks.
- In every option, the paper must not present a result that depends on the ±3.5 screen as its primary finding.

### C5. Accuracy confounds response bias with sensitivity
*Checklist items 15, 16, and 32.*

**Evidence.**
- **Figure 2** (P("different") by level and grip). High grip lowers P("different") on catch trials (auditory: about 15% → 11%) **and** at signal levels Δ1–Δ2 (visual Δ1: about 21% → 14%). That is the signature of a criterion shift toward "same", not lost sensitivity. It matches the parent study on the same trials. Sun et al. (2026) found that high grip raised psychometric thresholds but not slopes or response times. They interpret this as "a more conservative criterion for a 'different' response" (Results; Discussion ¶ 2). A reviewer who knows that paper will expect this paper to separate bias from sensitivity.
- "Physical load compressed perceptual sensitivity" is therefore unsupported. The paper analyses accuracy, not sensitivity.
- **Orthogonal polynomials (item 16, CONFIRMED).** `stim_level_index` is an ordered factor with levels 0–4, where 0 is the catch trial. The polynomial contrasts span catch plus four signal levels. Accuracy over that span is U-shaped (catch trials are "correct" when the participant says "same"), hence the quadratic OR of 30.87. The coefficients are not interpretable.
- One polynomial is shared across modalities, with no modality × difficulty term. The Methods ("within each modality") describe something else.
- A predictor that pushes responses toward "same" raises accuracy on catch trials and lowers it on signal trials. That produces a significant tremor × difficulty interaction on accuracy with no change in discrimination.

**Recommended.**
- Describe the response exactly: a "Different?" yes/no prompt (D8).
- Model `resp_is_diff` (the column already exists; Figure 2 uses it).
- Predictors: modality, offset level as a categorical variable within modality, the within-participant tremor deviation, and its interaction with signal (catch vs. offset > 0).
- The tremor main effect then indexes criterion; the tremor × signal-level terms index sensitivity.
- Keep accuracy as a secondary, descriptive outcome.

### C6. "Trial-level coupling" has not been tested
*Checklist item 17.*

**Evidence.** All models use random intercepts only. The predictor is z-scored across participants within each grip arm. With C3's normalization term, the coefficient is an unknown blend of between-participant effects (stronger or weaker participants, different devices or sources) and within-participant effects.

**Recommended.**
- Decompose each feature into its participant mean and the trial deviation from that mean.
- Enter both.
- Add a by-participant random slope for the within term where it is estimable (Barr et al., 2013 [CITATION NEEDED: add to references.bib]).
- Report which component carries any effect.
- Only the within term supports a "trial-level" claim.

---

### C7 (v5). Practice files and duplicate run files enter the pipeline
*New; found by the real-data diagnostics (R6, R7).*

**Location.** `scripts/gripforce_io.py`: `OUTSIDE_SCANNER_SUBJECTS` (L32), `_segment_run` (L175–199), and the grouping keys in `gripforce_features.py` (`TRIAL_GROUP_COLS`, L18).

**Evidence.**
- BAP166's and BAP171's only grip files are pre-scan practice blocks (R6). They were allow-listed in commit `2427586` as relocated scanner data.
- Restart files for the same subject, session, and run (BAP166, BAP171, BAP176) are merged sample-by-sample, because the source file is not part of the grouping key.

**Why it matters.** These errors produced the extreme values that the ±3.5 screen later removed. They contaminate any feature computed from these participants.

**Fix (Phase 3).**
- Remove the allowlist. BAP166 and BAP171 have no scanner grip data.
- Key all grip data by source file, and take the trial number from column 4.
- Choose one file per run by a written rule (for example, the complete 30-trial file recorded last), logged in the flow table.
- Assert that each analysed trial has exactly one gauge segment.

## MAJOR issues

**M1. The visual probe-timing bug (new).**
- `analysis/01_ingest.qmd` L311–333 sets `probe_onset_s = stim_offset` for visual trials. `stim_offset` is the contrast offset (0, 0.06, 0.12, 0.24, 0.48), not a time.
- Everything built on it is invalid:
  - the pre/post-probe windowed features (`reports/windowed_*`, `probe_window_validation.csv`);
  - the "probe onset" marker in Supp Figs S1 and S2, which is placed at 0.12 s while force is still zero;
  - the "Window × Difficulty β = +19.4" result and the "exact millisecond of peak cognitive demand" claim in `analysis/portfolio.qmd` and the README.
- The auditory comment "probe onset is at trial start (confirmed: RT distribution fits…)" is also wrong. The probe is at 4.35 s.
- Remove all of these, and rebuild probe-locked timing from the task code (C1).

**M2. Trial alignment is counted, not read (new; OPEN, needs data run).**
- `_segment_run` assigns `trial_idx` by counting the segments that survive the 100-row filter. The file already stores the true trial number in column 4.
- If any gauge segment in a run has fewer than 100 rows, every later trial in that run is shifted by one and joined to the wrong behavioral row. Nothing in the code detects this.
- The diagnostic writes `trial_alignment_check.csv`.
- Fix: group by column 4 and assert agreement with `trial_num`.

**M3. Hypotheses do not match tests (item 12, CONFIRMED).**
- No model has power as the outcome and difficulty as the predictor. The tracking hypothesis is tested backwards (power → accuracy).
- In a pre-stimulus window the stated prediction is not testable at all (C1).
- Recommend one test per hypothesis, specified in Phase 2.

**M4. Tremor framing vs. the grip interaction (item 13, CONFIRMED).**
- The tremor × grip interaction is non-significant (*p* = .244). Low grip shows the same sign.
- Yet these places still frame the result around "high physical load":
  - the title (implicitly),
  - the abstract conclusion ("under high physical load"),
  - Introduction ¶ 16,
  - the Discussion ("the within-grip significant effects … consistent with the core prediction"),
  - the README.
- Also, the interaction compares slopes in each arm's own z units of raw power, so it does not compare like with like (C3).

**M5. No pre-specified primary test; the primary analysis moved after results (item 14, CONFIRMED).**
- The first modeling commit (`7180c3d`, Jun 23) fit a pooled model with grip as a covariate.
- Commit `731bae8` (Jun 24) "Refocus[ed] primary analysis on high-grip" around a "direction flip" (high OR < 1, low OR > 1). The flip later disappeared.
- Inferential tests in the paper:
  1. high-grip LRT;
  2. tremor Wald test;
  3. tracking Wald test;
  4. stratified high;
  5. stratified low;
  6. tremor × grip;
  7. tremor × difficulty;
  8. ΔAUC (no test);
  9–11. three LC correlations;
  12. five sensitivity variants;
  13. the windowed model (portfolio/Supp).
- Recommend one primary test (Phase 2), a short labelled secondary set with Holm correction, and everything else marked exploratory.

**M6. The Methods describe analyses that do not exist (new).**

| Methods statement | What the code does |
|---|---|
| "Separate models … for each modality and grip condition" | Grip-stratified only |
| "interactions with the force features" | No force-feature interactions in the primary model |
| "polynomial … within each modality" | One polynomial across modalities |
| "average log-power" | Raw integrated power |
| "no force-clipping artifacts, no missing samples" | No such check in code |
| Cohen's d-analogue adherence metric, "used as a covariate in secondary analyses" | Never computed here. The paragraph is a paraphrase of Sun et al. (2026, "Grip adherence"), which computed and used the metric there. Either compute it in this pipeline and use it as stated, or cite Sun et al. and drop "used as a covariate". |

**M7. Convergence (item 20).** `bobyqa` is used, but convergence and singular-fit status are never reported or saved.

**M8. Predictive validation (items 21–24, CONFIRMED).**
- The trial sets differ: 7,001 vs. 6,911. 6,911 is the **unscreened** high-grip set, so the ML analysis and the GLMM use different data.
- The logistic baseline (AUC 0.617) and the random forest (0.850) cannot differ this much with only difficulty and modality as inputs unless the logistic model is misspecified. With ten cells, a saturated logistic model reproduces the cell means exactly. The difficulty index was almost certainly entered as linear.
- No CI, no permutation test, no Brier score.
- The SHAP model (N = 13,582, includes grip condition) is a different model from the ROC model ("high-grip only").
- ΔAUC is 0.006 in the abstract and 0.005 in the Results.
- Recommend: one baseline with difficulty as categorical, identical rows for both models, a participant-level bootstrap CI for ΔAUC, a within-participant feature-permutation null, and the Brier score. Describe a ΔAUC of about 0.005 as negligible.

**M9. Several reported numbers have no generating code (item 45).**
- These files exist in `reports/`, but no commit contains code that writes them:
  - `sensitivity_outlier_screen.csv`
  - `ml_auc_summary.csv`
  - `ml_roc_curves.csv`
  - `ml_feature_importance.csv`
  - `shap_*`
  - `lc_bootstrap_ci.csv`
  - `subject_level_summary.csv` (the source of "56%", "1.3 pp", "SD 6.0", and ΔTremor)
  - `windowed_*`
- The Zenodo snapshot therefore cannot reproduce Supp Tables 1 and 4, Figs S6 and S8–S10, or several Results numbers.
- `supplementary.qmd` L161 uses `` `r 23` `` and `` `r 4` ``, which are literals dressed as inline code.

**M10. Counts do not reconcile (item 25, CONFIRMED).**

| Count | Problem |
|---|---|
| Participants | 70 recruited − 2 = "66" (arithmetic error: should be 68), then 65 (inline; includes BAP196, which has no features), then 64 (Results), then "≈ 64" (abstract). The parent study gives the source of the confusion: "68 participants who completed at least one task (auditory: n = 66; visual: n = 66; both: n = 64)" (Sun et al., 2026, Participants). The manuscript's "66" is the per-task n. Its "65 … who completed both tasks" contradicts Sun et al.'s 64. |
| Trials | 13,759 is the whole analysis table; 13,545 were modelled. The difference of 214 is 37 screened plus a derived 177 with missing response or features (to confirm). |
| Demographics | Age 69.5 (SD 6.4) and 50% female are hard-coded. They are Sun et al.'s per-task values (Table 1: N = 66 per task, 33 female). They are not computed for the grip-analysis sample, which is a different subset (participants with usable grip files). |
| Behavioral exclusions | The percentages are copied from Sun et al. (2026, Data cleaning), where each is described as "an additional" share of trials. They sum to 10.68%, but 100 − 90.01 = 9.99%. The discrepancy is inherited from the parent paper. State the denominators (or overlap), or report the counts for the grip-analysis sample instead. |
| Attrition funnel (Supp Table 2) | Stages are not additive. "Feature extraction loss" also counts grip trials whose behavioral trial was removed by v3 cleaning (inner join in `_attach_trial_targets`), not only failed extraction. |
| Screen | "< 0.4% per grip arm" and "0.3% of spectral-ready" **agree** (refuted as an inconsistency). "Four participants" is stated for all 37 trials, but the Supplement attributes four participants only to the 23 high-grip trials. |

**M11. Cohort consistency (item 26).** Three versions of the cohort now exist:
- Sun et al. (2026): 70 recruited; 2 removed; 68 with at least one task, 66 per task, 64 with both.
- The dissertation analysis: 69 enrolled, 67 retained.
- This manuscript: 70; "66"; 65; 64.

The paper needs one flow diagram. It should start from Sun et al.'s 70 → 68 and add the grip-specific steps: no grip files, partial grip files, missing band power, and the artifact rule. Every step needs a stated reason, so that a reader can reconcile it with the parent study. The 69/67 numbers in the dissertation chapter should be reconciled the same way.

**M12. Response-timing statement (item 27: the numbers are right; the manuscript's wording attaches one of them to the wrong event).**
- The task code puts the response prompt 0.25 s after probe offset: a 0.25-s relax screen (`GripRelaxTime = 0*TR + 0.25`), then the "Different?" screen.
- Sun et al. (2026, Data cleaning) word it correctly: "a lower bound of 200 ms after the same/different response prompt (450 ms after offset of the second stimulus)". The 450 ms is the cutoff, not the prompt (250 + 200 = 450).
- The manuscript's paraphrase ("< 200 ms after the response prompt, which falls 450 ms after probe offset") places the prompt at 450 ms. Fix: "responses faster than 200 ms after the response prompt, that is, within 450 ms of probe offset (the prompt appeared 250 ms after probe offset)".
- Figure 1 labels that 0.25-s relax screen (blue frame, the release cue) as "blank". It should say "relax (blue frame)".
- "Reaction time was locked to probe onset" (citing an unavailable manuscript) needs checking. The task code times RT from response-screen onset (`Resp1StartTimeD`). Confirm which reference `same_diff_resp_secs` in v3 uses.

**M13. Power analysis (item 29, CONFIRMED irrelevant).** The G*Power paragraph is the parent study's (Sun et al., 2026, Participants), written for a repeated-measures ANOVA. Remove it. State that the sample was fixed by the parent study. Optionally add a simulation-based sensitivity analysis for the primary model.

**M14. Overlap statement and inaccessible citations (item 30).**
- No statement says what is published or preprinted from this cohort, or what is new here.
- `dastgheib2026cognitive` is "Manuscript in preparation". It is used to justify a methods choice, and the note is not even rendered in the reference list.
- `sun2026modulation` has the wrong title and status. The bib says *Modulation of Perception and Metacognition by Hand Grip-Based Arousal in Older Adults* ("Manuscript under review"). The current preprint is titled *Effects of Handgrip Effort on Perceptual Judgments and Metacognitive Performance in Older Adults*, with Sun and Dastgheib as shared first authors. Update the entry to the preprint with its DOI, https://doi.org/10.31234/osf.io/wjerv_v1 (supplied by the author; resolves to OSF `wjerv_v1`).
- **Text recycling (new).** The Participants, Procedure, Task, and Equipment paragraphs, plus the exclusion and adherence paragraphs, are near-verbatim copies of Sun et al. (2026). The Equipment paragraph is effectively identical. APA journals, including *Psychology and Aging*, now screen submissions for similarity with published content.
  - Recommend: summarize the shared methods in a few sentences, cite Sun et al. for full details, and write in full only what is new here (grip signal processing and models).
  - The overlap statement should name Sun et al. (2026) as the parent report on these trials.

**M15. Language the data do not support (item 31).**

| Location | Current wording | Proposed neutral wording |
|---|---|---|
| Results heading §3.1; Supp Fig S1 caption | "spectral phenotype" | "band-power summary" |
| Methods band definitions | "somatic expression of overdriven motor control" | delete |
| Methods "Stratification"; Introduction ¶ 16; 02 notebook | "At 5% MVC, target-normalized deviations are dominated by precision noise near zero"; low-grip "overshoot" | delete. Low-grip participants held near the middle of the 5–15% green band, as instructed (D3). |
| Introduction ¶¶ 16, 18 | "marker of physical-cognitive strain"; "trial-level marker" | "covariate of accuracy" |
| Methods (CV paragraph); abstract conclusion | "candidate behavioral signals"; "candidate marker" | delete |
| Introduction ¶ 14 | "partial breakdown of concurrent-demand regulation" | delete |
| Methods adherence paragraph | "instructed arousal manipulation" | "grip manipulation". No arousal measure is analysed. |
| Introduction ¶¶ 7–9; Discussion ¶ 4 | LC-NE and arousal interpretation | Remove or label as speculation (see M18) |
| Discussion ¶ 5 | "the non-significant results reported here are therefore reassuring from a false-discovery perspective" | delete. This is a logical error: non-significant results do not reassure about false positives; the significant ones are the concern. |

**M16. Results that interpret (item 32).**
- "compressed perceptual sensitivity" → see C5.
- The load cost (1.3 pp, SD 6.0; 56% of participants lower under high grip) is close to the 50% expected by chance. Test it formally in the P("different") model, or drop it.
- "consistent with a dual-task cost concentrated where evidence is weakest" is interpretation. Move it to the Discussion.

**M17. Theory length (item 33).**
- The Introduction is about 2,700 words. Resource competition and adaptive gain each get roughly 600–800 words, and neither is tested.
- Recommend about 1,100 words, a two-row predictions table, and the terms "physical effort", "task difficulty", and "capacity account".

**M18. LC analysis (item 34).**
- N = 55; the CIs include zero; fICVF is never defined; acquisition is not described; the code is absent (M9).
- A `02_cognitive_motor_model.qmd` plot title states "Higher LC Integrity → Smaller Accuracy Drop", and the notebook's interpretation cites "Bennett et al. (2024)". That citation is not in the paper.
- Recommend cutting it, or moving it to the Supplement as exploratory with full definitions.

**M19. Pupil opportunity (item 36).**
- Pupil data exist for the same trials and the same 1.00–4.35 s grip window.
- A trial-level pupil covariate would be a direct arousal check for any arousal language.
- Without it, the arousal language should go. Do not implement without approval.

**M20. Time-on-task and force level (items 7, 8; CONFIRMED untested).**
- No model includes trial number, run, or block.
- No model includes the steady-state force/target ratio.
- `trial_num` and `run_num` are in v3; the diagnostic computes `force_ss_over_target`.
- Both belong in the robustness set.

**M21. Welch settings (item 4, CONFIRMED and worse than suspected).**
- Each trial has one Hann segment of 256 samples. The 50% overlap is never used.
- Single-trial band power is therefore a single periodogram integrated over 10 bins, roughly 20 degrees of freedom before Hann correlation. Expect a coefficient of variation of about 30–45% per trial from estimation noise alone.
- In a 3.35-s steady-state window, `nperseg = 128` with 50% overlap gives four segments at 0.78-Hz resolution, or a multitaper estimate could be used. Decide in Phase 2.

**M22. Public materials contradict the paper (new).**
- The README and `portfolio_case_study.html` (public, and linked through the Zenodo DOI) state findings the paper no longer claims ("direction flip", "exact millisecond of peak cognitive demand", wearables and gaming applications), and they rest on the M1 bug.
- Reviewers will read them. Align them, or remove them from the archived release.

**M23. The "representative" trial is the most extreme trial (new).**
- Supp Fig S1 is chosen as `arrange(desc(pow_8_12hz)) %>% slice(1)` among incorrect high-grip visual trials (`03_hero_visuals.qmd` L226–233). By construction that is the maximum, not a representative trial.
- Select by median power, or show several trials.

---

## MINOR issues

- **"Oddball" (item 28, CONFIRMED).** The word appears in:
  - the Supp Table 2 stage label;
  - `gripforce_io.py`;
  - the README ("perceptual oddball performance");
  - the notebooks.

  The filename tokens (`Aoddball`/`Voddball`) must stay, but all prose should say "same–different discrimination".
- **Bullets in the prose (item 38).** The Methods band definitions and the labelled abstract use bullets or labels. Convert them, unless the journal requires a structured abstract.
- **Undefined notation (item 39).** "Δ2–Δ3", "DSP features", "spectral-ready", "MVIC" versus "MVC" (both are used), and "compliance = 1.10×" are never defined. Use "MVC" throughout.
- **APA formatting (item 40).** `fmt_p` prints "0.025", which needs to be ".025". CIs are in parentheses instead of brackets, and decimals are inconsistent.
- **Figures (item 41).**
  - Fig. 4's forest plot disagrees with its caption (C3).
  - Fig. 2's title and subtitle interpret ("reduces detection sensitivity").
  - Fig. 1 mislabels the relax screen.
  - There is no task-and-epoch figure.
  - The palette is close to Okabe–Ito, but the grayscale contrast between the two grip colors is low; check it.
- **Supplement (item 42).** The Supp Table 2 and Table 4 columns break in the PDF ("Sub­ject-tasks", "N tri­als"), and S2 must be removed (M1).
- **Metadata (item 43).**
  - The date 2026-06-24 is stale.
  - The CRediT statement lists one author but refers to "Additional authors".
  - "Supplementary materials … are available at supplementary.qmd" is a file path, not a location a reader can use.
  - A preregistration statement is present ("not pre-registered"), but it is in the Participants paragraph.
- **Viewing distance.** The manuscript and Sun et al. (2026) both say 12 cm. The task code's `v_dist = 31.5` sets only the size of the fixation dot and may be a laptop default. Treat 12 cm as the reported value, but confirm it with whoever built the scanner setup.
- **Grip hand (new).** Sun et al. (2026, Task) state that participants held the dynamometer in the **left** hand. Inclusion required right-handedness, so the grip was in the non-dominant hand. The manuscript never says which hand. This matters for interpreting force steadiness and tremor in older adults; add it to the Methods.
- **References (item 44).**
  - Seven bib entries are never cited.
  - `plummer2011` holds a 2008 stroke study that is cited as evidence about aging.
  - Duplicated book titles in Craik & Byrd and in Huang & Clewett.
  - "Virtanen & others" (APA lists up to 20 authors).
  - "Psychtoolbox-3?." has doubled punctuation.
  - The CSL output drops "e0" in Chainani and drops the in-prep/under-review notes.
  - Citing Yerkes & Dodson (1908) for an arousal inverted-U is a known misattribution.
  - DOIs are not yet machine-checked; a Cursor prompt is provided.
- **Reproducibility (item 45).**
  - `requirements.txt` omits `scipy`, which `gripforce_features.py` imports. `scikit-learn` and `shap` are needed by ML code that is not in the repository.
  - There is no `renv.lock`.
  - No seeds are visible, because the ML code is absent.
  - `_manuscript-content.qmd` falls back to invented values ("~3,700", n = 66) if the trial table is missing, so a clean clone would render wrong numbers silently.
  - There is no single documented command for the full pipeline.

---

## Checklist status (items 1–45)

| # | Item | Status | Section |
|---|---|---|---|
| 1 | Release in epoch | **Refuted** (epoch ends at about 2.94 s). The real problem is that the epoch is pre-stimulus. | C1 |
| 2 | Ramp in epoch | **Confirmed**. In the published example traces, zero force plus the ramp make up roughly 40–60% of the samples Welch uses. | C1, C2 |
| 3 | Filter attenuates 0.5 Hz edge | **Refuted** for attenuation (97% at 0.78 Hz). The issue is non-stationarity. | C2 |
| 4 | Welch settings | **Confirmed, worse**: one segment per trial | M21 |
| 5 | Device bandwidth | **Resolved (v5): fails.** 64-AU (10-bit) steps; value repeats on 78–90% of frames; 8–12 Hz is not resolvable | R1 |
| 6 | Normalization 1/F² | **Confirmed** | C3 |
| 7 | Time on task | **Confirmed untested** | M20 |
| 8 | Force level | **Confirmed untested** | M20 |
| 9 | Screen dependence and timing | **Confirmed**; post hoc per git. v5: every removed participant is explained by a data problem | C4, R6 |
| 10 | z computed with outliers | **Confirmed**; plus raw (not log) power | C3 |
| 11 | Defensible alternative | Options given | C4 |
| 12 | Tracking hypothesis test | **Confirmed mismatch**; untestable pre-stimulus | M3 |
| 13 | Grip framing | **Confirmed inconsistent** | M4 |
| 14 | Primary test | **None pre-specified**; primary analysis changed | M5 |
| 15 | Bias vs. sensitivity | **Confirmed confound**; outcome open | C5 |
| 16 | Polynomial coding | **Confirmed** | C5 |
| 17 | Within vs. between | **Confirmed untested** | C6 |
| 18 | OR units | **Confirmed**; explained (pre/post-screen scaling) | C3 |
| 19 | Separate vs. pooled models | **Confirmed**: Methods misdescribe | M6 |
| 20 | Convergence | **Not reported** | M7 |
| 21–24 | Predictive validation | **All confirmed** | M8 |
| 25 | Counts | **Confirmed**; flow table filled from data | M10, R9 |
| 26 | Cohort consistency | **Confirmed inconsistent** (Sun et al.: 70 → 68; 66 per task; 64 both) | M11 |
| 27 | Response timing | **Wording error**: the prompt is at 250 ms; the 450 ms is the RT cutoff | M12 |
| 28 | "Oddball" | **Confirmed** | Minor |
| 29 | Power analysis | **Confirmed irrelevant** | M13 |
| 30 | Overlap and self-citation | **Confirmed missing/inaccessible** | M14 |
| 31 | Language | **Confirmed**; list given | M15 |
| 32 | Results interpret | **Confirmed** | M16 |
| 33 | Theory | **Confirmed** | M17 |
| 34 | LC | **Confirmed** | M18 |
| 35 | Abstract contradictions | **Confirmed**. "Reproducible" is not supported (M9). | C4, M9 |
| 36 | Pupil | Noted | M19 |
| 37 | Length/structure | **Confirmed** (Introduction about 2,700 words) | M17 |
| 38 | Bullets | **Confirmed** | Minor |
| 39 | Notation | **Confirmed** | Minor |
| 40 | APA | **Confirmed** | Minor |
| 41 | Figures | **Confirmed** | Minor, M23 |
| 42 | Supplement | **Confirmed** | Minor |
| 43 | Metadata | **Confirmed** | Minor |
| 44 | References | **Checked (v5)**: 3 wrong DOIs, 3 not found, 1 wrong article number, 4 year mismatches | R10 |
| 45 | Reproducibility | **Fails** | M9, Minor |

**New issues not on the checklist:**
- epoch is pre-stimulus (C1)
- probe-timing bug (M1)
- counted trial alignment (M2)
- Methods describe non-existent analyses (M6)
- untraceable outputs (M9)
- public materials (M22)
- extreme "representative" trial (M23)
- special-source outlier participants (C4)

---

## Gate 1: answers received and working decisions (2026-11-28)

| # | Question | Author's answer | Consequence for the revision |
|---|---|---|---|
| G1 | Target journal | Undecided. Frontiers is excluded unless nothing else fits. | Candidate list below. Pick after Phase 3, when the size and nature of the result are known. |
| G2 | Preprint | Update `manuscript-biorxiv.qmd` together with `manuscript.qmd`. Whether to post the preprint first or submit directly is decided later. | Every Phase 4 change goes into both files through `_manuscript-content.qmd`. The bioRxiv YAML abstract is kept in sync by hand and checked in Phase 5. |
| G3 | Authors | Mohammad Dastgheib (first), Aaron R. Seitz, Ilana J. Bennett. Others may be added, pending Aaron and Ilana. | Author block and CRediT go in at Phase 4. Note: in Sun et al. (2026) the CRediT statement credits other people for data curation (Andrew Y. Sun), investigation (Weiwei Zhang, Megan A. K. Peters), and funding acquisition (Xiaoping Hu, Weiwei Zhang, Megan A. K. Peters). Aaron and Ilana should decide whether they meet authorship criteria for this paper or go in the Acknowledgments. Leave a placeholder until they decide. |
| G4 | Options for the critical issues | Not decided. | **Working defaults:** the recommended option for each of C1–C6 (table below). These defaults are written into `docs/analysis_plan_v2.md` (Phase 2). They become decisions only when Mohammad approves that plan at Gate 2. Nothing is refit before then. |
| G5 | Device | Same device for all participants, as far as the author knows. Sun et al.: Current Designs "Grip Force", 100 Hz sampling. | **Revised in v4:** the task code accepts three serial numbers (two MR-compatible, one non-MR) and logs the one used for each run (D7). Device by run is now tabulated by `phase1_device_log_check.py`. |

### Working defaults for the critical issues (to be approved at Gate 2)

| Issue | Working default | Main alternative kept in the plan as robustness |
|---|---|---|
| C1 epoch | **(revised v3)** Primary spectral window: feedback hold, 1.00 s to gauge end. Secondary, time domain only: no-feedback hold, 3.0–4.35 s. Trials rebuilt from column 4. | Published gauge epoch (to show ramp contamination) |
| C2 band validity | Decide after the update-rate diagnostic. If the update rate is adequate, keep 8–12 Hz with a raw-signal QC rule. If not, rename the band and make detrended force variability the primary instability index. | Both indices reported |
| C3 scaling | **(revised v3)** Normalize by held force (CV spectrum); log; within/between split; robust scaling; mean held force % MVC as a covariate | Target-normalized; absolute units plus log MVC |
| C4 screen | Artifact rule on the raw signal, written into the plan before any refit. The original unscreened, null analysis is reported in the main text. | Published ±3.5 screen shown as history only |
| C5 outcome | P("different") as primary (bias vs. sensitivity); accuracy secondary | Accuracy model with categorical difficulty |
| C6 within/between | Decomposition plus a by-participant random slope | Random intercepts only, for comparison |

### Candidate journals

The right home depends on what Phase 3 shows. Three scenarios matter:
- **A:** the corrected analysis gives a small or null within-person association.
- **B:** a robust bias-type (criterion) effect of grip state.
- **C:** a valid 8–12 Hz signal with a clear motor-control story.

| Journal | Fit | Points to check |
|---|---|---|
| *Cognitive Research: Principles and Implications* (Psychonomic Society, open access) | Best overall fit for A or B. It publishes "use-inspired basic research" that grows from real-world problems, which suits the everyday dual-demand framing. The handgrip-effort literature this paper builds on (Park et al., 2021) and the author's own published chapter are there. It also offers Registered Reports. | Word limit: check the article-type page before submission. |
| *Psychology and Aging* (APA) | B, if the bias effect is robust and well framed for aging. APA 7 is native. | Regular articles run typically up to about 8,000 words, excluding references, tables, and figures. Submissions are screened for similarity, so the text recycled from Sun et al. must be rewritten first (M14). This is the highest bar on the list. |
| *Aging, Neuropsychology, and Cognition* (Taylor & Francis, hybrid open access) | A or B. Its scope covers normal and pathological cognitive aging and welcomes cognitive-neuroscience methods. | Word limit: check the instructions for authors. |
| *eNeuro* (Society for Neuroscience, open access) | A. It has a dedicated **Negative Results** article type, and manuscripts have no length limit. | Neuroscience readership: the motor-signal methods must be airtight (C2). |
| *Experimental Brain Research* (Springer) | C only. It publishes experimental research on the central and peripheral nervous system, including motor control. | Reviewers will be force-signal experts. Submit only if the update-rate diagnostic supports a real 8–12 Hz measure. |
| *Royal Society Open Science* | A, judged on soundness. | Publication requires open data, code, and materials. The current "data on request" statement would have to change, which is a decision for Aaron and Ilana. APC is £1,200. |

My recommendation: aim first for *CR:PI* if the result is A or B, and for *eNeuro* (Negative Results) if the result is cleanly null. Keep *Psychology and Aging* in view only if B comes out strong. All of these accept an initial bioRxiv preprint as far as I know, but check each journal's preprint policy when the target is chosen.

Sources for this table:
- CR:PI aims and scope: https://www.springer.com/journal/41235
- CR:PI Registered Reports: https://cognitiveresearchjournal.springeropen.com/submission-guidelines/preparing-your-manuscript/registered-reports
- *Psychology and Aging* length (profile read from APA pages, 2026-11-08): https://casrai.org/guides/psychology-and-aging-journal
- *Psychology and Aging* similarity screening: https://www.apa.org/pubs/journals/pag/submit
- ANC aims and scope: https://www.tandfonline.com/journals/nanc20
- *eNeuro* article types: https://www.eneuro.org/node/1
- *eNeuro* length: https://www.eneuro.org/node/88945
- EBR aims and scope: https://link.springer.com/journal/221/aims-and-scope
- Royal Society open data: https://royalsociety.org/journals/open-access/open-science/
- Royal Society APC: https://royalsociety.org/journals/authors/author-guidelines/author-faq

### Still needed from the author

1. ~~The source of `HandgripDisplayCurrentDesign_windows9.m`~~. Received; see D1–D6.
2. ~~The PsyArXiv DOI for Sun et al. (2026)~~. Received: https://doi.org/10.31234/osf.io/wjerv_v1. It resolves to OSF record `wjerv_v1`. The record page is script-rendered, so I could not machine-check its title; confirm that the title matches when updating `references.bib`.
3. If available: the Current Designs interface model and its stated output resolution and update rate. This would settle D1 and the quantization question without waiting for the diagnostic.
4. **(v4) Where the per-run task logs are stored:** `<baseName>_logP.txt` and `<baseName>.mat`. The task code writes them next to each `_gripforce.csv`. If they are in the `BAP data` folders, Prompt 2 finds them automatically. If they are somewhere else, add that folder to the search or copy them in. They are the only record of which dynamometer (S/N) each run used (D7).
5. **(v4, optional)** `run3_getmvcnpractice_v5c.m` from the same task-code folder, to verify the MVC procedure ("mean of three 5-s squeezes") and the MVC units against the v3 `mvc` column.
6. The results of Cursor Prompt 2 (the diagnostics zip), which close C2, M2, M10, D7, and the DOI check.
7. Approval or edits of the working defaults, at Gate 2.

---

## Changes from v1 (same day)

- Added the parent-study preprint as an audited source.
- **C2, C4:** recorded that all participants used the same device, and what that implies.
- **C5:** added the parent study's own criterion-shift result as support.
- **M6:** the adherence metric comes from Sun et al.
- **M10, M11:** counts reconciled against Sun et al. (70 → 68; 66 per task; 64 both). The demographics and exclusion percentages are inherited from that paper.
- **M12:** corrected. The 450 ms is the RT cutoff, not the prompt time, so the manuscript's error is in the wording, not the numbers.
- **M13:** the power analysis is the parent study's.
- **M14:** the `sun2026modulation` entry has the wrong title and status; added the text-recycling finding.
- **Minor:** added the grip hand (left, non-dominant); viewing distance aligned with Sun et al.
- Replaced the Gate 1 questions with the answers, working defaults, and candidate journals. Removed Frontiers.

## Changes in v3 (same day)

- Added "New evidence (v3)" from `HandgripDisplayCurrentDesign_windows9.m` (D1–D6):
  - frame-locked sampling;
  - ~70-ms unrecorded gaps between segments;
  - feedback only during the gauge, with green bands of 40–55% and 5–15% MVC;
  - floor clipping at zero;
  - a per-run baseline;
  - 3-sample feedback smoothing.
- **C1:** withdrew the single 1.00–4.35 s spectral window. New default: spectral feedback hold (1.00 s to gauge end), plus a time-domain no-feedback hold (3.0–4.35 s).
- **C2:** the staircase now localizes to the device's reported value, not the logger.
- **C3:** new default normalization by held force (CV spectrum); fixed a C5→C6 cross-reference.
- **M15:** the low-grip "precision noise" and "overshoot" claims are refuted by the green-band design.
- **M14:** DOI recorded.
- **Diagnostic script:** now reports sampling irregularity, segment gaps, quantization step, zero clipping, green-band use, feedback vs. no-feedback CV and drift, and feedback-window features (target- and CV-normalized).

## Changes in v4 (same day)

- Received the task-code folder; confirmed the audited task code is identical.
- **D7:** multiple dynamometers (S/N 4115258 and 4113735 MR-compatible, 4115263 non-MR), logged per run in `_logP.txt`. This revises the Gate 1 device answer; C4 now points to device.
- **D8:** the response prompt was "Different?" Y/N; added to C5.
- **D9:** design of 6 identical + 24 offset trials per run, balanced across grip; TR-locked jitter.
- **D10:** RT is timed from response-screen onset; confirms M12.
- New read-only script `scripts/diagnostics/phase1_device_log_check.py`.
- Added two requests: the location of the `_logP.txt`/`.mat` files, and (optional) the MVC script.

## Gate 1b: decision needed after the real-data results (v5)

The diagnostics remove the paper's central construct. Before Phase 2, Mohammad (with Aaron and Ilana) needs to choose what this paper is. My recommendation comes first.

**(A) Recommended: a grip-state paper with an honest measurement section.**
- **Question:** does the measurable pre-stimulus grip state predict same/different decisions within participants, separating bias from sensitivity (P("different"))? The grip-state variables are:
  - held force as % MVC in the feedback hold;
  - force onset latency and rise time;
  - slow force variability (detrended CV in the feedback hold);
  - force drift after the feedback disappears.
- **Measurement section:** why this setup cannot resolve 8–12 Hz tremor (quantization, repeats, gaps), with the R1 evidence. This is useful to anyone running a handgrip-effort design in an MRI scanner.
- The tremor hypothesis is dropped. The original analysis is reported briefly as superseded, together with its history (C4).
- **Fit:** *CR:PI*, or *eNeuro* if the grip-state effects are null. A measurement-focused version could also suit a methods journal (not yet checked).

**(B) A short methods or negative-results report only.** It would show that the published spectral pipeline, applied to this recording setup, measures quantization, ramp kinetics, and data-handling errors rather than tremor. No new behavioral question.

**(C) No separate paper.** Fold the measurable grip-state covariates (held force, drift) into the existing psychometric/pupil chapter of the same cohort, and archive this repository's analysis as superseded.

Under any option:
- Fix the pipeline errors (C7).
- Correct or withdraw public claims (README, portfolio, Zenodo record; M22).
- Keep the preprint offline until the revision is done.

## Changes in v5 (same day)

- Added section R (real-data diagnostics) and Gate 1b.
- **C2:** resolved negatively. The 8–12 Hz feature is dominated by quantization and grip strength (R1).
- **C4:** resolved. All four outlier participants are explained by practice files, spliced restart files, or a very low MVC (R6).
- **New C7:** practice files and duplicate run files enter the pipeline (R6, R7).
- **M2:** resolved (alignment errors confined to BAP166/BAP171).
- **D7:** narrowed to one recorded in-scanner device; fixed a device-script bug that had produced a spurious "two devices" list.
- **M10/M11:** flow table filled (R9); new MVC inconsistency for 16 participants.
- **Item 44:** DOI results (R10).
- `phase1_device_log_check.py` fixed (blank vs. missing S/N).
