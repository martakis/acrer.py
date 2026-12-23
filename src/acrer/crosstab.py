"""
Cross-Tabulation and Group Pattern Classifier for ACRER.
Converted from crosstab.R and NGroup0.R - NGroup4.R (Martakis, 2021).

Dynamically calculates binary presence/absence cross-tables of recreation destinations
across activity patterns and time segments, and classifies them into group numbers
using the exact NGroup0..NGroup4 segment-partitioning algorithm from ACRER.
"""

from typing import Tuple, List, Optional, Union, Any
import numpy as np
import pandas as pd


def _assign_subset(
    d1: np.ndarray,
    d2: np.ndarray,
    d3: np.ndarray,
    fRecrIDX: np.ndarray,
    groups: np.ndarray,
    Index_group_number: int,
    first: int,
    fdata: Optional[np.ndarray],
    tdata: Optional[np.ndarray],
    nRowMatrix: int,
) -> Tuple[int, int, Optional[np.ndarray], Optional[np.ndarray]]:
    """
    Assign group numbers for rows in d1 where all columns are non-zero,
    matching the inner assignment block of NGroup0.R - NGroup4.R.
    """
    if d1.ndim == 1:
        d1 = d1.reshape(1, -1)

    # Which rows have no zeros across all selected columns
    d4 = np.where(np.all(d1 != 0, axis=1))[0]
    if len(d4) == 0:
        return Index_group_number, first, fdata, tdata

    Index_group_number += 1
    grp_val = groups[Index_group_number - 1]  # 1-based index in R

    fRecrIDX_sub = fRecrIDX[d4]
    if fRecrIDX_sub.ndim == 1:
        fRecrIDX_sub = fRecrIDX_sub.reshape(-1, 1)

    len_d4 = len(d4)
    len_d2 = len(d2)

    # Repeat each row of fRecrIDX_sub len_d2 times (matching rep_row in R)
    r1 = np.repeat(fRecrIDX_sub, len_d2, axis=0)

    if nRowMatrix == 1:
        # d2 is c1 (activity_pattern), d3 is c2 (Time_segment)
        d6 = np.column_stack([d2, d3, np.full(len_d2, grp_val, dtype=np.int64)])
        d7 = np.tile(d6, (len_d4, 1))
        d9 = np.column_stack([r1[:, 0], d7])
        ftdata = np.column_stack([fRecrIDX_sub[:, 0], np.full(len_d4, grp_val, dtype=np.int64)])
    else:
        # d2 is c1 (Time_segment)
        d6 = np.column_stack([d2, np.full(len_d2, grp_val, dtype=np.int64)])
        d7 = np.tile(d6, (len_d4, 1))
        d9 = np.column_stack([r1, d7])
        ftdata = np.column_stack([fRecrIDX_sub, np.full(len_d4, grp_val, dtype=np.int64)])

    if first == 1:
        first += 1
        fdata = d9
        tdata = ftdata
    else:
        fdata = np.vstack([fdata, d9])
        tdata = np.vstack([tdata, ftdata])

    return Index_group_number, first, fdata, tdata


def _ngroup_partition(
    ngroups_expected: int,
    pos1: np.ndarray,
    sumc1c2: np.ndarray,
    c1: np.ndarray,
    c2: Optional[np.ndarray],
    activ_segment: np.ndarray,
    fRecrIDX: np.ndarray,
    first: int,
    Index_group_number: int,
    q: int,
    groups: np.ndarray,
    fdata: Optional[np.ndarray],
    tdata: Optional[np.ndarray],
    nRowMatrix: int,
) -> List[Any]:
    """
    Core implementation of NGroup0..NGroup4 from ACRER (Martakis, 2021).
    Splits active columns at pos1 into k = ngroups + 1 contiguous segments,
    merges segments with equal column-sum value, and checks single segments
    and segment pairs whose column count equals q.
    """
    if activ_segment.ndim == 1:
        activ_segment = activ_segment.reshape(1, -1)
    if fRecrIDX.ndim == 1 and nRowMatrix > 1:
        fRecrIDX = fRecrIDX.reshape(1, -1)

    n_cols = len(sumc1c2)
    c2_arr = c2 if c2 is not None else np.zeros(n_cols, dtype=np.int64)

    if ngroups_expected == 0:
        if n_cols == q:
            Index_group_number, first, fdata, tdata = _assign_subset(
                activ_segment, c1, c2_arr, fRecrIDX, groups,
                Index_group_number, first, fdata, tdata, nRowMatrix
            )
        return [fdata, Index_group_number, first, tdata]

    # Build k = ngroups_expected + 1 contiguous segments using 0-based slice boundaries
    # In R, pos1 is 1-based indices of diff(sumc1c2) != 0
    # Here pos1 is 0-based indices where sumc1c2[i] != sumc1c2[i+1], so split points are pos1 + 1
    split_pts = [0] + [int(p) + 1 for p in pos1] + [n_cols]
    k = len(split_pts) - 1

    g_vals = []
    ng_lens = []
    c1_segs = []
    c2_segs = []
    as_segs = []

    for idx in range(k):
        s, e = split_pts[idx], split_pts[idx + 1]
        g_vals.append(int(sumc1c2[s]))
        ng_lens.append(e - s)
        c1_segs.append(c1[s:e])
        c2_segs.append(c2_arr[s:e])
        as_segs.append(activ_segment[:, s:e])

    # Merge segments with equal g_vals following NGroup1.R - NGroup4.R:
    # For each segment a in 0 .. k-2, find the FIRST b > a with g_vals[a] == g_vals[b]
    # and combine (a, b) into combined[a] (with cmb[a] = 1).
    # The last segment (k - 1) gets cmb[k - 1] = 9999 if any pair was merged, else 0.
    orig_g = list(g_vals)
    orig_len = list(ng_lens)
    orig_c1 = [arr.copy() for arr in c1_segs]
    orig_c2 = [arr.copy() for arr in c2_segs]
    orig_as = [arr.copy() for arr in as_segs]

    cmb = [0] * k
    any_merged = False

    for a in range(k - 1):
        for b in range(a + 1, k):
            if orig_g[a] == orig_g[b]:
                ng_lens[a] = orig_len[a] + orig_len[b]
                c1_segs[a] = np.concatenate([orig_c1[a], orig_c1[b]])
                c2_segs[a] = np.concatenate([orig_c2[a], orig_c2[b]])
                as_segs[a] = np.hstack([orig_as[a], orig_as[b]])
                cmb[a] = 1
                any_merged = True
                break

    if any_merged:
        cmb[k - 1] = 9999

    active_indices = [idx for idx in range(k) if cmb[idx] in (0, 1)]

    # 1. Check each active single segment: if ng_lens[a] == q
    for a in active_indices:
        if ng_lens[a] == q:
            Index_group_number, first, fdata, tdata = _assign_subset(
                as_segs[a], c1_segs[a], c2_segs[a], fRecrIDX, groups,
                Index_group_number, first, fdata, tdata, nRowMatrix
            )

    # 2. Check pairs of active segments (a < b): if ng_lens[a] + ng_lens[b] == q
    for i_idx in range(len(active_indices)):
        for j_idx in range(i_idx + 1, len(active_indices)):
            a = active_indices[i_idx]
            b = active_indices[j_idx]
            if ng_lens[a] + ng_lens[b] == q:
                d1 = np.hstack([as_segs[a], as_segs[b]])
                d2 = np.concatenate([c1_segs[a], c1_segs[b]])
                d3 = np.concatenate([c2_segs[a], c2_segs[b]])
                Index_group_number, first, fdata, tdata = _assign_subset(
                    d1, d2, d3, fRecrIDX, groups,
                    Index_group_number, first, fdata, tdata, nRowMatrix
                )

    return [fdata, Index_group_number, first, tdata]


def NGroup0(
    pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
    first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
):
    """Port of NGroup0.R (Martakis, 2021)."""
    return _ngroup_partition(
        0, pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
        first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
    )


def NGroup1(
    pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
    first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
):
    """Port of NGroup1.R (Martakis, 2021)."""
    return _ngroup_partition(
        1, pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
        first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
    )


def NGroup2(
    pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
    first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
):
    """Port of NGroup2.R (Martakis, 2021)."""
    return _ngroup_partition(
        2, pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
        first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
    )


def NGroup3(
    pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
    first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
):
    """Port of NGroup3.R (Martakis, 2021)."""
    return _ngroup_partition(
        3, pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
        first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
    )


def NGroup4(
    pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
    first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
):
    """Port of NGroup4.R (Martakis, 2021)."""
    return _ngroup_partition(
        4, pos1, sumc1c2, c1, c2, activ_segment, fRecrIDX,
        first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
    )


def crosstab(
    Rmatrix: Union[np.ndarray, pd.DataFrame],
    Cmatrix: Union[np.ndarray, pd.DataFrame],
    C1: Optional[Union[np.ndarray, pd.DataFrame, List]] = None,
) -> List[Any]:
    """
    Port of crosstab.R (Martakis, 2021).

    Calculates binary presence/absence cross-tables and classifies rows into
    group numbers using NGroup0 - NGroup4, or populates a 2D matrix from C1
    when C1 is non-empty.

    Parameters
    ----------
    Rmatrix : np.ndarray or pd.DataFrame
        Row factor matrix (1 or 2 columns).
    Cmatrix : np.ndarray or pd.DataFrame
        Column factor matrix (1 or 2 columns).
    C1 : np.ndarray, pd.DataFrame, or list, optional
        Values to place into the cross-table cells (used in Mode C, e.g. list15).

    Returns
    -------
    list
        - When C1 is None or empty:
          [row_matrix, col_matrix, crosstable, groups_matrix, fdata, tdata]
        - When C1 is provided and non-empty:
          [r, c, dummy]
    """
    R_arr = Rmatrix.values if isinstance(Rmatrix, pd.DataFrame) else np.asarray(Rmatrix)
    C_arr = Cmatrix.values if isinstance(Cmatrix, pd.DataFrame) else np.asarray(Cmatrix)

    if R_arr.ndim == 1:
        R_arr = R_arr.reshape(-1, 1)
    if C_arr.ndim == 1:
        C_arr = C_arr.reshape(-1, 1)

    nRowMatrix = R_arr.shape[1]
    nColMatrix = C_arr.shape[1]

    c1_empty = C1 is None or (hasattr(C1, "__len__") and len(C1) == 0)

    # Mode A: nRowMatrix == 1 and C1 is empty (e.g. list10)
    if nRowMatrix == 1 and c1_empty:
        R_int = R_arr.astype(np.int64)
        C_int = C_arr.astype(np.int64)

        levelsrfactor1 = np.sort(np.unique(R_int[:, 0]))
        lnc = len(levelsrfactor1)
        row_matrix = levelsrfactor1.copy()

        # Unique sorted column pairs
        col_df = pd.DataFrame(C_int, columns=["c1", "c2"]).drop_duplicates().sort_values(by=["c1", "c2"])
        factors = col_df.values.T  # (2 x lnr)
        lnr = factors.shape[1]
        col_matrix = factors.copy()

        # Build binary presence matrix data3 (lnc x lnr)
        data3 = np.zeros((lnc, lnr), dtype=np.int64)
        N = R_int.shape[0]
        count = 0
        i = 0
        while i < N:
            for j in range(lnr):
                if C_int[i, 0] == factors[0, j] and C_int[i, 1] == factors[1, j]:
                    data3[count, j] = 1
                    break
            i += 1
            if i < N:
                if R_int[i - 1, 0] != R_int[i, 0]:
                    count += 1

        sum_of_rows = data3.sum(axis=1)
        fRecrID = levelsrfactor1
        Crossdata = np.column_stack([fRecrID, data3, sum_of_rows])

        # Stable sort by -sum_of_rows (matching R order(-sum_of_rows))
        order_idx = np.argsort(-Crossdata[:, -1], kind="mergesort")
        Ncrossdata = Crossdata[order_idx]

        Gcrossdata = np.sort(np.unique(Ncrossdata[:, -1]))[::-1]
        data4 = Ncrossdata[:, 1:-1]
        fRecrID1 = Ncrossdata[:, 0]

        groups = np.array(
            [4, 6, 7, 3, 1, 16, 2, 34, 25, 82, 31, 41, 21, 19, 15, 27, 37, 67, 77],
            dtype=np.int64,
        )

        k1 = 0
        k2 = 0
        levels_sr = 0
        first = 1
        Index_group_number = 0
        fdata = None
        tdata = None

        ngroup_funcs = {0: NGroup0, 1: NGroup1, 2: NGroup2, 3: NGroup3, 4: NGroup4}

        for i in range(lnc):
            if i < lnc - 1 and Ncrossdata[i, -1] == Ncrossdata[i + 1, -1]:
                k2 += 1
            else:
                q = int(Gcrossdata[levels_sr])
                activ_segment = data4[k1 : k2 + 1, :]
                fRecrIDX = fRecrID1[k1 : k2 + 1]
                k2 += 1
                k1 = k2
                levels_sr += 1

                sumc_of_groups = activ_segment.sum(axis=0)
                z5 = np.where(sumc_of_groups != 0)[0]

                c1_sub = factors[0, z5]
                c2_sub = factors[1, z5]
                activ_sub = activ_segment[:, z5]
                sumc1c2 = sumc_of_groups[z5]

                pos1 = np.where(np.diff(sumc1c2) != 0)[0]
                ngroups = len(pos1)

                func = ngroup_funcs[ngroups]
                res_ng = func(
                    pos1, sumc1c2, c1_sub, c2_sub, activ_sub, fRecrIDX,
                    first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
                )
                fdata, Index_group_number, first, tdata = res_ng

        # Sort Ncrossdata by RecrID ascending
        Ncrossdata = Ncrossdata[np.argsort(Ncrossdata[:, 0], kind="mergesort")]
        crosstable = Ncrossdata[:, :-1]

        # Sort fdata by (RecrID, activity_pattern, Time_segment)
        fdata_df = pd.DataFrame(
            fdata, columns=["RecrID", "activity_pattern", "Time_segment", "groupsRecr_at"]
        ).sort_values(by=["RecrID", "activity_pattern", "Time_segment"]).reset_index(drop=True)
        data5 = fdata_df.values
        groups_matrix = data5[:, -1]

        return [row_matrix, col_matrix, crosstable, groups_matrix, data5, tdata]

    # Mode B: nRowMatrix == 2 and C1 is empty (e.g. list1)
    elif nRowMatrix == 2 and c1_empty:
        R_int = R_arr.astype(np.int64)
        C_int = C_arr.astype(np.int64)

        row_df = pd.DataFrame(R_int, columns=["r1", "r2"]).drop_duplicates().sort_values(by=["r1", "r2"])
        rfactors = row_df.values  # (lnc x 2)
        lnc = rfactors.shape[0]
        row_matrix = rfactors.copy()

        levelsffactor2 = np.sort(np.unique(C_int[:, 0]))
        lnr = len(levelsffactor2)
        col_matrix = levelsffactor2.copy()

        data3 = np.zeros((lnc, lnr), dtype=np.int64)
        N = R_int.shape[0]
        count = 0
        i = 0
        while i < N:
            for j in range(lnr):
                if C_int[i, 0] == levelsffactor2[j]:
                    data3[count, j] = 1
                    break
            i += 1
            if i < N:
                if R_int[i - 1, 0] != R_int[i, 0] or R_int[i - 1, 1] != R_int[i, 1]:
                    count += 1

        sum_of_rows = data3.sum(axis=1)
        fRecrID = rfactors
        Crossdata = np.column_stack([fRecrID, data3, sum_of_rows])

        # Stable sort by -sum_of_rows
        order_idx = np.argsort(-Crossdata[:, -1], kind="mergesort")
        Ncrossdata = Crossdata[order_idx]

        Gcrossdata = np.sort(np.unique(Ncrossdata[:, -1]))[::-1]
        data4 = Ncrossdata[:, 2:-1]
        fRecrID1 = Ncrossdata[:, :2]

        groups = np.array([37, 1, 4, 25], dtype=np.int64)

        k1 = 0
        k2 = 0
        levels_sr = 0
        first = 1
        Index_group_number = 0
        fdata = None
        tdata = None

        ngroup_funcs = {0: NGroup0, 1: NGroup1, 2: NGroup2, 3: NGroup3, 4: NGroup4}

        for i in range(lnc):
            if i < lnc - 1 and Ncrossdata[i, -1] == Ncrossdata[i + 1, -1]:
                k2 += 1
            else:
                q = int(Gcrossdata[levels_sr])
                activ_segment = data4[k1 : k2 + 1, :]
                fRecrIDX = fRecrID1[k1 : k2 + 1, :]
                k2 += 1
                k1 = k2
                levels_sr += 1

                sumc_of_groups = activ_segment.sum(axis=0)
                z5 = np.where(sumc_of_groups != 0)[0]

                c1_sub = levelsffactor2[z5]
                c2_sub = np.zeros(len(z5), dtype=np.int64)
                activ_sub = activ_segment[:, z5]
                sumc1c2 = sumc_of_groups[z5]

                pos1 = np.where(np.diff(sumc1c2) != 0)[0]
                ngroups = len(pos1)

                func = ngroup_funcs[ngroups]
                res_ng = func(
                    pos1, sumc1c2, c1_sub, c2_sub, activ_sub, fRecrIDX,
                    first, Index_group_number, q, groups, fdata, tdata, nRowMatrix
                )
                fdata, Index_group_number, first, tdata = res_ng

        # Sort Ncrossdata by groupsRecr_at ascending (preserving order within ties)
        Ncrossdata = Ncrossdata[np.argsort(Ncrossdata[:, 0], kind="mergesort")]
        crosstable = Ncrossdata[:, 2:-1]

        # Sort fdata by (groupsRecr_at, activity_pattern, Time_segment)
        fdata_df = pd.DataFrame(
            fdata, columns=["groupsRecr_at", "activity_pattern", "Time_segment", "groupsRecr_act_ts"]
        ).sort_values(by=["groupsRecr_at", "activity_pattern", "Time_segment"]).reset_index(drop=True)
        data5 = fdata_df.values
        groups_matrix = data5[:, -1]

        return [row_matrix, col_matrix, crosstable, groups_matrix, data5, tdata]

    # Mode C: nRowMatrix == 1, nColMatrix == 1, and C1 is provided (e.g. list15)
    else:
        R_int = R_arr.astype(np.int64)
        C_int = C_arr.astype(np.int64)
        C1_arr = np.asarray(C1, dtype=np.float64).ravel()

        levelsrfactor1 = np.sort(np.unique(R_int[:, 0]))
        lnc = len(levelsrfactor1)
        r = levelsrfactor1.copy()

        levelsffactor2 = np.sort(np.unique(C_int[:, 0]))
        lnr = len(levelsffactor2)
        c = levelsffactor2.copy()

        data3 = np.zeros((lnc, lnr), dtype=np.float64)
        N = R_int.shape[0]
        count = 0
        i = 0
        while i < N:
            for j in range(lnr):
                if C_int[i, 0] == levelsffactor2[j]:
                    data3[count, j] = C1_arr[i]
                    break
            i += 1
            if i < N:
                if R_int[i - 1, 0] != R_int[i, 0]:
                    count += 1

        return [r, c, data3]


def compute_groups_recr_at(cdata: pd.DataFrame) -> np.ndarray:
    """
    Dynamically compute the group numbers of recreation areas (groupsRecr_at)
    based on the presence/absence of activity patterns and time segments via crosstab().
    """
    RmatrixA = cdata[["RecrID"]].values
    CmatrixA = cdata[["activity_pattern", "Time_segment"]].values
    list10 = crosstab(RmatrixA, CmatrixA, None)
    return list10[3].astype(np.int32)


def compute_groups_recr_act_ts(data2: pd.DataFrame) -> np.ndarray:
    """
    Dynamically compute groupsRecr_act_ts (1, 4, 37) based on groupsRecr_at,
    activity_pattern, and Time_segment via crosstab().
    """
    RmatrixB = data2[["groupsRecr_at", "activity_pattern"]].values
    CmatrixB = data2[["Time_segment"]].values
    list1 = crosstab(RmatrixB, CmatrixB, None)
    return list1[3].astype(np.int32)


def build_presence_table(data2: pd.DataFrame) -> Tuple[np.ndarray, pd.DataFrame]:
    """
    Build the 48 x 4 presence/absence matrix Table across the 4 Time_segments
    and the 48-row unique data3b DataFrame, matching Wageningen_SQLite_2023.R lines 295-315.

    Returns
    -------
    Table : np.ndarray (48 x 4)
    data3b : pd.DataFrame (48 rows with columns:
             groupsRecr_at, activity_pattern, number_of_locations, groupsRecr_act_ts)
    """
    RmatrixB = data2[["groupsRecr_at", "activity_pattern"]].values
    CmatrixB = data2[["Time_segment"]].values
    list1 = crosstab(RmatrixB, CmatrixB, None)
    Table = list1[2].astype(np.int32)

    data2_with_ts = data2.copy()
    if "groupsRecr_act_ts" not in data2_with_ts.columns:
        data2_with_ts["groupsRecr_act_ts"] = list1[3].astype(np.int32)

    # Matching R lines 312-315:
    # data3a <- data2[order(data2$groupsRecr_at, data2$activity_pattern),]
    # data33 <- select(data3a, !(3))  # drops column 3 (Time_segment)
    # data3b <- unique(data33)
    data3a = data2_with_ts.sort_values(
        by=["groupsRecr_at", "activity_pattern"], kind="mergesort"
    )
    cols_keep = [
        "groupsRecr_at",
        "activity_pattern",
        "number_of_locations",
        "groupsRecr_act_ts",
    ]
    data3b = data3a[cols_keep].drop_duplicates().reset_index(drop=True)
    return Table, data3b


def reconstruct_visit_matrix(
    amatrix: pd.DataFrame,
    sol5: np.ndarray,
    n_units: int = 48,
    n_segments: int = 4,
) -> np.ndarray:
    """
    Reconstruct the 48 x 4 matrix of visit numbers from sol5 (133 x 1)
    via crosstab(RmatrixC, CmatrixC, sol5), matching list15[[3]] in R.
    """
    RmatrixC = amatrix[["units"]].values
    CmatrixC = amatrix[["Time_segment"]].values
    list15 = crosstab(RmatrixC, CmatrixC, sol5)
    return list15[2]
