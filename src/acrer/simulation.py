"""
ACRER Main Simulation Engine.
Converted from Wageningen_SQLite_2023.R (Martakis, 2021).

Simulates household trip allocation, quadratic programming visit distribution,
time-budget allocations, and expected visit durations across destination recreation areas.
"""

from pathlib import Path
from typing import Optional, Union, Dict, Any
import numpy as np
import pandas as pd

from acrer.db import wageningen_conn
from acrer.queries import (
    run_queries,
    load_basic_tables,
    save_basic_tables,
    save_complete_tables,
)
from acrer.maps import generate_maps
from acrer.duration import expected_visit_duration
from acrer.optimization import solve_qp, interior_point
from acrer.combinations import combinations, rep_row
from acrer.crosstab import (
    crosstab,
    compute_groups_recr_at,
    compute_groups_recr_act_ts,
    build_presence_table,
    reconstruct_visit_matrix,
)
from acrer.pivots import (
    generate_pivot,
    percent_GT_NV_pivot,
    percent_NV_zip_code,
    percent_GT_EVD_pivot,
    percent_NV_Recr,
    percent_EVD_zip_code,
    percent_EVD_Recr,
    save_pivots,
    save_pivots_to_excel,
)


def _build_canonical_c3() -> np.ndarray:
    """
    Construct the canonical 9 x 3 combination matrix c3_def from Wageningen_SQLite_2023.R
    and dataset3.RData (columns d0, d6, d1 from combinations(3)):
    d0 = [1, 1, 1, 1, 1, 1, 0, 0, 0]
    d6 = [0, 0, 1, 1, 1, 0, 1, 1, 1]
    d1 = [1, 1, 1, 0, 1, 1, 1, 0, 0]
    """
    d0 = [1, 1, 1, 1, 1, 1, 0, 0, 0]
    d6 = [0, 0, 1, 1, 1, 0, 1, 1, 1]
    d1 = [1, 1, 1, 0, 1, 1, 1, 0, 0]
    return np.column_stack([d0, d6, d1]).astype(np.float64)


def run_acrer_model(
    db_choice: Union[int, str] = 1,
    db_path: Optional[str] = None,
    output_dir: Optional[Union[str, Path]] = None,
    seed: int = 42,
    dataset1: Optional[Any] = None,
    basic_tables_dir: Optional[Union[str, Path]] = None,
    map_choice: Optional[Union[int, str]] = None,
    open_maps: bool = False,
) -> Dict[str, Any]:
    """
    Run the complete ACRER recreation accessibility model simulation.
    Port of run_Acrer_model() in Wageningen_SQLite_2023.R (Martakis, 2021).

    Parameters
    ----------
    db_choice : int or str, default 1
        1 for Basic tables (queries executed dynamically), 2 for complete tables.
    db_path : str, optional
        Direct path to SQLite database or directory. Uses bundled Basic_Tables.db by default.
    output_dir : str or Path, optional
        Directory where fdata20.csv, pivot CSV/HTML files, basic/complete tables, and maps will be saved.
    seed : int, default 42
        Random seed for reproducible combination matrices.
    dataset1 : dict, list, str, or Path, optional
        Custom 14 Basic Tables (`my_basic_tables` / `dataset1`) as a dict of DataFrames,
        list of 14 DataFrames, or directory path of CSV files.
    basic_tables_dir : str or Path, optional
        Directory containing the 14 Basic Tables as CSV files (e.g., `"data/basic_tables"`).
    map_choice : int or str, optional
        1 for Zip Codes map, 2 for Recreation Areas map, None/"both" for both maps.
    open_maps : bool, default False
        If True, opens the generated interactive HTML maps in the web browser.

    Returns
    -------
    dict
        Dictionary containing all R ACRER outputs and Pythonic keys:
        - 'basic_tables' / 'dataset1': Dictionary of the 14 Basic Tables
        - 'complete_tables' / 'dataset2': Dictionary of SQL-created Complete Tables (Final_table, data, ActInfo, TimeInfo)
        - 'maps': Dictionary of paths to the generated interactive HTML maps ('zip_codes_map', 'recreation_areas_map')
        - 'pivot', 'pivot1', 'pivot2', 'pivot3', 'pivot4', 'pivot5', 'pivot6'
        - 'pivots': Dictionary of summary pivot tables
        - 'fdata20' / 'my_data': Master filtered dataset of visit rates and durations
        - 'fdata15', 'fdata16', 'Ndata', 'Ndata10', 'Table_l1'
        - 'qp_solution': Solution vector from quadratic program (48 x 1)
        - 'linear_solution': Solution vector from interior point LP (133 x 1)
        - 'data7', 'c3', 'p', 'NumberAvail', 'timeMax', 'lin_cond_max', 'files'
    """
    out_dir = Path(output_dir) if output_dir else Path.cwd()
    out_dir.mkdir(parents=True, exist_ok=True)
    html_dir = out_dir / "HTML"
    html_dir.mkdir(parents=True, exist_ok=True)

    print("Step 1/5: Loading the 14 Basic Tables and executing SQL query pipeline...")
    source = dataset1 if dataset1 is not None else basic_tables_dir
    basic_tables = load_basic_tables(source=source, db_choice=db_choice, db_path=db_path)

    if source is not None or str(db_choice).lower() in ("1", "basic", "basic_tables"):
        final_table, data, act_info, time_info = run_queries(dataset1=basic_tables)
    else:
        conn = wageningen_conn(db_choice=db_choice, db_path=db_path)
        final_table, data, act_info, time_info = run_queries(conn=conn)
        conn.close()

    complete_tables = {
        "Final_table": final_table,
        "data": data,
        "ActInfo": act_info,
        "TimeInfo": time_info,
    }

    print("Step 2/5: Cross-tabulating presence/absence across recreation areas & activities...")
    # Group data by RecrID, activity_pattern, Time_segment (lines 257-268)
    cdata = (
        data.groupby(["RecrID", "activity_pattern", "Time_segment"])
        .size()
        .reset_index(name="Counts_transport_type_ID")
    )
    cdata = cdata.sort_values(
        by=["RecrID", "activity_pattern", "Time_segment"], kind="mergesort"
    ).reset_index(drop=True)

    # Mode A crosstab: list10 <- crosstab(RmatrixA, CmatrixA, C1C) (lines 275-282)
    RmatrixA = cdata[["RecrID"]].values
    CmatrixA = cdata[["activity_pattern", "Time_segment"]].values
    list10 = crosstab(RmatrixA, CmatrixA, None)
    cdata["groupsRecr_at"] = list10[3].astype(np.int32)

    # Group by groupsRecr_at, activity_pattern, Time_segment (lines 286-294)
    data2 = (
        cdata.groupby(["groupsRecr_at", "activity_pattern", "Time_segment"])
        .size()
        .reset_index(name="number_of_locations")
    )
    data2 = data2.sort_values(
        by=["groupsRecr_at", "activity_pattern", "Time_segment"], kind="mergesort"
    ).reset_index(drop=True)

    # Mode B crosstab: list1 <- crosstab(RmatrixB, CmatrixB, C1C) (lines 296-306)
    RmatrixB = data2[["groupsRecr_at", "activity_pattern"]].values
    CmatrixB = data2[["Time_segment"]].values
    list1 = crosstab(RmatrixB, CmatrixB, None)
    data2["groupsRecr_act_ts"] = list1[3].astype(np.int32)
    Table = list1[2].astype(np.int32)

    # Build 48-row data3b (lines 312-315):
    # data3a <- data2[order(data2$groupsRecr_at, data2$activity_pattern),]
    # data33 <- select(data3a, !(3))  # drops column 3 (Time_segment)
    # data3b <- unique(data33)
    data3a = data2.sort_values(
        by=["groupsRecr_at", "activity_pattern"], kind="mergesort"
    )
    data33 = data3a[
        ["groupsRecr_at", "activity_pattern", "number_of_locations", "groupsRecr_act_ts"]
    ]
    data3b = data33.drop_duplicates().reset_index(drop=True)

    # NumberAvail vector from TimeInfo (4 x 1) (line 307)
    number_avail = time_info["AvgOfnumber_available_per_time_segment"].values.astype(np.float64)

    print("Step 3/5: Setting up design matrices and Quadratic Programming optimization...")
    # Build design matrices (lines 317-334)
    # design2: 10 x 48 for activity_pattern (factor levels 1..10)
    act_patterns = data3b["activity_pattern"].values
    unique_acts = np.sort(np.unique(act_patterns))
    design2 = np.zeros((len(unique_acts), len(act_patterns)), dtype=np.float64)
    for i, a in enumerate(act_patterns):
        idx = int(np.where(unique_acts == a)[0][0])
        design2[idx, i] = 1.0

    # design3: 3 x 48 for groupsRecr_act_ts (sorted factor levels: 1, 4, 37)
    groups_ts = data3b["groupsRecr_act_ts"].values
    unique_ts = np.sort(np.unique(groups_ts))
    design3 = np.zeros((len(unique_ts), len(groups_ts)), dtype=np.float64)
    for i, g in enumerate(groups_ts):
        idx = int(np.where(unique_ts == g)[0][0])
        design3[idx, i] = 1.0

    # design1: 10 x 48 row-normalized indicator matrix for groupsRecr_at
    groups_at = data3b["groupsRecr_at"].values
    unique_groups_at = np.sort(np.unique(groups_at))
    design1_raw = np.zeros((len(unique_groups_at), len(groups_at)), dtype=np.float64)
    for i, g in enumerate(groups_at):
        idx = int(np.where(unique_groups_at == g)[0][0])
        design1_raw[idx, i] = 1.0
    row_sums = design1_raw.sum(axis=1, keepdims=True)
    design1 = design1_raw / np.where(row_sums == 0, 1.0, row_sums)

    # Construct data6, data7, data8 (lines 349-354):
    # data6 <- cbind(Table, data3b[, 4])[, c(5, 4, 3, 2, 1)]
    # data7 <- unique(data6)
    # data8 <- data7[, c(2, 3, 4, 5)]
    data6 = np.column_stack([Table, data3b.iloc[:, 3].values])[:, [4, 3, 2, 1, 0]]
    _, uniq_idx = np.unique(data6, axis=0, return_index=True)
    data7 = data6[np.sort(uniq_idx)].astype(np.float64)
    data8 = data7[:, 1:5].astype(np.float64)

    # Combination matrix c3 (9 x 3) and timeMax (lines 362-472)
    c3 = _build_canonical_c3()
    p_raw = c3 @ data8
    p_mat = p_raw > 0
    time_max = p_mat.astype(np.float64) @ number_avail

    act_max = act_info["maximum_number_of_times_per_activity"].values.astype(np.float64)
    z_act_max = np.zeros_like(act_max)

    lin_cond_max = np.concatenate([time_max, act_max, z_act_max])
    # In Wageningen_SQLite_2023.R line 322, factor(as.matrix(data3b[,4])) orders levels
    # lexicographically ("1", "37", "4"), whereas design3 above is ordered (1, 4, 37);
    # permute columns [0, 2, 1] of c3 (or equivalently d0, d2, d4) to match R's c3 %*% design3
    c3_for_design3 = np.column_stack([
        [1, 1, 1, 1, 1, 1, 0, 0, 0],
        [1, 1, 1, 0, 0, 1, 1, 1, 0],
        [0, 1, 1, 1, 0, 1, 1, 1, 0],
    ]).astype(np.float64)
    c3_design3 = c3_for_design3 @ design3  # (9 x 48)
    lin_mat = np.vstack([c3_design3, design2, -design2])  # (29 x 48)

    # Construct Hessian Matrix (Dmat) (lines 480-523)
    # Note: In R lines 480, 485, 505, data3b[, 4] (4th column of data3b = groupsRecr_act_ts) is used
    loc = data3b.iloc[:, 3].values.astype(np.float64)
    m1 = np.diag(1.0 / np.where(loc == 0, 1.0, loc))

    Li = design1 @ loc  # (10 x 1)
    design1_bin = (design1 > 0).astype(np.float64)
    m2 = design1_bin.T @ np.diag(1.0 / np.where(Li == 0, 1.0, Li)) @ design1_bin

    sum_mi = float(np.sum(act_max))
    dia5 = np.eye(len(act_max)) / (sum_mi ** 2)
    m3 = design2.T @ dia5 @ design2

    g11 = (act_max / (sum_mi ** 2)).reshape(1, -1)
    design0 = np.ones((48, 1), dtype=np.float64)
    m4 = design0 @ g11 @ act_max.reshape(-1, 1) @ design0.T
    m5 = design0 @ design0.T

    Dmat = (m1 + m2 + m3 + m4 + m5) / 2.0

    l1 = 2.0 * g11 @ design2  # (1 x 48)
    l2 = -2.0 * sum_mi * design0  # (48 x 1)
    f10 = 0.5 * l1.T + l2
    dvec = -f10.ravel()

    # Constraints for solve.QP: Amat^T x >= bvec (lines 515-524)
    Amat = np.vstack([-lin_mat, np.eye(48)]).T
    bvec = np.concatenate([-lin_cond_max, np.zeros(48)])

    qp_res = solve_qp(Dmat=Dmat, dvec=dvec, Amat=Amat, bvec=bvec)
    n_sol = qp_res["solution"]  # (48 x 1)

    print("Step 4/5: Solving time-segment allocation via Interior Point LP...")
    # Active units in Table (133 non-zero pairs of 48 x 4) (lines 536-561)
    amatrix_list = []
    for u in range(48):
        for s in range(4):
            if Table[u, s] > 0:
                amatrix_list.append({"units": u + 1, "Time_segment": s + 1})
    amatrix = pd.DataFrame(amatrix_list)  # (133 x 2)

    n_active = len(amatrix)
    z11 = np.zeros((48, n_active), dtype=np.float64)
    for i, row in amatrix.iterrows():
        z11[int(row["units"]) - 1, i] = 1.0

    z12 = np.zeros((4, n_active), dtype=np.float64)
    for i, row in amatrix.iterrows():
        z12[int(row["Time_segment"]) - 1, i] = 1.0

    linm = np.vstack([z11, z12])  # (52 x 133)
    bvec_l = np.concatenate([n_sol, number_avail])  # (52 x 1)
    cvec = np.ones(n_active, dtype=np.float64)

    # Solve interior point LP (line 598)
    ip_res = interior_point(t=-1, c=cvec, bM=bvec_l, M=linm, e=1e-04)
    sol5 = ip_res["optimal_solution"]  # (133 x 1)

    # Reconstruct 48 x 4 visit matrix via crosstab (lines 601-603)
    nt = reconstruct_visit_matrix(amatrix, sol5, n_units=48, n_segments=4)

    # Melt nt into DataFrame (units, Time_segment, number_of_visits) (lines 641-645)
    melt_list = []
    for u in range(48):
        for s in range(4):
            melt_list.append({
                "units": u + 1,
                "Time_segment": s + 1,
                "number_of_visits": nt[u, s],
            })
    result1a = pd.DataFrame(melt_list)

    # Repeat each row of data3b across 4 time segments (lines 635-649):
    # for (i in 1:48) { mm2 <- rep_row(data3b[i,], 4); data9 <- rbind(data9, mm2) }
    # result <- cbind(data9, result1a[, 2], result1a[, 3])
    # colnames(result) <- c("groupsRecr_at", "activity_pattern", "groupsRecr_act_ts",
    #                       "nrOfLocations", "Time_segment", "number_of_visits")
    data9 = np.vstack([rep_row(data3b.values[i], 4) for i in range(len(data3b))])
    result = pd.DataFrame({
        "groupsRecr_at": data9[:, 0].astype(np.int64),
        "activity_pattern": data9[:, 1].astype(np.int64),
        "groupsRecr_act_ts": data9[:, 2].astype(np.int64),
        "nrOfLocations": data9[:, 3].astype(np.int64),
        "Time_segment": result1a["Time_segment"].values.astype(np.int64),
        "number_of_visits": result1a["number_of_visits"].values.astype(np.float64),
    })

    # Merge with cdata to produce visit rates per RecrID (lines 650-653)
    result1 = pd.merge(
        cdata,
        result,
        on=["groupsRecr_at", "activity_pattern", "Time_segment"],
    )
    result1 = result1.sort_values(
        by=["groupsRecr_at", "activity_pattern", "Time_segment", "RecrID"],
        kind="mergesort",
    ).reset_index(drop=True)
    result1 = result1[result1["number_of_visits"] > 1e-06].copy()

    print("Step 5/5: Vectorized expected visit duration & final synthesis...")
    Ndata = final_table.copy()
    personal_costs = Ndata["total_activities_costs"].values.astype(np.float64)
    min_duration_abs = Ndata["to_spend_minimum_time_per_activity"].values.astype(np.float64)
    max_duration_abs = Ndata["to_spend_maximum_time_per_activity"].values.astype(np.float64)
    available_time = (
        Ndata["Time_available_per_time_segment"].values.astype(np.float64)
        - 2.0 * Ndata["transport_travel_time_total"].values.astype(np.float64)
    )

    with np.errstate(divide="ignore", invalid="ignore"):
        max_dur_costs = np.where(
            personal_costs == 0.0,
            available_time,
            (60.0 * (Ndata["maximum_budget_per_day"].values - Ndata["travel_costs"].values))
            / personal_costs,
        )

    step1 = np.minimum(max_duration_abs, max_dur_costs)
    min_dur = np.maximum(Ndata["maxduration"].values.astype(np.float64), min_duration_abs)
    max_dur = np.minimum(available_time, step1)

    exp_duration = expected_visit_duration(min_duration_abs, max_duration_abs, min_dur, max_dur)
    Ndata["expected_visiting_duration"] = exp_duration

    # Merge Ndata with result1, matching R's base::merge(Ndata, result1, by=c("RecrID", "activity_pattern", "Time_segment"))
    # Preserving Ndata row order within each (RecrID, activity_pattern, Time_segment) key
    Ndata["_orig_order"] = np.arange(len(Ndata))
    ndata10 = pd.merge(
        Ndata,
        result1,
        on=["RecrID", "activity_pattern", "Time_segment"],
        suffixes=(".x", ".y"),
    )
    ndata10 = ndata10.sort_values(
        by=["RecrID", "activity_pattern", "Time_segment", "_orig_order"],
        kind="mergesort",
    ).drop(columns=["_orig_order"]).reset_index(drop=True)
    Ndata = Ndata.drop(columns=["_orig_order"])

    fdata15 = ndata10[
        (ndata10["number_of_visits"] > 1e-06) & (ndata10["expected_visiting_duration"] > 0)
    ].copy()

    # fdata16 (lines 679-684)
    cols_fdata16 = [
        "RecrID", "activity_pattern", "Time_segment", "zip_code", "recreation_areas",
        "hgpID", "transport_type_ID", "transport_type_definition", "distances_km",
        "Time_available_per_time_segment", "maximum_budget_per_day", "activity_pattern_definition",
        "personal_time_spend_min", "personal_time_spend_max", "minimum_duration_per_activity",
        "maximum_duration_per_activity", "total_activities_costs", "transport_travel_time_total",
        "fuel_cost_total", "expected_visiting_duration", "number_of_visits",
    ]
    avail_cols_16 = [c for c in cols_fdata16 if c in fdata15.columns]
    fdata16 = fdata15[avail_cols_16].copy()

    # fdata20 (lines 685-688)
    cols_fdata20 = [
        "RecrID", "activity_pattern_definition", "transport_type_ID", "transport_type_definition",
        "Time_segment", "zip_code", "recreation_areas", "Time_available_per_time_segment",
        "distances_km", "total_activities_costs", "fuel_cost_total", "expected_visiting_duration",
        "number_of_visits",
    ]
    avail_cols_20 = [c for c in cols_fdata20 if c in fdata16.columns]
    fdata20 = fdata16[avail_cols_20].copy()
    # Preserve 1-based R row index from ndata10 (as in R write.csv(fdata20))
    fdata20.index = fdata15.index + 1

    # Save CSV output
    csv_path = out_dir / "fdata20.csv"
    fdata20.to_csv(csv_path, index=False)
    print(f"Saved simulated master dataset to: {csv_path} ({len(fdata20):,} records)")

    # Generate all 7 R summary pivot tables (lines 696-722)
    pt_main = generate_pivot(fdata20)
    pt_gt_nv = percent_GT_NV_pivot(fdata20)
    pt_nv_zip = percent_NV_zip_code(fdata20)
    pt_gt_evd = percent_GT_EVD_pivot(fdata20)
    pt_nv_recr = percent_NV_Recr(fdata20)
    pt_evd_zip = percent_EVD_zip_code(fdata20)
    pt_evd_recr = percent_EVD_Recr(fdata20)

    r_pivots_dict = {
        "pivot": pt_main,
        "pivot1": pt_gt_nv,
        "pivot2": pt_nv_zip,
        "pivot3": pt_gt_evd,
        "pivot4": pt_nv_recr,
        "pivot5": pt_evd_zip,
        "pivot6": pt_evd_recr,
    }
    saved_files = save_pivots(r_pivots_dict, dir_path=out_dir)

    pivots_dict = {
        "Summary_Pivot": pt_main,
        "Percent_GT_NV": pt_gt_nv,
        "Percent_NV_Zip": pt_nv_zip,
        "Percent_GT_EVD": pt_gt_evd,
        "Percent_NV_Recr": pt_nv_recr,
        "Percent_EVD_Zip": pt_evd_zip,
        "Percent_EVD_Recr": pt_evd_recr,
        **r_pivots_dict,
    }
    excel_path = out_dir / "acrer_pivot_results.xlsx"
    save_pivots_to_excel(
        {
            "Summary_Pivot": pt_main,
            "Percent_GT_NV": pt_gt_nv,
            "Percent_NV_Zip": pt_nv_zip,
            "Percent_GT_EVD": pt_gt_evd,
            "Percent_NV_Recr": pt_nv_recr,
            "Percent_EVD_Zip": pt_evd_zip,
            "Percent_EVD_Recr": pt_evd_recr,
        },
        excel_path,
    )
    print(f"Saved summary pivot tables to: {excel_path} and {out_dir}/pivot*.csv")

    # Save the 14 Basic Tables (CSV, Excel, and HTML viewer)
    basic_out_dir = out_dir / "basic_tables"
    basic_saved = save_basic_tables(
        basic_tables,
        output_dir=basic_out_dir,
        save_excel=True,
        save_html=True,
        html_path=html_dir / "Basic_Tables.html",
    )
    print(f"Saved 14 Basic Tables to: {basic_out_dir} and {html_dir / 'Basic_Tables.html'}")

    # Save the SQL-created Complete Tables (data, ActInfo, TimeInfo, Final_table + HTML viewer)
    complete_out_dir = out_dir / "complete_tables"
    complete_saved = save_complete_tables(
        complete_tables,
        output_dir=complete_out_dir,
        save_html=True,
        html_path=html_dir / "SQL_created_tables.html",
    )
    print(f"Saved SQL Complete Tables to: {complete_out_dir} and {html_dir / 'SQL_created_tables.html'}")

    # Generate the 2 interactive mapview HTML maps (Zip Codes and Recreation Areas)
    maps_saved = generate_maps(
        basic_tables=basic_tables,
        output_dir=html_dir,
        map_choice=map_choice,
        open_browser=open_maps,
    )
    # Also write top-level copies in out_dir for convenient access
    for map_key, map_file in list(maps_saved.items()):
        top_copy = out_dir / map_file.name
        if top_copy.resolve() != map_file.resolve():
            top_copy.write_text(map_file.read_text(encoding="utf-8"), encoding="utf-8")
    print(
        f"Generated interactive mapview maps: "
        f"{', '.join(str(p) for p in maps_saved.values())}"
    )

    saved_files.update(basic_saved)
    saved_files.update(complete_saved)
    saved_files.update(maps_saved)

    return {
        "basic_tables": basic_tables,
        "dataset1": basic_tables,
        "complete_tables": complete_tables,
        "dataset2": complete_tables,
        "Final_table": final_table,
        "data": data,
        "ActInfo": act_info,
        "TimeInfo": time_info,
        "maps": maps_saved,
        "fdata20": fdata20,
        "my_data": fdata20,
        "fdata15": fdata15,
        "fdata16": fdata16,
        "Ndata": Ndata,
        "Ndata10": ndata10,
        "Table_l1": Table,
        "pivot": pt_main,
        "pivot1": pt_gt_nv,
        "pivot2": pt_nv_zip,
        "pivot3": pt_gt_evd,
        "pivot4": pt_nv_recr,
        "pivot5": pt_evd_zip,
        "pivot6": pt_evd_recr,
        "pivots": pivots_dict,
        "qp_solution": n_sol,
        "linear_solution": sol5,
        "data7": data7,
        "c3": c3,
        "p": p_mat,
        "NumberAvail": number_avail,
        "timeMax": time_max,
        "lin_cond_max": lin_cond_max,
        "files": saved_files,
    }


# R ACRER function alias
run_Acrer_model = run_acrer_model
