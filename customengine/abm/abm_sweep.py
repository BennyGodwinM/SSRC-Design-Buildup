"""Design sweep for the reheat module: duct diameter D x gutter width x liner concept x atomiser.  For each: M1, lip velocity, stability probability (log-uniform wake factor over the NASA-derived bracket),
combustion efficiency (methods A and B), cold loss (two methods), thermal (min IN625 gauge), bottom-up mass (MC), dash probability at M1.05 (mid Reynolds) and MTOW against the Rev G.0 freeze.  -> out/sweep.json"""
import io, contextlib, json, math, sys, os
import numpy as np
from math import erf
from burner import *
import thermal as TH
with contextlib.redirect_stdout(io.StringIO()):
    import p550_g0 as G0
RNG = np.random.default_rng(11)
Phi = lambda z: 0.5*(1+erf(z/math.sqrt(2)))
KB = (0.2, 3.64)                         # NASA-derived wake-factor bracket (premixed prediction at 1255 K ... measured far spacing at 920 K); log-uniform prior is ASSUMED
def p_stable(d, u_lip, Tt, phi_min, n=24):
    ks = np.exp(np.linspace(math.log(KB[0]), math.log(KB[1]), n)); ok = [phi_lbo_psr(d, u_lip, Tt, k)[0] <= phi_min for k in ks]; return float(np.mean(ok))
BURN = 15.0; LIM_NOM, LIM_HOT = 1300.0, 1450.0       # IN625 single short burn: nominal <= 1300 K, bounding hot case <= 1450 K (solidus 1563 K)
_gas = TH.gas_T
def liner_gauge(D, L, Tcfg, w=1.0, burn=None):
    TH.D = D; TH.A = math.pi/4*D*D; TH.GMASS = MD/TH.A; TH.L = L; res = {}; burn = burn or BURN
    TH.gas_T = (lambda x, eta: TH.TT5+w*(_gas(x, eta)-TH.TT5))
    try:
        for t in (0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0):
            cfg = dict(t=t, bleed=0.02, Tc=466, fuel_jacket_kW=Tcfg)
            nom = TH.run(cfg, 1, t_burn=burn)[1].max(); hot = TH.run(cfg, 1, t_burn=burn, eta_b=1.0, hmul=1.25, eps_g=0.18)[1].max()
            res[t] = (float(nom), float(hot))
            if nom <= LIM_NOM and hot <= LIM_HOT: return t, res
    finally: TH.gas_T = _gas
    return None, res
RHO = 8440.0
def mass_mc(D, L, t, dg, jacket, airassist, n=6000):
    S = D/0.097; liner = math.pi*D*L*t*1e-3*RHO*1.05
    it = {"diffuser": (0.10*S, 0.14*S, 0.22*S), "liner": (0.95*liner, liner, 1.2*liner), "heat shield + blanket": (0.35*S*L/0.5, 0.45*S*L/0.5, 0.65*S*L/0.5), "flameholder rings and struts": tuple(x*S*(dg/6e-3)**0.5 for x in (0.05, 0.08, 0.14)),
          "spray bars, manifold, fittings": (0.10, 0.14, 0.22), "igniter, spark unit, harness": (0.05, 0.08, 0.15), "one-shot nozzle": tuple(x*S for x in (0.20, 0.30, 0.50)), "fuel pump and valves": (0.20, 0.30, 0.45),
          "controller and sensors": (0.06, 0.10, 0.18), "film bleed line and valve": (0.05, 0.08, 0.15), "brackets, V-bands, slide mount": tuple(x*L/0.5 for x in (0.20, 0.30, 0.50))}
    if jacket: it["fuel jacket (wrap, manifolds)"] = (0.25*S, 0.35*S, 0.55*S)
    if airassist: it["air-assist lines and valve"] = (0.06, 0.10, 0.18)
    tot = sum(RNG.triangular(a, m, b, n) for a, m, b in it.values()); gross = np.percentile(tot, 50); return gross, np.percentile(tot, 10), np.percentile(tot, 90), {k: v[1] for k, v in it.items()}
PRE = G0.T if hasattr(G0, "T") else None
ref_ratio = thrust_ratio(0.8, 0.06, 0.14*math.sqrt(0.5))[0]
def dash(rh_scale, thr, mdl=None):
    c = dict(ob=0.06, tt7=2000); return {h: G0.pd(c, 1.05, h, 0.5, rh_scale=rh_scale, thr=thr) for h in (8000, 9000, 10000)}
ATOM = {"plain": (35e-6, 0.0), "preheat-flash": (20e-6, 0.0), "air-assist": (12e-6, 0.015)}
def evaluate(D, L, dg, liner, atom, Tt=1216.0, B=0.35, n=300):
    fl = flow(D, B, Tt); d32m, bleed_extra = ATOM[atom]; jacket = 12.0 if liner == "jacket" else 0.0
    t, tab = liner_gauge(D, L, jacket, w=0.7 if liner == "sink_w" else 1.0)
    thermal_ok = t is not None; t = t or 2.0
    cold, parts = cold_loss_m2(D, L, B, Tt)
    ps = p_stable(dg, fl["u_lip"], Tt, 0.79); ps_dry = p_stable(dg, fl["u_lip"], 1131.0, 0.79)
    etaA = np.array([eta_A(D, L, d32m*math.exp(RNG.normal(0, 0.35)), Tt, B, kS=RNG.uniform(0.6, 1.4))[0]*RNG.uniform(0.88, 1.0) for _ in range(n)]); etaB = eta_B(D, L, Tt, B)[0]
    thr = 1-0.02*(0.0 if jacket else 1.0)-bleed_extra-(0.01 if jacket else 0.0)
    eta_c = float(np.median(etaA)); rat = thrust_ratio(min(eta_c, 0.97), cold, D)[0]; rh = (rat-1)/(ref_ratio-1)
    pd_ = dash(rh, thr)
    gross, g10, g90, items = mass_mc(D, L, t, dg, liner == "jacket", atom == "air-assist"); net = gross-0.354+0.10
    mtow = 25.77+1.12*(net-3.7)-0.29; p25 = Phi((25-mtow)/1.2)
    return dict(D=D, L=L, dg=dg, liner=liner, atom=atom, M1=fl["M1"], u_lip=fl["u_lip"], t_liner=t, thermal_ok=thermal_ok, thermal_tab=tab, cold=cold, cold_parts=parts, eta_A_med=eta_c, eta_A_p10=float(np.percentile(etaA, 10)), eta_B=etaB, thrust_ratio=rat, rh_scale=rh, thr=thr,
                p_stable_rated=ps, p_stable_dry=ps_dry, dash=pd_, gross=gross, net=net, mtow=mtow, p25=p25, items=items, joint_9km=ps*pd_[9000]*p25 if False else ps*min(pd_[9000], 1)*p25)
if __name__ == "__main__":
    rows = []
    for D in (0.097, 0.110, 0.127):
        for dg in (0.010, 0.014):
            for liner in ("sink", "sink_w", "jacket"):
                for atom in ("plain", "preheat-flash"):
                    r = evaluate(D, 0.5, dg, liner, atom); rows.append(r)
                    print(f"D{D*1e3:.0f} dg{dg*1e3:.0f} {liner:6s} {atom:13s} t{r['t_liner']:.1f} ok{int(r['thermal_ok'])} ulip{r['u_lip']:.0f} Pstab{r['p_stable_rated']:.2f} etaA{r['eta_A_med']:.2f} cold{r['cold']:.3f} net{r['net']:.2f} MTOW{r['mtow']:.2f} P25 {r['p25']:.2f} dash9 {r['dash'][9000]:.2f} joint {r['joint_9km']:.2f}", flush=True)
    # reference: predecessor M5 as specified (D 97, 6 mm gutters, 0.5 mm film liner, plain atomiser)
    json.dump(rows, open(os.path.join(HERE, "out", "sweep.json"), "w"), indent=1, default=float)
