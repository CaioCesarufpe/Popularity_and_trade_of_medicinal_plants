# Data dictionary: additions in version 2.0.0

Append to `docs/DATA_DICTIONARY.md`.

| File | Content |
|---|---|
| `data/processed/ml_brutos_unificados.csv` | 119,953 raw records returned by the scraper, before manual filtering (one malformed row not counted). |
| `data/processed/ml_manual_decisions.csv` | Decision table of the review of products outside the focal group: `source` (species label), `ID` (listing), `CATEGORY_raw` (original category), `TITLE_example`, `category_before_decision`, `action` (`exclude`, `change`, `keep`), `new_category`, `reason_group`, `reason`, `decision_origin`. One row per source, ID and original category (355 rows; 372 database rows). |
| `data/processed/ml_recategorized_scientific_final_v2.csv` | Table after the review (14,928 rows); same columns as `ml_recategorized_scientific_final.csv`. |
| `data/processed/ml_listings_final_deduplicated_v2.csv` | Analytical database: 9,995 listings, first row of each (source, ID) pair. |
| `results/ml_record_flow.csv` | Number of records at each step (step, n). |
| `results/ml_categories.csv` | Listings per final category: all (`all`) and title-verified (`named`). "Jardim e Ar Livre" = Garden and Outdoors. |
| `results/ml_nomenclature.csv` | Listings by type of scientific name found in the title (`scientific_name_in_title`; `all` and title-verified `named`). |
| `results/ml_listings_title_audit.csv` | One row per listing of the analytical database: `source`, `ID`, `TITLE`, `CATEGORY_final`, `SCIENTIFIC_MATCH_TYPE` and `named` (whether the title names the assigned entry). |
| `results/entries_three_dimensions.csv` | One row per RENISUS entry: label, `records` (deduplicated), `records_named` (title-verified), `anvisa` status (`V`, `C/V`, `C` or none), rows after manual filtering, and the Google Trends eligibility and result (`status`, `slope_change`, `q`, `trend_change`). |
| `results/ml_title_dictionary.csv` | Dictionary of expressions used in the title audit (Table S3). |
| `results/ml_anvisa_gt_tests.csv`, `results/ml_anvisa_gt_entry_counts.csv` | Fisher and Mann-Whitney comparisons among the three sources and the counts behind them. |
| `results/ml_pipeline_trace.xlsx` | Record-level trace of the recategorization steps (basis of Tables S11 and S12). |
| `results/its_revision_*.csv`, `results/fig2_fits.csv` | Outputs of the revised time series analysis (07, 07b). |
