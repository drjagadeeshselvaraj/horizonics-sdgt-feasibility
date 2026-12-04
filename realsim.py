import json, datetime as dt, numpy as np
from scipy.optimize import minimize, brentq
D = json.load(open('design_dedup.json'))
END = dt.date(2023, 12, 31)
C = np.array([(END - dt.date.fromisoformat(d)).days for d, _ in D['persons']], float)
N = len(C); E_obs = D['E']
def expected_events(lam, theta):
    if theta == 0: return np.sum(1 - np.exp(-lam * C))
    return np.sum(1 - (1 + theta * lam * C) ** (-1 / theta))
lam0 = brentq(lambda l: expected_events(l, 0.0) - E_obs, 1e-9, 1.0)
def draw(theta, rng):
    z = rng.gamma(1 / theta, theta, N) if theta > 0 else np.ones(N)
    T = rng.exponential(1 / (lam0 * z))
    return np.minimum(T, C), (T <= C).astype(float)
def nll(p, t, d):
    lam = np.exp(np.clip(p[0], -40, 2)); th = np.exp(np.clip(p[1], -6, 3))
    x = 1 + th * lam * t
    return -np.sum(d * (np.log(lam) - (1 / th + 1) * np.log(x)) + (1 - d) * (-(1 / th) * np.log(x)))
def lrt(t, d):
    m0 = minimize(lambda q: nll([q[0], np.log(1e-3)], t, d), [np.log(lam0)], method='Nelder-Mead')
    m1 = minimize(lambda q: nll(q, t, d), [np.log(lam0), np.log(0.5)], method='Nelder-Mead')
    return max(0.0, 2 * (m0.fun - m1.fun))
if __name__ == '__main__':
    import sys
    rng = np.random.default_rng(20261203)
    print(f'N={N}, observed events={E_obs}, lambda0={lam0:.2e}/day, expected events under theta=0 at lambda0={expected_events(lam0,0):.1f}', flush=True)
    null = np.array([lrt(*draw(0.0, rng)) for _ in range(999)])
    crit = float(np.quantile(null, 0.95))
    print(f'bootstrap null B=999: crit95={crit:.3f}', flush=True)
    json.dump({'crit': crit}, open('real_crit.json', 'w'))
    for theta in [0.0, 0.5]:
        s = np.array([lrt(*draw(theta, rng)) for _ in range(200)])
        print(f'theta={theta}: rejection rate={np.mean(s > crit):.3f} (200 reps)', flush=True)
