"""
ACRER Python Simulation Runner
Run this script directly in VS Code (F5 or Run button).
"""

import sys
import time
from pathlib import Path

# Ensure src is in python path
src_dir = Path(__file__).resolve().parent / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

import acrer


def main():
    print("=" * 68)
    print("         ACRER: Urban Recreation Model (Python Edition)         ")
    print("=" * 68)

    root_dir = Path(__file__).resolve().parent
    basic_tables_dir = root_dir / "data" / "basic_tables"
    output_dir = root_dir / "output"
    output_dir.mkdir(exist_ok=True)

    t_start = time.time()

    # Run the full simulation (automatically reads the 14 Basic Tables from data/basic_tables/ if present)
    results = acrer.run_acrer_model(
        db_choice=1,
        basic_tables_dir=basic_tables_dir if basic_tables_dir.is_dir() else None,
        output_dir=output_dir,
    )

    elapsed = time.time() - t_start

    fdata20 = results["fdata20"]
    basic_tables = results["basic_tables"]
    complete_tables = results["complete_tables"]
    maps = results["maps"]

    print("\n" + "=" * 68)
    print(f"SUCCESS! Simulation completed in {elapsed:.2f} seconds.")
    print("=" * 68)
    print("14 Basic Input Tables (dataset1 — editable in data/basic_tables/):")
    for idx, (tbl_name, df_tbl) in enumerate(basic_tables.items(), start=1):
        print(f"  {idx:2d}. {tbl_name:<38} ({df_tbl.shape[0]:>4} rows x {df_tbl.shape[1]:>2} cols)")
    print("-" * 68)
    print("SQL-Created Complete Tables (dataset2 — in output/complete_tables/):")
    for tbl_name, df_tbl in complete_tables.items():
        print(f"  • {tbl_name:<38} ({df_tbl.shape[0]:>6,} rows x {df_tbl.shape[1]:>2} cols)")
    print("-" * 68)
    print(f"• Total simulated records (fdata20): {len(fdata20):,}")
    print(f"• Destination areas modeled:        {fdata20['recreation_areas'].nunique()} areas")
    print(f"• Origin postal codes:              {fdata20['zip_code'].nunique()} zip codes")
    print(f"• Total simulated annual visits:    {fdata20['number_of_visits'].sum():,.2f}")
    print(f"• Average visit duration (min):     {fdata20['expected_visiting_duration'].mean():.2f}")
    print("-" * 68)
    print("Output Files & Interactive Views Generated:")
    print(f"  1. Editable 14 Basic Tables (CSV): {basic_tables_dir}")
    print(f"  2. 14 Basic Tables HTML Viewer:    {output_dir / 'HTML' / 'Basic_Tables.html'}")
    print(f"  3. SQL Complete Tables HTML:       {output_dir / 'HTML' / 'SQL_created_tables.html'}")
    print(f"  4. Interactive Zip Codes Map:      {maps.get('zip_codes_map')}")
    print(f"  5. Interactive Recreation Map:     {maps.get('recreation_areas_map')}")
    print(f"  6. Master CSV (fdata20):           {output_dir / 'fdata20.csv'}")
    print(f"  7. Pivot CSVs & HTML:              {output_dir / 'pivot.csv'} .. {output_dir / 'pivot6.csv'}")
    print(f"  8. Excel Pivots Workbook:          {output_dir / 'acrer_pivot_results.xlsx'}")
    print("=" * 68)


if __name__ == "__main__":
    main()
