import numpy as np
from src.monte_carlo import price_asian

PARAMS = dict(S0=100, K=100, T=1.0, r=0.05, sigma=0.2, n_steps=252, n_sims=20000, seed=42)

def test_reproducibility():
    a = price_asian(**PARAMS)
    b = price_asian(**PARAMS)
    assert a["prix_mc"] == b["prix_mc"]
    assert a["prix_cv"] == b["prix_cv"]

def test_ci_contains_price():
    res = price_asian(**PARAMS)
    assert res["ic_bas"] <= res["prix_mc"] <= res["ic_haut"]

def test_control_variate_reduces_se_typically():
    res = price_asian(**PARAMS)
    assert res["se_cv"] <= res["se"] * 1.05  # tolérance faible

def test_positive_outputs():
    res = price_asian(**PARAMS)
    assert res["prix_mc"] >= 0
    assert res["se"] >= 0
    assert res["se_cv"] >= 0
