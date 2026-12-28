# 07b_export_figure2_fits.R - fitted trends shown in Figure 2. Run after sourcing 07_gt_its_revision.R in the same session.
ff <- do.call(rbind, lapply(c("allium", "glycine", "bauhinia"), function(s) {
  X <- design(); X$y <- df[[s]]/100
  mo <- suppressWarnings(glm(y ~ t + D + ta + s1 + c1 + s2 + c2, quasibinomial, X))
  Z <- X; Z[, c("s1", "c1", "s2", "c2")] <- 0; cf <- Z; cf$D <- 0; cf$ta <- 0
  data.frame(gt_column = s, date = df$date, y = df[[s]], trend = 100*predict(mo, Z, type = "response"), counter = 100*predict(mo, cf, type = "response")) }))
write.csv(ff, file.path(OUT, "fig2_fits.csv"), row.names = FALSE)
