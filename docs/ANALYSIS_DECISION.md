# 代码与分析结果决策 / Analysis Decision

**Completed:** 2 November 2026  
**Code:** `analysis/` package + executed notebook  
**Data:** `data/processed/collisions_analysis.csv` (513,801 × 36)

---

## 1. 代码完成情况

已建立可读、可复现的分析包：

| File | Role |
|---|---|
| `analysis/config.py` | paths、category order、formulas |
| `analysis/data.py` | load/validate、LAD density、analysis samples |
| `analysis/descriptive.py` | sample flow、surface/density tables、chi-square、Mantel–Haenszel |
| `analysis/models.py` | cluster-robust logistic、OR table、adjusted risk difference、Wald test |
| `analysis/figures.py` | 4 张 300 dpi 图 |
| `analysis/run_analysis.py` | 一键生成全部 tables/figures/summary |
| `analysis/team05_analysis.ipynb` | 已执行、无 error 的 narrative notebook |
| `analysis/team05_analysis.html` | 可直接浏览的 HTML 版 |
| `analysis/README.md` | 代码结构和解释说明 |

运行命令：

```powershell
cd CISC7204_Team05_Project
& 'C:\Users\Lenovo\.conda\envs\CSP\python.exe' -m analysis.run_analysis
```

Notebook 已用 CSP kernel 执行，24 个 cells，无 error。

---

## 2. 主要结果

### 2.1 Surface

| Surface | n | KSI % | Fatal % |
|---|---:|---:|---:|
| Dry | 374,268 | 24.29 | 1.42 |
| Wet/damp | 120,572 | 25.36 | 1.75 |
| Snow | 1,257 | 22.99 | 1.11 |
| Frost/ice | 6,668 | 22.65 | 1.18 |
| Flood | 788 | 27.28 | 2.79 |

- Chi-square p < 0.001，但 Cramér's V = 0.012，效应很小。
- E&W 的 crude wet−dry risk difference = **+0.68 pp**（95% CI +0.39 to +0.96）。

### 2.2 Density

| Density quartile | n | KSI % | Fatal % |
|---|---:|---:|---:|
| Q1 lowest | 164,431 | 28.40 | 2.57 |
| Q2 | 101,456 | 23.09 | 1.17 |
| Q3 | 90,821 | 21.91 | 0.82 |
| Q4 highest | 136,506 | 18.75 | 0.50 |

密度越高，KSI share 越低。这个梯度很强，但必须调整 speed/urban/rural；不能直接解释为“密度保护效应”。

### 2.3 Surface × density

| Quartile | Dry KSI % | Wet/damp KSI % | Gap (pp) |
|---|---:|---:|---:|
| Q1 lowest | 29.10 | 27.63 | **−1.47** |
| Q2 | 23.09 | 23.98 | **+0.89** |
| Q3 | 21.76 | 23.59 | **+1.84** |
| Q4 highest | 19.20 | 19.51 | **+0.31** |

- Mantel–Haenszel pooled OR = **1.002**（95% CI 0.987–1.018），但 homogeneity p < 0.001：不同 density strata 的 effect 不一致，不能用一个“平均 OR”概括。
- 结论：surface gap **不是单调的**；proposal 用 “vary” 而不是 “larger” 是正确的。

### 2.4 Primary model

- n = 482,952；cluster-robust by police force；pseudo-R² = 0.0157；condition number = 180.7。
- Wet/damp × density interaction joint Wald：χ² = 60.64，df = 3，**p < 0.001**。
- Adjusted risk difference (wet − dry)：

| Quartile | Adjusted RD | 95% CI |
|---|---:|---:|
| Q1 lowest | **−3.29 pp** | −4.02 to −2.55 |
| Q2 | **−0.33 pp** | −1.00 to +0.35 |
| Q3 | **+0.67 pp** | −0.28 to +1.63 |
| Q4 highest | **−0.69 pp** | −1.10 to −0.29 |

### 2.5 Crude vs adjusted（关键）

| Quartile | Crude | Minimal adjustment | Full adjustment |
|---|---:|---:|---:|
| Q1 lowest | −1.47 | −1.60 | −3.29 |
| Q2 | +0.89 | +0.75 | −0.33 |
| Q3 | +1.84 | +1.65 | +0.67 |
| Q4 highest | +0.31 | +0.13 | −0.69 |

Minimal model 只调整 year + reporting；full model 再加 speed、light、urban/rural。  
Full adjustment 把 Q2/Q4 推向负值，说明 road-environment composition 很重要。**Speed/light/urban 可能是 weather/surface 的下游变量**，所以 full model 是“conditional road-environment association”，不是 total effect。这个区分必须写进报告。

### 2.6 Robustness

- Injury-based subsample：interaction p < 0.001；wet/damp × Q2/Q3/Q4 OR 约 1.15–1.23。
- LAD density（MAUP）：interaction p < 0.001；结论方向与 LSOA 一致。
- Weather-defined rain：interaction p < 0.001；rain vs fine 的 adjusted RD 在 Q1 为 −4.06 pp，Q2/Q3 接近 0，Q4 为 −0.93 pp。
- 所有模型收敛；未出现 separation warning；condition number 可接受。

---

## 3. 是否需要额外数据？

**不需要。** 理由：

1. 当前数据已经包含 outcome、surface、weather、density、speed、light、urban/rural、year、reporting flag。
2. 结果没有暴露“缺一个关键变量导致无法回答”的问题；主要问题是**调整策略和解释**，不是数据缺失。
3. 加 traffic volume 会把问题变成“每 vehicle-km 的 collision risk”，不是当前的 severity composition。
4. 加 NRS Scotland 只增加 4% 样本，却引入 cross-census 和 boundary join 风险。

**代码改动才是正确方向**，已做：

- 加 minimal-adjustment model，区分 conditional association 和 total effect；
- 加 LAD-density MAUP sensitivity；
- 加 weather-defined robustness；
- 主表同时报告 OR、risk difference 和 95% CI；
- 加 interaction joint Wald test；
- 把 sample flow、row accounting、model diagnostics 写成可复现输出。

---

## 4. 解释上的 guardrails

- 这是 observational association，不是 causal effect。
- Density 不是 traffic volume；不能解释为“密度保护效应”。
- Full model 调整了可能是 mediator 的 speed/light/urban，因此不能当作 total effect。
- Crude 和 adjusted 方向不完全一致，必须在报告中同时呈现，不能只挑一个。
- LSOA 2011→2021 是 validated approximation。
- Scotland 不在 density analysis 中。
- `collision_injury_based` 是 reporting-system confounder，不是普通协变量。

---

## 5. 建议团队下一步

1. 打开 `analysis/team05_analysis.html` 或 notebook，逐段核对结果。
2. 决定报告叙事：建议以 **“crude gap is non-monotonic; adjustment changes it; interaction is detectable but not a simple harmful-wet story”** 为主线。
3. Proposal 不需要塞入这些结果；这些留给 final report / presentation。
4. 若要做 presentation，优先用：
   - `fig02_surface_by_density.png`（crude pattern）
   - `fig03_adjusted_risk.png`（adjusted pattern）
   - `table14_risk_difference_comparison.csv`（crude vs adjusted）
5. 如果团队坚持加数据，只建议加 **traffic-volume exposure**，但那是另一个研究问题。

---

## 6. 文件入口

- Code README: `analysis/README.md`
- Executed notebook: `analysis/team05_analysis.ipynb`
- HTML: `analysis/team05_analysis.html`
- Results summary: `analysis/outputs/results_summary.md`
- Key comparison: `analysis/outputs/table14_risk_difference_comparison.csv`
- Figures: `analysis/outputs/fig01`–`fig04`
- Model summaries: `analysis/outputs/primary_model_summary.txt`, `minimal_model_summary.txt`
