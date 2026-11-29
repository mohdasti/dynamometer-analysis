# Phase 3, step 08 (secondary; decision log I15). Two checks on 07's psychometric model (S2):
#  (a) Optimizer check: S2 refitted with bobyqa, Nelder_Mead and nlminb; reports estimates, max|grad| and warnings
#      (07 printed convergence warnings without saying which fit they came from).
#  (b) S3 benchmark / positive control: the same psychometric model with GRIP LEVEL (high vs low) instead of vigor,
#      on all trials of the participants in the model sample (RT >= 0.200 s). This tests whether this sample and this
#      model reproduce Sun et al.'s grip-level effect (higher threshold, unchanged slope), and puts the vigor effects
#      on the same scale (threshold in SD units of the stimulus offset, using S2's scaling).
#      Wald / multivariate-normal intervals (10,000 draws of the fixed effects); no bootstrap.
# Output (aggregate): outputs/v2/benchmark_estimates.csv, outputs/v2/s2_optimizer_check.csv
# Usage (repo root): Rscript scripts/v2/08_checks_benchmark.R

suppressPackageStartupMessages({ library(data.table); library(lme4); library(MASS) })
source("scripts/v2/v2_data.R")
P <- v2_paths()
set.seed(20261129)
COV <- "vigor_between + F0_z + trial_z + run_c + prev_correct + prev_correct_missing + prev_high + log_iti_z"
OPT <- list(bobyqa = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)),
            nelder_mead = glmerControl(optimizer = "Nelder_Mead", optCtrl = list(maxfun = 2e5)))
if (requireNamespace("optimx", quietly = TRUE))
  OPT$nlminb <- glmerControl(optimizer = "optimx", optCtrl = list(method = "nlminb"))
fit_w <- function(f, d, ctl) {
  w <- character()
  m <- withCallingHandlers(glmer(f, data = d, family = binomial("probit"), control = ctl),
                           warning = function(x) { w <<- c(w, conditionMessage(x)); invokeRestart("muffleWarning") },
                           message = function(x) invokeRestart("muffleMessage"))
  list(m = m, w = if (length(w)) paste(substr(w, 1, 70), collapse = " | ") else "none")
}
maxgrad <- function(m) { g <- m@optinfo$derivs$gradient; if (is.numeric(g) && length(g)) max(abs(g)) else NA_real_ }
thr_stats <- function(b, term) {   # threshold/slope and their change with `term` (vigor or high)
  a <- b[["(Intercept)"]]; bx <- b[["x"]]; at <- b[[term]]; bxt <- b[[paste0("x:", term)]]
  c(threshold = -a / bx, slope = bx, delta_threshold = (a * bxt - at * bx) / bx^2, delta_slope = bxt,
    delta_threshold_discrete = -(a + at) / (bx + bxt) + a / bx)
}
mvn_ci <- function(m, term) {
  b <- fixef(m); dr <- mvrnorm(10000, b, as.matrix(vcov(m))); colnames(dr) <- names(b)
  s <- t(apply(dr, 1, function(r) thr_stats(r, term)))
  data.table(estimand = colnames(s), est = thr_stats(b, term), lo95 = apply(s, 2, quantile, .025),
             hi95 = apply(s, 2, quantile, .975), p = apply(s, 2, function(x) min(1, 2 * min(mean(x <= 0), mean(x >= 0)))))
}

d_all <- merge(load_model_data(), fread(P$beh, select = c(K, "stim_offset")), by = K)
beh <- fread(P$beh, select = c(K, "resp_is_diff", "stim_offset", "is_high_grip", "same_diff_resp_secs"))
beh[, `:=`(resp_is_diff = as.integer(tolower(as.character(resp_is_diff)) %in% c("true", "1")),
           high = as.integer(tolower(as.character(is_high_grip)) %in% c("true", "1")),
           rt = as.numeric(same_diff_resp_secs))]
opt_rows <- list(); bench <- list()
for (tk in c("aud", "vis")) {
  d <- d_all[task_modality == tk]; mu <- mean(d$stim_offset); s <- sd(d$stim_offset)
  d[, x := (stim_offset - mu) / s]
  # (a) S2 optimizer check, random-intercept structure as used in 07
  f2 <- as.formula(paste("resp_is_diff ~ x * vigor +", COV, "+ (1 | subject_id)"))
  for (o in names(OPT)) {
    r <- fit_w(f2, d, OPT[[o]]); st <- thr_stats(fixef(r$m), "vigor")
    opt_rows[[length(opt_rows) + 1]] <- data.table(task = tk, optimizer = o, delta_threshold = st[["delta_threshold"]],
      delta_slope = st[["delta_slope"]], max_abs_grad = maxgrad(r$m), singular = isSingular(r$m), warnings = r$w)
  }
  # (b) S3 grip-level benchmark on the same participants, same offset scaling
  b <- beh[task_modality == tk & subject_id %in% unique(d$subject_id) & !is.na(stim_offset) & (is.na(rt) | rt >= 0.200)]
  b[, x := (stim_offset - mu) / s]
  r3 <- fit_w(resp_is_diff ~ x * high + (1 + high || subject_id), b, OPT$bobyqa); re3 <- "int + high slope"
  if (r3$w != "none" || isSingular(r3$m)) { r3 <- fit_w(resp_is_diff ~ x * high + (1 | subject_id), b, OPT$bobyqa); re3 <- "int" }
  bench[[length(bench) + 1]] <- cbind(analysis = "S3 grip level high vs low (benchmark, secondary)", task = tk,
    mvn_ci(r3$m, "high"), n_participants = uniqueN(b$subject_id), n_trials = nrow(b),
    random_effects = re3,
    warnings = r3$w)
  # S2 vigor effects re-expressed with the same MVN method, for a like-for-like comparison
  r2 <- fit_w(f2, d, OPT$bobyqa)
  bench[[length(bench) + 1]] <- cbind(analysis = "S2 vigor per within-person SD (same model as 07; MVN intervals)", task = tk,
    mvn_ci(r2$m, "vigor"), n_participants = uniqueN(d$subject_id), n_trials = nrow(d), random_effects = "int", warnings = r2$w)
}
O <- rbindlist(opt_rows); B <- rbindlist(bench, fill = TRUE)
fwrite(O, file.path(P$out, "s2_optimizer_check.csv")); fwrite(B, file.path(P$out, "benchmark_estimates.csv"))
print(O[, .(task, optimizer, delta_threshold = round(delta_threshold, 4), delta_slope = round(delta_slope, 4),
            max_abs_grad = signif(max_abs_grad, 3), singular, warnings)])
print(B[estimand %in% c("threshold", "slope", "delta_threshold", "delta_slope", "delta_threshold_discrete"),
        .(analysis = substr(analysis, 1, 2), task, estimand, est = round(est, 3), lo95 = round(lo95, 3),
          hi95 = round(hi95, 3), p = round(p, 3), n_trials, warnings = substr(warnings, 1, 40))])
