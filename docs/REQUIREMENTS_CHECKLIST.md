# Project Data and Jupyter Notebooks — Requirements Checklist

**Assignment:** CISC7204 Class K — Submission Link of Project Assignment (Project Data and Jupyter Notebooks)  
**Due:** Saturday, 5 December 2026, 11:00 PM  
**Filename:** `cisc7204-Class_K-Team_05-FinalProjectArchive.zip`  
**Submission site:** HOME UMMoodle — Class K (not the MAIN CISC7204 site)

---

## 1. Requirement-by-requirement mapping

| Course requirement | Where it is in this archive | Status |
|---|---|---|
| **README** — what is entailed + installation/test-run guide | `README.md` | Done |
| **Data sets** — full data sets with short description | `data/raw/`, `data/processed/`, `docs/README_DATASETS.md` | Done |
| **Jupyter Notebooks (IPYNB)** | `notebooks/01_team05_analysis.ipynb` | Done |
| **Codebook** — explains research work | `docs/CODEBOOK.md` | Done |
| **Visual(s)** — help interpret results | `visuals/fig01`–`fig04`, `analysis/outputs/fig01`–`fig04` | Done |
| **Zipped file unzips into a folder** | archive has top-level folder `cisc7204-Class_K-Team_05-FinalProjectArchive/` | Done |
| **GitHub URL** — public repository | `GITHUB_URL.txt` | **Needs real URL** |
| **Cairo five questions in notebook markdown** | notebook Section 9; `docs/CAIRO_VISUAL_CHECKLIST.md` | Done |

---

## 2. Exact deliverables

### 2.1 README

`README.md` contains:

- what the submission contains;
- installation instructions;
- test-run instructions (notebook and batch pipeline);
- data description;
- GitHub URL location;
- team members;
- key results and interpretation guardrails.

### 2.2 Data sets

- Raw DfT collisions: 513,801 rows, 44 fields, 2021–2025.
- Raw DfT data guide.
- ONS LSOA density, mid-2024.
- ONS LSOA 2011→2021 best-fit lookup.
- ONS 2011 density (validation only).
- Processed analysis table: 513,801 × 36.
- LSOA density table: 35,672 rows.

Short descriptions and source URLs: `docs/README_DATASETS.md`.

### 2.3 Jupyter Notebook

`notebooks/01_team05_analysis.ipynb`:

- 28 cells;
- executed end-to-end with no errors;
- loads the processed data;
- reproduces descriptive tables, tests, models, robustness checks and figures;
- includes the Cairo visual explanations as markdown.

A read-only preview is `notebooks/01_team05_analysis.html`.

### 2.4 Codebook

`docs/CODEBOOK.md` covers:

- source data;
- raw fields used;
- surface/weather code mappings;
- derived variables;
- LSOA vintage and density harmonisation;
- missing-value sentinels;
- analysis samples;
- units and interpretation.

### 2.5 Visuals

Four figures:

1. `fig01_surface_ksi.png`
2. `fig02_surface_by_density.png`
3. `fig03_adjusted_risk.png`
4. `fig04_interaction_forest.png`

Each is in `visuals/` and `analysis/outputs/`.

### 2.6 Zip folder

The archive is named:

```text
cisc7204-Class_K-Team_05-FinalProjectArchive.zip
```

It unzips into:

```text
cisc7204-Class_K-Team_05-FinalProjectArchive/
```

### 2.7 GitHub URL

The placeholder is `GITHUB_URL.txt`. Replace the placeholder with the real public
repository URL before submission. Suggested name:
`cisc7204-Class_K-Team_05-FinalProject`.

### 2.8 Cairo five questions

For each of the four figures, the notebook has a markdown subsection answering:

1. How does it follow effective visual-design guidelines?
2. Is it truthful? How do you tell?
3. Is it functional? How do you tell?
4. Is it beautiful? How do you tell?
5. Is it insightful? How do you tell?

The same answers are summarised in `docs/CAIRO_VISUAL_CHECKLIST.md`.

---

## 3. What is still required outside the archive

- [ ] Create the **public GitHub repository** and paste its URL into `GITHUB_URL.txt`.
- [ ] Upload the zip to the **Class K** UMMoodle site.
- [ ] **Each member** must submit through his/her own link and select the group under his/her own name.
- [ ] Confirm the file name is exactly `cisc7204-Class_K-Team_05-FinalProjectArchive.zip`.
- [ ] Check the upload size limit; the archive includes the raw 97.7 MB DfT CSV and the 115 MB processed CSV.
- [ ] If GitHub rejects files over 100 MB, use Git LFS or exclude the raw CSV from Git and keep it in the UMMoodle zip.
- [ ] Do not submit in the MAIN CISC7204 site.

---

## 4. Quick verification

- Data integrity: 25/25 checks passed (`tools/final_check.py`).
- Notebook: 28 cells, 0 errors.
- Analysis: cluster-robust logistic models; 4 figures; 14 output tables.
- Archive: top-level folder; README, data, notebook, codebook, visuals, GitHub placeholder.
