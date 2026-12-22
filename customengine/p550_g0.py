"""Rev G.0 follow-up: lighter reheat module (15-20 s duty), thrust-margin options, Reynolds sensitivity, relight options -> out/p550g.json"""
import json, math, os, sys, io, contextlib
import numpy as np
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/reheat", "customengine", "mission"): sys.path.insert(0, os.path.join(ROOT, p))
import revg
from revg import P, N, tri, re_ratio
with contextlib.redirect_stdout(io.StringIO()):
    import p550_targets as T
out = {}
# ---- 1. liner thermal: heat-sink thickness for a 15-20 s burn, no film
def wall(t_mm, Tg, tmax, eg=0.2, hf=213.0):
    rhoc = 8440*t_mm/1e3*580; Tw = 600.0; dt = 0.02
    for i in range(int(tmax/dt)):
        t = i*dt; Tgg = 1131+(Tg-1131)*min(t/2.0, 1.0); q = hf*(Tgg-Tw)+0.85*5.67e-8*(eg*Tgg**4-Tw**4); Tw += q/rhoc*dt
    return Tw
th = {}
for Tg in (2000, 2100):
    for tb in (15, 20):
        rows = {t: wall(t, Tg, tb) for t in (0.5, 0.8, 1.2, 1.6, 2.0, 2.5, 3.0)}
        need = {lim: next((t for t, v in rows.items() if v <= lim), None) for lim in (1300, 1400)}
        th[f"{Tg}|{tb}"] = dict(Tw=rows, t_needed_mm=need)
out["liner"] = th
# ---- module mass options (kg), triangular like the preliminary design
rho = 8440.0; D = 0.0969; rng = np.random.default_rng(3)
def mc(items):
    tot = sum(rng.triangular(a, m, b, 20000) for a, m, b in items.values()); return float(np.percentile(tot, 50)), float(np.percentile(tot, 10)), float(np.percentile(tot, 90))
def module(L, t_mm, nozzle, film, relight):
    area = math.pi*D*L; liner = area*t_mm*1e-3*rho
    nz = {"fixed": (0.15, 0.22, 0.35), "one-shot": (0.20, 0.30, 0.50), "two-position servo": (0.30, 0.45, 0.80)}[nozzle]
    it = {"diffuser": (0.10, 0.14, 0.22), "liner": (0.9*liner, liner, 1.25*liner), "shell": tuple(x*L/0.7 for x in (0.18, 0.26, 0.40)), "flameholders": (0.05, 0.08, 0.14), "spray bars": (0.08, 0.12, 0.20), "igniter": (0.05, 0.08, 0.15), "nozzle": nz, "fuel pump and valves": (0.20, 0.30, 0.45),
          "controller and sensors": (0.06, 0.10, 0.18), "insulation": (0.15, 0.25, 0.45), "brackets": tuple(x*L/0.7 for x in (0.10, 0.16, 0.30))}
    if film: it["film bleed line"] = (0.05, 0.08, 0.15)
    p50, p10, p90 = mc(it); net = p50-0.354+relight
    return dict(L=L, t_mm=t_mm, nozzle=nozzle, film=film, liner_kg=liner, gross_p50=p50, net_p50=net, p10=p10, p90=p90)
opts = {
 "M0 preliminary design (L 0.70, 0.8 mm, film, 2-position, relight 0.30)": module(0.70, 0.8, "two-position servo", True, 0.30),
 "M1 heat-sink liner, 20 s duty, 2-position nozzle (relight 0.10)": module(0.70, 2.0, "two-position servo", False, 0.10),
 "M2 heat-sink liner, 15-20 s duty, one-shot nozzle (relight 0.10)": module(0.70, 2.0, "one-shot", False, 0.10),
 "M3 as M2, duct shortened to 0.50 m": module(0.50, 2.0, "one-shot", False, 0.10),
 "M4 as M2 with fixed wet-size nozzle": module(0.70, 2.0, "fixed", False, 0.10)}
out["module"] = opts
# fixed-nozzle penalty on dry thrust at M1.1 9 km (closed form, same flow, area x1.59): jet expansion from pt5 lower
g = 1.33; R = 287.0; from ssrc.atmos import isa
a9 = float(isa(9000.0)[3]); pa = float(isa(9000.0)[1]); V = 1.1*a9; ue = lambda Tt, pt: math.sqrt(2*g*R/(g-1)*Tt*(1-(pa/pt)**((g-1)/g)))
pt_d = 115.4e3; Tt5 = 1131.0; m5 = 0.563; F_n = m5*(ue(Tt5, pt_d)-V); F_big = m5*(ue(Tt5, pt_d/1.59)-V)
out["fixed_nozzle_dry_loss_M1p1_9km"] = dict(F_nominal=F_n, F_oversize=F_big, loss=1-F_big/F_n)
# convergent-divergent gain at wet NPR 3.28
NPR = 3.28; Me = brentq(lambda M: (1+(g-1)/2*M*M)**(g/(g-1))-NPR, 1.0, 3.0); Tt = 2000.0
Ae_over_As = (1/Me)*((2/(g+1))*(1+(g-1)/2*Me*Me))**((g+1)/(2*(g-1))); Ve = Me*math.sqrt(g*R*Tt/(1+(g-1)/2*Me*Me)); pe = pa
Vs = math.sqrt(2*g*R/(g+1)*Tt); ps = NPR*pa/(1+(g-1)/2)**(g/(g-1)); Fconv = Vs+(ps-pa)/(1.0)*0  # per unit mass flow: need area
mdot = 1.0; rho_s = ps/(R*Tt/(1+(g-1)/2)); As = mdot/(rho_s*Vs); Fc = mdot*Vs+(ps-pa)*As; Fcd = mdot*Ve
out["cd_nozzle"] = dict(Me=Me, area_ratio=Ae_over_As, F_conv_per_mdot=Fc, F_cd_per_mdot=Fcd, gross_gain_pct=100*(Fcd/Fc-1), net_gain_pct=100*(Fcd-Fc)/(Fc-V*mdot*1.0))
# ---- 2. thrust-margin options and Reynolds weights (M1.05, P550 reheat)
def pd(c, M, h, re_w, rh_scale=1.0, ob=None, thr=1.0, drag=1.0, seed=7):
    rng = np.random.default_rng(seed); xr = np.clip(rng.normal(1.0, 0.04, N), 0.8, 1.2); rng.uniform(0, 1, N); k = tri(rng, 2.6, 3.0, 3.5); rhd = tri(rng, 0.85, 1.0, 1.12); dr = np.clip(rng.normal(1, 0.06, N), 0.5, None)
    Fd = T.interp(M, "Fd_{M}_%d" % h); rr = np.interp(M, (1.02, 1.1), (re_ratio(f"1.02_{h}"), re_ratio(f"1.1_{h}"))); Fd = Fd*(1-re_w*(1-rr))
    ob = c["ob"] if ob is None else ob; gain = (1+ob)**k if ob else 1.0; rat = T.interp(M, "rat%d_{M}_%d" % (c["tt7"], h)); ratio = 1+(rat-1)*rh_scale*rhd
    F = 0.5*Fd*gain*ratio*xr*P["inst"]*thr; D = T.Dtab(M, h)*drag*dr; td = F/D; ok = np.isfinite(td); return float((td[ok] >= 1).mean())
cfgs = {"6 % rating, 2000 K (G.0 design)": dict(ob=0.06, tt7=2000), "8 % rating, 2000 K": dict(ob=0.08, tt7=2000), "6 %, 2100 K (efficiency -5 %)": dict(ob=0.06, tt7=2000, rh=1.0997*0.95), "8 %, 2100 K": dict(ob=0.08, tt7=2000, rh=1.0997*0.95),
        "6 %, C-D nozzle (+3 % net, ASSUMED half the ideal gain)": dict(ob=0.06, tt7=2000, thr=1.03), "8 %, 2100 K, C-D nozzle": dict(ob=0.08, tt7=2000, rh=1.0997*0.95, thr=1.03), "4 %, 2000 K": dict(ob=0.04, tt7=2000)}
res = {}
for nm, c in cfgs.items():
    res[nm] = {rw: {h: pd(c, 1.05, h, rw, rh_scale=c.get("rh", 1.0), thr=c.get("thr", 1.0)) for h in (8000, 9000, 10000)} for rw in (0.0, 0.5, 1.0)}
out["thrust_options"] = res
# fuel for 2100 K: 23.5 g/s vs 21.2; life at 8 % (LM) 1.2 h; burst margins from p550d.json
D2 = json.load(open(os.path.join(HERE, "out", "p550d.json"))); out["burst"] = {k: v["burst_speed_margin"] for k, v in D2["burst"].items() if k.endswith("0.08") or k.endswith("0.06")}
# ---- 3. relight options and MTOW deltas against the Rev G.0 freeze (module 3.7 incl relight, tank 5.5, P50 25.77, P(<=25) 26 %)
idle_g_s = 3.65; t_ret = 230.0; idle_kg = idle_g_s*t_ret/1000
G0 = dict(p50=25.77, sd=1.2); from math import erf
Phi = lambda z: 0.5*(1+erf(z/math.sqrt(2)))
def p25(p50): return Phi((25.0-p50)/G0["sd"])
sp = 1.12
rel = {"G.0 as frozen (relight 0.30, tank 5.5)": 0.0,
       "powered return, no relight hardware (relight 0, idle burn 0.84 kg already in tank 5.5)": -0.30*sp,
       "glide home + relight via own controller (0.10 kg), idle return fuel removed": (-0.20-idle_kg)*sp,
       "dead-stick landing, no relight (0 kg), idle fuel removed": (-0.30-idle_kg)*sp}
out["relight"] = {k: dict(dMTOW=v, p50=G0["p50"]+v, p25=p25(G0["p50"]+v)) for k, v in rel.items()}
# module options vs G.0 module 3.7 (incl relight 0.30): MTOW delta = 1.12 x (new module net incl relight - 3.7) + 1.12 x tank change
base_net = 3.7
for nm, o in opts.items():
    tank = -(30-18)*21.2/1000 if True else 0.0   # reheat budget 18 s instead of 30 s
    d = sp*((o["net_p50"]-base_net)+tank); o["dMTOW_vs_G0"] = d; o["p50_MTOW"] = G0["p50"]+d; o["p25"] = p25(G0["p50"]+d)
json.dump(out, open(os.path.join(HERE, "out", "p550g.json"), "w"), indent=1, default=float)
print(json.dumps(out["liner"], indent=0)[:900]); print({k: (round(v["gross_p50"], 2), round(v["net_p50"], 2), round(v["dMTOW_vs_G0"], 2), round(v["p50_MTOW"], 2), round(v["p25"], 2), round(v["liner_kg"], 2)) for k, v in opts.items()})
print(out["fixed_nozzle_dry_loss_M1p1_9km"], out["cd_nozzle"]); print({k: {rw: [round(x, 2) for x in v.values()] for rw, v in r.items()} for k, r in res.items()}); print(out["relight"]); print(out["burst"])
