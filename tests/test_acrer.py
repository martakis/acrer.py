import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

# Add src to path
src_path = str(Path(__file__).resolve().parent.parent / "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

import acrer


def test_expected_visit_duration_precision():
    # Ground truth values from R ACRER::expected_visit_duration
    d_min_abs = [45, 45, 45, 45, 45, 45]
    d_max_abs = [150, 150, 150, 150, 150, 150]
    d_min = [45, 45, 100, 60, 45, 50]
    d_max = [45, 70, 140, 120, 160, 40]

    expected_r = np.array([45.0, 61.66666667, 115.55555556, 93.01282051, 0.0, 0.0])
    actual = acrer.expected_visit_duration(d_min_abs, d_max_abs, d_min, d_max)

    np.testing.assert_allclose(actual, expected_r, rtol=1e-7, atol=1e-7)
    print("✓ test_expected_visit_duration_precision passed!")


def test_expected_visit_duration_scalar():
    res = acrer.expected_visit_duration(45.0, 150.0, 45.0, 70.0)
    assert isinstance(res, float)
    assert abs(res - 61.66666667) < 1e-6
    print("✓ test_expected_visit_duration_scalar passed!")


def test_database_connection():
    conn = acrer.wageningen_conn(db_choice=1)
    tables = acrer.list_tables(conn)
    assert len(tables) == 14
    print(f"✓ test_database_connection passed! Found {len(tables)} tables: {tables[:5]}...")

    df = acrer.read_table(conn, tables[0])
    assert len(df) > 0
    conn.close()


def test_crosstab_dynamic_classification():
    conn = acrer.wageningen_conn(db_choice=1)
    _, data, _, _ = acrer.run_queries(conn=conn)
    conn.close()

    cdata = (
        data.groupby(["RecrID", "activity_pattern", "Time_segment"])
        .size()
        .reset_index(name="Counts_transport_type_ID")
    )
    list10 = acrer.crosstab(
        cdata[["RecrID"]].values,
        cdata[["activity_pattern", "Time_segment"]].values,
        None,
    )
    assert len(list10) == 6
    assert list10[2].shape == (33, 35)
    assert len(list10[3]) == 515

    cdata["groupsRecr_at"] = list10[3]
    data2 = (
        cdata.groupby(["groupsRecr_at", "activity_pattern", "Time_segment"])
        .size()
        .reset_index(name="number_of_locations")
    )
    list1 = acrer.crosstab(
        data2[["groupsRecr_at", "activity_pattern"]].values,
        data2[["Time_segment"]].values,
        None,
    )
    assert len(list1) == 6
    assert list1[2].shape == (48, 4)
    assert int(list1[2].sum()) == 133
    assert set(np.unique(list1[3])) == {1, 4, 37}
    print("✓ test_crosstab_dynamic_classification passed!")


def test_solve_qp():
    # Minimize 0.5 * (x1^2 + x2^2) subject to x1 + x2 >= 2
    Dmat = np.array([[1.0, 0.0], [0.0, 1.0]])
    dvec = np.array([0.0, 0.0])
    Amat = np.array([[1.0], [1.0]])
    bvec = np.array([2.0])

    res = acrer.solve_qp(Dmat, dvec, Amat, bvec)
    assert res["success"]
    np.testing.assert_allclose(res["solution"], [1.0, 1.0], atol=1e-4)
    print("✓ test_solve_qp passed! Solution:", res["solution"])


def test_combinations():
    c2 = acrer.combinations(2)
    assert c2.shape == (4, 2)
    c3 = acrer.combinations(3, seed=42)
    assert c3 is not None
    assert c3.shape == (9, 3)
    print("✓ test_combinations passed!")


def test_grand_total_pivots():
    data = {
        "recreation_areas": ["Area A", "Area A", "Area B", "Area B"],
        "transport_type_definition": ["car", "bicycle", "car", "bicycle"],
        "zip_code": [6701, 6702, 6701, 6702],
        "number_of_visits": [10.0, 20.0, 30.0, 40.0],
        "expected_visiting_duration": [100.0, 200.0, 300.0, 400.0],
    }
    df = pd.DataFrame(data)

    pt_gt_nv = acrer.percent_gt_nv(df, margins=True)
    assert not pt_gt_nv.empty
    assert abs(pt_gt_nv.loc[("Grand_Total", ""), "Grand_Total"] - 100.0) < 1e-2

    pt_gt_evd = acrer.percent_gt_evd(df, margins=True)
    assert not pt_gt_evd.empty
    assert abs(pt_gt_evd.loc[("Grand_Total", ""), "Grand_Total"] - 100.0) < 1e-2

    # Also test R outline pivot functions
    r_gt_nv = acrer.percent_GT_NV_pivot(df)
    assert not r_gt_nv.empty
    assert abs(r_gt_nv.loc["Total ", "All_zip_codes % of All"] - 100.0) < 1e-9
    print("✓ test_grand_total_pivots passed!")


def test_basic_tables_and_run_queries(tmp_path):
    # 1. Load the 14 Basic Tables
    basic_tables = acrer.load_basic_tables()
    assert len(basic_tables) == 14
    assert list(basic_tables.keys()) == acrer.BASIC_TABLE_NAMES

    # 2. Save the 14 Basic Tables to a directory and reload from CSV
    saved_basic = acrer.save_basic_tables(basic_tables, output_dir=tmp_path / "basic_tables")
    assert (tmp_path / "basic_tables" / "zip_code_coordinates.csv").is_file()
    assert (tmp_path / "basic_tables" / "Basic_Tables.xlsx").is_file()
    assert (tmp_path / "basic_tables" / "Basic_Tables.html").is_file()

    reloaded = acrer.load_basic_tables(tmp_path / "basic_tables")
    assert len(reloaded) == 14

    # 3. Execute Run_Queries using a 14-element list (matching R's my_basic_tables / dataset1)
    dataset1_list = [reloaded[name] for name in acrer.BASIC_TABLE_NAMES]
    final_table, data, act_info, time_info = acrer.Run_Queries(dataset1_list)
    assert len(final_table) == 164024
    assert len(data) == 1092
    assert len(act_info) == 10
    assert len(time_info) == 4
    print("✓ test_basic_tables_and_run_queries passed!")


def test_mapview_maps(tmp_path):
    basic_tables = acrer.load_basic_tables()
    maps = acrer.generate_maps(
        basic_tables=basic_tables,
        output_dir=tmp_path,
        open_browser=False,
    )
    assert "zip_codes_map" in maps and maps["zip_codes_map"].is_file()
    assert "recreation_areas_map" in maps and maps["recreation_areas_map"].is_file()

    zip_html = maps["zip_codes_map"].read_text(encoding="utf-8")
    recr_html = maps["recreation_areas_map"].read_text(encoding="utf-8")
    assert "Centrum" in zip_html and "6701" in zip_html and "zip_code name" in zip_html
    assert "Beeldengalerij Het Depot" in recr_html and "recreation_data recreation_names" in recr_html

    # Verify adding a new custom zip code to zip_code_coordinates dynamically updates the map
    custom_zips = pd.concat(
        [
            basic_tables["zip_code_coordinates"],
            pd.DataFrame([{"zip_code": 6710, "Latitude": "51.9900", "Longitude": "5.6800"}]),
        ],
        ignore_index=True,
    )
    custom_map_path = acrer.map_zip_codes(
        zip_data=custom_zips,
        output_path=tmp_path / "custom_zip_map.html",
        open_browser=False,
    )
    custom_html = custom_map_path.read_text(encoding="utf-8")
    assert "6710" in custom_html
    print("✓ test_mapview_maps passed!")


if __name__ == "__main__":
    import tempfile
    test_grand_total_pivots()
    test_expected_visit_duration_precision()
    test_expected_visit_duration_scalar()
    test_database_connection()
    test_crosstab_dynamic_classification()
    test_solve_qp()
    test_combinations()
    with tempfile.TemporaryDirectory() as tmp:
        test_basic_tables_and_run_queries(Path(tmp))
        test_mapview_maps(Path(tmp))
    print("\nAll tests passed successfully!")
