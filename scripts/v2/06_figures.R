# Phase 3, step 06: Figures 1-4 (analysis_plan_v2.md, section 13). Run after 05_models.R.
# Inputs : outputs/v2/private/{grip_timing.csv, gauge_samples.csv.gz, trials_high.csv} (via v2_data.R),
#          outputs/v2/{estimates.csv, tertile_curves.csv, validity.json}
# Outputs: outputs/v2/figures/fig{1..4}_*.{pdf,png}. No participant IDs appear in any figure.
# Usage (repo root): Rscript scripts/v2/06_figures.R

suppressPackageStartupMessages({ library(data.table); library(ggplot2); library(patchwork); library(jsonlite) })
source("scripts/v2/v2_data.R")
P <- v2_paths()
FIG <- file.path(P$out, "figures"); dir.create(FIG, showWarnings = FALSE, recursive = TRUE)
TASK <- c(aud = "Auditory", vis = "Visual")
OI <- c("#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9")   # Okabe-Ito
theme_set(theme_classic(base_size = 10) + theme(strip.background = element_blank(), strip.text = element_text(face = "bold"),
                                                legend.position = "bottom"))
save <- function(p, name, w, h) {
  ggsave(file.path(FIG, paste0(name, ".pdf")), p, width = w, height = h)
  ggsave(file.path(FIG, paste0(name, ".png")), p, width = w, height = h, dpi = 300)
}
g <- copy(load_grip())

# ---- Figure 1: example high-grip gauge trace with T90 (trial whose T90 is closest to the sample median) ----
smp <- fread(file.path(P$priv, "gauge_samples.csv.gz"))
ex <- g[which.min(abs(T90 - median(T90)))]
tr <- smp[ex, on = K][, .(t = t_vpx - t_vpx[1], pct = 100 * force / ex$mvc_log)]
f1 <- ggplot(tr, aes(t, pct)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = 40, ymax = 55, fill = OI[3], alpha = .15) +
  annotate("text", x = 0.05, y = 52, label = "green band (40-55% MVC)", hjust = 0, size = 3, colour = OI[3]) +
  geom_hline(yintercept = 36, linetype = 2, colour = "grey40") +
  annotate("text", x = 0.05, y = 33.5, label = "90% of target (36% MVC)", hjust = 0, size = 3, colour = "grey30") +
  geom_step(colour = OI[1]) +
  geom_vline(xintercept = ex$T90, colour = OI[2]) +
  annotate("text", x = ex$T90 + 0.05, y = 8, label = sprintf("T90 = %.2f s", ex$T90), hjust = 0, size = 3, colour = OI[2]) +
  labs(x = "Time from gauge onset (s)", y = "Force (% MVC)",
       subtitle = "Trial: gauge with visual feedback (3 s) -> hold without feedback -> standard and probe ->\n\"Different?\" prompt 0.25 s after probe offset. Shown: the high-grip trial whose T90 is closest to the sample median.") +
  coord_cartesian(ylim = c(0, 65)) + theme(plot.subtitle = element_text(size = 8))
save(f1, "fig1_trial_and_T90", 7, 3.2)

# ---- Figure 2: T90 measurement: within-person spread and split-half reliability of person means ----------
v <- fromJSON(file.path(P$out, "validity.json"))
g[, task := TASK[task_modality]]
f2a <- ggplot(g, aes(dev, colour = task)) + geom_density(linewidth = .7) + scale_colour_manual(values = OI[1:2], name = NULL) +
  labs(x = "Within-person deviation of log T90", y = "Density", title = "A  Trial-to-trial variation")
setorder(g, subject_id, task_modality, session_num, run_num, trial_num)
g[, half := seq_len(.N) %% 2, by = .(subject_id, task_modality)]
sh <- dcast(g[, .(m = mean(log_T90)), by = .(subject_id, task, half)], subject_id + task ~ half, value.var = "m")
lab <- data.table(task = TASK, txt = sprintf("Spearman-Brown = %.2f", c(v$aud$split_half_spearman_brown, v$vis$split_half_spearman_brown)),
                  x = exp(min(sh[["0"]], sh[["1"]])), y = exp(max(sh[["0"]], sh[["1"]])))
f2b <- ggplot(sh, aes(exp(`0`), exp(`1`))) + geom_abline(linetype = 2, colour = "grey60") + geom_point(colour = OI[1], size = 1.3) +
  geom_text(data = lab, aes(x = x, y = y, label = txt), inherit.aes = FALSE, hjust = 0, vjust = 1, size = 3) +
  facet_wrap(~task) + scale_x_log10(breaks = c(.6, .7, .8, .9, 1, 1.2, 1.4, 1.6)) + scale_y_log10(breaks = c(.6, .7, .8, .9, 1, 1.2, 1.4, 1.6)) +
  labs(x = "Mean T90, even trials (s)", y = "Mean T90, odd trials (s)", title = "B  Split-half reliability (one point per participant)")
save(f2a + f2b + plot_layout(widths = c(1, 2)), "fig2_T90_measurement", 8, 3.2)

# ---- Figure 3: psychometric functions by within-person vigor tertile (descriptive) ------------------------
tc <- fread(file.path(P$out, "tertile_curves.csv"))[, task := TASK[task_modality]]
tc[, tertile := factor(tertile, levels = c("slow", "mid", "fast"), labels = c("Slowest third", "Middle third", "Fastest third"))]
f3 <- ggplot(tc, aes(level, p_diff, colour = tertile)) +
  geom_line(position = position_dodge(.25)) +
  geom_pointrange(aes(ymin = p_diff - se, ymax = p_diff + se), position = position_dodge(.25), size = .25) +
  facet_wrap(~task) + scale_colour_manual(values = OI[c(5, 3, 2)], name = "Within-person grip speed") +
  scale_x_continuous(breaks = 0:4, labels = c("0\n(identical)", 1:4)) + scale_y_continuous(limits = c(0, 1)) +
  labs(x = "Stimulus difference level", y = "P(\"different\"), participant mean +/- SE")
save(f3, "fig3_psychometric_by_vigor", 7, 3.4)

# ---- Figure 4: estimands with 95% CIs and the SESOI band -------------------------------------------------
e <- fread(file.path(P$out, "estimates.csv"))[estimand %in% c("d_prime", "criterion") &
                                              analysis %in% c("primary", "R7 pooled tasks (mean of task contrasts)")]
e[, task_lab := fifelse(task == "both", "Pooled (robustness)", TASK[task])]
e[, task_lab := factor(task_lab, levels = c("Auditory", "Visual", "Pooled (robustness)"))]
e[, estimand := factor(estimand, levels = c("d_prime", "criterion"), labels = c("Sensitivity~(Delta*italic(d)*minute)", "Criterion~(Delta*italic(c))"))]
f4 <- ggplot(e, aes(est, task_lab, shape = task_lab == "Pooled (robustness)")) +
  annotate("rect", xmin = -0.05, xmax = 0.05, ymin = -Inf, ymax = Inf, fill = "grey85") +
  geom_vline(xintercept = 0, colour = "grey40") +
  geom_errorbar(aes(xmin = lo95, xmax = hi95), width = .15, orientation = "y", colour = OI[1]) +
  geom_point(size = 2.2, colour = OI[1], fill = "white") + scale_shape_manual(values = c(16, 21), guide = "none") +
  facet_wrap(~estimand, labeller = label_parsed) + scale_y_discrete(limits = rev) +
  labs(x = "Effect per within-person SD of faster grip (probit units; 95% CI)", y = NULL,
       caption = "Grey band: smallest effect of interest (-0.05 to 0.05). Primary CIs: parametric bootstrap (2,000 draws); pooled model: Wald.")
save(f4, "fig4_estimates", 7, 2.8)
cat("Figures written to", FIG, "\n")
