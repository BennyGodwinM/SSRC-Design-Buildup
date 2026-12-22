"""Acceleration time through M0.8-1.1 at 9 km, no-rating alternatives, reheat-gain cross-check, turbine life -> out/p550b.json"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/reheat", "customengine", "mission"): sys.path.insert(0, os.path.join(ROOT, p))
import revg
from mission_model_hi import Tables
from ssrc.atmos import isa, G0
from p1000_deck import P1000, duct_revE
from reheat_calc import wet
tb = Tables(); e = P1000(duct=duct_revE); S = 0.5; h = 9000.0; a = float(isa(h)[3]); out = {}
Ms = np.round(np.arange(0.80, 1.1001, 0.01), 3)
RAT = {M: wet(e, float(M), h, 2000.0, 0.8) for M in (0.8, 0.9, 0.95, 1.0, 1.05, 1.1)}
def rat(M):
    xs = sorted(RAT); return float(np.interp(M, xs, [RAT[x]["ratio"] for x in xs]))
def mfab(M):
    xs = sorted(RAT); return S*float(np.interp(M, xs, [RAT[x]["mf_ab"] for x in xs]))
def run(m, ob, rh_from, rh_scale=1.0, tsc=1.0, dsc=1.0, k=3.0):
    t = 0.0; fuel = 0.0; pinch = 9e9; res = {}; ok = True; t_on = 0.0
    for i in range(len(Ms)-1):
        M = 0.5*(Ms[i]+Ms[i+1]); F = S*tb.full(M, h)[0]*(1+ob)**k*tsc; on = rh_from is not None and M >= rh_from
        if on: F *= 1+(rat(M)-1)*rh_scale
        D = tb.drag(M, h, m*G0)*dsc; ex = F-D; pinch = min(pinch, ex)
        if ex <= 0: ok = False; break
        dt = m*a*(Ms[i+1]-Ms[i])/ex; t += dt
        if on: fuel += mfab(M)*dt; t_on += dt if Ms[i] < 1.02 else 0.0
        res[round(float(Ms[i+1]), 2)] = t
    return dict(ok=ok, t_to_1p0=res.get(1.0), t_to_1p02=res.get(1.02), t_to_1p10=res.get(1.1), pinch_N=pinch if pinch < 9e8 else None, t_on_to_1p02=t_on, on_time_total_s=t_on+5.0+3.0, fuel_kg=fuel)
for m in (22.5, 24.5):
    for nm, kw in (("dry stock", dict(ob=0, rh_from=None)), ("dry +6 % rating", dict(ob=.06, rh_from=None)), ("RH 2000 K from M0.80, no rating", dict(ob=0, rh_from=0.8)), ("RH from M0.80 + 4 % rating", dict(ob=.04, rh_from=0.8)), ("RH from M0.80 + 6 % rating", dict(ob=.06, rh_from=0.8)), ("RH from M0.95 + 6 % rating", dict(ob=.06, rh_from=0.95)),
                   ("pessimistic RH from M0.80 + 6 %", dict(ob=.06, rh_from=0.8, tsc=0.93, rh_scale=0.85, dsc=1.10))):
        out[f"{m}|{nm}"] = run(m, **kw)
for ob in (0, .04, .06):
    m = 22.5; row = []
    for M in (0.8, 0.9, 0.95, 1.0, 1.05, 1.1):
        F = S*tb.full(M, h)[0]*(1+ob)**3; D = tb.drag(M, h, m*G0); row.append((M, round(F, 1), round(D, 1), round(F*rat(M), 1)))
    out[f"TD_ob{ob}"] = row
base = dict(Fe=550, me=4.9, d=.1786, sfc=.144, xs=0.04)
r0 = rat(1.1)-1; alt = {}
for T in (2000, 2100, 2200):
    w = wet(e, 1.1, h, float(T), 0.8); sc = (w["ratio"]-1)/r0
    r = revg.evaluate(dict(id="x", name="x", tt7=2000, ob=0.0, **base), dict(rh_scale=sc)); alt[T] = dict(scale=sc, ratio=w["ratio"], mf_ab=S*w["mf_ab"], p={k: r["p"][f"1.1_{k}"] for k in (8000, 9000, 10000)})
out["no_rating_hotter"] = alt
for sc in (0.7, 0.85, 1.0, 1.15, 1.3):
    for ob in (0.0, 0.04, 0.06):
        r = revg.evaluate(dict(id="x", name="x", tt7=2000, ob=ob, **base), dict(rh_scale=sc)); out[f"rh_scale_{sc}_ob{ob}"] = {k: r["p"][f"1.1_{k}"] for k in (8000, 9000, 10000)}
g = 1.33; R = 287.0; cp = g*R/(g-1); pa = float(isa(h)[1]); V = 1.1*a; w = RAT[1.1]; pt_ = e.point(1.1, h)
m5 = S*(pt_["md"]+pt_["mf"]); Tt5 = w["Tt5"]; A8d = S*w["A8_dry_m2"]; ff = lambda M: M*math.sqrt(g/R)*(1+(g-1)/2*M*M)**(-(g+1)/(2*(g-1)))
pt_d = m5*math.sqrt(Tt5)/(A8d*ff(1.0)); ue = lambda Tt, pt: math.sqrt(2*cp*Tt*(1-(pa/pt)**((g-1)/g)))
Fd = m5*(ue(Tt5, pt_d)-V); pt_w = w["NPR"]*pa; mw = m5+S*w["mf_ab"]; Fw = mw*(ue(2000.0, pt_w)-V)
out["gain_closed_form"] = dict(F_dry=Fd, F_wet=Fw, ratio=Fw/Fd, deck_ratio=w["ratio"], pt_dry_kPa=pt_d/1e3, pt_wet_kPa=pt_w/1e3)
def LM(T, t_h, C=20.0): return T*(C+math.log10(t_h))
out["life"] = {}
for ob, dT in ((0.04, 55), (0.06, 85), (0.08, 115)):
    lm = LM(1200.0, 100.0); T2 = 1200.0+dT; t_h = 10**(lm/T2-20.0); out["life"][ob] = dict(dT=dT, life_h=t_h, stress_ratio=(1+ob)**2, n_20s_dashes_at_life=t_h*3600/20)
json.dump(out, open(os.path.join(HERE, "out", "p550b.json"), "w"), indent=1, default=float)
for k, v in out.items():
    if k.startswith(("22.5|", "24.5|", "no_rating", "gain", "life", "rh_scale")) : print(k, json.dumps(v, default=float)[:330])
print(out["TD_ob0.06"]); print(out["TD_ob0"])
