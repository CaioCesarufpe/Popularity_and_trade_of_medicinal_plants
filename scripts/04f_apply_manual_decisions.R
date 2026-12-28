# =============================================================================
# 04f_apply_manual_decisions.R
# Purpose : apply the manual decisions (exclusions and category changes) recorded in
#           ml_manual_decisions.csv to the table produced by step 04d, and write the final
#           analytical tables used in the revised manuscript.
# Input   : data/processed/ml_recategorized_scientific_final.csv   (15,121 rows)
#           data/processed/ml_manual_decisions.csv                  (one row per source, ID, original category)
# Output  : data/processed/ml_recategorized_scientific_final_v2.csv (expected: 14,928 rows)
#           data/processed/ml_listings_final_deduplicated_v2.csv    (expected: 9,995 unique listings)
# Run from the repository root.
# =============================================================================
library(readr)
library(dplyr)

base <- read_csv(file.path("data", "processed", "ml_recategorized_scientific_final.csv"),
                 col_types = cols(.default = "c"), show_col_types = FALSE)
dec  <- read_csv(file.path("data", "processed", "ml_manual_decisions.csv"),
                 col_types = cols(.default = "c"), show_col_types = FALSE) %>%
  distinct(source, ID, CATEGORY_raw, action, new_category)

stopifnot(!any(duplicated(dec[, c("source", "ID", "CATEGORY_raw")])))

out <- base %>%
  left_join(dec, by = c("source", "ID", "CATEGORY_raw")) %>%
  filter(is.na(action) | action != "exclude") %>%
  mutate(CATEGORY_final = if_else(!is.na(action) & action == "change", new_category, CATEGORY_final)) %>%
  select(-action, -new_category)

dedup <- out %>% distinct(source, ID, .keep_all = TRUE)

cat("Rows before decisions:", nrow(base), "\n")
cat("Rows after decisions :", nrow(out), "(expected 14,928)\n")
cat("Unique (source, ID)  :", nrow(dedup), "(expected 9,995)\n")

write_csv(out,   file.path("data", "processed", "ml_recategorized_scientific_final_v2.csv"))
write_csv(dedup, file.path("data", "processed", "ml_listings_final_deduplicated_v2.csv"))
