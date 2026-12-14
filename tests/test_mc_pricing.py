import numpy as np
from src.monte_carlo import compute_price

PARAMS = dict(S0=100, K=100, T=1.0, r=0.05, sigma=0.2, n_steps=252, n_sims=30000, seed=42)

def test_price_and_ci_consistency():
    res = compute_price('asian_call', **PARAMS)
    assert res['prix_mc'] >= 0
    assert res['ic_bas'] <= res['prix_mc'] <= res['ic_haut']
    assert res['se'] >= 0

def test_reproducibility():
    a = compute_price('asian_call', **PARAMS)
    b = compute_price('asian_call', **PARAMS)
    assert a['prix_mc'] == b['prix_mc']
    assert a['prix_cv'] == b['prix_cv']

def test_control_variate_not_worse_typically():
    res = compute_price('asian_call', **PARAMS)
    assert res['se_cv'] <= res['se'] * 1.1
