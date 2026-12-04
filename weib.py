import numpy as np, json, datetime as dt
from scipy.optimize import brentq
import realsim as rs
C = rs.C; N = rs.N
def expected_w(lam, k, theta):
    x = (lam * C) ** k
    if theta == 0: return np.sum(1 - np.exp(-x))
    return np.sum(1 - (1 + theta * x) ** (-1 / theta))
def make(k):
    lam = brentq(lambda l: expected_w(l, k, 0.0) - 92, 1e-9, 1.0)
    def draw(theta, rng):
        z = rng.gamma(1/theta, theta, N) if theta > 0 else np.ones(N)
        E = rng.exponential(1.0, N)
        T = (E / z) ** (1 / k) / lam   # H(t) = z (lam t)^k
        return np.minimum(T, C), (T <= C).astype(float)
    return lam, draw
