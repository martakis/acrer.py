# Accessibility Model for Urban Recreation (`acrer` — Python Vignette)

**Author:** G. Martakis  
**Version:** 1.0.1  
**License:** GPL-3.0-or-later

---

## 1. Introduction

The **ACRER** model (*Accessibility for Recreation*) is based on the original **ACRE** model developed in 1995 by J.C.A.M. Bervaes, H.J.J. Kroon, G.F.P. Martakis, and D.C. van der Werf (Bervaes *et al.*, 1996, 1999). It uses **Quadratic Programming (QP)** and **Interior Point Linear Programming (LP)** optimization to simulate how household recreation groups distributed across urban origin postal codes (**zip codes**) allocate trips across surrounding **recreation areas** (forests, nature reserves, parks, and sights) using three transport modes: **on foot**, **by bicycle**, or **by car**.

The model accounts for:
- **Demographics & Budgets**: Household composition (adults, children, dogs) and daily/annual recreation budgets.
- **Activity Preferences**: Minimum and maximum annual frequencies and desired stay durations across 10 activity patterns.
- **Time-Budget Segments**: Available recreation days and hours across 4 time segments.
- **Spatial & Transport Constraints**: Origin–destination distances, travel speeds, waiting times, fuel/transport costs, entrance fees, and parking prices.

The Python package **`acrer`** is a standalone, pure-Python implementation of the R `ACRER` package. It requires no R runtime, bundles the complete Wageningen relational dataset (both as a SQLite database and as 14 human-editable CSV tables), vectorizes the expected visit duration integral in NumPy, and produces identical numerical results, summary pivot tables, and interactive `mapview`-style Leaflet maps.

---

## 2. Package Architecture

The Python package (`src/acrer/`) is organized into seven modular components that mirror the R scripts in `ACRER`:

| Python Module | R Counterpart | Purpose |
| :--- | :--- | :--- |
| `acrer.simulation` (`simulation.py`) | `Wageningen_SQLite_2023.R` | Main simulation pipeline (`run_acrer_model` / `run_Acrer_model`) |
| `acrer.queries` (`queries.py`, `queries_sql.py`) | `Run_Queries.R` | Loads/saves the 14 Basic Tables and executes the 13 SQL queries (`Run_Queries`) |
| `acrer.db` (`db.py`) | `db_connection.R` | SQLite database connection (`wageningen_conn`, `read_table`, `list_tables`) |
| `acrer.crosstab` (`crosstab.py`) | `crosstab_E.R`, `NGroup0.R`–`NGroup4.R` | Dynamic binary incidence matrix grouping (`crosstab`, `NGroup0`–`NGroup4`) |
| `acrer.combinations` (`combinations.py`) | `combinations.R`, `rep_row.R` | Random binary combination matrix generator (`combinations`) and row replication (`rep_row`) |
| `acrer.optimization` (`optimization.py`) | `quadprog::solve.QP`, `intpoint::interior_point` | Goldfarb–Idnani active-set QP solver (`solve_qp`) and Vanderbei LP solver (`interior_point`) |
| `acrer.duration` (`duration.py`) | `expected_visit_duration.R` | Vectorized expected visit duration integral (`expected_visit_duration`) |
| `acrer.pivots` (`pivots.py`) | `pivottabler` / `rpivotTable` | Generates and exports the 7 summary pivot tables (`pivot.csv`–`pivot6.csv`, HTML & Excel) |
| `acrer.maps` (`maps.py`) | `mapview` in `Wageningen_SQLite_2023.R` | Interactive Leaflet/OpenStreetMap maps (`map_zip_codes`, `map_recreation_areas`) |

---

## 3. Basic Tables, SQL Queries, and Complete Tables

### 3.1 The Wageningen Case Study Dataset

The bundled dataset models **9 four-digit origin zip codes** (`6701`–`6709`) in the city of Wageningen and **33 destination recreation areas** within ~37 km of Wageningen:

- **52 Household/Group Types (`hgpID` 1..52)**: Formed from 10 household types and 18 group types (varying by adult age, number/age of children, car ownership, and dog ownership), documented in `Table_14_hgpID_groups_types` and `Table_16_hgpID_min_max_budgets`.
- **10 Activity Patterns (`activity_pattern` 1..10)**: Stationary, walking, cycling, dog walking, sightseeing, and combined activities, with fixed/hourly/per-person costs in `Table_5_activities_definition_costs` and frequency/duration bounds in `Table_10_hgpId_activity_time`.
- **3 Transport Modes (`transport_type_ID` 1..3)**: On foot (`1`), bicycle (`2`), and car (`3`), with speed, distance bounds, and per-km costs in `Table_15_Transport_Type_costs` and origin–destination distances in `Table_9_zip_code_RecrID_distances`.
- **4 Time Segments (`Time_segment` 1..4)**: Available days and daily hours per time segment in `Time_segment_selected`.

### 3.2 Inspecting and Editing the 14 Basic Tables

All **14 Basic Input Tables** (`dataset1`) are stored as human-editable CSV files in `data/basic_tables/` (see **Appendix A** for the complete list) and can also be viewed in your browser via `output/HTML/Basic_Tables.html` or in Excel via `output/basic_tables/Basic_Tables.xlsx`.

```python
import acrer

# Load all 14 basic tables as a dictionary of pandas DataFrames
dataset1 = acrer.load_basic_tables("data/basic_tables")
for i, (name, df) in enumerate(dataset1.items(), start=1):
    print(f"{i:2d}. {name}: {df.shape[0]} rows x {df.shape[1]} cols")
```

If you edit any CSV file in `data/basic_tables/` (for example, adding a new postal code to `zip_code_coordinates.csv` or adjusting prices/coordinates in `Table_2_RecrID_type_coordinates_prices.csv`) or modify a DataFrame in `dataset1`, passing `dataset1` into `acrer.Run_Queries(dataset1)` executes the 13 relational SQLite queries to synthesize the **Complete Tables** (`dataset2`):

```python
# Combine the 14 Basic Tables with the 13 SQL Queries
final_table, data, act_info, time_info = acrer.Run_Queries(dataset1)
print("Final_table:", final_table.shape)  # (164024, 62)
print("data:", data.shape)                # (1092, 4)
```

From `Final_table` (`164,024` records × `62` columns), SQL aggregation produces `data` (`1,092` records of `RecrID`, `activity_pattern`, `transport_type_ID`, `Time_segment`), **`ActInfo`** (Table 1), and **`TimeInfo`** (Table 2):

#### Table 1: `ActInfo` (Average Maximum Visits per Activity Pattern)

| `activity_pattern` | `maximum_number_of_times_per_activity` |
| :---: | :---: |
| 1 | 32.91 |
| 2 | 56.24 |
| 3 | 50.14 |
| 4 | 46.65 |
| 5 | 38.55 |
| 6 | 34.03 |
| 7 | 49.88 |
| 8 | 44.07 |
| 9 | 52.56 |
| 10 | 38.69 |

#### Table 2: `TimeInfo` (Available Days per Time Segment)

| `Time_segment` | `AvgOfnumber_available_per_time_segment` (`NumberAvail`) |
| :---: | :---: |
| 1 | 15.00 |
| 2 | 10.00 |
| 3 | 4.90 |
| 4 | 3.00 |

---

## 4. Optimization Process

### 4.1 Cross-Tabulation and Incidence Grouping (`crosstab`)

Only the unique combinations of `(RecrID, activity_pattern, Time_segment)` are needed for the structural optimization:

1. **Grouping Recreation Areas (`groupsRecr_at`)**:
   Grouping `data` (`1,092` rows) by `(RecrID, activity_pattern, Time_segment)` yields **`cdata`** (`515` unique combinations). Passing `RmatrixA = cdata[["RecrID"]]` and `CmatrixA = cdata[["activity_pattern", "Time_segment"]]` to `acrer.crosstab()` builds a $33 \times 35$ binary presence/absence matrix and partitions the 33 recreation areas into **10 homogeneous groups (`groupsRecr_at`)** that share identical activity and time-segment availability profiles.
2. **Grouping Activity–Time Segment Profiles (`groupsRecr_act_ts`)**:
   Aggregating `cdata` by `(groupsRecr_at, activity_pattern, Time_segment)` yields **`data2`** (`133` rows) with location counts `number_of_locations`. A second call to `acrer.crosstab()` builds a $48 \times 4$ presence matrix (`Table`) across the 4 time segments and classifies the 48 `(groupsRecr_at, activity_pattern)` units into **3 time-segment availability groups (`groupsRecr_act_ts` = 4, 1, 37)**, summarized in **`data3b`** ($48 \times 4$) and **`data7`** (Table 3):

#### Table 3: `data7` (Time-Segment Presence Profiles per `groupsRecr_act_ts`)

| Row | `groupsRecr_act_ts` | Segment 1 | Segment 2 | Segment 3 | Segment 4 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 4 | 1 | 1 | 1 | 1 |
| 2 | 1 | 1 | 1 | 0 | 0 |
| 3 | 37 | 0 | 0 | 1 | 1 |

### 4.2 Design Matrices and `timeMax` Vector

From `data3b` ($48 \times 4$), three indicator design matrices are constructed without intercept:
- `design1` ($10 \times 48$): Row-normalized indicator matrix for the 10 `groupsRecr_at` levels.
- `design2` ($10 \times 48$): Binary indicator matrix for the 10 `activity_pattern` levels.
- `design3` ($3 \times 48$): Binary indicator matrix for the 3 `groupsRecr_act_ts` levels.

Using the canonical $9 \times 3$ binary combination matrix **`c3`** (Table 4) generated by `acrer.combinations(3)` and multiplying $\mathbf{p} = (\mathbf{c}_3 \cdot \mathbf{data}_8) > 0$ ($9 \times 4$, Table 5) by `NumberAvail` ($4 \times 1$, Table 6) gives the 9 upper-bound time constraints **`timeMax`** (Table 7):

#### Table 4 (`c3`, $9 \times 3$), Table 5 (`p`, $9 \times 4$), and Table 7 (`timeMax`, $9 \times 1$)

| Row | `c3[:, 1]` | `c3[:, 2]` | `c3[:, 3]` | `p[:, 1]` | `p[:, 2]` | `p[:, 3]` | `p[:, 4]` | `timeMax` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 1 | 0 | 1 | TRUE | TRUE | TRUE | TRUE | 32.90 |
| 2 | 1 | 0 | 1 | TRUE | TRUE | TRUE | TRUE | 32.90 |
| 3 | 1 | 1 | 1 | TRUE | TRUE | TRUE | TRUE | 32.90 |
| 4 | 1 | 1 | 0 | TRUE | TRUE | TRUE | TRUE | 32.90 |
| 5 | 1 | 1 | 1 | TRUE | TRUE | TRUE | TRUE | 32.90 |
| 6 | 1 | 0 | 1 | TRUE | TRUE | TRUE | TRUE | 32.90 |
| 7 | 0 | 1 | 1 | TRUE | TRUE | TRUE | TRUE | 32.90 |
| 8 | 0 | 1 | 0 | TRUE | TRUE | FALSE | FALSE | 25.00 |
| 9 | 0 | 1 | 0 | TRUE | TRUE | FALSE | FALSE | 25.00 |

### 4.3 Quadratic Programming (`solve_qp`)

To distribute visits across the 48 `(groupsRecr_at, activity_pattern)` units as evenly as possible across locations and in proportion to maximum activity demand, `acrer.solve_qp` solves the strictly convex Quadratic Programming problem (Goldfarb & Idnani, 1983):

$$\min_{\mathbf{x}} \left( -\mathbf{d}^T \mathbf{x} + \frac{1}{2} \mathbf{x}^T \mathbf{D} \mathbf{x} \right) \quad \text{subject to} \quad \mathbf{A}^T \mathbf{x} \ge \mathbf{b}_0$$

where:
- **Hessian Matrix ($\mathbf{D}$, $48 \times 48$)**:
  $$\mathbf{D} = \frac{1}{2}\left(\mathbf{m}_1 + \mathbf{m}_2 + \mathbf{m}_3 + \mathbf{m}_4 + \mathbf{m}_5\right)$$
  combining the reciprocal location counts $\mathbf{m}_1 = \operatorname{diag}(1/\text{loc})$, the group-level location weights $\mathbf{m}_2$, the activity demand proportions $\mathbf{m}_3 = \text{design2}^T \operatorname{diag}(1/\Sigma^2)\text{design2}$ (where $\Sigma = \sum_{i=1}^{10} \text{ActMax}_i = 443.71$), and the global coupling matrices $\mathbf{m}_4, \mathbf{m}_5$.
- **Linear Vector ($\mathbf{d}$, $48 \times 1$)**:
  $$\mathbf{d} = -\left(\frac{1}{2}\mathbf{l}_1^T + \mathbf{l}_2\right), \quad \mathbf{l}_1 = 2 \mathbf{g}_{11}\,\text{design2}, \quad \mathbf{l}_2 = -2\Sigma\,\mathbf{1}_{48}$$
- **Linear Constraints ($\mathbf{A}$, $48 \times 77$; $\mathbf{b}_0$, $77 \times 1$)**:
  Combines the 29 upper/lower constraint rows $\mathbf{lin\_mat} = [\mathbf{c}_3\text{design3};\; \text{design2};\; -\text{design2}]$ bounded by $\mathbf{lin\_cond\_max} = [\text{timeMax};\; \text{ActMax};\; \mathbf{0}]$ together with 48 non-negativity bounds $\mathbf{x} \ge \mathbf{0}$.

Solving `qp_res = acrer.solve_qp(Dmat, dvec, Amat, bvec)` yields the optimal 48-element visit vector `qp_solution` (`n_sol`).

### 4.4 Interior Point Linear Programming (`interior_point`)

Next, the 48 unit visit totals (`n_sol`) are allocated across the **133 active `(unit, Time_segment)` cells** in `Table` using the projected-gradient Interior Point LP algorithm of Vanderbei, Meketon & Freedman (1986) implemented in `acrer.interior_point`:

$$\max_{\mathbf{x} \ge \mathbf{0}} \mathbf{c}^T \mathbf{x} \quad \text{subject to} \quad \mathbf{M}\mathbf{x} \le \mathbf{b}_M$$

where $\mathbf{M} = [\mathbf{z}_{11};\; \mathbf{z}_{12}]$ ($52 \times 133$) links each active variable to its unit ($48$ rows) and time segment ($4$ rows), and $\mathbf{b}_M = [\text{n\_sol};\; \text{NumberAvail}]$ ($52 \times 1$). Reconstructing the $48 \times 4$ matrix `nt` via `reconstruct_visit_matrix` and merging with `cdata` yields the visit rate `number_of_visits` for every recreation area, activity pattern, and time segment (`result1`).

---

## 5. Vectorized Expected Visit Duration

For each of the `164,024` origin–destination–household–transport–activity combinations in `Final_table`, `acrer` computes the **expected visiting duration** (in minutes) based on available time after round-trip travel and daily monetary budget constraints:

1. **Available Activity Time**:
   $$\text{available\_time} = \text{Time\_available\_per\_time\_segment} - 2 \times \text{transport\_travel\_time\_total}$$
2. **Budget-Constrained Maximum Duration**:
   $$\text{max\_dur\_costs} = \begin{cases} \text{available\_time}, & \text{if } \text{personal\_costs} = 0 \\ \dfrac{60 \times (\text{maximum\_budget\_per\_day} - \text{travel\_costs})}{\text{personal\_costs}}, & \text{otherwise} \end{cases}$$
3. **Effective Feasible Interval $[d_{\min}, d_{\max}]$**:
   $$d_{\min} = \max(\text{maxduration}, d_{\min,\text{abs}}), \qquad d_{\max} = \min(\text{available\_time}, \min(d_{\max,\text{abs}}, \text{max\_dur\_costs}))$$
4. **Expected Visit Duration (`acrer.expected_visit_duration`)**:
   Vectorized evaluation over $[d_{\min,\text{abs}}, d_{\max,\text{abs}}]$ and $[d_{\min}, d_{\max}]$ in `duration.py` computes all `164,024` rows in **< 10 ms**. Merging with `result1` and filtering for `number_of_visits > 1e-6` and `expected_visiting_duration > 0` produces the master dataset **`fdata20`** (**`140,547` records × `13` columns**).

---

## 6. Simulation Results, Pivot Tables, and Interactive Maps

### 6.1 Running the Complete Simulation

```python
import acrer

results = acrer.run_acrer_model(output_dir="output")
fdata20 = results["fdata20"]
print(f"Simulated records: {len(fdata20):,}")
print(f"Total annual visits: {fdata20['number_of_visits'].sum():,.2f}")
print(f"Mean expected visit duration: {fdata20['expected_visiting_duration'].mean():.2f} min")
```

### 6.2 Summary Pivot Tables (`pivot.csv` – `pivot6.csv`)

`run_acrer_model` automatically generates 7 summary pivot tables (saved as CSVs in `output/`, interactive HTML tables in `output/HTML/`, and sheets in `output/acrer_pivot_results.xlsx`):

1. **`pivot`** (`generate_pivot`): Mean distance, fuel cost, activity cost, expected visiting duration, and number of visits by `(recreation_areas, transport_type_definition)` across all 9 zip codes.
2. **`pivot1`** (`percent_GT_NV_pivot`): Percentage of Grand Total number of visits (`% of All`).
3. **`pivot2`** (`percent_NV_zip_code`): Percentage of column total number of visits per zip code.
4. **`pivot3`** (`percent_GT_EVD_pivot`): Percentage of Grand Total expected visiting duration.
5. **`pivot4`** (`percent_NV_Recr`): Row-wise zip code percentage of number of visits per recreation area.
6. **`pivot5`** (`percent_EVD_zip_code`): Percentage of column total expected visiting duration per zip code.
7. **`pivot6`** (`percent_EVD_Recr`): Row-wise zip code percentage of expected visiting duration per recreation area.

#### Key Findings from the Wageningen Simulation

- **Top 4 Most Visited Recreation Areas (`pivot1`)**:
  1. **Arboretum Belmonte**: `17.37%` of total visits
  2. **Arboretum de Dreijen**: `16.96%` of total visits
  3. **Uitwaarden Wageningen**: `16.35%` of total visits
  4. **Wageningen Berg en Bergpad**: `15.96%` of total visits
- **Top 4 Areas by Share of Total Expected Visiting Duration (`pivot3`)**:
  1. **Wageningen Berg en Bergpad**: `7.60%`
  2. **Arboretum Belmonte**: `6.80%`
  3. **Arboretum de Dreijen**: `6.70%`
  4. **Uitwaarden Wageningen**: `6.56%`
- **Comparison of the Two Regional Zoos (`pivot`, `pivot1`, `pivot3`)**:
  - **Burgers' Zoo (Arnhem)**: Mean visit rate = `0.32` (`0.50%` of all visits), mean expected visiting duration = `77.86 min` (`0.30%` of total duration).
  - **Ouwehands Dierenpark (Rhenen)**: Mean visit rate = `0.03` (`0.22%` of all visits), mean expected visiting duration = `79.45 min` (`1.62%` of total duration).

### 6.3 Interactive `mapview` Maps

The package generates two interactive Leaflet/OpenStreetMap HTML maps (saved in `output/HTML/`):
1. **`zip_codes_map.html`** (`acrer.map_zip_codes()`): Displays the 9 Wageningen postal codes (`6701`–`6709`) colored with the Viridis palette, labeled by neighborhood name (`Centrum`, `Nude/Wageningen-West`, `Wageningen-Hoog`, etc.).
2. **`recreation_areas_map.html`** (`acrer.map_recreation_areas()`): Displays all 33 recreation areas around Wageningen with hover tooltips, click attribute popups (showing `RecrID`, coordinates, area type, entrance fees, and parking prices), layer switcher, and interactive zoom-to-feature legend.

```python
# Generate both maps (and optionally open them in the browser)
maps = acrer.generate_maps(output_dir="output/HTML", open_browser=False)
```

---

## 7. Adapting the Model to a New City or Region

To apply `acrer` to a new municipality or updated recreation dataset:
1. Edit the 14 CSV files in `data/basic_tables/` (keeping the same column names), such as:
   - `zip_code_coordinates.csv` (new origin postal codes and coordinates)
   - `Table_2_RecrID_type_coordinates_prices.csv` (new destination recreation areas, coordinates, and prices)
   - `Table_9_zip_code_RecrID_distances.csv` (origin–destination distances and travel times per transport mode)
2. Run `acrer.run_acrer_model(basic_tables_dir="data/basic_tables", output_dir="output")`. Both the simulation results and the two interactive maps will automatically reflect your updated tables.

---

## 8. References

- **Bervaes, J.C.A.M., H.J.J. Kroon, G.F.P. Martakis, & D.C. van der Werf (1996).** *Een model voor het gebruik van de groene ruimte in stadslandschappen (Fase I).* IBN-rapport 246. DLO-Instituut voor Bos- en Natuuronderzoek, Wageningen, 100 p.
- **Bervaes, J.C.A.M., D.C. van der Werf, G.F.P. Martakis, & A. Griffioen (1999).** *Strandrecreatie op de landaanwinning en de stranden in de omgeving.*
- **Goldfarb, D., & A. Idnani (1983).** A numerically stable dual method for solving strictly convex quadratic programs. *Mathematical Programming*, 27, 1–33.
- **Vanderbei, R.J., M.S. Meketon, & B.A. Freedman (1986).** A modification of Karmarkar's linear programming algorithm. *Algorithmica*, 1, 395–407.

---

## Appendix A: The 14 Basic Input Tables (`data/basic_tables/`)

| # | Table Name | Rows × Cols | Primary Key(s) | Description |
| :-: | :--- | :---: | :--- | :--- |
| 1 | `Table_10_hgpId_activity_time` | 260 × 10 | `hgpID`, `activity_pattern` | Min/max annual frequency and stay duration (min) per activity pattern |
| 2 | `Table_14_hgpID_groups_types` | 52 × 12 | `hgpID` | Household types, group types, adult/child ages, and dog ownership |
| 3 | `Table_15_Transport_Type_costs` | 3 × 11 | `transport_type_ID` | Transport modes (on foot, bicycle, car), speeds, distance limits & costs |
| 4 | `Table_16_hgpID_min_max_budgets` | 52 × 11 | `hgpID` | Annual and daily maximum recreation budgets per household group |
| 5 | `Table_2_RecrID_type_coordinates_prices` | 33 × 10 | `RecrID` | Recreation area names, coordinates (lat/lon), types, entrance & parking prices |
| 6 | `Table_3_RecrID_activity_pattern` | 221 × 17 | `RecrID`, `activity_pattern` | Available activity patterns per recreation area, periods & costs |
| 7 | `Table_5_activities_definition_costs` | 10 × 6 | `activity_pattern` | Activity pattern definitions and fixed/hourly/per-person costs |
| 8 | `Table_7_zip_hgpID_budget` | 468 × 12 | `zip_code`, `hgpID` | Distribution and counts of household groups across origin zip codes |
| 9 | `Table_9_zip_code_RecrID_distances` | 891 × 8 | `ID_origin_area`, `RecrID` | Distances (km), travel times (sec), and speeds by zip code, area & mode |
| 10 | `Time_segment_selected` | 80 × 5 | `RecrID`, `Time_segment` | Available days and daily minutes per time segment (`1..4`) |
| 11 | `hgpID_budget` | 52 × 16 | `hgpID` | Consolidated household group demographics and recreation budgets |
| 12 | `hgpID_household_group_types` | 52 × 12 | `hgpID` | Household and recreation group classification lookup |
| 13 | `hgpID_transportID` | 124 × 2 | `hgpID`, `transport_type_ID` | Eligible transport modes per household group |
| 14 | `zip_code_coordinates` | 9 × 3 | `zip_code` | Wageningen 4-digit postal codes (`6701`–`6709`) and coordinates |

---

## Appendix B: Python Dependencies & `solve_qp` Example

### Required Python Packages

- **`numpy`** (`>= 1.20.0`): Matrix algebra, active-set KKT solver, interior point LP solver, and vectorized duration integrals.
- **`pandas`** (`>= 1.5.0`): Relational table manipulation, cross-tabulation, and pivot table generation.
- **`scipy`** (`>= 1.9.0`): Numerical optimization utilities and fallback solvers.
- **`openpyxl`** (`>= 3.0.0`): Multi-sheet Excel export (`acrer_pivot_results.xlsx`, `Basic_Tables.xlsx`).
- **`sqlite3`** (Python standard library): In-memory and file-based relational SQL query execution.

### Example: Solving a Constrained Quadratic Program with `acrer.solve_qp`

Minimize:
$$z = x_1 - 2x_2 + 4x_3 + x_1^2 + 2x_2^2 + 3x_3^2 + x_1 x_3$$
subject to:
$$\begin{aligned}
2x_1 + 3x_2 + 4x_3 &= 5 && \text{(1 equality constraint: } \text{meq} = 1\text{)} \\
-3x_1 - 4x_2 + 2x_3 &\ge -10 && \text{(inequality)} \\
-3x_1 + 2x_2 + x_3 &\ge 2 && \text{(inequality)} \\
0 \le x_1 \le 5,\;\; 1 \le x_2 &\le 5,\;\; 0 \le x_3 \le 5 && \text{(lower & upper bounds)}
\end{aligned}$$

```python
import numpy as np
import acrer

Dmat = np.array([
    [2.0, 0.0, 1.0],
    [0.0, 4.0, 0.0],
    [1.0, 0.0, 6.0],
])
dvec = np.array([-1.0, 2.0, -4.0])

# Constraint rows (transposed to 3 x 9 for Amat^T x >= bvec)
A_rows = np.array([
    [ 2.0,  3.0,  4.0],  # equality: 2*x1 + 3*x2 + 4*x3 = 5
    [-3.0, -4.0,  2.0],  # >= -10
    [-3.0,  2.0,  1.0],  # >= 2
    [ 1.0,  0.0,  0.0],  # x1 >= 0
    [ 0.0,  1.0,  0.0],  # x2 >= 1
    [ 0.0,  0.0,  1.0],  # x3 >= 0
    [-1.0,  0.0,  0.0],  # -x1 >= -5
    [ 0.0, -1.0,  0.0],  # -x2 >= -5
    [ 0.0,  0.0, -1.0],  # -x3 >= -5
])
Amat = A_rows.T
bvec = np.array([5.0, -10.0, 2.0, 0.0, 1.0, 0.0, -5.0, -5.0, -5.0])

sol = acrer.solve_qp(Dmat, dvec, Amat, bvec, meq=1)
print("Optimal solution:", np.round(sol["solution"], 8))
# [0.29045402, 1.41327125, 0.04481956]
print("Objective value:", round(sol["value"], 6))
# 1.741269
print("Unconstrained solution:", np.round(sol["unconstrained_solution"], 7))
# [-0.1818182, 0.5, -0.6363636]
```

