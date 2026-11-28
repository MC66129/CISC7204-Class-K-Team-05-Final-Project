# Codebook — CISC7204 Team 05

**Project:** Road surface, rainfall, population density and collision severity in Great Britain, 2021–2025  
**Unit of analysis:** one reported personal-injury collision  
**Primary outcome:** KSI = fatal or serious injury (vs slight)  
**Primary exposure:** road-surface condition; secondary definition: weather at the time  
**Effect modifier:** population-density quartile (LSOA, England and Wales)

---

## 1. Source data

| Source | Role | Local file |
|---|---|---|
| DfT STATS19 collisions, last 5 years (2021–2025) | Outcome, surface, weather, road environment, LSOA | `data/raw/dft_collisions_last_5_years.csv` |
| DfT Road Safety Open Data Guide 2025 | Code book for categorical fields | `data/raw/dft_data_guide_2025.xlsx` |
| ONS LSOA 2021 population density, mid-2024 | Population density for England and Wales | `data/raw/ons_lsoa_density_mid2024.xlsx` |
| ONS LSOA 2011 → LSOA 2021 best-fit lookup | Harmonises the 2021–2023 LSOA vintage | `data/raw/ons_lsoa11_lsoa21_best_fit.csv` |
| ONS LSOA 2011 density, mid-2020 | Validation only | `data/raw/ons_lsoa_density_mid2020_2011lsoa.xlsx` |

All sources are Open Government Licence v3.0. URLs and SHA-256 hashes are in `data/raw/download_manifest.json`.

---

## 2. Raw DfT fields used

| Field | Type | Definition | Notes |
|---|---|---|---|
| `collision_index` | string | Unique collision identifier | 513,801 unique values |
| `collision_year` | integer | Calendar year | 2021–2025 |
| `date` | date | Collision date | dd/mm/yyyy |
| `time` | time | Collision time | 24-hour |
| `police_force` | integer | Police force code | 44 clusters |
| `local_authority_ons_district` | string | LAD code as recorded | Used to derive country |
| `lsoa_of_accident_location` | string | LSOA code | England and Wales only; vintage changes |
| `collision_severity` | integer | 1 fatal, 2 serious, 3 slight | Outcome source |
| `number_of_casualties` | integer | Casualties in collision | Descriptive |
| `number_of_vehicles` | integer | Vehicles involved | Descriptive |
| `road_surface_conditions` | integer | Surface code | See below |
| `weather_conditions` | integer | Weather code | See below |
| `speed_limit` | integer | Posted speed limit (mph) | -1 sentinel (3 rows) |
| `urban_or_rural_area` | integer | Urban/rural code | -1 sentinel (8 rows) |
| `light_conditions` | integer | Light code | -1 sentinel (34 rows) |
| `collision_injury_based` | 0/1 | 0 severity reporting, 1 injury-code reporting | Reporting-system confounder |
| `latitude`, `longitude` | float | Coordinates | 53 missing |

---

## 3. Road-surface codes

| Code | Meaning | Analysis category |
|---:|---|---|
| 1 | Dry | `dry` |
| 2 | Wet or damp | `wet_damp` |
| 3 | Snow | `snow` |
| 4 | Frost or ice | `frost_ice` |
| 5 | Flood over 3 cm | `flood` |
| 6 | Oil or diesel | `other` (not present) |
| 7 | Mud | `other` (not present) |
| -1 | Missing / out of range | `missing` |
| 9 | Unknown (self-reported) | `unknown` |

Analysis uses codes 1–5; `-1` and `9` are excluded from surface models but retained in row accounting.

---

## 4. Weather codes

| Code | Meaning | Analysis category |
|---:|---|---|
| 1 | Fine, no high winds | `fine_no_wind` |
| 2 | Raining, no high winds | `rain_no_wind` |
| 3 | Snowing, no high winds | `snow_no_wind` |
| 4 | Fine + high winds | `fine_high_wind` |
| 5 | Raining + high winds | `rain_high_wind` |
| 6 | Snowing + high winds | `snow_high_wind` |
| 7 | Fog or mist | `fog_mist` |
| 8 | Other | `other` |
| 9 | Unknown | `unknown` |
| -1 | Missing | `missing` |

**Important:** code 4 (fine + high winds) is not treated as “fine” by default; it has a higher KSI share than code 1. The clean rain-vs-fine comparison uses code 1 vs codes 2/5 only.

The 2024 code list was validated against `road_surface_conditions`:
- code 2: 95.76% wet/damp surface;
- code 1: 85.62% dry surface;
- code 3: 46.90% snow / 22.67% frost-ice.

---

## 5. Derived variables

| Variable | Definition | Notes |
|---|---|---|
| `ksi` | 1 if `collision_severity` in {1,2}, else 0 | Primary outcome |
| `fatal` | 1 if `collision_severity` = 1, else 0 | Secondary outcome |
| `country` | First letter of LAD code: E/W/S | England/Wales/Scotland |
| `lsoa_original` | LSOA code as recorded | Empty for Scotland |
| `lsoa21` | Harmonised LSOA 2021 code | 2021–2023 mapped; 2024–2025 direct |
| `lsoa_match_method` | `lookup_2011_to_2021`, `direct_2021`, `missing_or_invalid` | Audit trail |
| `density` | ONS mid-2024 persons per sq km | Missing for Scotland/invalid LSOA |
| `density_q` | Area-level quartile: Q1 lowest … Q4 highest | 8,918 LSOAs per quartile |
| `rain` | 1 for weather 2/5; 0 for weather 1; NaN otherwise | Clean rain-vs-fine contrast |
| `fine_no_wind` | 1 for weather 1; 0 for weather 2/5; NaN otherwise | Clean contrast |
| `surface_valid` | Surface code in 1–5 | Analysis flag |
| `weather_valid` | Weather code in 1–8 | Analysis flag |
| `density_valid` | Density is not null | Analysis flag |
| `analysis_surface` | `surface_valid` | GB surface sample |
| `analysis_density` | `surface_valid` and `density_valid` | E&W surface × density sample |

---

## 6. LSOA vintage and density harmonisation

The DfT field is England and Wales only and changes vintage across the five years:

- 2021–2023: LSOA 2011 codes;
- 2024–2025: LSOA 2021 codes;
- a naive join to ONS 2021 density matches only 95.85% of valid E&W rows;
- the ONS 2011→2021 best-fit lookup maps 2021–2023 codes to LSOA 2021;
- join coverage: 493,214 / 493,214 valid E&W LSOA rows (100%);
- validation against 2011 density: Spearman 0.9878; exact quartile agreement 92.44%; within one quartile 99.69%.

Density quartiles are defined over 35,672 LSOAs (8,918 per quartile), not over collisions.

---

## 7. Missing-value sentinels

- `-1`: data missing or out of range.
- `9`: unknown (often self-reported).
- Do not treat `-1` as a valid category.
- Model rows with `-1` in speed limit, light or urban/rural are excluded (45 rows total).
- `collision_injury_based` has no missing values (204,752 zeros; 309,049 ones).

---

## 8. Analysis samples

| Sample | Definition | n |
|---|---|---:|
| All collisions | all rows | 513,801 |
| GB surface | `analysis_surface` | 503,553 |
| E&W with density | `density_valid` | 493,214 |
| Surface-valid density | `analysis_density` | 482,971 |
| Valid model covariates | `analysis_density` + valid speed/light/urban | 482,952 |
| Weather-defined | model + `rain` non-missing | 452,066 |
| Injury-based | model + `collision_injury_based` = 1 | 284,019 |
| LAD-density | model + `lad_density_q` non-missing | 482,952 |

---

## 9. Units and interpretation

- KSI/fatal shares are percentages of collisions, not risk per vehicle-kilometre.
- Density is persons per square kilometre; it is not traffic volume.
- Risk differences are percentage points (pp).
- Odds ratios are relative measures; with a common outcome (~24% KSI), ORs can be larger than risk ratios. Report risk differences alongside ORs.
- Speed, light and urban/rural are potential downstream variables of weather/surface; the full model is a conditional road-environment association, not a total causal effect.
