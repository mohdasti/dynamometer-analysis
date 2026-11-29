# Diagnostic (read-only): are the primary estimates stable across optimizers? (results memo, open check)
# Refits each task's primary model, with the random-effects structure 05 settled on, using three optimizers
# and prints the two estimands and the max |gradient| for each. Aggregate output only; nothing is written.
# Usage (repo root): Rscript scripts/v2/diag_optimizer_check.R

suppressPackageStartupMessages({ library(data.table); library(lme4) })
source("scripts/v2/v2_data.R")
d_all <- load_model_data()
dg <- fread("outputs/v2/model_diagnostics.csv")[analysis == "primary"]
COV <- "vigor_between + F0_z + trial_z + run_c + prev_correct + prev_correct_missing + prev_high + log_iti_z"
RE <- c(full = "(1 + vigor | subject_id)", nocorr = "(1 + vigor || subject_id)", int = "(1 | subject_id)")
OPT <- list(bobyqa = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)),
            nelder_mead = glmerControl(optimizer = "Nelder_Mead", optCtrl = list(maxfun = 2e5)),
            nlminb = glmerControl(optimizer = "optimx", optCtrl = list(method = "nlminb")))
if (!requireNamespace("optimx", quietly = TRUE)) OPT$nlminb <- NULL
# Gradient is not stored by every optimizer; fall back to lme4's own convergence message, else NA.
maxgrad <- function(m) {
  g <- m@optinfo$derivs$gradient
  if (is.numeric(g) && length(g)) return(max(abs(g)))
  msg <- paste(m@optinfo$conv$lme4$messages, collapse = " ")
  v <- regmatches(msg, regexpr("max\\|grad\\| = [0-9.e-]+", msg))
  if (length(v)) as.numeric(sub(".*= ", "", v)) else NA_real_
}
fit_w <- function(f, d, ctl) {
  w <- character()
  m <- withCallingHandlers(glmer(f, data = d, family = binomial("probit"), control = ctl),
                           warning = function(x) { w <<- c(w, conditionMessage(x)); invokeRestart("muffleWarning") })
  list(m = m, w = if (length(w)) paste(substr(w, 1, 80), collapse = " | ") else "none")
}
out <- list()
for (tk in c("aud", "vis")) {
  re <- dg[task == tk, re_final]
  f <- as.formula(paste("resp_is_diff ~ 0 + level + level:vigor +", COV, "+", RE[[re]]))
  for (o in names(OPT)) {
    r <- fit_w(f, d_all[task_modality == tk], OPT[[o]]); m <- r$m; w <- r$w
    b <- fixef(m); cn <- sdt_contrasts(names(b))
    out[[length(out) + 1]] <- data.table(task = tk, random_effects = re, optimizer = o,
      d_prime = sum(cn$d_prime * b), criterion = sum(cn$criterion * b),
      max_abs_grad = maxgrad(m), singular = isSingular(m),
      warnings = w)
  }
}
# R7 pooled model (robustness): the only model in 05 fitted without the fallback, so the likeliest source of the warning
dp <- copy(d_all)[, tl := interaction(task_modality, level, sep = "_")]
fp <- as.formula(paste("resp_is_diff ~ 0 + tl + tl:vigor +", COV, "+ (1 + vigor || subject_id)"))
for (o in names(OPT)) {
  r <- fit_w(fp, dp, OPT[[o]]); b <- fixef(r$m)
  wd <- wc <- b * 0
  for (tk in c("aud", "vis")) {
    s <- paste0("tl", tk, "_L", 0:4, ":vigor")
    wd[s[1]] <- wd[s[1]] - 1 / 2; wd[s[2:5]] <- wd[s[2:5]] + 1 / 8
    wc[s[1]] <- wc[s[1]] - 1 / 4; wc[s[2:5]] <- wc[s[2:5]] - 1 / 16
  }
  out[[length(out) + 1]] <- data.table(task = "both (R7 pooled)", random_effects = "nocorr", optimizer = o,
    d_prime = sum(wd * b), criterion = sum(wc * b), max_abs_grad = maxgrad(r$m), singular = isSingular(r$m), warnings = r$w)
}
print(rbindlist(out)[, `:=`(d_prime = round(d_prime, 4), criterion = round(criterion, 4), max_abs_grad = signif(max_abs_grad, 3))])
