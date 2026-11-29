# Phase 3, step 07: SECONDARY analyses added after the primary results (decision log I14). They do not change
# the primary decision (decision.json). Reason: the task has ONE identical (noise) condition, so all levels share
# one false-alarm rate. Under single-noise SDT the conventional c mixes in sensitivity; the clean bias index is the
# criterion location k = -z(F). Sun et al. (parent study) summarised the same data as psychometric threshold and slope.
#
# A. Criterion location (same primary model and fallback as 05; refitted, so estimates must match estimates.csv):
#      delta k = -b_0   (b_0 = vigor slope at the identical level; positive = fewer false alarms = more conservative)
#    reported with delta d' and delta c from the same bootstrap draws (consistency check against 05).
# B. Psychometric threshold and slope (probit, stimulus offset as a continuous predictor, z-scored within task):
#      resp_is_diff ~ x * vigor + covariates + (1 + x + vigor || subject_id)
#      slope = b_x ; threshold (offset at P = .5) = -a / b_x
#      delta slope = b_{x:vigor} ; delta threshold = d/dv [-(a + a_v v) / (b_x + b_xv v)] at v = 0
#                  = (a * b_xv - a_v * b_x) / b_x^2   (in SD units of the offset; positive = higher threshold)
#    No guess or lapse parameters (the identical trials anchor the lower end).
# CIs: parametric bootstrap (bootMer, NBOOT draws). Output (aggregate): outputs/v2/secondary_estimates.csv
# Settings: NBOOT (default 2000), NCORES (default all but one). Usage: Rscript scripts/v2/07_secondary_sdt.R

suppressPackageStartupMessages({ library(data.table); library(lme4); library(parallel) })
source("scripts/v2/v2_data.R")
P <- v2_paths()
NBOOT <- as.integer(Sys.getenv("NBOOT", "2000"))
NCORES <- as.integer(Sys.getenv("NCORES", max(1L, detectCores() - 1L)))
set.seed(20261129)
COV <- "vigor_between + F0_z + trial_z + run_c + prev_correct + prev_correct_missing + prev_high + log_iti_z"
RE <- c(full = "(1 + vigor | subject_id)", nocorr = "(1 + vigor || subject_id)", int = "(1 | subject_id)")
ctl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
bad_fit <- function(m) isSingular(m) || length(m@optinfo$conv$lme4$messages) > 0
fit_fallback <- function(f_of_re, d, res = names(RE)) {
  for (s in res) {
    m <- tryCatch(suppressMessages(glmer(f_of_re(RE[[s]]), data = d, family = binomial("probit"), control = ctl)),
                  error = function(e) NULL)
    if ((!is.null(m) && !bad_fit(m)) || s == tail(res, 1)) return(list(model = m, re = s))
  }
}
boot_q <- function(m, f) {
  bt <- bootMer(m, f, nsim = NBOOT, type = "parametric", use.u = FALSE,
                parallel = if (NCORES > 1) "multicore" else "no", ncpus = NCORES)
  ok <- stats::complete.cases(bt$t)
  list(est = bt$t0, n_ok = sum(ok),
       lo95 = apply(bt$t[ok, , drop = FALSE], 2, quantile, .025), hi95 = apply(bt$t[ok, , drop = FALSE], 2, quantile, .975),
       p_boot = apply(bt$t[ok, , drop = FALSE], 2, function(x) min(1, 2 * min(mean(x <= 0), mean(x >= 0)))))
}

d_all <- load_model_data()
off <- fread(P$beh, select = c(K, "stim_offset"))
d_all <- merge(d_all, off, by = K)
out <- list()

for (tk in c("aud", "vis")) {
  d <- d_all[task_modality == tk]
  # ---- A: criterion location from the primary model ----
  fA <- fit_fallback(function(re) as.formula(paste("resp_is_diff ~ 0 + level + level:vigor +", COV, "+", re)), d)
  stat_A <- function(x) {
    b <- fixef(x); s <- paste0("levelL", 0:4, ":vigor")
    c(d_prime = mean(b[s[2:5]]) - b[[s[1]]], criterion = -mean((b[s[2:5]] + b[[s[1]]]) / 2), criterion_location_k = -b[[s[1]]])
  }
  cat(sprintf("[%s] A: primary refit (%s); bootstrapping %d...\n", tk, fA$re, NBOOT))
  bA <- boot_q(fA$model, stat_A)
  out[[length(out) + 1]] <- data.table(analysis = "S1 single-noise SDT (secondary, added after results)", task = tk,
    estimand = names(bA$est), est = bA$est, lo95 = bA$lo95, hi95 = bA$hi95, p_boot = bA$p_boot, n_boot_ok = bA$n_ok,
    random_effects = fA$re, n_participants = uniqueN(d$subject_id), n_trials = nrow(d))

  # ---- B: psychometric threshold and slope ----
  d[, x := (stim_offset - mean(stim_offset)) / sd(stim_offset)]
  REB <- c(full = "(1 + x + vigor || subject_id)", int = "(1 | subject_id)")
  fB <- NULL
  for (s in names(REB)) {
    m <- tryCatch(suppressMessages(glmer(as.formula(paste("resp_is_diff ~ x * vigor +", COV, "+", REB[[s]])),
                                         data = d, family = binomial("probit"), control = ctl)), error = function(e) NULL)
    if ((!is.null(m) && !bad_fit(m)) || s == "int") { fB <- list(model = m, re = s); break }
  }
  stat_B <- function(x) {
    b <- fixef(x); a <- b[["(Intercept)"]]; bx <- b[["x"]]; av <- b[["vigor"]]; bxv <- b[["x:vigor"]]
    c(threshold = -a / bx, slope = bx, delta_threshold = (a * bxv - av * bx) / bx^2, delta_slope = bxv)
  }
  cat(sprintf("[%s] B: psychometric fit (%s); bootstrapping %d...\n", tk, fB$re, NBOOT))
  bB <- boot_q(fB$model, stat_B)
  out[[length(out) + 1]] <- data.table(analysis = "S2 psychometric threshold/slope (secondary, added after results)", task = tk,
    estimand = names(bB$est), est = bB$est, lo95 = bB$lo95, hi95 = bB$hi95, p_boot = bB$p_boot, n_boot_ok = bB$n_ok,
    random_effects = fB$re, n_participants = uniqueN(d$subject_id), n_trials = nrow(d))
}
O <- rbindlist(out)
fwrite(O, file.path(P$out, "secondary_estimates.csv"))

# Consistency check: S1 d' and c must reproduce the primary point estimates in estimates.csv
E <- fread(file.path(P$out, "estimates.csv"))[analysis == "primary", .(task, estimand, est_primary = est)]
chk <- merge(O[estimand %in% c("d_prime", "criterion"), .(task, estimand, est)], E, by = c("task", "estimand"))
chk[, abs_diff := abs(est - est_primary)]
print(chk)
if (any(chk$abs_diff > 1e-3)) warning("S1 does not reproduce the primary estimates: check the fallback path.")
print(O[, .(analysis = substr(analysis, 1, 3), task, estimand, est = round(est, 3), lo95 = round(lo95, 3),
            hi95 = round(hi95, 3), p_boot = round(p_boot, 3), n_boot_ok, random_effects)])
