from odoo import api, fields, models

# Import du moteur de calcul (à adapter selon structure du repo: src/ ou lib dans le module)
try:
    from ..lib.monte_carlo import compute_price
except Exception:
    try:
        from src.monte_carlo import compute_price
    except Exception:
        compute_price = None

class CoursMonteCarlo(models.Model):
    _name = "cours.montecarlo"
    _description = "Simulation Monte-Carlo - Options exotiques"

    name = fields.Char(string="Référence", required=True, default="Nouvelle simulation")
    option_type = fields.Selection([
        ("asian_call", "Asiatique Call (arithmétique)"),
        ("asian_put", "Asiatique Put (arithmétique)"),
        ("barrier_ko_call", "Barrière Knock-Out Call (extension)"),
    ], string="Type", default="asian_call", required=True)

    s0 = fields.Float(string="S0", required=True, default=100.0)
    k = fields.Float(string="K", required=True, default=100.0)
    t = fields.Float(string="T (années)", required=True, default=1.0)
    r = fields.Float(string="r", required=True, default=0.05)
    sigma = fields.Float(string="Sigma", required=True, default=0.2)
    barriere = fields.Float(string="Barrière H")
    n_dates = fields.Integer(string="n dates", default=252)
    n_simulations = fields.Integer(string="N simulations", default=100000)
    seed = fields.Integer(string="Graine", default=42)

    prix_mc = fields.Float(string="Prix MC", readonly=True)
    ecart_type = fields.Float(string="Écart-type", readonly=True)
    se = fields.Float(string="SE", readonly=True)
    ic_bas = fields.Float(string="IC 95% bas", readonly=True)
    ic_haut = fields.Float(string="IC 95% haut", readonly=True)
    prix_cv = fields.Float(string="Prix (contrôle)", readonly=True)
    se_cv = fields.Float(string="SE (contrôle)", readonly=True)
    variance_reduction_ratio = fields.Float(string="Ratio SE/SE_cv", readonly=True)

    def action_simuler(self):
        for rec in self:
            if compute_price is None:
                continue
            res = compute_price(
                option_type=rec.option_type,
                S0=rec.s0, K=rec.k, T=rec.t, r=rec.r, sigma=rec.sigma,
                n_steps=rec.n_dates, n_sims=rec.n_simulations, seed=rec.seed,
                barrier=rec.barriere if rec.option_type == "barrier_ko_call" else None,
            )
            rec.prix_mc = res["prix_mc"]
            rec.ecart_type = res.get("ecart_type", 0.0)
            rec.se = res["se"]
            rec.ic_bas = res["ic_bas"]
            rec.ic_haut = res["ic_haut"]
            rec.prix_cv = res["prix_cv"]
            rec.se_cv = res["se_cv"]
            rec.variance_reduction_ratio = res["variance_reduction_ratio"]
        return True
