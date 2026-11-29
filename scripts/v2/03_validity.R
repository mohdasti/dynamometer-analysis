# Phase 3, step 03: is T90 a usable measure? (analysis_plan_v2.md, section 9). Reads NO outcome data.
# Output: outputs/v2/validity.json (aggregate only) and outputs/v2/flow_grip.csv
# Optional: outputs/v2/private/mvic_external.csv with columns subject_id, mvic (from the Vernier inventory step).
# Usage (repo root): Rscript scripts/v2/03_validity.R

suppressPackageStartupMessages({ library(data.table); library(lme4); library(jsonlite) })
source("scripts/v2/v2_data.R")
set.seed(20261128)
P <- v2_paths()
g <- load_grip()
fwrite(attr(g, "flow"), file.path(P$out, "flow_grip.csv"))

per_task <- function(dt) {
  # 1. Split-half reliability of person-mean log T90 (odd vs even trial order within cell), Spearman-Brown corrected
  setorder(dt, subject_id, session_num, run_num, trial_num)
  dt[, half := (seq_len(.N) %% 2), by = subject_id]
  pm <- dcast(dt[, .(m = mean(log_T90)), by = .(subject_id, half)], subject_id ~ half, value.var = "m")
  r_half <- cor(pm[["0"]], pm[["1"]]); sb <- 2 * r_half / (1 + r_half)
  # Trial-level reliability of the within-person component: correlation of adjacent-trial deviations is NOT used;
  # instead the share of within-person variance is reported (ICC from an intercept-only model).
  m0 <- lmer(log_T90 ~ 1 + (1 | subject_id), data = dt, REML = TRUE)
  vc <- as.data.frame(VarCorr(m0)); icc <- vc$vcov[1] / sum(vc$vcov)
  # 2. What drives T90 (outcome-blind): trial-level predictors of log T90
  m1 <- lmer(log_T90 ~ F0_z + trial_z + run_c + prev_high + prev_correct + prev_correct_missing + log_iti_z + (1 | subject_id),
             data = dt, REML = TRUE)
  fe <- summary(m1)$coefficients
  # 3. Ceiling / floor descriptives
  list(participants = uniqueN(dt$subject_id), trials = nrow(dt),
       T90_median = median(dt$T90), T90_q25 = unname(quantile(dt$T90, .25)), T90_q75 = unname(quantile(dt$T90, .75)),
       T90_at_or_below_0p1s = mean(dt$T90 <= 0.1), F0_ge_010 = mean(dt$F0 >= 0.10, na.rm = TRUE),
       split_half_r = r_half, split_half_spearman_brown = sb,
       icc_between = icc, within_share = 1 - icc,
       drivers = lapply(split(as.data.table(fe, keep.rownames = "term"), by = "term"),
                        function(x) list(b = x$Estimate, se = x$`Std. Error`, t = x$`t value`)))
}
res <- lapply(split(g, by = "task_modality"), per_task)

# 4. Cross-task stability of person means (auditory vs visual, different days)
pm <- dcast(unique(g[, .(subject_id, task_modality, lT90_pm)]), subject_id ~ task_modality, value.var = "lT90_pm")
pm <- pm[complete.cases(pm)]
res$cross_task <- list(n = nrow(pm), r = if (nrow(pm) > 3) cor(pm$aud, pm$vis) else NA)

# 5. Convergent: person-mean T90 vs strength (external Vernier MVIC if supplied, else in-scanner log MVC)
mv_ext <- file.path(P$priv, "mvic_external.csv")
strength <- if (file.exists(mv_ext)) {
  s <- fread(mv_ext); list(src = "Vernier MVIC (outside-scanner non-MRI dynamometer; median per participant; author confirmed 2026-11-28)", dt = s[, .(subject_id, strength = mvic)])
} else list(src = "log-header MVC (fallback; in-scanner device, see Ghaffari et al. 2025 on its nonlinearity)",
            dt = g[, .(strength = mean(mvc_log)), by = subject_id])
cv <- merge(unique(g[, .(subject_id, task_modality, lT90_pm)]), strength$dt, by = "subject_id")
res$convergent <- list(source = strength$src,
  by_task = lapply(split(cv, by = "task_modality"), function(x)
    list(n = nrow(x), spearman = suppressWarnings(cor(x$lT90_pm, log(x$strength), method = "spearman")))))

# No pass/fail thresholds: the plan (section 9) reports these descriptively; the reviewer decides at the validity checkpoint.
write_json(res, file.path(P$out, "validity.json"), auto_unbox = TRUE, digits = 6, pretty = TRUE)
cat(toJSON(res[c("aud", "vis", "cross_task", "convergent")], auto_unbox = TRUE, digits = 3, pretty = TRUE), "\n")
