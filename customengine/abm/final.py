"""ABM-1 baseline (D 127 mm, L 0.40 m, 18 mm gutters, unfueled outer annulus, 0.5 mm IN625 heat-sink liner, no film bleed): Monte-Carlo, tornado, comparison with the M5 module as specified.  -> out/final.json"""
import json, math, io, contextlib
import numpy as np
from abm_sweep import *
import thermal as TH
from abm_sweep import _gas
BASE = dict(D=0.127, L=0.40, dg=0.018, B=0.30, t=0.5, w=0.7, d32=35e-6, burn=15.0, re_w=0.5, rating=1.0, bleed=0.0, Tt=1216.0, kwake=None)
def wall_peak(D, L, t, w, burn, bleed, hmul, eps, eta_b):
    TH.D = D; TH.A = math.pi/4*D*D; TH.GMASS = MD/TH.A; TH.L = L; TH.gas_T = (lambda x, eta: TH.TT5+w*(_gas(x, eta)-TH.TT5))
    try: return float(TH.run(dict(t=t, bleed=bleed, Tc=466), 1, t_burn=burn, eta_b=eta_b, hmul=hmul, eps_g=eps)[1].max())
    finally: TH.gas_T = _gas
def one(p, rng, hot=False):
    D, L, dg, B = p["D"], p["L"], p["dg"], p["B"]; fl = flow(D, B, p["Tt"])
    k = p["kwake"] if p["kwake"] else math.exp(rng.uniform(math.log(KB[0]), math.log(KB[1]))); stable = phi_lbo_psr(dg, fl["u_lip"], p["Tt"], k)[0] <= 0.79
    d32 = p["d32"]*math.exp(rng.normal(0, 0.35)); kS = rng.uniform(0.6, 1.4); md = rng.uniform(0.88, 1.0)
    eta = eta_A(D, L, d32, p["Tt"], B, kS=kS)[0]*md; cold, _ = cold_loss_m2(D, L, B, p["Tt"], Cd=rng.uniform(0.9, 1.5))
    rat = thrust_ratio(min(eta, 0.97), cold, D)[0]; rh = (rat-1)/(ref_ratio-1); thr = 1-0.02*(p["bleed"]/0.02 if p["bleed"] else 0)
    dsh = G0.pd(dict(ob=0.06*p["rating"], tt7=2000), 1.05, 9000, p["re_w"], rh_scale=rh, thr=thr)
    T = wall_peak(D, L, p["t"], p["w"] if not hot else p["w"], p["burn"], p["bleed"], math.exp(rng.normal(0, 0.15)), rng.uniform(0.08, 0.18), rng.uniform(0.7, 1.0))
    return dict(stable=bool(stable), eta=eta, cold=cold, rh=rh, dash=dsh, Twall=T, k=k)
def mtow_of(p, rng):
    g, _, _, it = mass_mc(p["D"], p["L"], p["t"], p["dg"], False, False); net = g-0.354+0.10-(0.08 if not p["bleed"] else 0.0)
    return 25.77+1.12*(net-3.7)-0.29*(p["burn"]/18.0 if False else 1.0)+0.29*(1-(18-p["burn"])/18*0)*0 , net, it
def mc(p, n=240, seed=5):
    rng = np.random.default_rng(seed); rows = [one(p, rng) for _ in range(n)]; mt, net, it = mtow_of(p, rng)
    mt -= 1.12*0.0212*(18-p["burn"])*0.0        # fuel difference for shorter burn is below 0.1 kg: neglected
    wall_ok = np.array([r["Twall"] <= 1400 for r in rows]); stable = np.array([r["stable"] for r in rows]); dash = np.array([r["dash"] for r in rows]); eta = np.array([r["eta"] for r in rows])
    m_ok = 0.5*(1+np.array([math.erf((25-mt)/(1.2*math.sqrt(2)))]))[0]
    return dict(p=p, stable=float(stable.mean()), wall_ok=float(wall_ok.mean()), Twall_p50=float(np.median([r["Twall"] for r in rows])), Twall_p90=float(np.percentile([r["Twall"] for r in rows], 90)), eta_p10=float(np.percentile(eta, 10)), eta_p50=float(np.median(eta)), eta_p90=float(np.percentile(eta, 90)),
                dash9=float(dash.mean()), net=net, mtow=mt, p25=float(m_ok), joint=float((stable & wall_ok).mean()*dash.mean()*m_ok), cold=float(np.median([r["cold"] for r in rows])))
if __name__ == "__main__":
    out = {"base": mc(BASE)}; print("base", {k: round(v, 3) for k, v in out["base"].items() if isinstance(v, float)}, flush=True)
    out["M5_as_specified"] = mc(dict(BASE, D=0.097, L=0.50, dg=0.006, B=0.35, t=0.5, w=1.0, bleed=0.02, burn=18.0)); print("M5", {k: round(v, 3) for k, v in out["M5_as_specified"].items() if isinstance(v, float)}, flush=True)
    out["M5_film_modelled_0.4"] = None
    tor = {}
    for nm, lo, hi in (("wake factor k (0.2 / 3.6)", dict(kwake=0.2), dict(kwake=3.64)), ("spray d32 (60 / 20 um)", dict(d32=60e-6), dict(d32=20e-6)), ("outer-annulus buffer w (1.0 / 0.6)", dict(w=1.0), dict(w=0.6)), ("burn time (18 / 12 s)", dict(burn=18.0), dict(burn=12.0)),
                       ("Reynolds loss (full / none)", dict(re_w=1.0), dict(re_w=0.0)), ("rpm rating realised (4 % / 6 %)", dict(rating=0.67), dict(rating=1.0)), ("duct length (0.30 / 0.50 m)", dict(L=0.30), dict(L=0.50)), ("liner gauge (0.5 / 0.8 mm)", dict(t=0.5), dict(t=0.8)),
                       ("burner inlet Tt5 (1131 K dry / 1216 K rated)", dict(Tt=1131.0), dict(Tt=1216.0)), ("gutter width (10 / 22 mm)", dict(dg=0.010), dict(dg=0.022))):
        a = mc(dict(BASE, **lo), n=120)["joint"]; b = mc(dict(BASE, **hi), n=120)["joint"]; tor[nm] = (a, b); print(nm, round(a, 3), round(b, 3), flush=True)
    out["tornado"] = tor
    out["alt"] = {}
    for nm, ch in (("A1 L 0.50 m, 14 mm gutters, w 0.7", dict(L=0.5, dg=0.014)), ("A2 liner 0.8 mm, no outer-annulus buffer (w 1.0)", dict(t=0.8, w=1.0)), ("A3 D 110 mm, L 0.35, 14 mm gutters", dict(D=0.110, L=0.35, dg=0.014)), ("A4 two-slot 2 % bleed film kept", dict(bleed=0.02))):
        out["alt"][nm] = mc(dict(BASE, **ch), n=160); print(nm, round(out["alt"][nm]["joint"], 3), flush=True)
    json.dump(out, open(os.path.join(HERE, "out", "final.json"), "w"), indent=1, default=float)
