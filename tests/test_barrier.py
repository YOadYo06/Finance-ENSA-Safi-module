from src.monte_carlo import compute_price

PARAMS = dict(S0=100, K=100, T=1.0, r=0.05, sigma=0.2, n_steps=252, n_sims=30000, seed=42)

def test_knockout_not_greater_than_asian():
    asian = compute_price('asian_call', **PARAMS)
    ko = compute_price('barrier_ko_call', barrier=130, **PARAMS)
    assert ko['prix_mc'] <= asian['prix_mc'] + 1e-6
