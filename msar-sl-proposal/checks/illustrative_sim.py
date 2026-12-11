"""Illustrative simulation: the browser demonstration of the HTML deck, run offline.

Settings:
  - 30 x 30 grid, rook neighbors, each row of W scaled to add to one (900 sites);
  - chain A -> B -> C inside every site, beta = 0.8, unit shock variances:
    the innovations E* follow the chain, e*_A = eps_A, e*_B = beta e*_A + eps_B, e*_C = beta e*_B + eps_C;
  - the table follows the multivariate spatial autoregression Y = W Y Lambda + E*, with three spillover matrices:
      (a) Lambda = 0.9 I                        the same spillover for every column, none between columns;
      (b) Lambda = diag(0.95, 0.5, 0.9)         a different spillover for each column, none between columns;
      (c) Lambda = 0.9 I with lambda_AC = 0.72  column A at the neighboring sites also acts on column C;
  - exact filter with the full spillover matrix: F = W Y Lambda and L = Y - F (= E*);
  - PC with Fisher's z at 5%; conditioning sets of up to 2 columns on Y and L, up to 3 on [L, F];
  - only edges are compared, not directions; on [L, F] only the edges among the local parts;
  - also reported: how often the test of A and C given B, run on Y, rejects independence.
The random draws are made in the same order as in the version of 2 December 2026; the tables Y are the same
as in that version, so the column Y repeats its values.

Run: python3 illustrative_sim.py   (a few seconds)
"""
import itertools
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

SIDE, R, SEED, BETA = 30, 1000, 20261202, 0.8
N = SIDE * SIDE
ZCRIT = 1.959964


def grid_w(side):
    rows, cols = [], []
    for r in range(side):
        for c in range(side):
            i = r * side + c
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < side and 0 <= cc < side:
                    rows.append(i); cols.append(rr * side + cc)
    W = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(side * side, side * side))
    deg = np.asarray(W.sum(1)).ravel()
    return sp.diags(1.0 / deg) @ W


W = grid_w(SIDE)
LU = {}


def solve_y(estar, Lam):
    """Solve Y = W Y Lam + E*, i.e. (I - Lam^T kron W) vec(Y) = vec(E*), columns stacked."""
    key = tuple(np.round(Lam, 12).ravel())
    p = Lam.shape[0]
    if key not in LU:
        A = sp.identity(N * p, format="csc") - sp.kron(sp.csr_matrix(Lam.T), W, format="csc")
        LU[key] = spla.splu(A.tocsc())
    y = LU[key].solve(estar.ravel())            # estar has shape (p, N): columns stacked
    return y.reshape(p, N)


def independent(Rm, n, i, j, S):
    idx = [i, j] + list(S)
    P = np.linalg.inv(Rm[np.ix_(idx, idx)])
    r = -P[0, 1] / np.sqrt(P[0, 0] * P[1, 1])
    r = min(max(r, -0.999999), 0.999999)
    z = 0.5 * np.log((1 + r) / (1 - r))
    return abs(np.sqrt(n - len(S) - 3) * z) < ZCRIT


def pc_skeleton(cols, max_k):
    X = np.column_stack(cols)
    Rm = np.corrcoef(X, rowvar=False)
    p, n = X.shape[1], X.shape[0]
    adj = ~np.eye(p, dtype=bool)
    for k in range(0, min(max_k, p - 2) + 1):
        for i in range(p):
            for j in range(i + 1, p):
                if not adj[i, j]:
                    continue
                others = [q for q in range(p) if q not in (i, j) and (adj[i, q] or adj[j, q])]
                if len(others) < k:
                    continue
                for S in itertools.combinations(others, k):
                    if independent(Rm, n, i, j, S):
                        adj[i, j] = adj[j, i] = False
                        break
    return adj


def recovered(adj):
    edges = {(i, j) for i in range(3) for j in range(i + 1, 3) if adj[i, j]}
    return edges == {(0, 1), (1, 2)}


def one(rng, Lam):
    eA, eB, eC = rng.standard_normal((3, N))
    estar = np.vstack([eA, BETA * eA + eB, BETA * (BETA * eA + eB) + eC])
    Y = solve_y(estar, Lam)                       # rows: columns A, B, C
    F = (W @ (Y.T @ Lam)).T                       # F = W Y Lam
    L = Y - F                                     # exact filter: equals E*
    return (recovered(pc_skeleton(list(Y), 2)),
            recovered(pc_skeleton(list(L), 2)),
            recovered(pc_skeleton(list(L) + list(F), 3)),
            not independent(np.corrcoef(Y), N, 0, 2, [1]))   # test of A and C given B on Y rejects


LAM_C = 0.9 * np.eye(3); LAM_C[0, 2] = 0.72     # lambda_AC: neighbors' A acts on C
SETTINGS = [("(a) Lambda = 0.9 I", 0.9 * np.eye(3)),
            ("(b) Lambda = diag(0.95, 0.5, 0.9)", np.diag([0.95, 0.5, 0.9])),
            ("(c) Lambda = 0.9 I, lambda_AC = 0.72", LAM_C)]

if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    print(f"{R} data sets per setting, seed {SEED}; share returning the true skeleton A - B - C")
    print(f"{'':40s} {'Y':>8s} {'L':>8s} {'[L,F]':>8s}")
    for name, Lam in SETTINGS:
        res = np.array([one(rng, Lam) for _ in range(R)])
        share = res[:, :3].mean(0)
        se = np.sqrt(share * (1 - share) / R)
        print(f"{name:40s} " + " ".join(f"{100*s:7.1f}%" for s in share)
              + "   (standard errors " + ", ".join(f"{100*e:.1f}" for e in se) + ")"
              + f";  test of A, C given B on Y rejects in {100*res[:, 3].mean():.1f}%", flush=True)
