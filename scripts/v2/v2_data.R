# Shared data assembly for scripts/v2 R steps (analysis_plan_v2.md, sections 4-6).
# Sourced by 04_sensitivity_sim.R and 05_models.R. 03_validity.R does NOT use outcomes and does not call load_model_data().

suppressPackageStartupMessages({ library(data.table); library(yaml); library(jsonlite) })

v2_paths <- function() {
  cfg <- if (file.exists("config/paths.local.yaml")) "config/paths.local.yaml" else "config/paths.example.yaml"
  p <- yaml::read_yaml(cfg)
  list(beh = file.path(p$behavioral_root, "bap_beh_trialdata_v3.csv"),
       out = "outputs/v2", priv = "outputs/v2/private")
}

MIN_TRIALS <- 30L   # minimum usable high-grip trials per participant x task (plan section 6)
K <- c("subject_id", "session_num", "run_num", "task_modality", "trial_num")

# Grip timing only (no outcomes). Applies plan exclusions and recomputes vigor on the analysed trials.
load_grip <- function(min_trials = MIN_TRIALS, paths = v2_paths()) {
  g <- fread(file.path(paths$priv, "grip_timing.csv"))
  flow <- data.table(step = "high-grip trials with grip timing", participants = uniqueN(g$subject_id), trials = nrow(g))
  g <- g[no_T90 == 0]
  flow <- rbind(flow, data.table(step = "reach T90", participants = uniqueN(g$subject_id), trials = nrow(g)))
  g <- g[T90 > 0]
  flow <- rbind(flow, data.table(step = "T90 > 0 (not already at 90% of target at gauge onset)",
                                 participants = uniqueN(g$subject_id), trials = nrow(g)))
  g[, n_cell := .N, by = .(subject_id, task_modality)]
  g <- g[n_cell >= min_trials]
  flow <- rbind(flow, data.table(step = sprintf("cells with >= %d usable trials", min_trials),
                                 participants = uniqueN(g$subject_id), trials = nrow(g)))
  g[, log_T90 := log(T90)]
  g[, lT90_pm := mean(log_T90), by = .(subject_id, task_modality)]
  g[, dev := log_T90 - lT90_pm]
  g[, sd_w := sd(dev), by = task_modality]
  g[, vigor := -dev / sd_w]                                    # within-person, SD units, positive = faster
  g[, sd_b := sd(unique(.SD, by = "subject_id")$lT90_pm), by = task_modality, .SDcols = c("subject_id", "lT90_pm")]
  g[, vigor_between := -(lT90_pm - mean(unique(.SD, by = "subject_id")$lT90_pm)) / sd_b,
    by = task_modality, .SDcols = c("subject_id", "lT90_pm")]
  z <- function(x) (x - mean(x, na.rm = TRUE)) / sd(x, na.rm = TRUE)
  g[, `:=`(F0_z = z(F0), trial_z = z(trial_num), run_c = run_num - mean(run_num), log_iti_z = z(log_iti)), by = task_modality]
  attr(g, "flow") <- flow
  g
}

# Grip timing joined to outcomes. Used only by 04 and 05.
load_model_data <- function(min_trials = MIN_TRIALS, paths = v2_paths()) {
  g <- load_grip(min_trials, paths)
  flow <- attr(g, "flow")
  b <- fread(paths$beh, select = c(K, "resp_is_diff", "stim_level_index", "same_diff_resp_secs"))
  b[, resp_is_diff := as.integer(tolower(as.character(resp_is_diff)) %in% c("true", "1"))]
  b[, rt := as.numeric(same_diff_resp_secs)]
  d <- merge(g, b, by = K, all.x = FALSE)
  fast <- d[!is.na(rt) & rt < 0.200]
  d <- d[is.na(rt) | rt >= 0.200]
  flow <- rbind(flow, data.table(step = "excluded: RT < 0.200 s from response screen",
                                 participants = uniqueN(fast$subject_id), trials = nrow(fast)))
  d <- d[!is.na(resp_is_diff) & !is.na(stim_level_index)]
  d[, level := factor(stim_level_index, levels = 0:4, labels = paste0("L", 0:4))]
  flow <- rbind(flow, data.table(step = "with response and stimulus level", participants = uniqueN(d$subject_id), trials = nrow(d)))
  attr(d, "flow") <- flow
  d
}

# Contrast vectors on the level:vigor slopes. Names follow lme4 coefficient naming for `0 + level + level:vigor`.
sdt_contrasts <- function(fe_names) {
  s <- paste0("levelL", 0:4, ":vigor")
  stopifnot(all(s %in% fe_names))
  dd <- setNames(numeric(length(fe_names)), fe_names); dc <- dd
  dd[s[1]] <- -1; dd[s[2:5]] <- 1 / 4                    # delta d' = mean(b_L) - b_0
  dc[s[1]] <- -1 / 2; dc[s[2:5]] <- -1 / 8                # delta c  = -mean((b_L + b_0)/2)
  list(d_prime = dd, criterion = dc)
}

PRIMARY_FORMULA <- resp_is_diff ~ 0 + level + level:vigor + vigor_between + F0_z + trial_z + run_c +
  prev_correct + prev_correct_missing + prev_high + log_iti_z + (1 + vigor | subject_id)
