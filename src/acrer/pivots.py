"""
Pivot Tables and Summaries for ACRER.
Converted from generate_pivot.R, save_pivots.R, and percent_*.R (Martakis, 2021).

Provides both the exact R ACRER multi-metric outline pivot tables (matching
pivottabler::PivotTable$asDataFrame() in pivot.csv - pivot6.csv) and Pythonic
pandas pivot helpers.
"""

from pathlib import Path
from typing import Optional, Union, List, Dict
import numpy as np
import pandas as pd


def _make_r_unique_rownames(names: List[str]) -> List[str]:
    """
    Replicate R's make.unique() for DataFrame row names:
    First occurrence is unchanged ('bicycle'), second is 'bicycle.1', third is 'bicycle.2', etc.
    """
    counts: Dict[str, int] = {}
    result: List[str] = []
    for name in names:
        if name not in counts:
            counts[name] = 0
            result.append(name)
        else:
            counts[name] += 1
            result.append(f"{name}.{counts[name]}")
    return result


def generate_pivot(my_data: pd.DataFrame) -> pd.DataFrame:
    """
    Port of generate_pivot.R (Martakis, 2021).

    Generates the 8-metric outline summary pivot table across recreation_areas,
    transport_type_definition, and zip_code, matching R's `generate_pivot(my_data)`
    and `pivot.csv`.
    """
    if my_data.empty:
        return pd.DataFrame()

    # Check if all columns required for full R pivot are present
    required_cols = {
        "recreation_areas",
        "transport_type_definition",
        "zip_code",
        "distances_km",
        "fuel_cost_total",
        "total_activities_costs",
        "number_of_visits",
        "expected_visiting_duration",
    }
    if not required_cols.issubset(my_data.columns):
        # Fallback for partial synthetic DataFrames
        val_cols = [
            c for c in [
                "distances_km", "fuel_cost_total", "total_activities_costs",
                "number_of_visits", "expected_visiting_duration"
            ] if c in my_data.columns
        ]
        agg_map = {
            "distances_km": "mean",
            "fuel_cost_total": "mean",
            "total_activities_costs": "mean",
            "number_of_visits": "sum",
            "expected_visiting_duration": "sum",
        }
        return pd.pivot_table(
            my_data,
            index=["recreation_areas", "transport_type_definition"],
            columns="zip_code",
            values=val_cols,
            aggfunc={c: agg_map[c] for c in val_cols},
            fill_value=0.0,
        )

    zip_codes = sorted(my_data["zip_code"].unique())
    recr_areas = sorted(my_data["recreation_areas"].unique())

    metric_names = [
        "distances_km",
        "Count_hgpID",
        "total_fuel_cost",
        "T_activ_costs",
        "Sum_of_number_of_visits",
        "expected_visiting_duration",
        "mean_of_visits",
        "mean_exp_visit_duration",
    ]
    col_groups = [str(z) for z in zip_codes] + ["All_zip_codes"]
    columns = [f"{cg} {m}" for cg in col_groups for m in metric_names]

    def _compute_8_metrics(sub: pd.DataFrame) -> List[float]:
        n = len(sub)
        if n == 0:
            return [np.nan] * 8
        return [
            float(sub["distances_km"].mean()),
            float(n),
            float(sub["fuel_cost_total"].mean()),
            float(sub["total_activities_costs"].mean()),
            float(sub["number_of_visits"].sum()),
            float(sub["expected_visiting_duration"].sum()),
            float(sub["number_of_visits"].mean()),
            float(sub["expected_visiting_duration"].mean()),
        ]

    # Pre-group for fast lookup
    by_rtz = {k: v for k, v in my_data.groupby(["recreation_areas", "transport_type_definition", "zip_code"])}
    by_rt = {k: v for k, v in my_data.groupby(["recreation_areas", "transport_type_definition"])}
    by_rz = {k: v for k, v in my_data.groupby(["recreation_areas", "zip_code"])}
    by_r = {k: v for k, v in my_data.groupby("recreation_areas")}
    by_z = {k: v for k, v in my_data.groupby("zip_code")}

    empty_df = my_data.iloc[0:0]
    rows_data: List[List[float]] = []
    raw_row_names: List[str] = []

    for area in recr_areas:
        # 1. Outline group header row
        raw_row_names.append(f"{area} ")
        rows_data.append([np.nan] * len(columns))

        area_df = by_r.get(area, empty_df)
        transports = sorted(area_df["transport_type_definition"].unique())

        # 2. Transport type rows within area
        for tr in transports:
            raw_row_names.append(str(tr))
            row_vals: List[float] = []
            for z in zip_codes:
                sub = by_rtz.get((area, tr, z), empty_df)
                row_vals.extend(_compute_8_metrics(sub))
            row_vals.extend(_compute_8_metrics(by_rt.get((area, tr), empty_df)))
            rows_data.append(row_vals)

        # 3. All_transport_types and Total (area) rows
        area_row_vals: List[float] = []
        for z in zip_codes:
            sub = by_rz.get((area, z), empty_df)
            area_row_vals.extend(_compute_8_metrics(sub))
        area_row_vals.extend(_compute_8_metrics(area_df))

        raw_row_names.append("All_transport_types")
        rows_data.append(list(area_row_vals))

        raw_row_names.append(f"Total ({area}) ")
        rows_data.append(list(area_row_vals))

    # 4. Grand Total row
    total_row_vals: List[float] = []
    for z in zip_codes:
        total_row_vals.extend(_compute_8_metrics(by_z.get(z, empty_df)))
    total_row_vals.extend(_compute_8_metrics(my_data))
    raw_row_names.append("Total ")
    rows_data.append(total_row_vals)

    unique_row_names = _make_r_unique_rownames(raw_row_names)
    return pd.DataFrame(rows_data, index=unique_row_names, columns=columns)


def _build_4metric_outline_pivot(
    my_data: pd.DataFrame,
    row_outer_col: str,
    row_inner_col: str,
    col_group_col: str,
    inner_total_label: str,
    col_total_label: str,
    metric_names: List[str],
    value_col: str,
    denom_mode: str,
    count_first: bool,
) -> pd.DataFrame:
    """
    Generic builder for the 6 R percentage pivot tables (pivot1.csv - pivot6.csv).

    Parameters
    ----------
    denom_mode : str
        - 'grand_total': 3rd metric is GrandTotal across entire dataset
        - 'row_outer_total': 3rd metric is total of `value_col` for the current `row_outer_col` group
                             (or grand total on the final 'Total ' row)
    count_first : bool
        - If True: metrics are [Count_hgpID, sum_val, denom, pct] (used in pivot1 & pivot3)
        - If False: metrics are [sum_val, Count_hgpID, denom, pct] (used in pivot2, pivot4, pivot5, pivot6)
    """
    if my_data.empty:
        return pd.DataFrame()

    outer_vals = sorted(my_data[row_outer_col].unique())
    col_vals = sorted(my_data[col_group_col].unique())

    col_groups = [str(c) for c in col_vals] + [col_total_label]
    columns = [f"{cg} {m}" for cg in col_groups for m in metric_names]

    grand_total_val = float(my_data[value_col].sum())

    by_oic = {k: v for k, v in my_data.groupby([row_outer_col, row_inner_col, col_group_col])}
    by_oi = {k: v for k, v in my_data.groupby([row_outer_col, row_inner_col])}
    by_oc = {k: v for k, v in my_data.groupby([row_outer_col, col_group_col])}
    by_o = {k: v for k, v in my_data.groupby(row_outer_col)}
    by_c = {k: v for k, v in my_data.groupby(col_group_col)}

    empty_df = my_data.iloc[0:0]
    rows_data: List[List[float]] = []
    raw_row_names: List[str] = []

    def _cell_4_metrics(sub: pd.DataFrame, denom: float) -> List[float]:
        n = len(sub)
        if n == 0:
            if count_first:
                return [np.nan, np.nan, denom, np.nan]
            else:
                return [np.nan, np.nan, denom, np.nan]
        s_val = float(sub[value_col].sum())
        pct = (s_val / denom * 100.0) if denom != 0 else np.nan
        if count_first:
            return [float(n), s_val, denom, pct]
        else:
            return [s_val, float(n), denom, pct]

    for ov in outer_vals:
        raw_row_names.append(f"{ov} ")
        rows_data.append([np.nan] * len(columns))

        ov_df = by_o.get(ov, empty_df)
        denom_val = grand_total_val if denom_mode == "grand_total" else float(ov_df[value_col].sum())

        inners = sorted(ov_df[row_inner_col].unique())
        for iv in inners:
            raw_row_names.append(str(iv))
            row_vals: List[float] = []
            for cv in col_vals:
                sub = by_oic.get((ov, iv, cv), empty_df)
                row_vals.extend(_cell_4_metrics(sub, denom_val))
            row_vals.extend(_cell_4_metrics(by_oi.get((ov, iv), empty_df), denom_val))
            rows_data.append(row_vals)

        ov_row_vals: List[float] = []
        for cv in col_vals:
            sub = by_oc.get((ov, cv), empty_df)
            ov_row_vals.extend(_cell_4_metrics(sub, denom_val))
        ov_row_vals.extend(_cell_4_metrics(ov_df, denom_val))

        raw_row_names.append(inner_total_label)
        rows_data.append(list(ov_row_vals))

        raw_row_names.append(f"Total ({ov}) ")
        rows_data.append(list(ov_row_vals))

    # Final Grand Total row
    total_row_vals: List[float] = []
    for cv in col_vals:
        total_row_vals.extend(_cell_4_metrics(by_c.get(cv, empty_df), grand_total_val))
    total_row_vals.extend(_cell_4_metrics(my_data, grand_total_val))
    raw_row_names.append("Total ")
    rows_data.append(total_row_vals)

    unique_row_names = _make_r_unique_rownames(raw_row_names)
    return pd.DataFrame(rows_data, index=unique_row_names, columns=columns)


def percent_GT_NV_pivot(my_data: pd.DataFrame) -> pd.DataFrame:
    """
    Port of percent_GT_NV_pivot.R (Martakis, 2021).
    Matches `pivot1.csv`.
    """
    return _build_4metric_outline_pivot(
        my_data=my_data,
        row_outer_col="recreation_areas",
        row_inner_col="transport_type_definition",
        col_group_col="zip_code",
        inner_total_label="All_transport_types",
        col_total_label="All_zip_codes",
        metric_names=["Count_hgpID", "sum_number_of_visits", "GrandTotalRecreationAreas", "% of All"],
        value_col="number_of_visits",
        denom_mode="grand_total",
        count_first=True,
    )


def percent_NV_zip_code(my_data: pd.DataFrame) -> pd.DataFrame:
    """
    Port of percent_NV_zip_code.R (Martakis, 2021).
    Matches `pivot2.csv`.
    """
    return _build_4metric_outline_pivot(
        my_data=my_data,
        row_outer_col="zip_code",
        row_inner_col="transport_type_definition",
        col_group_col="recreation_areas",
        inner_total_label="All_transport_types",
        col_total_label="All_recreation_areas",
        metric_names=["Sum_of_number_of_visits", "Count_hgpID", "zip_codes_Total", "N_of_vis_%_zipcode"],
        value_col="number_of_visits",
        denom_mode="row_outer_total",
        count_first=False,
    )


def percent_GT_EVD_pivot(my_data: pd.DataFrame) -> pd.DataFrame:
    """
    Port of percent_GT_EVD_pivot.R (Martakis, 2021).
    Matches `pivot3.csv`.
    """
    return _build_4metric_outline_pivot(
        my_data=my_data,
        row_outer_col="recreation_areas",
        row_inner_col="transport_type_definition",
        col_group_col="zip_code",
        inner_total_label="All_transport_types",
        col_total_label="All_zip_codes",
        metric_names=["Count_hgpID", "total_exp_visit_duration", "GrandTotalRecreationAreas", "% of All"],
        value_col="expected_visiting_duration",
        denom_mode="grand_total",
        count_first=True,
    )


def percent_NV_Recr(my_data: pd.DataFrame) -> pd.DataFrame:
    """
    Port of percent_NV_Recr.R (Martakis, 2021).
    Matches `pivot4.csv`.
    """
    return _build_4metric_outline_pivot(
        my_data=my_data,
        row_outer_col="recreation_areas",
        row_inner_col="transport_type_definition",
        col_group_col="zip_code",
        inner_total_label="All_transport_types",
        col_total_label="All_recreation_areas",
        metric_names=["Sum_of_number_of_visits", "Count_hgpID", "recreation_areas_Total", "N_of_vis_%_Recr"],
        value_col="number_of_visits",
        denom_mode="row_outer_total",
        count_first=False,
    )


def percent_EVD_zip_code(my_data: pd.DataFrame) -> pd.DataFrame:
    """
    Port of percent_EVD_zip_code.R (Martakis, 2021).
    Matches `pivot5.csv`.
    """
    return _build_4metric_outline_pivot(
        my_data=my_data,
        row_outer_col="zip_code",
        row_inner_col="transport_type_definition",
        col_group_col="recreation_areas",
        inner_total_label="All_transport_types",
        col_total_label="All_recreation_areas",
        metric_names=["expected_visiting_duration", "Count_hgpID", "zip_codes_Total", "N_of_evd_%_zipcode"],
        value_col="expected_visiting_duration",
        denom_mode="row_outer_total",
        count_first=False,
    )


def percent_EVD_Recr(my_data: pd.DataFrame) -> pd.DataFrame:
    """
    Port of percent_EVD_Recr.R (Martakis, 2021).
    Matches `pivot6.csv`.
    """
    return _build_4metric_outline_pivot(
        my_data=my_data,
        row_outer_col="recreation_areas",
        row_inner_col="transport_type_definition",
        col_group_col="zip_code",
        inner_total_label="All_transport_types",
        col_total_label="All_recreation_areas",
        metric_names=["Sum_of_expected_visiting_duration", "Count_hgpID", "recreation_areas_Total", "N_of_vis_%_Recr"],
        value_col="expected_visiting_duration",
        denom_mode="row_outer_total",
        count_first=False,
    )


# Pythonic percentage pivot helpers (preserving backwards compatibility with existing Python API)
def percent_gt_nv(df: pd.DataFrame, margins: bool = True) -> pd.DataFrame:
    """
    Percentage of Grand Total Number of Visits across recreation areas, transport types, and zip codes.
    """
    if df.empty or "number_of_visits" not in df.columns:
        return pd.DataFrame()

    pt_sum = df.pivot_table(
        index=["recreation_areas", "transport_type_definition"],
        columns="zip_code",
        values="number_of_visits",
        aggfunc="sum",
        fill_value=0.0,
        margins=margins,
        margins_name="Grand_Total" if margins else "Total",
    )
    grand_total = df["number_of_visits"].sum()
    if grand_total == 0:
        return pt_sum * 0.0
    pt_pct = (pt_sum / grand_total) * 100.0
    return pt_pct.round(2)


def percent_gt_evd(df: pd.DataFrame, margins: bool = True) -> pd.DataFrame:
    """
    Percentage of Grand Total Expected Visiting Duration across recreation areas, transport types, and zip codes.
    """
    if df.empty or "expected_visiting_duration" not in df.columns:
        return pd.DataFrame()

    pt_sum = df.pivot_table(
        index=["recreation_areas", "transport_type_definition"],
        columns="zip_code",
        values="expected_visiting_duration",
        aggfunc="sum",
        fill_value=0.0,
        margins=margins,
        margins_name="Grand_Total" if margins else "Total",
    )
    grand_total = df["expected_visiting_duration"].sum()
    if grand_total == 0:
        return pt_sum * 0.0
    pt_pct = (pt_sum / grand_total) * 100.0
    return pt_pct.round(2)


def percent_evd_recr(df: pd.DataFrame) -> pd.DataFrame:
    """
    Percentage of Expected Visiting Duration per Recreation Area across zip codes.
    """
    if df.empty or "expected_visiting_duration" not in df.columns:
        return pd.DataFrame()

    pt_sum = df.pivot_table(
        index=["recreation_areas", "transport_type_definition"],
        columns="zip_code",
        values="expected_visiting_duration",
        aggfunc="sum",
        fill_value=0.0,
    )
    recr_total = df.groupby("recreation_areas")["expected_visiting_duration"].sum()
    pt_pct = pt_sum.div(recr_total, level="recreation_areas", axis=0) * 100.0
    return pt_pct.round(2)


def percent_nv_recr(df: pd.DataFrame) -> pd.DataFrame:
    """
    Percentage of Number of Visits per Recreation Area across zip codes.
    """
    if df.empty or "number_of_visits" not in df.columns:
        return pd.DataFrame()

    pt_sum = df.pivot_table(
        index=["recreation_areas", "transport_type_definition"],
        columns="zip_code",
        values="number_of_visits",
        aggfunc="sum",
        fill_value=0.0,
    )
    recr_total = df.groupby("recreation_areas")["number_of_visits"].sum()
    pt_pct = pt_sum.div(recr_total, level="recreation_areas", axis=0) * 100.0
    return pt_pct.round(2)


def percent_nv_zip_code(df: pd.DataFrame) -> pd.DataFrame:
    """
    Percentage of Number of Visits per Zip Code across recreation areas and transport types.
    """
    if df.empty or "number_of_visits" not in df.columns:
        return pd.DataFrame()

    pt_sum = df.pivot_table(
        index=["zip_code", "transport_type_definition"],
        columns="recreation_areas",
        values="number_of_visits",
        aggfunc="sum",
        fill_value=0.0,
    )
    zip_total = df.groupby("zip_code")["number_of_visits"].sum()
    pt_pct = pt_sum.div(zip_total, level="zip_code", axis=0) * 100.0
    return pt_pct.round(2)


def percent_evd_zip_code(df: pd.DataFrame) -> pd.DataFrame:
    """
    Percentage of Expected Visiting Duration per Zip Code across recreation areas and transport types.
    """
    if df.empty or "expected_visiting_duration" not in df.columns:
        return pd.DataFrame()

    pt_sum = df.pivot_table(
        index=["zip_code", "transport_type_definition"],
        columns="recreation_areas",
        values="expected_visiting_duration",
        aggfunc="sum",
        fill_value=0.0,
    )
    zip_total = df.groupby("zip_code")["expected_visiting_duration"].sum()
    pt_pct = pt_sum.div(zip_total, level="zip_code", axis=0) * 100.0
    return pt_pct.round(2)


def save_pivots(
    df_list: Union[Dict[str, pd.DataFrame], List[pd.DataFrame]],
    dir_path: Optional[Union[str, Path]] = None,
) -> Dict[str, List[str]]:
    """
    Port of save_pivots.R (Martakis, 2021).

    Saves a list or dict of pivot DataFrames as CSV files in `dir_path`
    and HTML files in `dir_path / "HTML"`.
    """
    out_dir = Path(dir_path) if dir_path is not None else Path.cwd()
    out_dir.mkdir(parents=True, exist_ok=True)
    html_dir = out_dir / "HTML"
    html_dir.mkdir(parents=True, exist_ok=True)

    if isinstance(df_list, dict):
        items = list(df_list.items())
    else:
        default_names = ["pivot", "pivot1", "pivot2", "pivot3", "pivot4", "pivot5", "pivot6"]
        items = [
            (default_names[i] if i < len(default_names) else f"pivot_{i + 1}", df)
            for i, df in enumerate(df_list)
        ]

    csv_paths: List[str] = []
    html_paths: List[str] = []

    for name, df in items:
        csv_file = out_dir / f"{name}.csv"
        html_file = html_dir / f"{name}.html"
        df.to_csv(csv_file, index=True, na_rep="")
        df.to_html(html_file, na_rep="")
        csv_paths.append(str(csv_file))
        html_paths.append(str(html_file))

    return {"csv": csv_paths, "html": html_paths}


def save_pivots_to_excel(
    pivots_dict: dict[str, pd.DataFrame],
    file_path: Union[str, Path] = "acrer_pivot_results.xlsx",
) -> Path:
    """Save dictionary of pivot DataFrames into multi-sheet Excel file."""
    path = Path(file_path)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet_name, table in pivots_dict.items():
            if not table.empty:
                safe_name = str(sheet_name)[:31]
                table.to_excel(writer, sheet_name=safe_name)
    return path
