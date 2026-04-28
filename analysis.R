suppressPackageStartupMessages({
  library(tidyverse)
  library(infer)
})

infile  <- "final-results/2025-09-22-results-all.csv"  # adjust date if needed
outdir  <- "final-Routput"
dir.create(outdir, showWarnings = FALSE)

d <- readr::read_csv(infile, show_col_types = FALSE) %>%
  mutate(
    dataset  = factor(dataset),
    strategy = factor(strategy),
    algo     = factor(algo, levels = c("none","prefer_easier","prefer_harder")),
    frontend = factor(frontend, levels = c("none","closer_to_mastery","further_from_mastery"))
  )

# helpers ---------------------------------------------------------------
boot_ci <- function(x, nboot=100, fun=mean, conf=.95){
  if(length(x) < 2) return(tibble(est=NA, lo=NA, hi=NA))
  ests <- replicate(nboot, fun(sample(x, replace=TRUE)))
  tibble(est = fun(x),
         lo  = quantile(ests, (1-conf)/2, na.rm=TRUE),
         hi  = quantile(ests, 1-(1-conf)/2, na.rm=TRUE))
}

perm_diff <- function(df, group, y, g1, g0="none", reps=5000){
  x <- df %>% filter(.data[[group]] %in% c(g0,g1)) %>%
    mutate(G = factor(.data[[group]], levels=c(g0,g1)))
  if(nrow(x) < 4) return(tibble(obs=NA, p=NA))
  obs <- x %>% group_by(G) %>% summarise(m=mean(.data[[y]]), .groups="drop") %>%
    summarise(diff = m[G==g1]-m[G==g0]) %>% pull(diff)
  null <- x %>% specify(as.formula(paste(y,"~ G"))) %>%
    hypothesize(null="independence") %>%
    generate(reps=reps, type="permute") %>%
    calculate(stat="diff in means", order=c(g1,g0))
  tibble(obs=obs, p = get_p_value(null, obs_stat=obs, direction="two-sided") %>% pull())
}

save_plot <- function(p, name, w=8, h=5){
  ggsave(file.path(outdir, name), p + theme_minimal(base_size=11) +
           theme(legend.position="bottom", panel.grid.minor=element_blank()),
         width=w, height=h, dpi=300)
}

# RQ1: impact of strategy (skill selection) & algo (problem selection)
# baseline: frontend==none; contrasts vs algo==none
rq1_dat <- d %>% filter(frontend=="none")

rq1_sum <- rq1_dat %>%
  group_by(dataset, strategy, algo) %>%
  summarise(boot_ci(average_opportunities), .groups="drop")

rq1_perm <- rq1_dat %>%
  group_by(dataset, strategy) %>%
  group_modify(~bind_rows(
    perm_diff(.x, "algo", "average_opportunities", "prefer_easier") %>% mutate(algo="prefer_easier"),
    perm_diff(.x, "algo", "average_opportunities", "prefer_harder") %>% mutate(algo="prefer_harder")
  )) %>% ungroup()

p_rq1 <- rq1_sum %>%
  ggplot(aes(algo, est, ymin=lo, ymax=hi, fill=algo)) +
  geom_col(width=.7, alpha=.9) +
  geom_errorbar(width=.15) +
  facet_grid(dataset ~ strategy) +
  labs(
    x = "Problem Selection Algorithm",
    y = "Avg opportunities per Skill (± 95% CI)",
    title = "RQ1: Strategy × Problem-Selection Effects Without User Constraints"
  ) +
  guides(fill="none") +
  theme_minimal(base_size = 15) +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1),
    legend.position = "bottom"
  )

save_plot(p_rq1, "rq1_strategy_x_algo.png")
readr::write_csv(rq1_perm, file.path(outdir, "rq1_perm.csv"))

# RQ2: guidance == frontend; interaction with strategy
# baseline: algo==none; contrasts vs frontend==none
rq2_dat <- d %>% filter(algo=="none")

rq2_sum <- rq2_dat %>%
  group_by(dataset, strategy, frontend) %>%
  summarise(boot_ci(average_opportunities), .groups="drop")

rq2_perm <- rq2_dat %>%
  group_by(dataset, strategy) %>%
  group_modify(~bind_rows(
    perm_diff(.x, "frontend", "average_opportunities", "closer_to_mastery") %>% mutate(frontend="closer_to_mastery"),
    perm_diff(.x, "frontend", "average_opportunities", "further_from_mastery") %>% mutate(frontend="further_from_mastery")
  )) %>% ungroup()

p_rq2 <- rq2_sum %>%
  ggplot(aes(frontend, est, ymin = lo, ymax = hi, fill = frontend)) +
  geom_col(width = .7, alpha = .9) +
  geom_errorbar(width = .15) +
  facet_grid(dataset ~ strategy) +
  labs(
    x = "Guidance (Frontend)",
    y = "Avg opportunities per Skill (± 95% CI)",
    title = "RQ2: Guidance × Strategy (Problem Selection = none)"
  ) +
  guides(fill = "none") +
  theme_minimal(base_size = 15) +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1),
    legend.position = "bottom"
  )

save_plot(p_rq2, "rq2_frontend_x_strategy.png")

readr::write_csv(rq2_perm, file.path(outdir, "rq2_perm.csv"))

# RQ3: combined effects — guidance (frontend) × choice constraints (algo) × strategy
rq3_sum <- d %>%
  group_by(dataset, strategy, frontend, algo) %>%
  summarise(boot_ci(average_opportunities), .groups="drop")

p_rq3 <- rq3_sum %>%
  ggplot(aes(algo, est, ymin = lo, ymax = hi, fill = frontend)) +
  geom_col(position = position_dodge(width = .8), width = .7, alpha = .9) +
  geom_errorbar(position = position_dodge(width = .8), width = .2) +
  facet_grid(dataset ~ strategy) +
  labs(
    x = "Problem Selection Algorithm",
    y = "Avg opportunities per Skill (± 95% CI)",
    fill = "Guidance (Frontend)",
    title = "RQ3: Strategy × Guidance × Problem-Selection"
  ) +
  theme_minimal(base_size = 15) +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1),
    legend.position = "bottom"
  )




save_plot(p_rq3, "rq3_strategy_x_frontend_x_algo.png")

# also save summaries
readr::write_csv(rq1_sum, file.path(outdir, "rq1_summary.csv"))
readr::write_csv(rq2_sum, file.path(outdir, "rq2_summary.csv"))
readr::write_csv(rq3_sum, file.path(outdir, "rq3_summary.csv"))



## Descriptives

library(tidyverse)

# --- Overall descriptives ---
d %>%
  summarise(
    mean_prof  = mean(final_proficiency, na.rm = TRUE),
    sd_prof    = sd(final_proficiency, na.rm = TRUE),
    mean_opps  = mean(average_opportunities, na.rm = TRUE),
    sd_opps    = sd(average_opportunities, na.rm = TRUE),
    n          = n()
  )

# --- By dataset and strategy ---
d %>%
  group_by(dataset) %>%
  summarise(
    mean_prof = mean(final_proficiency, na.rm = TRUE),
    mean_opps = mean(average_opportunities, na.rm = TRUE),
    .groups = "drop"
  )

# --- By frontend (guidance) and strategy ---
d %>%
  group_by(dataset, strategy, frontend) %>%
  summarise(
    mean_prof = mean(final_proficiency, na.rm = TRUE),
    mean_opps = mean(average_opportunities, na.rm = TRUE),
    .groups = "drop"
  )

# --- By algo (problem selection) and strategy ---
d %>%
  group_by(dataset, strategy, algo) %>%
  summarise(
    mean_prof = mean(final_proficiency, na.rm = TRUE),
    mean_opps = mean(average_opportunities, na.rm = TRUE),
    .groups = "drop"
  )

# --- Correlations (continuous measures) ---
d %>%
  group_by(dataset) %>%
  summarise(
    cor_prof_opps = cor(final_proficiency, average_opportunities, use = "complete.obs")
  )

# --- Publication-ready plots ---

# Distribution of proficiency by strategy
ggplot(d, aes(strategy, final_proficiency, fill = strategy)) +
  geom_boxplot(outlier.shape = NA, alpha = 0.7) +
  facet_wrap(~dataset) +
  labs(y = "Final Proficiency", x = "Student Strategy") +
  theme_minimal(base_size = 15) +
  theme(axis.text.x = element_text(angle = 45, hjust = 1),
        legend.position = "none")

# Scatter with correlation line
ggplot(d, aes(average_opportunities, final_proficiency, color = strategy)) +
  geom_point(alpha = 0.4) +
  geom_smooth(method = "lm", se = FALSE) +
  facet_wrap(~dataset) +
  labs(x = "Average Opportunities per Skill", y = "Final Proficiency") +
  theme_minimal(base_size = 15)

# Guidance × strategy plot (like RQ2)
d %>%
  group_by(dataset, strategy, frontend) %>%
  summarise(mean_prof = mean(final_proficiency), .groups="drop") %>%
  ggplot(aes(frontend, mean_prof, fill = frontend)) +
  geom_col(width = 0.7) +
  facet_grid(dataset ~ strategy) +
  labs(x = "Guidance (Frontend)", y = "Mean Final Proficiency") +
  theme_minimal(base_size = 15) +
  theme(axis.text.x = element_text(angle = 45, hjust = 1))

library(tidyverse)

# Top 10 highest and lowest average_opportunities
top_bottom <- bind_rows(
  d %>%
    arrange(desc(average_opportunities)) %>%
    slice_head(n = 10) %>%
    mutate(rank = "Top 10"),
  d %>%
    arrange(average_opportunities) %>%
    slice_head(n = 10) %>%
    mutate(rank = "Bottom 10")
)

# Save as CSV
readr::write_csv(top_bottom, file.path("final-Routput", "top_bottom_average_opps.csv"))

# Pretty table view
top_bottom %>%
  select(dataset, strategy, frontend, algo, kc, average_opportunities, final_proficiency, rank)

