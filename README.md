# CISC7204 Class K — Team 05 — Final Project Archive

**Course:** CISC7204-001-K — Data Science and Data Visualization  
**Class / Team:** Class K — Team 05  
**Academic year / semester:** 2026–2027 / Semester 1  
**Project:** *When the Road Is Wet and the Streets Are Crowded: Road Surface, Rainfall and Population Density in the Severity of Road Traffic Collisions in Great Britain, 2021–2025*

---

## 1. What is in this archive

```text
cisc7204-Class_K-Team_05-FinalProjectArchive/
  README.md                     <- this file
  requirements.txt
  GITHUB_URL.txt                <- public repository URL
  data/
    README.md                   <- short description of every data file
    raw/                        <- full raw data
    processed/                  <- analysis-ready data
  notebooks/
    01_team05_analysis.ipynb    <- main Jupyter notebook
    01_team05_analysis.html     <- read-only HTML preview
  analysis/
    README.md
    *.py                        <- reusable analysis modules
    run_analysis.py             <- one-command pipeline
    outputs/                    <- tables, figures, model summaries
  docs/
    CODEBOOK.md
    CAIRO_VISUAL_CHECKLIST.md
    README_DATASETS.md
    REQUIREMENTS_CHECKLIST.md
    GITHUB_SETUP.md
  visuals/
    fig01_surface_ksi.png
    fig02_surface_by_density.png
    fig03_adjusted_risk.png
    fig04_interaction_forest.png
```

---

## 2. Installation

The analysis was built and tested with Python 3.13; any Python 3.11+ environment
with the packages in `requirements.txt` should reproduce it.

```powershell
cd cisc7204-Class_K-Team_05-FinalProjectArchive
python -m pip install -r requirements.txt
```

The exact package versions used are pinned in `requirements.txt`.

---

## 3. Test-run the work

### Option A — run the notebook

```powershell
jupyter notebook notebooks/01_team05_analysis.ipynb
```

Run **Kernel → Restart & Run All**. The notebook loads the processed data,
reproduces the descriptive tables, models and figures, and displays the Cairo
visual checklist.

### Option B — run the batch pipeline

```powershell
python -m analysis.run_analysis
```

This writes all tables, figures and model summaries to `analysis/outputs/`.

### Rebuild the processed data from raw

The raw data are included, so this is optional:

```powershell
python tools\build_dataset.py
python tools\validate_data.py
```

---

## 4. Data

Full data sets are under `data/raw/`; the analysis-ready table is
`data/processed/collisions_analysis.csv` (513,801 rows × 36 columns).

- DfT STATS19 collisions, 2021–2025: 513,801 reported collisions, 44 raw fields.
- DfT Road Safety Open Data Guide 2025: code book.
- ONS LSOA 2021 population density, mid-2024: 35,672 LSOAs.
- ONS LSOA 2011 → 2021 best-fit lookup: harmonises the LSOA vintage change.
- ONS 2011 density, mid-2020: validation only.

Short descriptions and source URLs are in `docs/README_DATASETS.md`. Variable
definitions and code mappings are in `docs/CODEBOOK.md`.

Coverage:
- GB surface sample: 503,553.
- England & Wales density sample: 493,214.
- Surface-valid density model sample: 482,952.
- Scotland: surface analysis only; LSOA field is empty.

---

## 5. Notebook and Cairo visual explanations

The main notebook is `notebooks/01_team05_analysis.ipynb`. A second copy,
`analysis/team05_analysis.ipynb`, is the build output of `analysis/build_notebook.py`
and is byte-for-byte the same content; **open the copy under `notebooks/`**.

Section 9 contains the four figures and, for **each figure**, markdown answers to
the five required Cairo questions:

1. How does the visual follow effective visual-design guidelines?
2. Is it truthful? How do you tell?
3. Is it functional? How do you tell?
4. Is it beautiful? How do you tell?
5. Is it insightful? How do you tell?

A standalone summary is also in `docs/CAIRO_VISUAL_CHECKLIST.md`.

---

## 6. GitHub repository URL

**Public repository:** <https://github.com/MC66129/CISC7204-Class-K-Team-05-Final-Project>

The same URL is recorded in `GITHUB_URL.txt`. The repository mirrors the top-level
folders of this archive (`notebooks/`, `analysis/`, `docs/`, `visuals/`, `README.md`,
`requirements.txt`) together with the data documentation. The large raw and processed
CSV files are excluded from version control because of GitHub's 100 MB per-file limit;
they are shipped in full here under `data/raw/` and `data/processed/`, and
`data/raw/download_manifest.json` records where each source file came from.

---

## 7. Key results (for orientation)

- Crude KSI: dry 24.29%, wet/damp 25.36%.
- Crude wet−dry gap by density: Q1 −1.47, Q2 +0.89, Q3 +1.84, Q4 +0.31 pp.
- Interaction joint Wald: χ² = 60.64, df = 3, p < 0.001.
- Full adjusted risk difference: Q1 −3.29, Q2 −0.33, Q3 +0.67, Q4 −0.69 pp.
- Minimal-adjustment risk difference: Q1 −1.60, Q2 +0.75, Q3 +1.65, Q4 +0.13 pp.

The pattern is not a simple “wet is worse everywhere” story. The full model
adjusts for speed, light and urban/rural, which may be downstream of
weather/surface; it is a conditional road-environment association, not a total
effect.

---

## 8. Team

| Student ID | Full name |
|---|---|
| MC664991 | LIU ZIHAN |
| MC665213 | WEI ZIMING |
| MC664831 | WEN ZIMING |
| MC664822 | GAO TE |
| MC635840 | JIN XIN |
| MC661294 | DAI JUN |

---

## 9. Licence and attribution

Data are Open Government Licence v3.0. Cite DfT, ONS and the ONS Open Geography
Portal as appropriate. The analysis code is provided for coursework use.
