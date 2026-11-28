# 数据选择与判定 / Data Decision

**Decision date:** 2 November 2026  
**Project:** Road surface, rainfall, population density and collision severity in Great Britain, 2021–2025  
**Status:** core dataset downloaded, harmonised, validated, and judged suitable.

---

## 1. 最终决定

本项目使用以下 **核心数据组合**：

| Role | Dataset | Local file | Rows | Why |
|---|---|---|---:|---|
| Primary outcome + surface + weather | DfT STATS19 collisions, last 5 years | `data/raw/dft_collisions_last_5_years.csv` | 513,801 | Official police-reported collision data; 2021–2025; 44 fields; severity, surface, weather, LSOA, speed, light, urban/rural |
| Code book | DfT road safety open data guide 2025 | `data/raw/dft_data_guide_2025.xlsx` | — | Authority for severity/surface/weather codes and the injury-based flag |
| Population density | ONS LSOA 2021 population density, mid-2024 | `data/raw/ons_lsoa_density_mid2024.xlsx` | 35,672 LSOAs | Current ONS density for England and Wales; includes LAD 2023 code/name for MAUP checks |
| Geography harmonisation | ONS LSOA 2011 → LSOA 2021 best-fit lookup | `data/raw/ons_lsoa11_lsoa21_best_fit.csv` | 34,753 LSOA11 | Required because the DfT LSOA field changes vintage across 2021–2025 |
| Validation only | ONS LSOA 2011 density, mid-2020 | `data/raw/ons_lsoa_density_mid2020_2011lsoa.xlsx` | 34,753 LSOAs | Used only to validate the 2011→2021 harmonisation; not used in the main analysis |

**Processed analysis dataset:** `data/processed/collisions_analysis.csv` — 513,801 rows × 36 columns, with flags for the GB surface sample and the E&W density sample.

**Coverage:** 503,553 collisions in the GB surface sample; 482,971 in the surface × density model sample (E&W); Scotland retained for surface analysis but excluded from density.

---

## 2. 关键发现：LSOA 代码跨年份换了版本

这是本次数据检查最重要的发现，也是原提案数据计划里没有处理的问题。

- 2021–2023 的 `lsoa_of_accident_location` 使用的是 **LSOA 2011** 代码；
- 2024–2025 使用的是 **LSOA 2021** 代码；
- 直接把所有年份 join 到 ONS 2021 LSOA density，只能匹配 **472,757 / 493,214 = 95.85%**，有 **20,514 行** 匹配不上；
- 用 ONS 的 **LSOA 2011 → LSOA 2021 best-fit lookup** 后：
  - 2021–2023 的 299,037 行全部映射到 LSOA 2021；
  - 2024–2025 的 194,177 行直接使用 LSOA 2021；
  - E&W 有效 LSOA 行 **493,214 / 493,214 = 100%** 获得密度值。

### 这个 harmonisation 可靠吗？——用 2011 density 做了独立验证

对 2021–2023 的 299,037 行，比较“原始 2011 LSOA density”与“映射后的 2021 LSOA density”：

| Check | Result |
|---|---|
| Spearman correlation | **0.9878** |
| Exact quartile agreement | **92.44%** |
| Agreement within one quartile | **99.69%** |
| KSI by Q1–Q4 (2011 density) | 28.85%, 22.78%, 21.19%, 17.52% |
| KSI by Q1–Q4 (harmonised 2021 density) | 28.86%, 22.88%, 21.15%, 17.46% |

结论：映射没有改变密度分层的实质，**可以放心使用**；比直接丢掉 2021–2023 的 4.2% 未匹配行要好得多。

---

## 3. 数据质量检查（全部通过）

### 3.1 结构与唯一性

- 513,801 行，`collision_index` 唯一，无重复。
- 年份齐全：2021: 101,087；2022: 106,004；2023: 104,258；2024: 100,927；2025: 101,525。
- 国家分布：England 477,483；Scotland 20,530；Wales 15,788。
- ONS density：35,672 行，35,672 个唯一 LSOA21，无重复、无缺失密度。

### 3.2 Join 覆盖率

| Item | Count / rate |
|---|---|
| E&W collisions | 493,271 |
| E&W with valid LSOA | 493,214 |
| E&W with ONS density | 493,214 |
| Join rate, all E&W rows | **99.988%** |
| Join rate, valid LSOA rows | **100.000%** |
| Scotland with density | 0 (expected; LSOA blank) |
| GB surface sample | 503,553 |
| Density analysis sample | 482,971 |

### 3.3 Weather code sanity check

The 2024 code list says `weather_conditions`: 1 = fine, 2 = raining, 3 = snowing, 4 = fine + high winds, 5 = raining + high winds.

| Weather code | n | Dry % | Wet/damp % | Snow % | Frost/ice % |
|---|---:|---:|---:|---:|---:|
| 1 Fine no wind | 413,632 | **85.62** | 12.64 | 0.04 | 0.98 |
| 2 Rain no wind | 55,834 | 2.41 | **95.76** | 0.11 | 0.26 |
| 3 Snow no wind | 1,791 | 2.51 | 26.80 | **46.90** | 22.67 |
| 4 Fine + high wind | 4,472 | 61.72 | 35.91 | 0.22 | 1.27 |
| 5 Rain + high wind | 5,173 | 0.91 | **93.87** | 0.12 | 0.46 |
| 7 Fog/mist | 2,128 | 20.86 | 66.49 | 0.23 | **11.94** |

This is strong internal evidence that the 2024 code list is the correct one for 2021–2025, despite the confusing conversion sheet. Use code 1 as “fine no wind” and code 2/5 as “rain”; do **not** pool code 4 into “fine” without a sensitivity check.

**Clean rain vs fine comparison (codes 1 vs 2/5 only):**

| Group | n | KSI % | Fatal % |
|---|---:|---:|---:|
| Fine no wind (1) | 413,632 | 24.738 | 1.521 |
| Rain (2+5) | 61,007 | 24.241 | 1.477 |

By **surface**, wet/damp is more severe than dry (KSI 25.356% vs 24.287%; fatal 1.746% vs 1.421%). By **weather**, rain is slightly less severe than fine (KSI 24.241% vs 24.738%; fatal 1.477% vs 1.521%). This reversal is the analytical hook; report both definitions and explain why they are not interchangeable.

### 3.4 Injury-based reporting is a real confounder

| Year | injury_based=0: n / KSI% | injury_based=1: n / KSI% |
|---|---|---:|
| 2021 | 50,929 / 18.59% | 50,158 / 26.50% |
| 2022 | 50,275 / 19.25% | 55,729 / 27.38% |
| 2023 | 48,241 / 19.19% | 56,017 / 28.04% |
| 2024 | 41,630 / 19.69% | 59,297 / 28.46% |
| 2025 | 13,677 / 21.38% | 87,848 / 27.00% |

The flag is not missing and is strongly associated with the outcome. Include `collision_injury_based` as a covariate and run a robustness check on the injury-based subsample.

### 3.5 Surface and weather counts

| Surface | n | KSI % | Fatal % |
|---|---:|---:|---:|
| Dry | 374,268 | 24.29 | 1.421 |
| Wet/damp | 120,572 | 25.36 | 1.746 |
| Snow | 1,257 | 22.99 | 1.114 |
| Frost/ice | 6,668 | 22.65 | 1.185 |
| Flood | 788 | 27.28 | 2.792 |
| Missing/unknown | 10,248 | — | — |

---

## 4. 初步可行性结果（不是最终结论）

密度四分位按 **LSOA 等数量** 定义（每个 quartile 8,918 个 LSOA），不是按碰撞数加权。密度中位数：

| Quartile | Median density (people/km²) | Collisions | KSI % | Fatal % |
|---|---:|---:|---:|---:|
| Q1 lowest | 283.99 | 164,431 | 28.40 | 2.568 |
| Q2 | 2,440.84 | 101,456 | 23.09 | 1.171 |
| Q3 | 4,694.79 | 90,821 | 21.91 | 0.817 |
| Q4 highest | 8,689.87 | 136,506 | 18.75 | 0.500 |

**Surface × density（dry vs wet/damp）:**

| Quartile | Dry KSI % | Wet/damp KSI % | Gap (wet − dry, pp) |
|---|---:|---:|---:|
| Q1 lowest | 29.10 | 27.63 | **−1.47** |
| Q2 | 23.09 | 23.98 | **+0.89** |
| Q3 | 21.76 | 23.59 | **+1.84** |
| Q4 highest | 19.20 | 19.51 | **+0.31** |

This is the most important substantive finding for the proposal: the surface gap is **not monotonic** across density. It is negative in the lowest-density quartile, positive in Q2–Q3, and close to zero in Q4. Therefore the research question should ask:

> “Does the surface gap **vary** across population-density quartiles?”

rather than the current leading wording:

> “Is the surface effect **larger** where population density is higher?”

The current data cannot support a simple “larger in denser areas” story; a neutral “varies” question is more honest and more interesting. The model will test whether the pattern survives adjustment for speed limit, light, urban/rural, year and reporting flag.

**Model feasibility check:** a cluster-robust logistic regression on the 482,971-row density sample (surface × density quartile + year + injury-based flag + urban/rural + speed limit, clustered by police force) converged in under 5 seconds. The wet/damp × density interaction terms are detectable (e.g. Q2 OR 1.148, 95% CI 1.103–1.195; Q3 OR 1.214, 95% CI 1.138–1.295; Q4 OR 1.114, 95% CI 1.062–1.168). The data support the planned model; this is a smoke test, not the final specification.

---

## 5. 为什么没有把 Scotland 放进 density 分析

- `lsoa_of_accident_location` 对 Scotland **全部为空**（20,530 行）。
- 要用 Scotland density，需要 NRS data zone / council-area population estimates + 边界连接；而且 Scotland 使用 Census 2022，E&W 使用 Census 2021，口径不一致。
- 这会显著增加四周内的工作量和失败风险，但只会增加 4% 的样本。

**决定：** Scotland 保留在 GB surface analysis；density analysis 明确限定 England & Wales（96.0% of GB collisions）。这是提案里必须写清楚的 scope statement。

---

## 6. 为什么没有把 EA rainfall 作为核心数据

- EA flood-monitoring 的雨量站覆盖 **England only**，不是 GB。
- 读数需要按站点循环调用；要把 15 分钟站点读数匹配到每起碰撞，需要空间/时间插值，工作量远超四周项目。
- STATS19 本身有 `weather_conditions`，可以作为“碰撞发生时是否下雨”的代理，而且与 surface code 形成有意义的定义对比。

**决定：** rainfall 的 core measure 使用 `weather_conditions`；EA API 只保留为可选的 England validation，不进入核心数据集。这样标题里的 “Rainfall” 仍然成立，但数据承诺更诚实。

---

## 7. 为什么没有把 ONS boundaries 作为核心数据

- 密度 join 只需要 LSOA code；边界文件不是必需的。
- ONS density 表已经带 `LAD 2023 Code/Name`，所以 MAUP sensitivity 可以直接在 LAD 层面聚合，不需要额外 boundary join。
- 边界文件只对地图有用；如果团队后面要做地图，再下载不迟。

**决定：** boundaries 从核心数据中移除；保留为 optional map layer。

---

## 8. 最终文件清单

### Raw (`data/raw/`)

| File | Size | SHA-256 (first 16) | Role |
|---|---:|---|---|
| `dft_collisions_last_5_years.csv` | 97,669,586 | `06a03c0e5504175e` | primary collisions |
| `dft_data_guide_2025.xlsx` | 85,112 | `51b08606ef3dad1a` | code book |
| `ons_lsoa_density_mid2024.xlsx` | 3,774,920 | `9d99482c3bb1a943` | primary density |
| `ons_lsoa11_lsoa21_best_fit.csv` | 2,653,270 | `a6a323f20c775fb9` | geography harmonisation |
| `ons_lsoa_density_mid2020_2011lsoa.xlsx` | 2,079,357 | `f58343d5e6fd57c4` | validation only |
| `download_manifest.json` | — | — | full URLs, licences, hashes |

### Processed (`data/processed/`)

| File | Size | Contents |
|---|---:|---|
| `collisions_analysis.csv` | 115,757,636 | 513,801 rows × 36 columns; all flags |
| `lsoa_density_2021.csv` | 3,044,501 | 35,672 LSOAs with density and quartile |
| `analysis_flow.csv` | 201 | row accounting |
| `data_quality_report.json` | 3,705 | machine-readable checks |
| `validation_report.md` | — | human-readable validation report |
| `validation_checks.json` | — | machine-readable validation |
| `weather_surface_crosstab.csv` | — | weather code vs surface check |
| `rain_vs_fine.csv` | — | clean rain (2/5) vs fine (1) comparison |
| `severity_by_injury_based.csv` | — | reporting-change table |
| `surface_by_density.csv` | — | preliminary surface × density table |
| `preliminary_surface_by_density.csv` | — | same table with 95% Wilson CIs |
| `density_validation.csv` | — | 2011 vs 2021 density validation |
| `model_smoke_test.txt` / `model_smoke_test_interactions.csv` | — | cluster-robust logistic smoke test (not final model) |

### Figure

`output/fig_preliminary_surface_by_density.png` — preliminary KSI by surface and density quartile, 300 dpi; useful as a proposal visual or appendix, clearly labelled “preliminary”.

---

## 9. 复现方式

```bash
cd CISC7204_Team05_Project
python tools/fetch_data.py          # DfT collisions, data guide, ONS density + validation workbook
python tools/fetch_lookup.py       # ONS LSOA 2011 -> 2021 best-fit lookup (ArcGIS, 34,753 rows)
python tools/update_manifest.py    # hashes every raw file
python tools/build_dataset.py      # builds the harmonised analysis table
python tools/validate_data.py      # writes validation report and tables
```

The lookup and 2011 validation workbook were downloaded separately from the ONS ArcGIS/ONS endpoints; their URLs and hashes are recorded in `data/raw/download_manifest.json`.

---

## 10. 判定

**Suitable.** The core dataset is authoritative, licensed, complete for 2021–2025, joinable at 99.99% overall (100% of valid E&W LSOA rows), and validated against an independent 2011 density table. The preliminary pattern is strong enough to justify the project and nuanced enough to make the interaction question interesting.

**Use it.** The only scope change required is: density analysis = England & Wales; Scotland = surface only; rainfall = STATS19 weather code, with EA gauges optional. The research question should say “vary” rather than “larger”.
