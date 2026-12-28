
library(dplyr)
library(stringr)
library(readr)
library(stringi)

infile <- file.path("data", "processed", "ml_unified_listings.csv")
outdir <- file.path("outputs", "first_pass")   # reproduced files; compare with data/processed/ml_recategorized_en.csv
dir.create(outdir, showWarnings = FALSE, recursive = TRUE)

base <- read_csv(infile, show_col_types = FALSE) %>%
  mutate(
    CATEGORY_raw = as.character(CATEGORY),
    TITLE_norm = str_to_lower(stri_trans_general(TITLE, "Latin-ASCII")),
    CATEGORY_en = case_when(
      CATEGORY_raw == "Cha" ~ "Tea",
      CATEGORY_raw == "Saude" ~ "Health",
      CATEGORY_raw == "Plantas" ~ "Plants",
      CATEGORY_raw == "Sementes" ~ "Seeds",
      CATEGORY_raw == "Suplementos Alimentares" ~ "Dietary Supplements",
      CATEGORY_raw == "Sem Categoria" ~ "Uncategorized",
      CATEGORY_raw == "Gengibre" ~ "Ginger",
      CATEGORY_raw == "Especiarias" ~ "Spices",
      CATEGORY_raw == "Sementes Agricolas" ~ "Agricultural Seeds",
      TRUE ~ CATEGORY_raw
    )
  )

recat_from_title <- function(title_norm) {
  case_when(
    str_detect(title_norm, "kombucha") ~ "Nutraceuticals",
    str_detect(title_norm, "detox|diuret|termogen|digest|imun|emagre|desinch|pos refei|p[oó]s refei|energia") ~ "Tea",
    str_detect(title_norm, "cha|infus|sache|soluvel|soluble|oolong|matcha|verde|mate|chimarrao|chimarr") ~ "Tea",
    TRUE ~ NA_character_
  )
}

base2 <- base %>%
  mutate(
    recat_suggested = recat_from_title(TITLE_norm),
    CATEGORY_final = case_when(
      CATEGORY_raw %in% c("Sem Categoria", "Gengibre") & !is.na(recat_suggested) ~ recat_suggested,
      CATEGORY_raw %in% c("Sem Categoria", "Gengibre") & is.na(recat_suggested) ~ "To Review",
      TRUE ~ CATEGORY_en
    )
  ) %>%
  select(-recat_suggested)

write_csv(base2, file.path(outdir, "ml_recategorized_en.csv"))
write_csv(base2 %>% count(CATEGORY_final, sort = TRUE), file.path(outdir, "ml_category_summary_en.csv"))
write_csv(base2 %>% filter(CATEGORY_raw %in% c("Sem Categoria", "Gengibre")) %>% select(ID, TITLE, CATEGORY_raw, CATEGORY_final, TITLE_norm), file.path(outdir, "ml_recat_only_uncat_gengibre.csv"))

message("Saved files in: ", outdir)
