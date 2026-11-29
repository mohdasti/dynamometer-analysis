# Phase 3, step 05: primary and robustness models (analysis_plan_v2.md, sections 6-8, 10).
# RUN ONLY AFTER 04_sensitivity_sim.R has finished and its output has been reviewed.
#
# Primary (per task): probit GLMM, resp_is_diff ~ 0 + level + level:vigor + covariates + (1 + vigor | subject_id)
#   Random-effects fallback (plan section 6): full -> drop correlation (||) -> random intercepts only.
#   Estimands: delta d' = mean(b_L) - b_0 ; delta c = -mean((b_L + b_0)/2), per within-person SD, positive = faster.
#   95% CI (and 90% CI for TOST) from a parametric bootstrap (bootMer, NBOOT draws); p from Wald z; Holm within task.
# Robustness (plan section 8): Wald estimates only.  Exploratory E1 (plan section 10): log RT on correct trials.
# Outputs (aggregate only): outputs/v2/estimates.csv, model_diagnostics.csv, decision.json, pp_change.csv,
#                           tertile_curves.csv (for Figure 3)
# Settings via environment: NBOOT (default 2000), NCORES (default all but one), SKIP_ROBUST=1 to skip section 8.
# Usage (repo root): Rscript scripts/v2/05_models.R

suppressPackageStartupMessages({ library(data.table); library(lme4); library(jsonlite); library(parallel) })
source("scripts/v2/v2_data.R")
P <- v2_paths()
NBOOT <- as.integer(Sys.getenv("NBOOT", "2000"))
NCORES <- as.integer(Sys.getenv("NCORES", max(1L, detectCores() - 1L)))
SKIP_ROBUST <- Sys.getenv("SKIP_ROBUST", "0") == "1"
SESOI <- 0.05
set.seed(20261128)

COV <- "vigor_between + F0_z + trial_z + run_c + prev_correct + prev_correct_missing + prev_high + log_iti_z"
RE <- c(full = "(1 + vigor | subject_id)", nocorr = "(1 + vigor || subject_id)", int = "(1 | subject_id)")
ctl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))

fml <- function(re, cov = COV, fixed = "0 + level + level:vigor")
  as.formula(paste("resp_is_diff ~", fixed, if (nzchar(cov)) paste("+", cov) else "", "+", re))

bad_fit <- function(m) isSingular(m) || length(m@optinfo$conv$lme4$messages) > 0

fit_fallback <- function(d, cov = COV, link = "probit", start_at = "full") {
  steps <- names(RE)[match(start_at, names(RE)):length(RE)]
  log <- character()
  for (s in steps) {
    m <- tryCatch(suppressMessages(glmer(fml(RE[[s]], cov), data = d, family = binomial(link = link), control = ctl)),
                  error = function(e) NULL)
    ok <- !is.null(m) && !bad_fit(m)
    log <- c(log, sprintf("%s:%s", s, if (is.null(m)) "error" else if (ok) "ok" else "singular/nonconverged"))
    if (ok || s == tail(steps, 1)) return(list(model = m, re = s, steps = paste(log, collapse = " > ")))
  }
}

contr <- function(m) {
  b <- fixef(m); V <- as.matrix(vcov(m)); cn <- sdt_contrasts(names(b))
  sapply(cn, function(w) { e <- sum(w * b); se <- sqrt(drop(t(w) %*% V %*% w)); c(est = e, se = se, p = 2 * pnorm(-abs(e / se))) })
}

boot_ci <- function(m) {
  f <- function(x) { b <- fixef(x); cn <- sdt_contrasts(names(b)); sapply(cn, function(w) sum(w * b)) }
  bt <- bootMer(m, f, nsim = NBOOT, type = "parametric", use.u = FALSE,
                parallel = if (NCORES > 1) "multicore" else "no", ncpus = NCORES)
  ok <- stats::complete.cases(bt$t)
  q <- function(j, a) unname(quantile(bt$t[ok, j], a))
  list(n_ok = sum(ok),
       d_prime = c(lo95 = q(1, .025), hi95 = q(1, .975), lo90 = q(1, .05), hi90 = q(1, .95)),
       criterion = c(lo95 = q(2, .025), hi95 = q(2, .975), lo90 = q(2, .05), hi90 = q(2, .95)))
}

pp_change <- function(m, d) {
  b <- fixef(m)
  covn <- intersect(c("vigor_between", "F0_z", "trial_z", "run_c", "prev_correct", "prev_correct_missing",
                      "prev_high", "log_iti_z"), names(b))
  base <- sum(b[covn] * colMeans(as.matrix(d[, ..covn])))
  rbindlist(lapply(0:4, function(L) {
    e0 <- b[[paste0("levelL", L)]] + base; s <- b[[paste0("levelL", L, ":vigor")]]
    data.table(level = L, p_at_mean = pnorm(e0), pp_per_sd = 100 * (pnorm(e0 + s) - pnorm(e0)))
  }))
}

# Re-derive the within/between split from another threshold column (robustness 1)
revigor <- function(d, col) {
  d <- copy(d)[is.finite(get(col)) & get(col) > 0]
  d[, lt := log(get(col))][, pm := mean(lt), by = .(subject_id, task_modality)]
  d[, vigor := -(lt - pm) / sd(lt - pm), by = task_modality]
  d[, vigor_between := { u <- unique(data.table(subject_id, pm)); -(pm - mean(u$pm)) / sd(u$pm) }, by = task_modality]
  d
}

d_all <- load_model_data()
fwrite(attr(d_all, "flow"), file.path(P$out, "flow_model.csv"))
est <- list(); diag <- list(); pp <- list(); primary <- list()

# ---- Primary ----------------------------------------------------------------------------------
for (tk in c("aud", "vis")) {
  d <- d_all[task_modality == tk]
  f <- fit_fallback(d)
  cc <- contr(f$model)
  cat(sprintf("\n[%s] primary fit: %s; bootstrapping %d draws...\n", tk, f$steps, NBOOT))
  bc <- boot_ci(f$model)
  p_holm <- p.adjust(cc["p", ], "holm")
  for (k in c("d_prime", "criterion")) {
    ci <- bc[[k]]
    est[[length(est) + 1]] <- data.table(analysis = "primary", task = tk, estimand = k,
      est = cc["est", k], se = cc["se", k], p = cc["p", k], p_holm = p_holm[[k]],
      lo95 = ci[["lo95"]], hi95 = ci[["hi95"]], lo90 = ci[["lo90"]], hi90 = ci[["hi90"]],
      equivalent = ci[["lo90"]] > -SESOI && ci[["hi90"]] < SESOI,
      n_participants = uniqueN(d$subject_id), n_trials = nrow(d), random_effects = f$re)
  }
  vc <- as.data.frame(VarCorr(f$model))
  diag[[length(diag) + 1]] <- data.table(analysis = "primary", task = tk, fallback_steps = f$steps, re_final = f$re,
    singular = isSingular(f$model), n_boot_ok = bc$n_ok, sd_intercept = vc$sdcor[1],
    sd_vigor_slope = if (f$re != "int") vc$sdcor[2] else NA_real_, aic = AIC(f$model))
  pp[[tk]] <- cbind(task = tk, pp_change(f$model, d))
  primary[[tk]] <- f$model
}
E <- rbindlist(est)

# ---- Decision rules (plan section 7) -------------------------------------------------------------
sig <- function(tk, k, dir) E[analysis == "primary" & task == tk & estimand == k, p_holm < .05 & sign(est) == dir]
nsig <- function(tk, k) E[analysis == "primary" & task == tk & estimand == k, p_holm >= .05]
eqv <- function(tk) all(E[analysis == "primary" & task == tk, equivalent])
both <- function(fun) all(sapply(c("aud", "vis"), fun))
any_one <- function(k) sum(sapply(c("aud", "vis"), function(t) E[analysis == "primary" & task == t & estimand == k, p_holm < .05])) == 1
conclusion <- if (both(function(t) sig(t, "d_prime", 1)) && both(function(t) nsig(t, "criterion"))) "H1 supported" else
  if (both(function(t) sig(t, "criterion", 1)) && both(function(t) nsig(t, "d_prime"))) "H2 supported" else
  if (both(eqv)) "H3 supported" else
  if (any_one("d_prime") || any_one("criterion")) "Not replicated (effect in one task only)" else "Inconclusive"
cat("\nDecision (plan section 7):", conclusion, "\n")

# ---- Figure 3 data: psychometric curves by within-person vigor tertile (descriptive) ---------------
tert <- d_all[, .(tertile = cut(vigor, quantile(vigor, 0:3 / 3), labels = c("slow", "mid", "fast"), include.lowest = TRUE),
                 level = stim_level_index, resp_is_diff, subject_id), by = task_modality]
tc <- tert[, .(p = mean(resp_is_diff)), by = .(task_modality, tertile, level, subject_id)][
  , .(p_diff = mean(p), se = sd(p) / sqrt(.N), n_participants = .N), by = .(task_modality, tertile, level)]
fwrite(tc[order(task_modality, tertile, level)], file.path(P$out, "tertile_curves.csv"))

# ---- Robustness (plan section 8): Wald only --------------------------------------------------------
rob <- function(label, d, cov = COV, link = "probit", start_at = "full", pooled = FALSE) {
  rbindlist(lapply(c("aud", "vis"), function(tk) {
    dd <- d[task_modality == tk]
    if (uniqueN(dd$subject_id) < 5) return(NULL)
    f <- fit_fallback(dd, cov, link, start_at); cc <- contr(f$model)
    diag[[length(diag) + 1]] <<- data.table(analysis = label, task = tk, fallback_steps = f$steps, re_final = f$re,
                                            singular = isSingular(f$model), n_boot_ok = NA, sd_intercept = NA,
                                            sd_vigor_slope = NA, aic = AIC(f$model))
    data.table(analysis = label, task = tk, estimand = c("d_prime", "criterion"), est = cc["est", ], se = cc["se", ],
               p = cc["p", ], p_holm = p.adjust(cc["p", ], "holm"),
               lo95 = cc["est", ] - 1.96 * cc["se", ], hi95 = cc["est", ] + 1.96 * cc["se", ],
               lo90 = cc["est", ] - 1.645 * cc["se", ], hi90 = cc["est", ] + 1.645 * cc["se", ],
               equivalent = NA, n_participants = uniqueN(dd$subject_id), n_trials = nrow(dd), random_effects = f$re)
  }))
}
if (!SKIP_ROBUST) {
  R <- list(
    rob("R1a threshold T50", revigor(d_all, "T50")),
    rob("R1b threshold green-band entry", revigor(d_all, "Tgreen")),
    rob("R2 exclude F0 >= 0.10", d_all[F0 < 0.10]),
    rob("R3 exclude out-of-band hold (> 50% of samples)", d_all[green_share_fb >= 0.50]),
    rob("R4 no covariates", d_all, cov = ""),
    rob("R5 random intercepts only", d_all, start_at = "int"),
    rob("R6 logit link (logit units)", d_all, link = "logit"),
    rob("R8 exclude BAP139", d_all[subject_id != "BAP139"]),
    rob("R9 >= 40 usable trials per task", load_model_data(min_trials = 40L)))
  # R7 pooled: both tasks in one model, task-specific level and vigor slopes; report the mean of the two task contrasts
  dp <- copy(d_all)[, tl := interaction(task_modality, level, sep = "_")]
  mp <- tryCatch(suppressMessages(glmer(as.formula(paste("resp_is_diff ~ 0 + tl + tl:vigor +", COV, "+ (1 + vigor || subject_id)")),
                 data = dp, family = binomial("probit"), control = ctl)), error = function(e) NULL)
  if (!is.null(mp)) {
    b <- fixef(mp); V <- as.matrix(vcov(mp)); w <- list(d_prime = b * 0, criterion = b * 0)
    for (tk in c("aud", "vis")) {
      s <- paste0("tl", tk, "_L", 0:4, ":vigor")
      w$d_prime[s[1]] <- w$d_prime[s[1]] - 1 / 2; w$d_prime[s[2:5]] <- w$d_prime[s[2:5]] + 1 / 8
      w$criterion[s[1]] <- w$criterion[s[1]] - 1 / 4; w$criterion[s[2:5]] <- w$criterion[s[2:5]] - 1 / 16
    }
    R[[length(R) + 1]] <- rbindlist(lapply(names(w), function(k) {
      e <- sum(w[[k]] * b); se <- sqrt(drop(t(w[[k]]) %*% V %*% w[[k]]))
      data.table(analysis = "R7 pooled tasks (mean of task contrasts)", task = "both", estimand = k, est = e, se = se,
                 p = 2 * pnorm(-abs(e / se)), p_holm = NA, lo95 = e - 1.96 * se, hi95 = e + 1.96 * se,
                 lo90 = e - 1.645 * se, hi90 = e + 1.645 * se, equivalent = NA,
                 n_participants = uniqueN(dp$subject_id), n_trials = nrow(dp), random_effects = "nocorr")
    }))
  }
  E <- rbind(E, rbindlist(R), fill = TRUE)
}

# ---- Exploratory E1 (plan section 10): log decision RT on correct trials ---------------------------
b <- fread(P$beh, select = c(K, "resp_is_correct"))
de <- merge(d_all, b, by = K)[tolower(as.character(resp_is_correct)) %in% c("true", "1")]
de[, log_rt := log(rt)]   # rt (s from response-screen onset) is added by load_model_data()
for (tk in c("aud", "vis")) {
  m <- suppressMessages(lmer(as.formula(paste("log_rt ~ 0 + level + vigor +", COV, "+ (1 + vigor || subject_id)")),
                             data = de[task_modality == tk & is.finite(log_rt)], REML = TRUE))
  s <- summary(m)$coefficients["vigor", ]
  E <- rbind(E, data.table(analysis = "E1 exploratory: log RT (correct trials)", task = tk, estimand = "vigor_slope_logRT",
                           est = s[["Estimate"]], se = s[["Std. Error"]], p = 2 * pnorm(-abs(s[["t value"]])),
                           lo95 = s[["Estimate"]] - 1.96 * s[["Std. Error"]], hi95 = s[["Estimate"]] + 1.96 * s[["Std. Error"]],
                           n_participants = uniqueN(de[task_modality == tk]$subject_id), n_trials = nobs(m)), fill = TRUE)
}

fwrite(E, file.path(P$out, "estimates.csv"))
fwrite(rbindlist(diag, fill = TRUE), file.path(P$out, "model_diagnostics.csv"))
fwrite(rbindlist(pp), file.path(P$out, "pp_change.csv"))
write_json(list(conclusion = conclusion, sesoi = SESOI, nboot = NBOOT,
                rule = "plan section 7; Holm within task; both tasks required"),
           file.path(P$out, "decision.json"), auto_unbox = TRUE, pretty = TRUE)
print(E[, .(analysis, task, estimand, est = round(est, 3), lo95 = round(lo95, 3), hi95 = round(hi95, 3),
            p = signif(p, 2), p_holm = signif(p_holm, 2), equivalent, n_participants, random_effects)])
