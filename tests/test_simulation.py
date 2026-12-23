import sys
import time
from pathlib import Path
import numpy as np

src_path = str(Path(__file__).resolve().parent.parent / "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

import acrer


def test_full_model_run():
    print("Testing full ACRER model simulation in Python (self-contained)...")
    t0 = time.time()
    out_dir = Path(__file__).resolve().parent / "output"
    res = acrer.run_acrer_model(
        db_choice=1,
        output_dir=out_dir,
    )
    t1 = time.time()
    print(f"\nSimulation finished in {t1 - t0:.2f} seconds!")

    fdata20 = res["fdata20"]
    print(f"fdata20 shape: {fdata20.shape}")
    assert fdata20.shape == (140547, 13)

    # Check exact R numerical totals
    np.testing.assert_allclose(fdata20["number_of_visits"].sum(), 26636.50415206, rtol=1e-9)
    np.testing.assert_allclose(fdata20["expected_visiting_duration"].sum(), 10846878.6079704, rtol=1e-9)

    pivots = res["pivots"]
    assert "Summary_Pivot" in pivots
    assert res["pivot"].shape == (169, 80)
    assert res["pivot1"].shape == (169, 40)
    assert res["pivot2"].shape == (55, 136)
    assert res["pivot3"].shape == (169, 40)
    assert res["pivot4"].shape == (169, 40)
    assert res["pivot5"].shape == (55, 136)
    assert res["pivot6"].shape == (169, 40)
    print("\nFull model simulation test passed successfully!")


if __name__ == "__main__":
    test_full_model_run()
