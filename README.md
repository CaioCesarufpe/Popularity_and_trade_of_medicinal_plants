# Data and code: popularity and trade of RENISUS medicinal plants on the Brazilian internet

Repository accompanying the manuscript *"Exploring the popularity and trade of medicinal plants on the Brazilian internet"*
(Silva, Brito Junior and Albuquerque), submitted to *Acta Botanica Brasilica*. **Version 2.0.0 (revised manuscript).**

The study is an exploratory analysis of the 71 entries of the Brazilian National List of Medicinal Plants of Interest to the Unified
Health System (RENISUS, Ministério da Saúde 2009; 54 entries refer to a species and 17 to a genus), based on three public sources:

1. **Google Trends** monthly search popularity (Brazil, January 2004 to December 2023), analysed with interrupted time series
   around the publication of RENISUS (February 2009): fractional logit regression (main model) and 12 alternative specifications.
2. **Mercado Livre** product listings, collected by web scraping, manually filtered, recategorized, reviewed and deduplicated, and audited by title.
3. **ANVISA** medicines database (valid vs. non-valid registration per entry), consulted manually on 20 March 2024.

## What changed in version 2.0.0

- Final Mercado Livre database: 119,953 raw records, 15,166 after manual filtering, 15,121 after the exclusion rules, 14,928 after the review of
  products outside the focal group, **9,995 deduplicated listings** (9,074 distinct listing IDs), of which **7,012 (70.2%) have a title that names the entry**.
- New scripts: `04c0` (first pass, reproduces `ml_recategorized_en.csv`), `04f` (applies the decision table), `10` (comparison of the three sources),
  `11` (record-level trace). Updated: `08` (title audit) and `09` (figures 1, 3 and 4; TIFF, 170 mm, 400 dpi). New data: `ml_manual_decisions.csv`,
  `ml_brutos_unificados.csv`, `*_v2.csv`.
- Corresponding author: Ulysses Paulino de Albuquerque.

## Repository structure

```
.
|-- README.md
|-- LICENSE                                   MIT License (code)
|-- LICENSE-data.md                           CC BY 4.0 for the data created by the authors, and its scope
|-- CITATION.cff, .zenodo.json
|-- requirements_collection.txt               Python packages for script 04a
|-- Supplementary_Script_1_recategorization.md
|-- data/
|   |-- raw/                                  renisus_knowledge_graph_ids.csv (= Table S1), gtrends_monthly_raw.xlsx,
|   |                                         ANVISA_RESULTS.xlsx, ml_sheets/ (71 manually filtered spreadsheets)
|   `-- processed/                            ml_unified_listings.csv, ml_recategorized_en.csv, ml_recategorized_en_final.csv,
|                                             ml_recategorized_scientific_final.csv, ml_manual_decisions.csv,
|                                             ml_recategorized_scientific_final_v2.csv, ml_listings_final_deduplicated_v2.csv,
|                                             ml_brutos_unificados.csv (119,953 raw records; one malformed row not counted)
|-- scripts/                                  01 to 11 (see below)
|-- results/                                  tables produced by scripts 07, 08, 10 and 11
|-- figures/                                  Figure_1, Figure_3, Figure_4 (TIFF), Figure_S1
`-- docs/                                     PROVENANCE.md, DATA_DICTIONARY.md, SOFTWARE.md, Supplementary Methods S1, Tables S1 to S6
```

Category labels in the data keep the platform's Portuguese names in some files; "Jardim e Ar Livre" corresponds to *Garden and Outdoors*
in the manuscript. The decision table has one row per (source, ID, original category), 355 rows, and covers the 372 reviewed rows of the database.

## How to reproduce

Run all scripts from the repository root. Scripts 01, 02 and 04a collect data again from the web and are **not needed**: the collected data are in `data/`.

| Step | Script | Input | Output |
|---|---|---|---|
| 1 | `01_collect_entity_ids_gkgraphR.R` | Google API key | Knowledge Graph IDs |
| 2 | `02_collect_google_trends.R` | IDs, Google API key | `data/raw/gtrends_monthly_raw.xlsx` |
| 3 | `03_gt_its_ols_newey_west.R` | Google Trends series | original OLS model (submitted version) |
| 4a | `04a_collect_mercado_livre_colab.py` | Mercado Livre (via scraper) | one spreadsheet per search term |
| 4b | `04b_unify_ml_sheets.R` | `data/raw/ml_sheets/*.xlsx` | `ml_unified_listings.csv` (15,166 rows) |
| 4c0 | `04c0_first_pass_recategorization.R` | `ml_unified_listings.csv` | `outputs/first_pass/ml_recategorized_en.csv` (identical to the deposited file) |
| 4c | `04c_recategorize_listings.R` | `ml_recategorized_en.csv` | `ml_recategorized_en_final.csv` (Supplementary Script 1; Table S2) |
| 4d | `04d_scientific_name_detection_source_audit.R` | `ml_recategorized_en_final.csv` | `ml_recategorized_scientific_final.csv` (15,121 rows) |
| 4e | `04e_deduplicate_listings.R` | `ml_recategorized_scientific_final.csv` | table before the review (10,176 listings); check only |
| 4f | `04f_apply_manual_decisions.R` | `ml_recategorized_scientific_final.csv`, `ml_manual_decisions.csv` | `ml_recategorized_scientific_final_v2.csv` (14,928 rows), `ml_listings_final_deduplicated_v2.csv` (9,995 listings) |
| 7 | `07_gt_its_revision.R` (`REPO=. OUT=results`) | `gtrends_monthly_raw.xlsx` | `results/its_revision_*.csv` |
| 7b | `07b_export_figure2_fits.R` | idem | `results/fig2_fits.csv` |
| 8 | `python scripts/08_ml_title_audit.py . results results` | data/processed, ITS tables, ANVISA | `ml_record_flow.csv`, `ml_categories.csv`, `ml_nomenclature.csv`, `ml_listings_title_audit.csv`, `entries_three_dimensions.csv`, `ml_title_dictionary.csv` |
| 9 | `python scripts/09_revised_figures.py . results figures 1,2,3,4` | results tables | Figures 1 to 4 (TIFF, 170 mm, 400 dpi) |
| 10 | `python scripts/10_ml_anvisa_gt_comparison.py results/entries_three_dimensions.csv results/ml_listings_title_audit.csv results` | idem | `ml_anvisa_gt_tests.csv`, `ml_anvisa_gt_entry_counts.csv` |
| 11 | `python scripts/11_ml_recategorization_trace.py data/processed` | processed tables | `output/ml_pipeline_trace.xlsx` (copy in `results/`) |

Scripts 05 and 06 produced the figures of the submitted version and are kept for the record. The script of one recategorization step
(1,747 category changes between `ml_recategorized_en.csv` and `ml_recategorized_en_final.csv`) was not preserved; both tables are deposited and
script 11 traces each change.

**Software.** R 4.5.2 (R Core Team 2025), packages in `docs/SOFTWARE.md`; Python 3.13 with pandas 3.0 for the title audit (08); scripts 09 to 11 also use matplotlib, scipy and openpyxl; Python on Google Colab for 04a.
`gtrendsAPI` (Correia 2024) and `gkgraphR` (Correia 2020) are needed for steps 1-2. The Mercado Livre scraper (Brito 2026,
`Igor-Britoo/Mercado-Livre-Plants-Scraper`) is a third-party project with its own license and is not redistributed here.

**API key.** Steps 1-2 need a Google API key: copy `.Renviron.example` to `~/.Renviron` and fill in `GOOGLE_API_KEY`. The key is never stored in the code.

## Collection dates

| Source | Date |
|---|---|
| Google Trends | 16 March 2024 (series 2004-01 to 2023-12) |
| Mercado Livre (scraping) | 8 November 2024 (file timestamps of the raw spreadsheets) |
| Mercado Livre (manual filtering) | spreadsheets dated 5 January 2025 |
| ANVISA medicines database | 20 March 2024 (manual query; the portal has since changed) |
| RENISUS list | 2009 (Ministério da Saúde) |

## Known limitations

Details in [docs/PROVENANCE.md](docs/PROVENANCE.md).

- The first 50 results of each Mercado Livre search were not stored, and the number of results per search is limited to 1,000.
- The reason for each manual removal and the rounds of the title audit were not logged; one recategorization script was not preserved.
- The ANVISA query could not be repeated in the same way after the portal changed.
- Google Trends returns sampled data; a new collection can differ slightly. The series used in the study is provided.
- Mercado Livre content (titles, IDs, links, prices) belongs to the platform and sellers; it is provided only for reproducibility.

## License

Code: MIT License (`LICENSE`). Data created by the authors: CC BY 4.0 (`LICENSE-data.md`). Third-party content is not covered.

## How to cite

Cite this repository using `CITATION.cff` and the article.

## Contact

Ulysses Paulino de Albuquerque (corresponding author), ORCID [0000-0002-8131-8429](https://orcid.org/0000-0002-8131-8429): upa677@hotmail.com
