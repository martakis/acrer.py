"""
ACRER: Accessibility Model for Urban Recreation (Python Edition)
Ported from the R package ACRER (Martakis, 2021).
"""

from acrer.duration import expected_visit_duration
from acrer.db import wageningen_conn, read_table, list_tables
from acrer.queries import (
    BASIC_TABLE_NAMES,
    BASIC_TABLE_DESCRIPTIONS,
    SQL_PIPELINE_TABLES,
    COMPLETE_TABLE_NAMES,
    load_basic_tables,
    save_basic_tables,
    save_complete_tables,
    run_queries,
    Run_Queries,
)
from acrer.maps import (
    map_zip_codes,
    map_recreation_areas,
    generate_maps,
    build_zip_map_dataframe,
    build_recreation_map_dataframe,
)
from acrer.optimization import solve_qp, interior_point
from acrer.combinations import combinations, rep_row
from acrer.crosstab import (
    crosstab,
    NGroup0,
    NGroup1,
    NGroup2,
    NGroup3,
    NGroup4,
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
    percent_gt_nv,
    percent_gt_evd,
    percent_evd_recr,
    percent_nv_recr,
    percent_nv_zip_code,
    percent_evd_zip_code,
    save_pivots,
    save_pivots_to_excel,
)
from acrer.simulation import run_acrer_model, run_Acrer_model

__version__ = "1.0.1"
__author__ = "Georgios Martakis"
__all__ = [
    "run_acrer_model",
    "run_Acrer_model",
    "BASIC_TABLE_NAMES",
    "BASIC_TABLE_DESCRIPTIONS",
    "SQL_PIPELINE_TABLES",
    "COMPLETE_TABLE_NAMES",
    "load_basic_tables",
    "save_basic_tables",
    "save_complete_tables",
    "run_queries",
    "Run_Queries",
    "map_zip_codes",
    "map_recreation_areas",
    "generate_maps",
    "build_zip_map_dataframe",
    "build_recreation_map_dataframe",
    "expected_visit_duration",
    "wageningen_conn",
    "read_table",
    "list_tables",
    "solve_qp",
    "interior_point",
    "combinations",
    "rep_row",
    "crosstab",
    "NGroup0",
    "NGroup1",
    "NGroup2",
    "NGroup3",
    "NGroup4",
    "compute_groups_recr_at",
    "compute_groups_recr_act_ts",
    "build_presence_table",
    "reconstruct_visit_matrix",
    "generate_pivot",
    "percent_GT_NV_pivot",
    "percent_NV_zip_code",
    "percent_GT_EVD_pivot",
    "percent_NV_Recr",
    "percent_EVD_zip_code",
    "percent_EVD_Recr",
    "percent_gt_nv",
    "percent_gt_evd",
    "percent_evd_recr",
    "percent_nv_recr",
    "percent_nv_zip_code",
    "percent_evd_zip_code",
    "save_pivots",
    "save_pivots_to_excel",
]
