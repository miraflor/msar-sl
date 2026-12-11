"""Numerical checks of the formulas of Appendices B and C, and the population numbers quoted in Appendices A and D.

Model: Y = W Y Lambda + E*, rows of E* independent with covariance Sigma_G.
Columns stacked: vec(Y) = S^{-1} vec(E*), with S = I - Lambda^T kron W, so that
Cov(vec Y) = S^{-1} (Sigma_G kron I_n) S^{-T}.

Checks:
  1. The formula of M_Y (Appendix B, step 19): the sum over pairs (t, t') of numbers of moves of
     c_tt' (Lambda^t)' Sigma_G Lambda^t', with c_tt' = tr((W^t)' W^t') / n, against the exact covariance,
     on a small random example.
  2. The ring example of Appendix B (Section B.8): correlation 0 in the local parts, 0.28 in the original columns.
  3. The pooled matrix M_Y on the 30 x 30 grid of the illustrative simulation, for the three spillover matrices,
     and the population partial correlation of A and C given B.
  4. The variance factor kappa and n_eff = n / kappa (Appendix C, step 19) on the same grid,
     against a simulation of the sample correlation of two independent columns.

Run: python3 appendix_checks.py   (about a minute)
"""
import numpy as np
from scipy.stats import norm


def grid_w(side):
    n = side * side
    W = np.zeros((n, n))
    for r in range(side):
        for c in range(side):
            i = r * side + c
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < side and 0 <= cc < side:
                    W[i, rr * side + cc] = 1.0
    return W / W.sum(1, keepdims=True)


def ring_w(n):
    W = np.zeros((n, n))
    for i in range(n):
        W[i, (i - 1) % n] = W[i, (i + 1) % n] = 0.5
    return W


def cov_vec(W, Lam, SigG):
    n, p = W.shape[0], Lam.shape[0]
    S = np.eye(n * p) - np.kron(Lam.T, W)
    Si = np.linalg.inv(S)
    return Si @ np.kron(SigG, np.eye(n)) @ Si.T


def pooled(W, Lam, SigG):
    n, p = W.shape[0], Lam.shape[0]
    C = cov_vec(W, Lam, SigG)
    return np.array([[np.trace(C[a*n:(a+1)*n, b*n:(b+1)*n]) / n for b in range(p)] for a in range(p)])


def pcor(M, j, k, S):
    idx = [j, k] + list(S)
    P = np.linalg.inv(M[np.ix_(idx, idx)])
    return -P[0, 1] / np.sqrt(P[0, 0] * P[1, 1])


rng = np.random.default_rng(1)

# 1. matrix formula of M_Y against the exact covariance
n, p = 12, 3
W = rng.random((n, n)); np.fill_diagonal(W, 0); W /= W.sum(1, keepdims=True)
Lam = rng.normal(0, 0.25, (p, p))
A = rng.normal(size=(p, p)); SigG = A @ A.T
assert max(abs(np.linalg.eigvals(W))) * max(abs(np.linalg.eigvals(Lam))) < 1
T = 150                                          # numbers of moves kept in the sum
Wp = [np.linalg.matrix_power(W, t) for t in range(T)]
Lp = [np.linalg.matrix_power(Lam, t) for t in range(T)]
MY = sum(np.trace(Wp[t].T @ Wp[u]) / n * (Lp[t].T @ SigG @ Lp[u]) for t in range(T) for u in range(T))
print(f"1. matrix formula of M_Y against the exact covariance: largest difference {np.abs(MY - pooled(W, Lam, SigG)).max():.1e}")

# 2. ring example
Lam = np.array([[0.5, 0.3], [0.0, 0.5]])
M = pooled(ring_w(200), Lam, np.eye(2))
print(f"2. ring: correlation in Y = {M[0,1]/np.sqrt(M[0,0]*M[1,1]):.3f}, in L = 0 (M_L = Sigma_G = I)")

# 3. pooled matrix on the grid for the three spillover matrices
B = np.array([[0, 0, 0], [0.8, 0, 0], [0, 0.8, 0]])
IB = np.linalg.inv(np.eye(3) - B); SigG = IB @ IB.T
Wg = grid_w(30)
LamC = 0.9 * np.eye(3); LamC[0, 2] = 0.72
for name, Lam in [("(a) 0.9 I", 0.9 * np.eye(3)), ("(b) diag(0.95, 0.5, 0.9)", np.diag([0.95, 0.5, 0.9])),
                  ("(c) 0.9 I, lambda_AC = 0.72", LamC)]:
    M = pooled(Wg, Lam, SigG)
    print(f"3. {name:30s} r_AC|B in M_Y = {pcor(M, 0, 2, [1]):.3f};  in M_L = Sigma_G: {pcor(SigG, 0, 2, [1]):.3f}")

# 4. kappa and n_eff for two independent columns, lambda = 0.9 in each
n = Wg.shape[0]
G = np.linalg.inv(np.eye(n) - 0.9 * Wg); G = G @ G.T          # gamma^(j)_{ii'} with unit shock variance
gbar = np.trace(G) / n
kappa = np.sum(G * G) / (n * gbar * gbar)
zeta = norm.ppf(0.975)
print(f"4. kappa = {kappa:.2f}, n_eff = {n/kappa:.0f} of n = {n}; predicted false rejection at 5%: "
      f"{2*(1-norm.cdf(zeta/np.sqrt(kappa))):.2f}")
Lc = np.linalg.cholesky(np.linalg.inv(np.eye(n) - 0.9 * Wg) @ np.linalg.inv(np.eye(n) - 0.9 * Wg).T)
R = 4000; rej = 0; rs = []
for _ in range(R):
    y1, y2 = Lc @ rng.standard_normal(n), Lc @ rng.standard_normal(n)
    r = np.corrcoef(y1, y2)[0, 1]; rs.append(r)
    rej += abs(np.sqrt(n - 3) * np.arctanh(r)) > zeta
print(f"   simulated: n Var(r) = {n*np.var(rs):.2f}, false rejection = {rej/R:.2f} ({R} data sets)")
