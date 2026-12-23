"""
Relational Queries Engine and Basic/Complete Tables Manager for ACRER.
Converted from Run_Queries.R and Wageningen_SQLite_2023.R (Martakis, 2021).

Manages the 14 Basic Tables (`dataset1` / `my_basic_tables`) and combines them
via the 13 relational SQL queries (`QUERIES`) into the Complete Tables (`dataset2`:
`Final_table`, `data`, `ActInfo`, `TimeInfo`, and the 9 intermediate SQL tables).
"""

import html
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple, Union
import pandas as pd
from acrer.db import wageningen_conn
from acrer.queries_sql import QUERIES


# Exact 14 Basic Tables in R's `my_basic_tables` (`dataset1`) order (Run_Queries.R lines 101-118)
BASIC_TABLE_NAMES: List[str] = [
    "Table_10_hgpId_activity_time",
    "Table_14_hgpID_groups_types",
    "Table_15_Transport_Type_costs",
    "Table_16_hgpID_min_max_budgets",
    "Table_2_RecrID_type_coordinates_prices",
    "Table_3_RecrID_activity_pattern",
    "Table_5_activities_definition_costs",
    "Table_7_zip_hgpID_budget",
    "Table_9_zip_code_RecrID_distances",
    "Time_segment_selected",
    "hgpID_budget",
    "hgpID_household_group_types",
    "hgpID_transportID",
    "zip_code_coordinates",
]

BASIC_TABLE_DESCRIPTIONS: Dict[str, str] = {
    "Table_10_hgpId_activity_time": "Household group (hgpID) minimum/maximum activity frequency and duration preferences per activity pattern.",
    "Table_14_hgpID_groups_types": "Household group (hgpID) demographic definitions, household types, group types, adults, children, and dogs.",
    "Table_15_Transport_Type_costs": "Transport mode definitions (walking, cycling, car), speeds, distance limits, waiting times, and per-km/fixed costs.",
    "Table_16_hgpID_min_max_budgets": "Household group (hgpID) annual and daily maximum recreation budgets.",
    "Table_2_RecrID_type_coordinates_prices": "Recreation areas (RecrID), names, geographic coordinates (Latitude/Longitude), area types, entrance fees, and parking prices.",
    "Table_3_RecrID_activity_pattern": "Available activity patterns per recreation area (RecrID), seasonal periods, coordinates, and entrance/activity costs.",
    "Table_5_activities_definition_costs": "Definitions of the 10 recreation activity patterns and their fixed, hourly, and per-person costs.",
    "Table_7_zip_hgpID_budget": "Distribution of household groups (hgpID) across origin zip codes (zip_code) and group counts.",
    "Table_9_zip_code_RecrID_distances": "Origin-destination distances (km), travel times (sec), and speeds between zip codes and recreation areas by transport mode.",
    "Time_segment_selected": "Available days and daily hours per time segment (Time_segment 1..4) for each recreation area (RecrID).",
    "hgpID_budget": "Consolidated household group (hgpID) demographics and annual/daily recreation budgets.",
    "hgpID_household_group_types": "Household group (hgpID) classification lookup table.",
    "hgpID_transportID": "Mapping of eligible transport modes (transport_type_ID) per household group (hgpID).",
    "zip_code_coordinates": "Origin postal codes (zip_code) and their geographic coordinates (Latitude, Longitude).",
}

# Intermediate and final SQL tables created by Run_Queries
SQL_PIPELINE_TABLES: List[str] = [
    "Table_8_hgpID_transportID_costs",
    "RecrID_activities_costs_prices",
    "zip_code_hgpID_budget",
    "zip_code_Recr_hgpID",
    "hgpID_Recr_activities_costs",
    "zip_code_Recr_hgpID_transport_costs",
    "zip_code_Recr_hgpID_transport_activities_costs",
    "z_c_R_hgpID_transport_activities_costs_A",
    "zip_code_Recr_hgpID_transport_activities_costs_B",
    "Final_table",
]

COMPLETE_TABLE_NAMES: List[str] = SQL_PIPELINE_TABLES + ["data", "ActInfo", "TimeInfo"]


def _format_num_str(val) -> str:
    if pd.isna(val):
        return ""
    s = str(val).strip()
    try:
        f = float(s)
        if f.is_integer():
            return str(int(f))
        return s
    except ValueError:
        return s


def _normalize_basic_table_types(name: str, df: pd.DataFrame) -> pd.DataFrame:
    """
    Ensure column types match Basic_Tables.db schema when loaded from CSV or DataFrame
    so that SQLite queries produce identical results to R's RSQLite / sqldf pipeline.
    """
    out = df.copy()
    if name == "Table_10_hgpId_activity_time":
        for col in ("minimum_number_of_times_per_activity", "maximum_number_of_times_per_activity"):
            if col in out.columns:
                out[col] = out[col].map(_format_num_str)
    elif name == "zip_code_coordinates":
        for col in ("Latitude", "Longitude"):
            if col in out.columns:
                out[col] = out[col].astype(str)
    return out


def load_basic_tables(
    source: Optional[Union[str, Path, sqlite3.Connection, Dict[str, pd.DataFrame], Sequence[pd.DataFrame]]] = None,
    db_choice: Union[int, str] = 1,
    db_path: Optional[str] = None,
) -> Dict[str, pd.DataFrame]:
    """
    Load the 14 Basic Tables (`dataset1` / `my_basic_tables`) into a dictionary of DataFrames.

    Parameters
    ----------
    source : dict, list, str, Path, or sqlite3.Connection, optional
        - If `dict[str, pd.DataFrame]`: returns a normalized copy of the 14 tables.
        - If `list` or `tuple` of 14 DataFrames: maps them in R's `my_basic_tables` order (`BASIC_TABLE_NAMES`).
        - If directory `Path`/`str` (e.g. `"data/basic_tables"`): reads `<table_name>.csv` for each of the 14 tables.
        - If `.db` file `Path`/`str` or `sqlite3.Connection`: reads the 14 tables from SQLite.
        - If `None`: checks ` ./data/basic_tables/` first (so user CSV edits are picked up automatically),
          then bundled `extdata/basic_tables/`, then `Basic_Tables.db`.

    Returns
    -------
    dict of str -> pd.DataFrame
        Ordered dictionary of the 14 basic tables keyed by table name.
    """
    # 1. Dictionary of DataFrames
    if isinstance(source, dict):
        result: Dict[str, pd.DataFrame] = {}
        for name in BASIC_TABLE_NAMES:
            if name not in source:
                raise KeyError(f"Missing required basic table '{name}' in dataset1 dictionary.")
            result[name] = _normalize_basic_table_types(name, source[name])
        for k, v in source.items():
            if k not in result and isinstance(v, pd.DataFrame):
                result[k] = v.copy()
        return result

    # 2. Sequence (list/tuple) of 14 DataFrames in R's `my_basic_tables` order
    if isinstance(source, (list, tuple)):
        if len(source) < len(BASIC_TABLE_NAMES):
            raise ValueError(
                f"Expected at least {len(BASIC_TABLE_NAMES)} DataFrames in dataset1 list, got {len(source)}."
            )
        return {
            name: _normalize_basic_table_types(name, source[idx])
            for idx, name in enumerate(BASIC_TABLE_NAMES)
        }

    # 3. Direct SQLite connection
    if isinstance(source, sqlite3.Connection):
        return {
            name: _normalize_basic_table_types(name, pd.read_sql_query(f'SELECT * FROM "{name}"', source))
            for name in BASIC_TABLE_NAMES
        }

    # 4. Path or string (directory of CSVs or SQLite .db file)
    if isinstance(source, (str, Path)):
        p = Path(source)
        if p.is_dir():
            result = {}
            for name in BASIC_TABLE_NAMES:
                csv_file = p / f"{name}.csv"
                if not csv_file.is_file():
                    raise FileNotFoundError(f"Basic table CSV not found: {csv_file}")
                result[name] = _normalize_basic_table_types(name, pd.read_csv(csv_file))
            return result
        elif p.is_file():
            conn = sqlite3.connect(f"file:{p.resolve()}?mode=ro", uri=True)
            try:
                return {
                    name: _normalize_basic_table_types(name, pd.read_sql_query(f'SELECT * FROM "{name}"', conn))
                    for name in BASIC_TABLE_NAMES
                }
            finally:
                conn.close()
        else:
            raise FileNotFoundError(f"Basic tables source path does not exist: {p}")

    # 5. Default automatic resolution when source is None:
    # Check workspace `data/basic_tables/` CSVs first if no custom db_path was requested
    if db_path is None:
        cwd_csv_dir = Path.cwd() / "data" / "basic_tables"
        if cwd_csv_dir.is_dir() and all((cwd_csv_dir / f"{name}.csv").is_file() for name in BASIC_TABLE_NAMES):
            return load_basic_tables(cwd_csv_dir)

        bundled_csv_dir = Path(__file__).resolve().parent / "extdata" / "basic_tables"
        if bundled_csv_dir.is_dir() and all((bundled_csv_dir / f"{name}.csv").is_file() for name in BASIC_TABLE_NAMES):
            return load_basic_tables(bundled_csv_dir)

    conn = wageningen_conn(db_choice=1, db_path=db_path)
    try:
        return {
            name: _normalize_basic_table_types(name, pd.read_sql_query(f'SELECT * FROM "{name}"', conn))
            for name in BASIC_TABLE_NAMES
        }
    finally:
        conn.close()


def _render_tables_html_report(
    tables: Dict[str, pd.DataFrame],
    title: str,
    subtitle: str,
    descriptions: Optional[Dict[str, str]] = None,
    queries_map: Optional[Dict[str, str]] = None,
    max_rows: Optional[int] = None,
) -> str:
    """
    Render an interactive tabbed HTML viewer for a collection of tables
    (mirroring R's `Basic_Tables.Rmd` and `SQL_created_tables.Rmd`).
    """
    descriptions = descriptions or {}
    queries_map = queries_map or {}

    nav_buttons = []
    tab_panels = []

    for idx, (name, df) in enumerate(tables.items()):
        active_cls = "active" if idx == 0 else ""
        total_rows, total_cols = df.shape
        desc = descriptions.get(name, "")
        sql_text = queries_map.get(name, "")

        nav_buttons.append(
            f'<button class="tab-btn {active_cls}" onclick="showTab(\'tab-{idx}\', this)">'
            f'<span class="tab-name">{html.escape(name)}</span>'
            f'<span class="tab-badge">{total_rows:,} &times; {total_cols}</span>'
            f"</button>"
        )

        display_df = df.head(max_rows) if (max_rows and total_rows > max_rows) else df
        trunc_note = (
            f'<div class="trunc-note">Showing first {len(display_df):,} of {total_rows:,} rows '
            f"(full table exported to CSV).</div>"
            if (max_rows and total_rows > max_rows)
            else ""
        )
        desc_html = f'<p class="table-desc">{html.escape(desc)}</p>' if desc else ""
        sql_html = (
            f'<details class="sql-details"><summary>View SQL Query used to build <code>{html.escape(name)}</code></summary>'
            f"<pre>{html.escape(sql_text)}</pre></details>"
            if sql_text
            else ""
        )

        table_html = display_df.to_html(index=False, classes="data-table", border=0)

        tab_panels.append(
            f'<div id="tab-{idx}" class="tab-panel {active_cls}">'
            f'<div class="panel-header">'
            f"<h2>{idx + 1}. {html.escape(name)} "
            f'<small>({total_rows:,} rows, {total_cols} columns)</small></h2>'
            f"{desc_html}"
            f"{sql_html}"
            f"{trunc_note}"
            f"</div>"
            f'<div class="table-scroll">{table_html}</div>'
            f"</div>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(title)} — ACRER</title>
<style>
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: #f3f4f6;
    color: #111827;
  }}
  header {{
    background: #1f2937;
    color: #ffffff;
    padding: 16px 24px;
    border-bottom: 1px solid #374151;
  }}
  header h1 {{
    margin: 0 0 4px 0;
    font-size: 18px;
  }}
  header p {{
    margin: 0;
    font-size: 13px;
    color: #9ca3af;
  }}
  .layout {{
    display: flex;
    min-height: calc(100vh - 68px);
  }}
  .sidebar {{
    width: 310px;
    background: #ffffff;
    border-right: 1px solid #e5e7eb;
    padding: 12px;
    box-sizing: border-box;
    flex-shrink: 0;
    overflow-y: auto;
  }}
  .tab-btn {{
    width: 100%;
    text-align: left;
    background: transparent;
    border: 1px solid transparent;
    padding: 8px 10px;
    margin-bottom: 4px;
    border-radius: 6px;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12.5px;
    color: #374151;
  }}
  .tab-btn:hover {{
    background: #f9fafb;
  }}
  .tab-btn.active {{
    background: #eff6ff;
    border-color: #bfdbfe;
    color: #1d4ed8;
    font-weight: 600;
  }}
  .tab-name {{
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    margin-right: 6px;
  }}
  .tab-badge {{
    font-size: 11px;
    background: #e5e7eb;
    color: #374151;
    padding: 2px 6px;
    border-radius: 999px;
    flex-shrink: 0;
  }}
  .tab-btn.active .tab-badge {{
    background: #dbeafe;
    color: #1e40af;
  }}
  .content {{
    flex: 1;
    padding: 20px 24px;
    overflow-x: hidden;
  }}
  .tab-panel {{
    display: none;
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 18px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  }}
  .tab-panel.active {{
    display: block;
  }}
  .panel-header h2 {{
    margin: 0 0 6px 0;
    font-size: 17px;
  }}
  .panel-header h2 small {{
    font-weight: normal;
    color: #6b7280;
    font-size: 13px;
  }}
  .table-desc {{
    margin: 4px 0 12px 0;
    color: #4b5563;
    font-size: 13.5px;
  }}
  .trunc-note {{
    margin: 8px 0 12px 0;
    padding: 6px 10px;
    background: #fffbeb;
    border: 1px solid #fde68a;
    color: #92400e;
    border-radius: 4px;
    font-size: 12.5px;
  }}
  .sql-details {{
    margin: 8px 0 12px 0;
    font-size: 12.5px;
  }}
  .sql-details summary {{
    cursor: pointer;
    color: #2563eb;
    font-weight: 500;
  }}
  .sql-details pre {{
    background: #1f2937;
    color: #f9fafb;
    padding: 12px;
    border-radius: 6px;
    overflow-x: auto;
    font-size: 12px;
    line-height: 1.45;
  }}
  .table-scroll {{
    overflow-x: auto;
    max-height: 72vh;
    overflow-y: auto;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
  }}
  table.data-table {{
    border-collapse: collapse;
    width: 100%;
    font-size: 12.5px;
  }}
  table.data-table th {{
    position: sticky;
    top: 0;
    background: #f9fafb;
    color: #111827;
    text-align: left;
    padding: 8px 10px;
    border-bottom: 2px solid #e5e7eb;
    white-space: nowrap;
  }}
  table.data-table td {{
    padding: 6px 10px;
    border-bottom: 1px solid #f3f4f6;
    white-space: nowrap;
  }}
  table.data-table tr:hover td {{
    background: #f9fafb;
  }}
</style>
</head>
<body>
<header>
  <h1>{html.escape(title)}</h1>
  <p>{html.escape(subtitle)}</p>
</header>
<div class="layout">
  <div class="sidebar">
    {"".join(nav_buttons)}
  </div>
  <div class="content">
    {"".join(tab_panels)}
  </div>
</div>
<script>
  function showTab(tabId, btn) {{
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
    btn.classList.add('active');
  }}
</script>
</body>
</html>
"""


def save_basic_tables(
    tables: Dict[str, pd.DataFrame],
    output_dir: Union[str, Path],
    save_excel: bool = True,
    save_sqlite: bool = False,
    save_html: bool = True,
    html_path: Optional[Union[str, Path]] = None,
) -> Dict[str, Path]:
    """
    Save all 14 Basic Tables to human-editable CSV files, an Excel workbook (`Basic_Tables.xlsx`),
    optional SQLite database (`Basic_Tables.db`), and an interactive HTML report (`Basic_Tables.html`).

    Parameters
    ----------
    tables : dict of str -> pd.DataFrame
        Dictionary of the 14 basic tables.
    output_dir : str or Path
        Directory where CSV files (and Excel/SQLite files) will be written.
    save_excel : bool, default True
        If True, writes all 14 tables as sheets in `Basic_Tables.xlsx`.
    save_sqlite : bool, default False
        If True, writes all 14 tables to `Basic_Tables.db` in `output_dir`.
    save_html : bool, default True
        If True, renders an interactive HTML viewer (`Basic_Tables.html`, mirroring R's `Basic_Tables.Rmd`).
    html_path : str or Path, optional
        Custom path for `Basic_Tables.html`.

    Returns
    -------
    dict of str -> Path
        Paths to the saved CSV, Excel, SQLite, and HTML files.
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    for name in BASIC_TABLE_NAMES:
        if name in tables:
            csv_file = out_dir / f"{name}.csv"
            tables[name].to_csv(csv_file, index=False)
            saved[name] = csv_file

    if save_excel:
        xlsx_file = out_dir / "Basic_Tables.xlsx"
        with pd.ExcelWriter(xlsx_file, engine="openpyxl") as writer:
            for name in BASIC_TABLE_NAMES:
                if name in tables:
                    sheet_name = name[:31]
                    tables[name].to_excel(writer, sheet_name=sheet_name, index=False)
        saved["Basic_Tables_xlsx"] = xlsx_file

    if save_sqlite:
        db_file = out_dir / "Basic_Tables.db"
        if db_file.exists():
            db_file.unlink()
        conn = sqlite3.connect(db_file)
        try:
            for name in BASIC_TABLE_NAMES:
                if name in tables:
                    df_norm = _normalize_basic_table_types(name, tables[name])
                    df_norm.to_sql(name, conn, index=False)
        finally:
            conn.close()
        saved["Basic_Tables_db"] = db_file

    if save_html:
        target_html = Path(html_path) if html_path else (out_dir / "Basic_Tables.html")
        target_html.parent.mkdir(parents=True, exist_ok=True)
        html_str = _render_tables_html_report(
            tables={k: tables[k] for k in BASIC_TABLE_NAMES if k in tables},
            title="ACRER — The 14 Basic Input Tables (dataset1)",
            subtitle="Editable relational input tables for zip codes, recreation areas, household groups, activities, and transport modes",
            descriptions=BASIC_TABLE_DESCRIPTIONS,
            max_rows=None,
        )
        target_html.write_text(html_str, encoding="utf-8")
        saved["Basic_Tables_html"] = target_html

    return saved


def save_complete_tables(
    complete_tables: Dict[str, pd.DataFrame],
    output_dir: Union[str, Path],
    save_html: bool = True,
    html_path: Optional[Union[str, Path]] = None,
    max_html_rows: int = 200,
) -> Dict[str, Path]:
    """
    Save the SQL-created Complete Tables (`Final_table`, `data`, `ActInfo`, `TimeInfo`,
    and intermediate relational tables) to CSV files and an interactive HTML report
    (`SQL_created_tables.html`, mirroring R's `SQL_created_tables.Rmd`).
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    # Always save the 4 core complete tables (Final_table, data, ActInfo, TimeInfo) + any intermediate tables present
    for name, df in complete_tables.items():
        if isinstance(df, pd.DataFrame):
            csv_file = out_dir / f"{name}.csv"
            df.to_csv(csv_file, index=False)
            saved[name] = csv_file

    if save_html:
        target_html = Path(html_path) if html_path else (out_dir / "SQL_created_tables.html")
        target_html.parent.mkdir(parents=True, exist_ok=True)
        # Order with the 4 primary output tables first for convenient inspection, followed by the 9 intermediate SQL tables
        display_order = ["data", "ActInfo", "TimeInfo", "Final_table"] + [
            t for t in SQL_PIPELINE_TABLES if t != "Final_table"
        ]
        ordered_tables = {
            k: complete_tables[k]
            for k in display_order
            if k in complete_tables and isinstance(complete_tables[k], pd.DataFrame)
        }
        html_str = _render_tables_html_report(
            tables=ordered_tables,
            title="ACRER — SQL-Created Complete Tables (dataset2)",
            subtitle="Complete relational tables synthesized by combining the 14 Basic Tables with the 13 SQL Queries",
            queries_map=QUERIES,
            max_rows=max_html_rows,
        )
        target_html.write_text(html_str, encoding="utf-8")
        saved["SQL_created_tables_html"] = target_html

    return saved


def run_queries(
    dataset1: Optional[
        Union[
            sqlite3.Connection,
            Dict[str, pd.DataFrame],
            Sequence[pd.DataFrame],
            str,
            Path,
        ]
    ] = None,
    conn: Optional[sqlite3.Connection] = None,
    db_choice: Union[int, str] = 1,
    db_path: Optional[str] = None,
    return_all_tables: bool = False,
) -> Union[Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame], Dict[str, pd.DataFrame]]:
    """
    Execute the 13 ACRER relational SQL queries on the 14 Basic Tables (`dataset1`)
    or a SQLite database connection (`conn`) to produce the Complete Tables:
    `(Final_table, data, ActInfo, TimeInfo)` (or all 13 SQL-created tables when `return_all_tables=True`).

    Supports both R's calling convention `Run_Queries(dataset1)` and `run_queries(conn=...)`.

    Parameters
    ----------
    dataset1 : dict, list, str, Path, or sqlite3.Connection, optional
        The 14 basic tables (as a dict of DataFrames, list of 14 DataFrames in R's `my_basic_tables`
        order, directory path containing the 14 CSV files, or SQLite connection).
    conn : sqlite3.Connection, optional
        SQLite database connection (for backwards compatibility).
    db_choice : int or str, default 1
        1 for Basic tables, 2 for pre-built Wageningen_complete_tables.db.
    db_path : str, optional
        Optional path to SQLite database file or directory.
    return_all_tables : bool, default False
        If False (default), returns the 4-tuple `(Final_table, data, ActInfo, TimeInfo)`.
        If True, returns a dictionary containing all 13 SQL-created tables (`SQL_PIPELINE_TABLES`
        plus `'data'`, `'ActInfo'`, `'TimeInfo'`).

    Returns
    -------
    tuple or dict
        `(Final_table, data, ActInfo, TimeInfo)` by default, or `dict[str, pd.DataFrame]` if `return_all_tables=True`.
    """
    # Handle positional `run_queries(conn)` backwards compatibility
    if isinstance(dataset1, sqlite3.Connection) and conn is None:
        conn = dataset1
        dataset1 = None

    # Case A: User supplied `dataset1` (dict of 14 DataFrames, list of 14 DataFrames, or directory of CSVs)
    if dataset1 is not None:
        basic_tables = load_basic_tables(dataset1)
        mem_conn = sqlite3.connect(":memory:")
        try:
            for tbl_name, df_tbl in basic_tables.items():
                df_norm = _normalize_basic_table_types(tbl_name, df_tbl)
                df_norm.to_sql(tbl_name, mem_conn, index=False)

            all_created: Dict[str, pd.DataFrame] = {}
            for tbl_name in SQL_PIPELINE_TABLES:
                qry = QUERIES[tbl_name]
                mem_conn.execute(f'CREATE TABLE "{tbl_name}" AS {qry.strip()}')
                if return_all_tables or tbl_name == "Final_table":
                    all_created[tbl_name] = pd.read_sql_query(f'SELECT * FROM "{tbl_name}"', mem_conn)

            final_table = all_created["Final_table"]
            data = pd.read_sql_query(QUERIES["data"], mem_conn)
            act_info = pd.read_sql_query(QUERIES["ActInfo"], mem_conn)
            time_info = pd.read_sql_query(QUERIES["TimeInfo"], mem_conn)

            if return_all_tables:
                all_created["data"] = data
                all_created["ActInfo"] = act_info
                all_created["TimeInfo"] = time_info
                return all_created

            return final_table, data, act_info, time_info
        finally:
            mem_conn.close()

    # Case B: No explicit `conn` or `dataset1` provided, and `db_choice == 1`:
    # Load via `load_basic_tables` (which picks up user CSV edits in `data/basic_tables/` if present!)
    if conn is None and str(db_choice).lower() in ("1", "basic", "basic_tables"):
        basic_tables = load_basic_tables(db_choice=db_choice, db_path=db_path)
        return run_queries(dataset1=basic_tables, return_all_tables=return_all_tables)

    # Case C: Explicit SQLite connection `conn` or `db_choice == 2`
    close_at_end = False
    if conn is None:
        conn = wageningen_conn(db_choice=db_choice, db_path=db_path)
        close_at_end = True

    try:
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Final_table';")
        has_final = cur.fetchone() is not None

        if has_final and not return_all_tables:
            final_table = pd.read_sql_query("SELECT * FROM Final_table", conn)
            data = pd.read_sql_query(QUERIES["data"], conn)
            act_info = pd.read_sql_query(QUERIES["ActInfo"], conn)
            time_info = pd.read_sql_query(QUERIES["TimeInfo"], conn)
            return final_table, data, act_info, time_info

        # Build in-memory database from `conn` base tables
        mem_conn = sqlite3.connect(":memory:")
        try:
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            tables = [r[0] for r in cur.fetchall()]

            for tbl in tables:
                df_t = pd.read_sql_query(f'SELECT * FROM "{tbl}"', conn)
                df_t = _normalize_basic_table_types(tbl, df_t)
                df_t.to_sql(tbl, mem_conn, index=False)

            all_created = {}
            for tbl_name in SQL_PIPELINE_TABLES:
                if tbl_name not in tables:
                    qry = QUERIES[tbl_name]
                    mem_conn.execute(f'CREATE TABLE "{tbl_name}" AS {qry.strip()}')
                if return_all_tables or tbl_name == "Final_table":
                    all_created[tbl_name] = pd.read_sql_query(f'SELECT * FROM "{tbl_name}"', mem_conn)

            final_table = all_created["Final_table"]
            data = pd.read_sql_query(QUERIES["data"], mem_conn)
            act_info = pd.read_sql_query(QUERIES["ActInfo"], mem_conn)
            time_info = pd.read_sql_query(QUERIES["TimeInfo"], mem_conn)

            if return_all_tables:
                all_created["data"] = data
                all_created["ActInfo"] = act_info
                all_created["TimeInfo"] = time_info
                return all_created

            return final_table, data, act_info, time_info
        finally:
            mem_conn.close()

    finally:
        if close_at_end:
            conn.close()


# R ACRER function alias
Run_Queries = run_queries
