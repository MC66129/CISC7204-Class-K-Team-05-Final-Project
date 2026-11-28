# Data Sets — CISC7204 Team 05

All files are included in the final archive under `data/`. The full URL, licence, size and SHA-256 of each raw file are in `data/raw/download_manifest.json`.

---

## 1. Raw data (`data/raw/`)

### `dft_collisions_last_5_years.csv`

- **Source:** Department for Transport, Road Safety Open Data (STATS19).
- **URL:** https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-last-5-years.csv
- **Size:** 97,669,586 bytes.
- **Rows:** 513,801 collisions.
- **Columns:** 44.
- **Coverage:** Great Britain, 2021–2025, personal-injury collisions reported to the police.
- **Role:** primary outcome (severity), surface/weather exposure, road-environment covariates and LSOA.
- **Licence:** Open Government Licence v3.0.

### `dft_data_guide_2025.xlsx`

- **Source:** Department for Transport.
- **URL:** https://assets.publishing.service.gov.uk/media/6ab2a71d997a4b2950cced58/dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx
- **Size:** 85,112 bytes.
- **Role:** code book for severity, surface, weather, LSOA and injury-based reporting.
- **Licence:** Open Government Licence v3.0.

### `ons_lsoa_density_mid2024.xlsx`

- **Source:** Office for National Statistics, LSOA population density.
- **URL:** https://www.ons.gov.uk/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity
- **Size:** 3,774,920 bytes.
- **Rows:** 35,672 LSOAs.
- **Coverage:** England and Wales.
- **Role:** usual resident population density (persons per sq km), mid-2022 revised to mid-2024; includes LAD 2023 code/name.
- **Licence:** Open Government Licence v3.0.

### `ons_lsoa11_lsoa21_best_fit.csv`

- **Source:** ONS Open Geography Portal.
- **URL:** https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_LSOA21_LAD22_EW_LU_v2/FeatureServer/0
- **Size:** 2,653,270 bytes.
- **Rows:** 34,753 LSOA11 records.
- **Role:** maps 2011 LSOA codes to 2021 LSOA codes; required because the DfT field changes vintage.
- **Licence:** Open Government Licence v3.0.

### `ons_lsoa_density_mid2020_2011lsoa.xlsx`

- **Source:** ONS.
- **URL:** https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity/mid2020sape23dt11/sape23dt11mid2020lsoapopulationdensity.xlsx
- **Size:** 2,079,357 bytes.
- **Rows:** 34,753 LSOAs.
- **Role:** validation only — compares 2011 density with the harmonised 2021 density for 2021–2023 collisions.
- **Licence:** Open Government Licence v3.0.

---

## 2. Processed data (`data/processed/`)

### `collisions_analysis.csv`

- **Rows:** 513,801.
- **Columns:** 36.
- **Unit:** one reported collision.
- **Contents:** raw identifiers, harmonised LSOA21, density and density quartile, KSI/fatal outcomes, surface/weather categories, covariates, and analysis flags.
- **Use:** the only input required by the analysis notebook and `analysis/run_analysis.py`.

### `lsoa_density_2021.csv`

- **Rows:** 35,672.
- **Contents:** LSOA21 code/name, LAD 2023 code/name, area, population, density and area-level density quartile.
- **Use:** LAD-level density construction and MAUP sensitivity.

### Supporting validation files

- `validation_report.md` — human-readable data checks.
- `validation_checks.json` — machine-readable checks.
- `data_quality_report.json` — build summary.
- `weather_surface_crosstab.csv` — weather code vs surface check.
- `rain_vs_fine.csv` — clean rain vs fine comparison.
- `severity_by_injury_based.csv` — reporting-system check.
- `surface_by_density.csv` — preliminary surface × density table.
- `density_validation.csv` — 2011 vs 2021 density validation.
- `analysis_flow.csv` — row accounting.

---

## 3. What is not included

- The ONS boundary polygons are not included: the core join uses LSOA codes, not point-in-polygon. Boundaries are only needed for a map.
- No traffic-volume/vehicle-kilometre dataset is included: the research question is severity composition among collisions, not collision risk per vehicle-kilometre.
- No NRS Scotland data-zone data are included: Scotland is surface-only because the DfT LSOA field is empty there.

---

## 4. Quick data checks

- 513,801 unique collision IDs; no duplicates.
- Years: 2021: 101,087; 2022: 106,004; 2023: 104,258; 2024: 100,927; 2025: 101,525.
- E&W density join: 493,214 / 493,214 valid LSOA rows = 100%.
- Surface-valid density sample: 482,971.
- Density quartiles: 8,918 LSOAs each.
- Data integrity checks: 25/25 passed (`tools/final_check.py`).
