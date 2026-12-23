"""
Expected Visit Duration Module for ACRER.
Converted and vectorized from expected_visit_duration.R (Martakis, 2021).

Computes via analytical integration the expected visit duration per recreation area
given triangular distribution parameters and activity time bounds.
"""

from typing import Union, Sequence
import numpy as np


def expected_visit_duration(
    d_min_abs: Union[float, Sequence[float], np.ndarray],
    d_max_abs: Union[float, Sequence[float], np.ndarray],
    d_min: Union[float, Sequence[float], np.ndarray],
    d_max: Union[float, Sequence[float], np.ndarray],
) -> Union[float, np.ndarray]:
    """
    Compute via integration the expected visit duration per recreation area.

    Parameters
    ----------
    d_min_abs : float or array-like
        Minimum time budget per activity (in minutes).
    d_max_abs : float or array-like
        Maximum time budget per activity (in minutes).
    d_min : float or array-like
        Effective minimum duration, e.g. max(maxduration, min_duration_abs) (in minutes).
    d_max : float or array-like
        Effective maximum duration, e.g. min(available_time_for_activity, step1) (in minutes).

    Returns
    -------
    float or np.ndarray
        Computed expected visit duration(s) in minutes. If inputs are scalars, returns float.
    """
    is_scalar = (
        np.isscalar(d_min_abs)
        and np.isscalar(d_max_abs)
        and np.isscalar(d_min)
        and np.isscalar(d_max)
    )

    a_min = np.asarray(d_min_abs, dtype=np.float64)
    a_max = np.asarray(d_max_abs, dtype=np.float64)
    b_min = np.asarray(d_min, dtype=np.float64)
    b_max = np.asarray(d_max, dtype=np.float64)

    # Broadcast all arrays to common shape
    a_min, a_max, b_min, b_max = np.broadcast_arrays(a_min, a_max, b_min, b_max)
    result = np.zeros_like(a_min, dtype=np.float64)

    # Valid region checks matching R package logic:
    # 1. No negative bounds
    # 2. b_max >= b_min
    # 3. b_min >= a_min
    # 4. b_max <= a_max
    # 5. a_max >= a_min
    valid = (
        (a_min >= 0.0)
        & (a_max >= 0.0)
        & (b_min >= 0.0)
        & (b_max >= 0.0)
        & (b_max >= b_min)
        & (b_min >= a_min)
        & (b_max <= a_max)
        & (a_max >= a_min)
    )

    # Boundary case: b_max == b_min
    mask_eq = valid & (b_max == b_min)
    result[mask_eq] = b_max[mask_eq]

    active = valid & ~mask_eq
    if np.any(active):
        d_mean = (a_max + a_min) / 2.0

        # Branch 1: "up" (b_max <= d_mean)
        mask_up = active & (b_max <= d_mean)
        if np.any(mask_up):
            ba = b_max[mask_up] - b_min[mask_up]
            b2a2 = b_max[mask_up] ** 2 - b_min[mask_up] ** 2
            b3a3 = b_max[mask_up] ** 3 - b_min[mask_up] ** 3
            amin = a_min[mask_up]

            num = (b3a3 / 3.0) - (b2a2 * amin / 2.0)
            den = (b2a2 / 2.0) - (ba * amin)
            # Avoid division by zero
            safe = den != 0.0
            sub_res = np.zeros_like(num)
            sub_res[safe] = num[safe] / den[safe]
            result[mask_up] = sub_res

        # Branch 2: "down" (b_min >= d_mean)
        mask_down = active & (b_min >= d_mean)
        if np.any(mask_down):
            ba = b_max[mask_down] - b_min[mask_down]
            b2a2 = b_max[mask_down] ** 2 - b_min[mask_down] ** 2
            b3a3 = b_max[mask_down] ** 3 - b_min[mask_down] ** 3
            amax = a_max[mask_down]

            num = (b2a2 * amax / 2.0) - (b3a3 / 3.0)
            den = (ba * amax) - (b2a2 / 2.0)
            safe = den != 0.0
            sub_res = np.zeros_like(num)
            sub_res[safe] = num[safe] / den[safe]
            result[mask_down] = sub_res

        # Branch 3: "up and down" (b_min < d_mean and b_max > d_mean)
        mask_both = active & (b_min < d_mean) & (b_max > d_mean)
        if np.any(mask_both):
            dm = d_mean[mask_both]
            bmin = b_min[mask_both]
            bmax = b_max[mask_both]
            amin = a_min[mask_both]
            amax = a_max[mask_both]

            ma = dm - bmin
            m2a2 = dm ** 2 - bmin ** 2
            m3a3 = dm ** 3 - bmin ** 3

            bm = bmax - dm
            b2m2 = bmax ** 2 - dm ** 2
            b3m3 = bmax ** 3 - dm ** 3

            num = (
                (m3a3 / 3.0)
                + (amax * b2m2 / 2.0)
                - (amin * m2a2 / 2.0)
                - (b3m3 / 3.0)
            )
            den = (m2a2 / 2.0) + (amax * bm) - (amin * ma) - (b2m2 / 2.0)
            safe = den != 0.0
            sub_res = np.zeros_like(num)
            sub_res[safe] = num[safe] / den[safe]
            result[mask_both] = sub_res

    if is_scalar:
        return float(result.item())
    return result
