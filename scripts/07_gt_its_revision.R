# =============================================================================
# 07_gt_its_revision.R   (revision of 03_gt_its_ols_newey_west.R)
# Purpose : interrupted time series of Google Trends indices for RENISUS entries, revised after review.
#   Main model : fractional logit (quasi-binomial, logit link) for the 0-100 index rescaled to 0-1
#                logit(E[y]) = b0 + b1*t + b2*D + b3*(t - 62)*D + annual + semi-annual harmonics
#                t = month index 1-240; D = 1 from month 62 (February 2009); b3 = change in slope
#   Inference  : Newey-West covariance, lag 4 = floor(4*(240/100)^(2/9)); Benjamini-Hochberg q < 0.05
#   Eligibility: index above zero in at least half (31 of 61) of the pre-February 2009 months
#   Robustness : lags 3, 6, 12, 24 and automatic; beta regression; OLS; no seasonality; symmetric window;
#                pre-pandemic window; Google Trends platform changes (2011, 2016, 2022); placebo break dates
# Input   : data/raw/gtrends_monthly_raw.xlsx        Output: data/processed/its_revision_*.csv
# Run from the repository root (or set REPO and OUT).
# =============================================================================
library(readxl); library(sandwich); library(lmtest); library(betareg)
REPO <- Sys.getenv("REPO", "."); OUT <- Sys.getenv("OUT", file.path(REPO, "data", "processed"))
dir.create(OUT, recursive = TRUE, showWarnings = FALSE)
df <- as.data.frame(read_excel(file.path(REPO, "data", "raw", "gtrends_monthly_raw.xlsx")))
df$date <- as.Date(df$date); sp <- setdiff(names(df), "date"); n <- nrow(df); m <- seq_len(n)
BR <- which(df$date == as.Date("2009-02-01")); stopifnot(BR == 62, n == 240)

design <- function(br = BR) data.frame(
  t = m, D = as.numeric(m >= br), ta = ifelse(m >= br, m - br, 0),
  s1 = sin(2*pi*m/12), c1 = cos(2*pi*m/12), s2 = sin(4*pi*m/12), c2 = cos(4*pi*m/12),
  g11 = as.numeric(df$date >= as.Date("2011-01-01")), g16 = as.numeric(df$date >= as.Date("2016-01-01")),
  g22 = as.numeric(df$date >= as.Date("2022-01-01")))

fit_one <- function(s, family = "flogit", season = TRUE, lag = 4, keep = rep(TRUE, n), br = BR, platform = FALSE) {
  X <- design(br); X$y <- as.numeric(df[[s]]); X <- X[keep & !is.na(X$y), ]
  f <- "y ~ t + D + ta"
  if (season)   f <- paste(f, "+ s1 + c1 + s2 + c2")
  if (platform) f <- paste(f, "+ g11 + g16 + g22")
  f <- as.formula(f)
  if (family == "ols")    mod <- lm(f, X)
  if (family == "flogit") { X$y <- X$y/100; mod <- suppressWarnings(glm(f, quasibinomial("logit"), X, control = glm.control(maxit = 200))) }
  if (family == "beta")   { N <- nrow(X); X$y <- ((X$y/100)*(N - 1) + 0.5)/N; mod <- betareg(f, data = X, link = "logit") }
  V <- if (identical(lag, "auto")) NeweyWest(mod, prewhite = FALSE) else NeweyWest(mod, lag = lag, prewhite = FALSE)
  b <- coef(mod); dfr <- nrow(X) - length(b)
  se <- sqrt(V["ta","ta"]); se_pre <- sqrt(V["t","t"]); se_post <- sqrt(V["ta","ta"] + V["t","t"] + 2*V["ta","t"])
  P <- function(z) unname(2*pt(-abs(z), dfr)); q975 <- qt(0.975, dfr)
  data.frame(gt_column = s, slope_pre = b[["t"]], p_pre = P(b[["t"]]/se_pre), slope_change = b[["ta"]], se = se,
             lo = b[["ta"]] - q975*se, hi = b[["ta"]] + q975*se, p = P(b[["ta"]]/se),
             slope_post = b[["t"]] + b[["ta"]], p_post = P((b[["t"]] + b[["ta"]])/se_post), n_months = nrow(X))
}
run <- function(set, ...) { r <- do.call(rbind, lapply(set, fit_one, ...)); r$q <- p.adjust(r$p, "BH"); r$q_post <- p.adjust(r$p_post, "BH"); r }

pre_nz  <- sapply(sp, function(s) sum(df[[s]][m <  BR] > 0, na.rm = TRUE))
post_nz <- sapply(sp, function(s) sum(df[[s]][m >= BR] > 0, na.rm = TRUE))
flat <- sapply(sp, function(s) var(df[[s]], na.rm = TRUE) == 0)
status <- ifelse(flat, "no variation", ifelse(pre_nz == 0, "no signal before 2009", ifelse(pre_nz < 31, "insufficient signal before 2009", "eligible")))
E <- sp[status == "eligible"]
k14 <- df$date < as.Date("2014-03-01"); k20 <- df$date < as.Date("2020-03-01")

specs <- list(main = run(E), lag3 = run(E, lag = 3), lag6 = run(E, lag = 6), lag12 = run(E, lag = 12), lag24 = run(E, lag = 24),
  lag_auto = run(E, lag = "auto"), beta = run(E, family = "beta"), ols = run(E, family = "ols"),
  ols_original = run(E, family = "ols", season = FALSE), no_season = run(E, season = FALSE),
  symmetric = run(E, keep = k14), pre_pandemic = run(E, keep = k20), platform = run(E, platform = TRUE))
sig <- sapply(specs, function(r) ifelse(r$q < 0.05, sign(r$slope_change), 0)); rownames(sig) <- E
main <- specs$main; main$agree <- rowSums(sig == sig[, "main"] & sig[, "main"] != 0); main$opposite <- rowSums(sig == -sig[, "main"] & sig[, "main"] != 0)
# original specification for all series with variation
orig <- run(sp[!flat], family = "ols", season = FALSE)
orig$status <- status[orig$gt_column]; orig$pre_nonzero <- pre_nz[orig$gt_column]; orig$post_nonzero <- post_nz[orig$gt_column]
# placebo break dates, 24 or more months on each side
brs <- 25:216
pl <- do.call(rbind, lapply(brs, function(b) { r <- run(E, br = b); data.frame(month = b, date = df$date[b], n_bh = sum(r$q < .05), n_pos = sum(r$q < .05 & r$slope_change > 0), n_neg = sum(r$q < .05 & r$slope_change < 0)) }))
summ <- do.call(rbind, lapply(names(specs), function(k) { r <- specs[[k]]; data.frame(specification = k, entries = nrow(r), p05 = sum(r$p < .05), bh = sum(r$q < .05), bh_pos = sum(r$q < .05 & r$slope_change > 0), bh_neg = sum(r$q < .05 & r$slope_change < 0)) }))
e12 <- run(sp[!flat & pre_nz >= 12]); summ <- rbind(summ, data.frame(specification = "eligibility_12_months", entries = nrow(e12), p05 = sum(e12$p < .05), bh = sum(e12$q < .05), bh_pos = sum(e12$q < .05 & e12$slope_change > 0), bh_neg = sum(e12$q < .05 & e12$slope_change < 0)))
write.csv(main, file.path(OUT, "its_revision_main.csv"), row.names = FALSE)
write.csv(data.frame(gt_column = E, sig), file.path(OUT, "its_revision_direction_by_specification.csv"), row.names = FALSE)
write.csv(summ, file.path(OUT, "its_revision_summary.csv"), row.names = FALSE)
write.csv(orig, file.path(OUT, "its_original_model_all_series.csv"), row.names = FALSE)
write.csv(pl, file.path(OUT, "its_revision_placebo_breaks.csv"), row.names = FALSE)
write.csv(data.frame(gt_column = sp, pre_nonzero = pre_nz, post_nonzero = post_nz, status = status), file.path(OUT, "its_revision_eligibility.csv"), row.names = FALSE)
writeLines(capture.output(sessionInfo()), file.path(OUT, "sessionInfo_07_its_revision.txt"))

