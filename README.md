# ACRER (Python Edition)

[![PyPI version](https://img.shields.io/pypi/v/acrer.svg)](https://pypi.org/project/acrer/)
[![Python Tests](https://github.com/martakis/acrer.py/actions/workflows/python-tests.yml/badge.svg)](https://github.com/martakis/acrer.py/actions/workflows/python-tests.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![License: GPL v3](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0.html)
[![R CRAN](https://img.shields.io/badge/R%20CRAN-ACRER-276DC3.svg)](https://CRAN.R-project.org/package=ACRER)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25385388.svg)](https://doi.org/10.5281/zenodo.25385388)

**ACRER** (*Accessibility for Recreation in Python*) is a standalone, pure-Python implementation of the CRAN R package [**ACRER**](https://CRAN.R-project.org/package=ACRER) (Martakis, 2021). It implements an optimization and spatial microsimulation model for urban recreation accessibility across origin postal codes (`zip_code`) and destination recreation areas (`RecrID`).

---

## 📦 Installation

Install the stable release directly from **PyPI**:

```bash
pip install acrer
```

With optional spatial (`geopandas`, `shapely`) or external QP solver (`qpsolvers`, `quadprog`) extras:

```bash
pip install "acrer[spatial,qp]"
```

Or install the latest development version directly from **GitHub**:

```bash
pip install "git+https://github.com/martakis/acrer.py.git"
```

---

## 📖 Vignette & Documentation

A concise vignette explaining the relational tables, cross-tabulation, Quadratic and Interior Point Linear Programming optimization, expected visit duration integral, summary pivot tables, and interactive maps is available in `vignettes/`:

- **Markdown Vignette**: [`vignettes/ACRER_Python_vignette.md`](vignettes/ACRER_Python_vignette.md)
- **RMarkdown / Quarto Vignette**: [`vignettes/ACRER_Python_vignette.Rmd`](vignettes/ACRER_Python_vignette.Rmd)
- **Rendered HTML Vignette**: [`vignettes/ACRER_Python_vignette.html`](vignettes/ACRER_Python_vignette.html) (rebuild anytime via `python vignettes/build_vignette.py`)

---

## 🚀 Quick Start

```python
import acrer

# 1. Run the complete simulation (loads the 14 Basic Tables, runs the 13 SQL queries,
#    solves QP & Interior Point LP, computes expected visit durations, and exports
#    fdata20.csv, pivot.csv..pivot6.csv, HTML tables, and interactive mapview maps)
results = acrer.run_acrer_model(output_dir="output")

fdata20 = results["fdata20"]
print(f"Total simulated records: {len(fdata20):,}")
print(f"Total annual visits:     {fdata20['number_of_visits'].sum():,.2f}")

# 2. Load and inspect/modify the 14 Basic Input Tables (data/basic_tables/*.csv)
dataset1 = acrer.load_basic_tables("data/basic_tables")
final_table, data, act_info, time_info = acrer.Run_Queries(dataset1)

# 3. Generate interactive Leaflet/OpenStreetMap maps (mapview equivalents)
maps = acrer.generate_maps(dataset1, output_dir="output/HTML", open_browser=False)
```

---

## 📂 Package Structure

```text
acrer_py/
├── pyproject.toml                       # Package build & dependency configuration
├── README.md                            # Project overview
├── run_simulation.py                    # One-click simulation runner
├── data/
│   └── basic_tables/                    # The 14 human-editable Basic Input Tables (CSV)
├── vignettes/
│   ├── ACRER_Python_vignette.md         # Concise Python Markdown vignette
│   ├── ACRER_Python_vignette.Rmd        # RMarkdown / Quarto vignette with Python chunks
│   ├── ACRER_Python_vignette.html       # Self-contained rendered HTML vignette
│   └── build_vignette.py                # Markdown-to-HTML vignette builder
├── src/
│   └── acrer/
│       ├── __init__.py                  # Public package API
│       ├── simulation.py                # Main simulation engine (run_acrer_model)
│       ├── queries.py                   # 14 Basic Tables loader & SQL query pipeline (Run_Queries)
│       ├── queries_sql.py               # The 13 relational SQL query definitions
│       ├── db.py                        # SQLite connection & table utilities
│       ├── crosstab.py                  # Dynamic binary incidence grouping (crosstab, NGroup0..4)
│       ├── combinations.py              # Random c3 matrices & row replication
│       ├── optimization.py              # Goldfarb-Idnani QP (solve_qp) & Vanderbei LP (interior_point)
│       ├── duration.py                  # Vectorized expected_visit_duration integral
│       ├── pivots.py                    # 7 summary pivot tables (CSV, HTML, Excel)
│       ├── maps.py                      # Interactive Leaflet HTML maps (zip codes & recreation areas)
│       └── extdata/
│           ├── Basic_Tables.db          # Bundled SQLite database
│           └── basic_tables/            # Bundled copies of the 14 Basic Input Tables (CSV)
└── tests/
    ├── test_acrer.py                    # Unit tests (duration, DB, crosstab, QP, tables, maps, pivots)
    └── test_simulation.py               # End-to-end simulation verification test
```

---

## 🧪 Testing

```bash
pip install ".[dev]"
pytest -v
```

---

## 📚 Citation & Related Resources

- **Python package (PyPI):** https://pypi.org/project/acrer/
- **R counterpart (CRAN):** Martakis, G. (2021). *ACRER: Accessibility for Recreation Model Developed in R*. https://doi.org/10.32614/CRAN.package.ACRER · [GitHub](https://github.com/martakis/ACRER)
- **Open benchmark dataset & workflow (Zenodo):** https://doi.org/10.5281/zenodo.25385388
