"""S4 - MC factorisé avec extension barrière knock-out et API pour Odoo."""
import math
import numpy as np

try:
    from scipy.stats import norm
    _HAS_SCIPY = True
except Exception:
    _HAS_SCIPY = False

def bs_call_price(S0, K, T, r, sigma):
    if T <= 0 or sigma <= 0:
        return max(S0 - K, 0.0)
    d1 = (math.log(S0 / K) + (r + 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    if _HAS_SCIPY:
        return S0 * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
    from math import erf
    N = lambda x: 0.5 * (1 + erf(x / math.sqrt(2)))
    return S0 * N(d1) - K * math.exp(-r * T) * N(d2)

def simulate_paths(S0, T, r, sigma, n_steps, n_sims, seed=42):
    rng = np.random.default_rng(seed)
    dt = T / n_steps
    Z = rng.standard_normal((n_sims, n_steps))
    increments = (r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z
    return np.exp(np.log(S0) + np.cumsum(increments, axis=1))

def compute_price(option_type, S0, K, T, r, sigma, n_steps=252, n_sims=100000, seed=42, barrier=None):
    S = simulate_paths(S0, T, r, sigma, n_steps, n_sims, seed)
    A = S.mean(axis=1)
    if option_type == "asian_put":
        payoff = np.maximum(K - A, 0.0)
    elif option_type == "barrier_ko_call":
        knocked = S.max(axis=1) >= (barrier if barrier is not None else np.inf)
        payoff = np.where(knocked, 0.0, np.maximum(A - K, 0.0))
    else:  # asian_call
        payoff = np.maximum(A - K, 0.0)

    X = np.exp(-r * T) * payoff
    price = float(X.mean())
    std = float(X.std(ddof=1))
    se = float(std / np.sqrt(n_sims))
    ci_low, ci_high = price - 1.96 * se, price + 1.96 * se

    # Contrôle: call européen (corrélé) - applicable surtout aux calls
    Y = np.exp(-r * T) * np.maximum(S[:, -1] - K, 0.0)
    EY = bs_call_price(S0, K, T, r, sigma)
    varY = np.var(Y, ddof=1)
    cov = np.cov(X, Y, ddof=1)[0, 1]
    beta = cov / varY if varY > 0 else 0.0
    Xc = X - beta * (Y - EY)
    price_cv = float(Xc.mean())
    se_cv = float(Xc.std(ddof=1) / np.sqrt(n_sims))
    ratio = float(se / se_cv) if se_cv > 0 else 0.0
    return {
        "prix_mc": price, "ecart_type": std, "se": se,
        "ic_bas": ci_low, "ic_haut": ci_high,
        "prix_cv": price_cv, "se_cv": se_cv,
        "variance_reduction_ratio": ratio,
    }
