"""
Optimization Solvers for ACRER.
Converted from Wageningen_SQLite_2023.R (solve.QP) and interior_point.R (Martakis, 2021).

Provides:
1. solve_qp: Quadratic programming solver for time-segment distribution.
2. interior_point: Exact affine-scaling Karmarkar interior-point LP algorithm (Vanderbei et al., 1986).
"""

from typing import Optional, Dict, Any
import numpy as np
from scipy.optimize import minimize, linprog


def solve_qp(
    Dmat: np.ndarray,
    dvec: np.ndarray,
    Amat: np.ndarray,
    bvec: np.ndarray,
    meq: int = 0,
) -> Dict[str, Any]:
    """
    Solve a quadratic programming problem matching R's quadprog::solve.QP.

    Minimizes:
        0.5 * x^T Dmat x - dvec^T x
    Subject to:
        Amat^T x >= bvec  (for first meq constraints, Amat^T x == bvec)
    """
    Dmat = np.asarray(Dmat, dtype=np.float64)
    dvec = np.asarray(dvec, dtype=np.float64).ravel()
    Amat = np.asarray(Amat, dtype=np.float64)
    bvec = np.asarray(bvec, dtype=np.float64).ravel()

    n = Dmat.shape[0]

    def objective(x):
        return 0.5 * np.dot(x, np.dot(Dmat, x)) - np.dot(dvec, x)

    def jacobian(x):
        return np.dot(Dmat, x) - dvec

    try:
        import qpsolvers
        if meq == 0 and "quadprog" in qpsolvers.available_solvers:
            sol = qpsolvers.solve_qp(
                P=Dmat,
                q=-dvec,
                G=-Amat.T,
                h=-bvec,
                solver="quadprog",
            )
            if sol is not None:
                val = 0.5 * np.dot(sol, np.dot(Dmat, sol)) - np.dot(dvec, sol)
                return {"solution": sol, "value": val, "success": True}
    except ImportError:
        pass

    constraints = []
    if meq > 0:
        A_eq = Amat[:, :meq].T
        b_eq = bvec[:meq]
        constraints.append({"type": "eq", "fun": lambda x: A_eq @ x - b_eq, "jac": lambda x: A_eq})

    A_ineq = Amat[:, meq:].T
    b_ineq = bvec[meq:]
    constraints.append({"type": "ineq", "fun": lambda x: A_ineq @ x - b_ineq, "jac": lambda x: A_ineq})

    x0 = np.zeros(n, dtype=np.float64)
    res = minimize(
        objective,
        x0,
        jac=jacobian,
        constraints=constraints,
        method="SLSQP",
        options={"ftol": 1e-14, "maxiter": 1000},
    )
    sol = res.x.copy()

    # Exact KKT active-set refinement (matching Goldfarb-Idnani quadprog::solve.QP precision)
    residuals = Amat.T @ sol - bvec
    active_mask = np.zeros(Amat.shape[1], dtype=bool)
    active_mask[:meq] = True
    active_mask[meq:] = np.abs(residuals[meq:]) < 1e-3
    active_idx = np.where(active_mask)[0]

    for _ in range(10):
        if len(active_idx) == 0:
            try:
                sol_kkt = np.linalg.solve(Dmat, dvec)
                if np.all(Amat.T @ sol_kkt - bvec >= -1e-9):
                    sol = sol_kkt
            except np.linalg.LinAlgError:
                pass
            break

        # Remove linearly dependent active columns
        A_act = Amat[:, active_idx]
        keep = []
        for idx_c in range(A_act.shape[1]):
            cand = keep + [idx_c]
            if np.linalg.matrix_rank(A_act[:, cand], tol=1e-10) == len(cand):
                keep.append(idx_c)
        eff_idx = active_idx[keep]
        A_eff = Amat[:, eff_idx]
        b_eff = bvec[eff_idx]
        m_act = len(eff_idx)

        K = np.zeros((n + m_act, n + m_act), dtype=np.float64)
        K[:n, :n] = Dmat
        K[:n, n:] = -A_eff
        K[n:, :n] = A_eff.T
        rhs = np.concatenate([dvec, b_eff])

        try:
            kkt_sol = np.linalg.solve(K, rhs)
        except np.linalg.LinAlgError:
            kkt_sol = np.linalg.lstsq(K, rhs, rcond=None)[0]

        x_cand = kkt_sol[:n]
        lam = kkt_sol[n:]

        # Drop inequality constraint with most negative multiplier if any
        ineq_positions = [pos for pos, orig_i in enumerate(eff_idx) if orig_i >= meq]
        if ineq_positions and np.min(lam[ineq_positions]) < -1e-9:
            worst_pos = ineq_positions[int(np.argmin(lam[ineq_positions]))]
            drop_orig = eff_idx[worst_pos]
            active_idx = active_idx[active_idx != drop_orig]
            continue

        # Check primal feasibility
        res_cand = Amat.T @ x_cand - bvec
        if np.min(res_cand[meq:]) < -1e-7:
            viol_idx = meq + int(np.argmin(res_cand[meq:]))
            if viol_idx not in active_idx:
                active_idx = np.sort(np.append(active_idx, viol_idx))
                continue

        sol = x_cand
        break

    val = float(0.5 * np.dot(sol, np.dot(Dmat, sol)) - np.dot(dvec, sol))
    return {
        "solution": sol,
        "value": val,
        "success": True,
        "message": res.message,
    }


def interior_point(
    t: int,
    c: np.ndarray,
    bA: Optional[np.ndarray] = None,
    A: Optional[np.ndarray] = None,
    bm: Optional[np.ndarray] = None,
    m: Optional[np.ndarray] = None,
    bM: Optional[np.ndarray] = None,
    M: Optional[np.ndarray] = None,
    e: float = 1e-04,
    a1: float = 1.0,
    a2: float = 0.97,
) -> Dict[str, Any]:
    """
    Linear programming solver using the Vanderbei et al. (1986) Interior Point algorithm.
    Exact line-for-line numerical equivalent of interior_point.R in ACRER.

    Parameters
    ----------
    t : int
        -1 for minimization, 1 for maximization.
    c : np.ndarray
        Objective function coefficients vector.
    bA, A : np.ndarray, optional
        Equality constraints: A x = bA.
    bm, m : np.ndarray, optional
        Greater-or-equal constraints: m x >= bm.
    bM, M : np.ndarray, optional
        Less-or-equal constraints: M x <= bM.
    e : float, default 1e-04
        Optimality tolerance.
    """
    parts = []
    if A is not None and bA is not None:
        parts.append(np.asarray(bA, dtype=np.float64).ravel())
    if m is not None and bm is not None:
        parts.append(np.asarray(bm, dtype=np.float64).ravel())
    if M is not None and bM is not None:
        parts.append(np.asarray(bM, dtype=np.float64).ravel())
    b = np.concatenate(parts)

    if A is not None:
        A = np.atleast_2d(A).astype(np.float64)
    elif m is not None:
        m = np.atleast_2d(m).astype(np.float64)
        A = np.hstack([m, np.eye(len(m))])
    else:
        M = np.atleast_2d(M).astype(np.float64)
        A = np.hstack([M, -np.eye(len(M))])

    c = np.asarray(c, dtype=np.float64).ravel()
    c = t * (-1.0) * c

    for i in range(len(b)):
        if b[i] < 0:
            b[i] = -b[i]
            A[i, :] = -A[i, :]

    # Artificial variable setup
    rows, cols = A.shape
    a = np.zeros((rows, cols + 1), dtype=np.float64)
    a[:, :cols] = A
    a[:, cols] = b - A.sum(axis=1)
    A = a

    col = A.shape[1]
    cn = np.zeros(col, dtype=np.float64)
    cn[:len(c)] = c
    cn[-1] = 1e6
    c = cn

    x = np.ones(len(c), dtype=np.float64)
    dx = x.copy()

    def get_C_bar(c_vec, A_mat, dx_vec):
        At = A_mat.T
        Dx2 = dx_vec ** 2
        if At.shape[0] <= 40:
            ec = A_mat @ np.diag(Dx2) @ At
            u, s, vt = np.linalg.svd(ec)
            pos = s > max(1e-8 * s[0], 0)
            inv = (vt.T[:, pos] / s[pos]) @ u.T[pos, :]
            return c_vec - At @ inv @ A_mat @ (Dx2 * c_vec)
        else:
            B = A_mat @ np.diag(Dx2) @ At
            y = A_mat @ (Dx2 * c_vec)
            try:
                w = np.linalg.solve(B, y)
            except np.linalg.LinAlgError:
                w = np.linalg.lstsq(B, y, rcond=None)[0]
            return c_vec - At @ w

    C = get_C_bar(c, A, dx)
    f = 1
    n_iter = 1
    l = len(x) - 1

    def is_optimal(C_vec, x_vec, tol, l_c):
        max_val = max(0.0, float(np.max(x_vec * C_vec)))
        min_val = min(max_val, float(np.min(C_vec)))
        return (max_val - min_val * float(np.mean(x_vec))) < (tol / l_c)

    l_orig_c = len(c)
    max_loops = 500
    while not is_optimal(C, x, e, l_orig_c) and n_iter < max_loops:
        if f == 1:
            p = -(dx ** 2) * C
            x2 = x.copy()
            max_val = np.max(np.abs(x * C))
            denom = max_val if max_val != 0.0 else 1.0
            x = x + (a1 * p / denom)
            if abs(x[l]) <= 1e-04:
                x[l] = 0.0
                A[:, l] = 0.0
                c[-1] = 0.0
                f = 2
            else:
                x = x2 + (a2 * p / denom)
                if abs(x[l]) <= 1e-04:
                    x[l] = 0.0
                    A[:, l] = 0.0
                    c[-1] = 0.0
                    f = 2
            n_iter += 1
            dx = x.copy()
            C = get_C_bar(c, A, dx)
        else:
            p = -(dx ** 2) * C
            max_val = np.max(np.abs(x * C))
            denom = max_val if max_val != 0.0 else 1.0
            x = x + (a2 * p / denom)
            n_iter += 1
            dx = x.copy()
            C = get_C_bar(c, A, dx)

    h = (len(M) if M is not None else 0) + 1
    xf = x[:len(x) - h]
    z = -np.sum(c[:len(xf)] * xf) if t == 1 else np.sum(c[:len(xf)] * xf)

    return {
        "optimum_value": float(z),
        "optimal_solution": xf,
        "iterations": n_iter,
        "success": True,
    }
