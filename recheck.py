import numpy as np
from scipy.optimize import minimize
import realsim as rs
def lrt_ms(t, d):
    m0 = minimize(lambda q: rs.nll([q[0], np.log(1e-3)], t, d), [np.log(rs.lam0)], method='Nelder-Mead')
    best = None
    for th_s in [0.05, 0.5, 3.0]:
        m1 = minimize(lambda q: rs.nll(q, t, d), [np.log(rs.lam0), np.log(th_s)], method='Nelder-Mead',
                      options={'maxiter': 2000})
        if best is None or m1.fun < best.fun: best = m1
    return max(0.0, 2 * (m0.fun - best.fun))
