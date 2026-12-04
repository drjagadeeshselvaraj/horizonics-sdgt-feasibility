import json, datetime as dt, numpy as np
from scipy.optimize import minimize
import realsim as rs
D = json.load(open('design_dedup.json'))
END = dt.date(2023, 12, 31); END_ORD = END.toordinal()
des_ord = np.array([dt.date.fromisoformat(d).toordinal() for d, _ in D['persons']], float)
C = END_ORD - des_ord                               # censoring time from designation (days)
G = np.array(sorted({dt.date.fromisoformat(e).toordinal() for _, e in D['persons'] if e} | {END_ORD}), float)  # inspection dates
def draw(theta, rng):
    z = rng.gamma(1/theta, theta, len(C)) if theta > 0 else np.ones(len(C))
    T = rng.exponential(1/(rs.lam0*z))
    ev = T <= C
    cal = des_ord + T                                # calendar time of removal
    ir = np.searchsorted(G, cal, side='left')        # first inspection >= removal
    R = np.minimum(G[np.clip(ir, 0, len(G)-1)], END_ORD) - des_ord
    il = ir - 1
    Lg = np.where(il >= 0, G[np.clip(il, 0, len(G)-1)], -np.inf)
    L = np.maximum(Lg, des_ord) - des_ord            # last inspection before removal, or designation
    return ev, L, R, C
def surv(t, lam, th):
    if th < 1e-6: return np.exp(-lam * t)
    return (1 + th * lam * t) ** (-1/th)
def nll(p, data, th_fixed=None):
    ev, L, R, Cc = data
    lam = np.exp(np.clip(p[0], -40, 2)); th = th_fixed if th_fixed is not None else np.exp(np.clip(p[1], -6, 3))
    S_R = surv(np.where(ev, R, Cc), lam, th)
    S_L = surv(np.where(ev, L, Cc), lam, th)
    ll_ev = np.log(np.clip(S_L - S_R, 1e-300, None))
    ll_cen = np.log(np.clip(surv(Cc, lam, th), 1e-300, None))
    return -np.sum(np.where(ev, ll_ev, ll_cen))
def lrt(data):
    m0 = minimize(lambda q: nll([q[0]], data, th_fixed=1e-3), [np.log(rs.lam0)], method='Nelder-Mead')
    best = None
    for th_s in [0.05, 0.5, 3.0]:
        m1 = minimize(lambda q: nll(q, data), [np.log(rs.lam0), np.log(th_s)], method='Nelder-Mead', options={'maxiter': 2000})
        if best is None or m1.fun < best.fun: best = m1
    return max(0.0, 2 * (m0.fun - best.fun))
