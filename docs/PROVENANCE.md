# Provenance and known limitations (version 2.0.0)

## Data pipeline and counts

| Stage | Rows | Distinct (label, listing ID) pairs | Evidence |
|---|---|---|---|
| Raw records returned by the scraper (71 spreadsheets) | 119,953 | 85,650 | `data/processed/ml_brutos_unificados.csv`; file dates 8 Nov 2024 |
| After manual filtering (unified table) | 15,166 | 10,205 | `ml_unified_listings.csv`; 71 spreadsheets in `data/raw/ml_sheets/` dated 5 Jan 2025; 64 labels with records, 7 spreadsheets empty |
| After keyword exclusion rules (45 rows) | 15,121 | 10,176 | `ml_recategorized_scientific_final.csv`; Supplementary Script 1 |
| After review of products outside the focal group (193 excluded; 38 reclassified; 141 kept) | 14,928 | 9,995 | `ml_manual_decisions.csv`, `04f_apply_manual_decisions.R`, `ml_recategorized_scientific_final_v2.csv` |
| Analytical database (first row of each label-ID pair) | 9,995 | 9,995 (9,074 distinct IDs; 62 labels) | `ml_listings_final_deduplicated_v2.csv` |
| Title-verified records | 7,012 (70.2%) | 52 entries | `results/ml_listings_title_audit.csv` (script 08) |

Nine of the 71 entries have no record in the analytical database: seven had empty spreadsheets, and two (*Eleutherine plicata*, *Orbignya speciosa*)
lost all their records in the review. Each decision of the review is in `ml_manual_decisions.csv` (one row per source, ID and original category;
355 rows covering 372 reviewed database rows). The label of a spreadsheet identifies the entry; it was not a search term.

## Collection dates

Google Trends: 16 March 2024. ANVISA: 20 March 2024. Mercado Livre scraping: 8 November 2024 (from file timestamps). Manual filtering: 5 January 2025.

## ANVISA query

Manual, one entry at a time, in the Advanced Search of the ANVISA medicines page, in the field "active ingredient", with the updated scientific name and
author abbreviation of each species. For the 17 genus entries the species cited in the list were searched; the entry counts as registered if at least
one had a valid registration. Common names and synonyms were not searched. The portal has since changed and the search cannot be repeated in the same way.

## Duplicated listings

The unified table has 4,961 repeated (label, ID) rows before any recategorization. Most repeated listings carry different original Mercado Livre categories,
so the same listing was retrieved by searches in more than one category (inferred from the data, not from scraper logs). 305 deduplicated listings (3.1%) had
appeared in more than one category; keeping the last occurrence instead of the first changes the share of Tea by less than 0.1 percentage point.

## Lost, not logged or reconstructed

- The first-pass recategorization script was reconstructed as `04c0` and reproduces `ml_recategorized_en.csv` exactly.
- The script of the step that changed 1,747 category assignments between `ml_recategorized_en.csv` and `ml_recategorized_en_final.csv` was not preserved; both
  tables are deposited, and `11_ml_recategorization_trace.py` traces each change (Tables S11 and S12 of the Supplementary Material).
- The criterion of each manual removal during filtering, and the rounds and changes of the taxonomic audit and consolidation, were not logged.
- The original script of Figs. 5A-C of the submitted version was lost; `06_time_series_figures.R` reuses the Fig. 1 script.
- The scraper reads the first page of each search only to obtain the total, so the first 50 results of each search were not stored; searches with 50 results or
  fewer return nothing. Rarely offered entries are therefore underestimated.

## Title audit

Each of the 9,995 titles was compared with a dictionary of common names, synonyms and scientific names of the entry to which it was assigned
(`results/ml_title_dictionary.csv`, Table S3). A title that names the plant does not prove the botanical identity of the product. Titles are the only text audited.

## Independent check of the time-series results

The submitted ITS results were recomputed independently in Python (statsmodels; OLS with Newey-West lag 4): 68 analysed series, 35 with a significant change
(30 positive, 5 negative), trend coefficients equal to those of the submitted manuscript. The R scripts were not executed in that check. The revised analysis
(`07_gt_its_revision.R`) has its outputs deposited in `results/`.

## Other notes

- RENISUS scientific names follow the 2009 list, which includes names that are now outdated; see Methods and Table S1.
- Mercado Livre listings are public; the tables contain no seller personal data. Platform terms apply to the listing content.
