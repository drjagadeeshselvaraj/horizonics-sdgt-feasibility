import numpy as np
from scipy.optimize import minimize, brentq
import realsim as rs
C = rs.C; N = rs.N
def nll_w(p, t, d, th_fixed=None):
    lam = np.exp(p[0]); k = np.exp(p[1])
    th = th_fixed if th_fixed is not None else np.exp(p[2])
    H = (lam * t) ** k
    logh = np.log(k) + k * np.log(lam) + (k - 1) * np.log(t + 1e-12)
    logS = -(1/th) * np.log(1 + th * H)
    logf = logh - (1/th + 1) * np.log(1 + th * H)
    return -np.sum(d * logf + (1 - d) * logS)
def lrt_w(t, d, lam0, k0):
    m0 = minimize(lambda q: nll_w([q[0], q[1]], t, d, th_fixed=1e-3), [np.log(lam0), np.log(k0)], method='Nelder-Mead', options={'maxiter': 3000})
    best = None
    for th_s in [0.05, 0.5, 3.0]:
        m1 = minimize(lambda q: nll_w(q, t, d), [np.log(lam0), np.log(k0), np.log(th_s)], method='Nelder-Mead', options={'maxiter': 3000})
        if best is None or m1.fun < best.fun: best = m1
    return max(0.0, 2 * (m0.fun - best.fun))
