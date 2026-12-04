import numpy as np, json, datetime as dt
import interval as iv
grid = np.array(sorted(set(json.load(open('grid_all.json'))) | {iv.END_ORD}), float)
iv.G = grid
# cluster = designation month
months = np.array([ (dt.date.fromordinal(int(o)).year*12 + dt.date.fromordinal(int(o)).month) for o in iv.des_ord ])
_, cl = np.unique(months, return_inverse=True)
NC = cl.max() + 1
def draw_cluster(phi, rng, theta=0.0):
    u = rng.gamma(1/phi, phi, NC)[cl] if phi > 0 else np.ones(len(cl))   # shared within designation month
    z = rng.gamma(1/theta, theta, len(cl)) if theta > 0 else np.ones(len(cl))
    T = rng.exponential(1/(iv.rs.lam0 * u * z))
    ev = T <= iv.C
    cal = iv.des_ord + T
    ir = np.searchsorted(iv.G, cal, side='left')
    R = np.minimum(iv.G[np.clip(ir,0,len(iv.G)-1)], iv.END_ORD) - iv.des_ord
    Lg = np.where(ir-1 >= 0, iv.G[np.clip(ir-1,0,len(iv.G)-1)], -np.inf)
    L = np.maximum(Lg, iv.des_ord) - iv.des_ord
    return ev, L, R, iv.C
