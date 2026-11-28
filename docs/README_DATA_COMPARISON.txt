CISC7204 TEAM 05 - DATA COMPARISON README
=========================================

Prepared: 2 November 2026
Purpose: plain-text record of where the current project data came from and
how it differs from the data used in the earlier proposal draft.

This file is intentionally plain text. It contains no Markdown tables.


1. WHERE THE CURRENT DATA WERE DOWNLOADED
-----------------------------------------

DfT STATS19 collisions, last five years (2021-2025)
  URL:
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-last-5-years.csv
  Local file:
  CISC7204_Team05_Project/data/raw/dft_collisions_last_5_years.csv
  Size: 97,669,586 bytes
  SHA-256: 06A03C0E5504175E23ED98E3E0B4767AC61D396C073405A1BDDAB9339C18F948

DfT Road Safety Open Data Guide 2025 (code book)
  URL:
  https://assets.publishing.service.gov.uk/media/6ab2a71d997a4b2950cced58/dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx
  Local file:
  CISC7204_Team05_Project/data/raw/dft_data_guide_2025.xlsx
  Size: 85,112 bytes
  SHA-256: 51B08606EF3DAD1AE5D4C8726241B022FC8E4BBDC910EF0E5CC2FB92B054FC12

ONS LSOA population density, mid-2022 revised to mid-2024
  Landing page:
  https://www.ons.gov.uk/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity
  Direct file:
  https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity/mid2022revisednov2025tomid2024/sapelsoapopulationdensity20222024.xlsx
  Local file:
  CISC7204_Team05_Project/data/raw/ons_lsoa_density_mid2024.xlsx
  Size: 3,774,920 bytes
  SHA-256: 9D99482C3BB1A9435C92EDA96613D8B6303E01641767D5CC3D2200E2D7B9A5AD

ONS LSOA 2011 to LSOA 2021 to LAD 2022 best-fit lookup
  ArcGIS service:
  https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LSOA11_LSOA21_LAD22_EW_LU_v2/FeatureServer/0
  Local file:
  CISC7204_Team05_Project/data/raw/ons_lsoa11_lsoa21_best_fit.csv
  Size: 2,653,270 bytes
  SHA-256: A6A323F20C775FB97D3F25F01173FC9359B97C2170BE0682F3AD510CD1C176E3

ONS LSOA 2011 population density, mid-2020 (validation only)
  URL:
  https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/lowersuperoutputareapopulationdensity/mid2020sape23dt11/sape23dt11mid2020lsoapopulationdensity.xlsx
  Local file:
  CISC7204_Team05_Project/data/raw/ons_lsoa_density_mid2020_2011lsoa.xlsx
  Size: 2,079,357 bytes
  SHA-256: F58343D5E6FD57C4DF047E5AC663D41768BF37579D58203611D32137685CD0FD

All files were downloaded on 2 November 2026. Full URLs, sizes and hashes
are recorded in:
  CISC7204_Team05_Project/data/raw/download_manifest.json


2. OLD DfT COLLISION DATA VS NEW DfT COLLISION DATA
---------------------------------------------------

Old file used in the earlier individual/pair proposal:
  assignment01/Proposal/data/road_safety/dft-collision-last-5-years.csv
  Size: 97,669,586 bytes
  SHA-256: 8CE3F1290EA4830C041DDD737B543FB06B8667215208A101B4432005386072EC

New file:
  CISC7204_Team05_Project/data/raw/dft_collisions_last_5_years.csv
  Size: 97,669,586 bytes
  SHA-256: 06A03C0E5504175E23ED98E3E0B4767AC61D396C073405A1BDDAB9339C18F948

Important finding:

  The two files have the same 513,801 rows and the same 44 columns.
  After sorting/aligning by collision_index, all 43 non-key fields are
  identical. There is no evidence that any collision record or field value
  changed.

  The SHA-256 differs only because the row order differs. The old file
  starts with 2025 records; the new file starts with 2024 records. This is
  a server-side regeneration/order change, not a data update.

  Therefore the "new" DfT collision download does not add new information.
  It is the same official data in a different row order.

Year counts (identical in both files):
  2021: 101,087
  2022: 106,004
  2023: 104,258
  2024: 100,927
  2025: 101,525


3. OLD DfT DATA GUIDE VS NEW DfT DATA GUIDE
-------------------------------------------

Old guide:
  assignment01/Proposal/data/road_safety/data-guide-2025.xlsx
  Size: 81,378 bytes
  SHA-256: 5EE0D473E212ED50B2723AE52FEEDA86487861ED6A5A627B900F7B93C9BBF6B6

New guide:
  CISC7204_Team05_Project/data/raw/dft_data_guide_2025.xlsx
  Size: 85,112 bytes
  SHA-256: 51B08606EF3DAD1AE5D4C8726241B022FC8E4BBDC910EF0E5CC2FB92B054FC12

Difference:

  The new guide adds four code-list rows:
    vehicle_type 33  Personal powered transporter
    casualty_type 23 Personal Powered Transporter
    escooter_flag 1  Casualty was using an e-scooter
    escooter_flag 0  Casualty was not using an e-scooter

  These are vehicle/casualty fields, not collision-level fields. They do
  not change the coding of collision_severity, road_surface_conditions,
  weather_conditions or lsoa_of_accident_location used in this project.

  The 2024_code_list sheet remains the authority for the fields used here.
  The new guide also documents the England-and-Wales-only LSOA field and
  the collision_injury_based flag.


4. WHAT ACTUALLY CHANGED IN THE PROJECT DATA PLAN
-------------------------------------------------

The real improvement is not the DfT collision file. It is the population
density and geography harmonisation:

Old draft:
  - ONS "Census 2021" density link, described generically.
  - NRS Scotland Census 2022 population estimates for Scottish data zones.
  - ONS Open Geography boundary polygons.
  - A point-in-polygon join from collision coordinates to boundaries.
  - Environment Agency rainfall API as an independent check.

New plan:
  - ONS LSOA 2021 population density, mid-2024 edition, 35,672 LSOAs.
  - ONS LSOA 2011 to LSOA 2021 best-fit lookup, 34,753 LSOA11 rows.
  - Density analysis restricted to England and Wales, because the DfT LSOA
    field is populated only there.
  - Scotland kept in the Great Britain surface analysis, but excluded from
    the density analysis. No NRS data zones and no Scottish boundary join.
  - Rainfall measured by STATS19 weather_conditions (rain vs fine); EA
    gauges are optional external validation only.
  - No ONS boundary polygons in the core data; they are only needed for a
    map. The ONS density table already includes LAD 2023 code/name, so a
    local-authority MAUP check does not need boundary files.
  - No geopandas point-in-polygon join in the core pipeline.

Why this is better:
  - It removes a large, slow spatial join that was not needed.
  - It gives 100% density coverage for valid England and Wales LSOA rows.
  - It correctly handles the LSOA 2011/2021 vintage change.
  - It avoids mixing Census 2021 (England and Wales) with Census 2022
    (Scotland) in the same density exposure.
  - It keeps the four-week project feasible.


5. THE LSOA VINTAGE PROBLEM AND HOW IT WAS SOLVED
-------------------------------------------------

The DfT data guide says lsoa_of_accident_location is England and Wales
only. It does not say which LSOA vintage is used.

Empirical check:
  - 2021-2023 collision rows use LSOA 2011 codes.
  - 2024-2025 collision rows use LSOA 2021 codes.
  - The union of the ONS 2011 and 2021 LSOA code lists covers 100% of the
    collision LSOA codes, but neither list alone does.
  - A direct join of all years to the ONS 2021 density table matches only
    472,757 of 493,214 valid England and Wales rows (95.85%).
  - Using the ONS 2011-to-2021 best-fit lookup gives 493,214 of 493,214
    (100%) density coverage for valid England and Wales LSOA rows.

Validation of the harmonisation:
  For 299,037 rows from 2021-2023, compare the original 2011 LSOA density
  with the mapped 2021 LSOA density:
    Spearman correlation: 0.9878
    Exact quartile agreement: 92.44%
    Agreement within one quartile: 99.69%
    KSI by quartile (2011 density):  28.85, 22.78, 21.19, 17.52 percent
    KSI by quartile (2021 density):  28.86, 22.88, 21.15, 17.46 percent

  The mapping does not materially change the density stratification.


6. FINAL ANALYSIS DATASET
-------------------------

All collisions:
  513,801 rows
  44 raw fields, 36 columns in the processed table

GB surface sample:
  503,553 collisions (10,248 rows with surface -1/9 excluded)

England and Wales with density:
  493,214 collisions

Surface x density model sample:
  482,971 collisions (surface valid and density valid)

Scotland:
  20,530 collisions, surface analysis only, no density

Density quartiles:
  Defined over 35,672 LSOAs, 8,918 LSOAs per quartile.
  Median density by quartile:
    Q1 lowest:  283.99 people per sq km
    Q2:       2,440.84
    Q3:       4,694.79
    Q4 highest: 8,689.87

Preliminary KSI shares by density quartile:
  Q1 lowest:  28.40%
  Q2:         23.09%
  Q3:         21.91%
  Q4 highest: 18.75%

Preliminary dry vs wet/damp KSI gap (wet minus dry):
  Q1 lowest:  -1.47 percentage points
  Q2:         +0.89
  Q3:         +1.84
  Q4 highest: +0.31

  The surface gap is not monotonic across density quartiles. The proposal
  should therefore ask whether the gap VARIES with density, not whether it
  is larger in denser areas.


7. WEATHER CODE CHECK
---------------------

Using the 2024 code list:
  weather_conditions 1 = fine no high winds: 85.62% dry surface
  weather_conditions 2 = raining no high winds: 95.76% wet/damp surface
  weather_conditions 3 = snowing: 46.90% snow, 22.67% frost/ice
  weather_conditions 5 = raining + high winds: 93.87% wet/damp surface

Clean rain vs fine comparison (codes 1 vs 2/5 only):
  Fine no wind: 413,632 collisions, KSI 24.738%, fatal 1.521%
  Rain:          61,007 collisions, KSI 24.241%, fatal 1.477%

This is the definition-sensitivity hook: by surface, wet/damp is more
severe than dry (KSI 25.356% vs 24.287%); by weather, rain is slightly
less severe than fine. Report both definitions and explain why they are
not interchangeable.


8. INJURY-BASED REPORTING FLAG
-------------------------------

collision_injury_based is not missing:
  0 = severity reporting: 204,752 collisions
  1 = injury-code reporting: 309,049 collisions

KSI share differs strongly:
  flag 0: about 18.6-21.4% across years
  flag 1: about 26.5-28.5% across years

The flag must be a covariate and a robustness check. Do not interpret the
2021-2025 rise in KSI share as a real safety trend without this adjustment.


9. FILES AND REPRODUCTION
-------------------------

Final processed data:
  CISC7204_Team05_Project/data/processed/collisions_analysis.csv
  CISC7204_Team05_Project/data/processed/lsoa_density_2021.csv

Data dictionary:
  CISC7204_Team05_Project/data/DATA_DICTIONARY.md

Validation report:
  CISC7204_Team05_Project/data/processed/validation_report.md

Data decision report:
  CISC7204_Team05_Project/notes/05_DATA_DECISION.md

Data package (processed data + docs, about 26 MB):
  CISC7204_Team05_Project/output/CISC7204_Team05_DataPackage.zip

Preliminary figure:
  CISC7204_Team05_Project/output/fig_preliminary_surface_by_density.png

Scripts (run with the CSP interpreter):
  tools/fetch_data.py       download DfT + ONS density + validation workbook
  tools/fetch_lookup.py     download ONS 2011-to-2021 lookup
  tools/update_manifest.py  write URLs, sizes and SHA-256 hashes
  tools/build_dataset.py    build the harmonised analysis table
  tools/validate_data.py    produce validation tables and report
  tools/final_check.py      run 25 integrity checks

Reproduction order:
  1. python tools/fetch_data.py
  2. python tools/fetch_lookup.py
  3. python tools/update_manifest.py
  4. python tools/build_dataset.py
  5. python tools/validate_data.py
  6. python tools/final_check.py


10. BOTTOM LINE
---------------

The DfT collision download is content-identical to the old file; only row
order changed. The substantive improvement is the ONS mid-2024 LSOA density
plus the ONS 2011-to-2021 best-fit lookup, which replaces the old
point-in-polygon/NRS Scotland plan and gives full density coverage for
England and Wales. Scotland remains in the GB surface analysis only.
