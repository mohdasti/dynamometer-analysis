# Phase 3, step 04: sensitivity simulation (analysis_plan_v2.md, section 7, last bullet). Run BEFORE 05_models.R.
#
# 1. Fit a baseline psychometric model per task WITHOUT any vigor term:
#      resp_is_diff ~ 0 + level + covariates + (1 | subject_id), probit.
#    This is the only place the outcome is touched before the primary model; vigor never enters it.
# 2. Keep the real design (trial counts, levels, covariates, the real within/between vigor values).
# 3. Simulate responses from the baseline fit plus an injected effect:
#      sensitivity effect delta_d: b_0 = -delta_d/2, b_1..4 = +delta_d/2   (gives delta d' = delta_d, delta c = 0)
#      criterion effect  delta_c: b_0 = b_1..4 = -delta_c                  (gives delta c = delta_c, delta d' = 0)
#    plus a random vigor slope with SD = SLOPE_SD (assumption; default 0.05, the SESOI).
# 4. Refit the primary model (random-slope correlation dropped for speed; see note) and test with Wald z.
# Output: outputs/v2/sensitivity_sim.json (aggregate only)
# Settings via environment: NSIM (default 200), NCORES (default: all but one), SLOPE_SD (default 0.05).
# Usage (repo root): Rscript scripts/v2/04_sensitivity_sim.R

suppressPackageStartupMessages({ library(data.table); library(lme4); library(jsonlite); library(parallel) })
source("scripts/v2/v2_data.R")
P <- v2_paths()
NSIM <- as.integer(Sys.getenv("NSIM", "200"))
NCORES <- as.integer(Sys.getenv("NCORES", max(1L, detectCores() - 1L)))
SLOPE_SD <- as.numeric(Sys.getenv("SLOPE_SD", "0.05"))
SESOI <- 0.05
GRID <- c(0, 0.025, 0.05, 0.075, 0.10, 0.15, 0.20, 0.30)
RNGkind("L'Ecuyer-CMRG"); set.seed(20261128)

d_all <- load_model_data()
COV <- "vigor_between + F0_z + trial_z + run_c + prev_correct + prev_correct_missing + prev_high + log_iti_z"
f_base <- as.formula(paste("resp_is_diff ~ 0 + level +", COV, "+ (1 | subject_id)"))
f_sim  <- as.formula(paste("y ~ 0 + level + level:vigor +", COV, "+ (1 + vigor || subject_id)"))
ctl <- glmerControl(optimizer = "bobyqa", calc.derivs = FALSE)

one_task <- function(d) {
  base <- glmer(f_base, data = d, family = binomial(link = "probit"), control = ctl)
  X <- model.matrix(lme4::nobars(f_base), d)
  eta0 <- drop(X %*% fixef(base)[colnames(X)])
  sd_int <- sqrt(VarCorr(base)$subject_id[1])
  subj <- as.integer(factor(d$subject_id)); ns <- max(subj)
  is_catch <- d$level == "L0"

  run_one <- function(kind, delta) {
    b_lvl <- if (kind == "d") ifelse(is_catch, -delta / 2, delta / 2) else rep(-delta, nrow(d))
    u <- rnorm(ns, 0, sd_int); v <- rnorm(ns, 0, SLOPE_SD)
    dd <- copy(d); dd[, y := rbinom(.N, 1, pnorm(eta0 + u[subj] + (b_lvl + v[subj]) * vigor))]
    fit <- tryCatch(suppressMessages(suppressWarnings(
      glmer(f_sim, data = dd, family = binomial(link = "probit"), control = ctl))), error = function(e) NULL)
    if (is.null(fit)) return(c(est_d = NA, se_d = NA, est_c = NA, se_c = NA))
    cn <- sdt_contrasts(names(fixef(fit))); V <- as.matrix(vcov(fit)); b <- fixef(fit)
    c(est_d = sum(cn$d_prime * b), se_d = sqrt(drop(t(cn$d_prime) %*% V %*% cn$d_prime)),
      est_c = sum(cn$criterion * b), se_c = sqrt(drop(t(cn$criterion) %*% V %*% cn$criterion)))
  }
  conds <- rbind(data.table(kind = "d", delta = GRID), data.table(kind = "c", delta = GRID[GRID > 0]))
  out <- rbindlist(lapply(seq_len(nrow(conds)), function(i) {
    k <- conds$kind[i]; del <- conds$delta[i]
    r <- do.call(rbind, mclapply(seq_len(NSIM), function(s) run_one(k, del), mc.cores = NCORES))
    est <- if (k == "d") r[, "est_d"] else r[, "est_c"]; se <- if (k == "d") r[, "se_d"] else r[, "se_c"]
    oth_e <- if (k == "d") r[, "est_c"] else r[, "est_d"]; oth_s <- if (k == "d") r[, "se_c"] else r[, "se_d"]
    ok <- is.finite(est) & is.finite(se)
    data.table(effect = ifelse(k == "d", "delta_d_prime", "delta_c"), injected = del, nsim = NSIM, n_ok = sum(ok),
               mean_est = mean(est[ok]), mean_se = mean(se[ok]),
               power_p05 = mean(abs(est[ok] / se[ok]) > qnorm(.975) & (del == 0 | sign(est[ok]) == sign(del))),  # two-sided rate at 0
               other_false_pos = mean(abs(oth_e[ok] / oth_s[ok]) > qnorm(.975)),
               tost_equiv = mean(abs(est[ok]) + qnorm(.95) * se[ok] < SESOI))
  }))
  mde <- function(eff) {
    x <- out[effect == eff & injected > 0]; i <- which(x$power_p05 >= 0.80)[1]
    if (is.na(i)) return(NA_real_); if (i == 1) return(x$injected[1])
    approx(x$power_p05[(i - 1):i], x$injected[(i - 1):i], xout = 0.80)$y
  }
  list(n_participants = ns, n_trials = nrow(d), baseline_sd_intercept = sd_int,
       baseline_singular = isSingular(base), grid = out,
       mde80_delta_d_prime = mde("delta_d_prime"), mde80_delta_c = mde("delta_c"),
       null_type1_d = out[effect == "delta_d_prime" & injected == 0, power_p05],
       null_equivalence_both = out[effect == "delta_d_prime" & injected == 0, tost_equiv])
}

t0 <- Sys.time()
res <- lapply(split(d_all, by = "task_modality"), one_task)
res$settings <- list(nsim = NSIM, slope_sd_assumed = SLOPE_SD, sesoi = SESOI, grid = GRID,
                     test = "Wald z on linear contrasts (bootstrap is reserved for the primary model)",
                     sim_fit_random_effects = "(1 + vigor || subject_id)", minutes = as.numeric(difftime(Sys.time(), t0, units = "mins")))
write_json(res, file.path(P$out, "sensitivity_sim.json"), auto_unbox = TRUE, digits = 6, pretty = TRUE)
for (tk in c("aud", "vis")) if (!is.null(res[[tk]])) {
  cat("\n==", tk, "==  MDE(80%) d':", round(res[[tk]]$mde80_delta_d_prime, 3), " c:", round(res[[tk]]$mde80_delta_c, 3), "\n")
  print(res[[tk]]$grid[, lapply(.SD, function(x) if (is.numeric(x)) round(x, 3) else x)])
}
