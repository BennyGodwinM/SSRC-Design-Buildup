"""De-risking numbers: joint(M1.05, 9 km) vs reheat-gain scale and realised rating; ground-test predicted ratio; wheel burst margin; fallback table -> out/p550d.json"""
import json, math, os, sys, io, contextlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/reheat", "customengine", "mission"): sys.path.insert(0, os.path.join(ROOT, p))
import revg
from revg import P, N, tri, re_ratio
with contextlib.redirect_stdout(io.StringIO()):
    import p550_targets as T
from ssrc.atmos import isa
from p1000_deck import P1000, duct_revE
from reheat_calc import wet
out = {}
def pd(c, M, h, rh_scale=1.0, ob_real=None, S_=0.5, dfac=1.0, thrust_scale=1.0, nn=1, seed=7):
    rng = np.random.default_rng(seed); xr = np.clip(rng.normal(1.0, c.get("xs", 0.0), N), 0.8, 1.2) if c.get("xs") else np.ones(N)
    wre = rng.uniform(0, 1, N); k = tri(rng, 2.6, 3.0, 3.5); rhd = tri(rng, 0.85, 1.0, 1.12); dr = np.clip(rng.normal(1, 0.06, N), 0.5, None)
    Fd = T.interp(M, "Fd_{M}_%d" % h); rr = np.interp(M, (1.02, 1.1), (re_ratio(f"1.02_{h}"), re_ratio(f"1.1_{h}"))); Fd = Fd*(1-wre*(1-rr))
    ob = c.get("ob", 0.0) if ob_real is None else ob_real; gain = (1+ob)**k if ob else 1.0
    ratio = 1.0
    if c.get("tt7"): rat = T.interp(M, "rat%d_{M}_%d" % (c["tt7"], h)); ratio = 1+(rat-1)*rh_scale*rhd
    F = S_*Fd*gain*ratio*xr*P["inst"]*thrust_scale*0.99**(nn-1); Dm = T.Dtab(M, h)*dfac*dr; td = F/Dm; ok = np.isfinite(td); return float((td[ok] >= 1).mean())
base = dict(Fe=550, me=4.9, d=.1786, sfc=.144, xs=0.04)
p25 = revg.evaluate(dict(id="x", name="x", tt7=2000, ob=0.06, extra_mass=T.extra0+0.55, **base), dict(td=30.0))["p25"]; out["p25_30s"] = p25
grid = {}
for rs in (0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3):
    grid[rs] = {ob: pd(dict(tt7=2000, ob=0.06, **base), 1.05, 9000, rh_scale=rs, ob_real=ob)*p25 for ob in (0.0, 0.02, 0.04, 0.06)}
out["joint_M105_9km"] = grid
# burner efficiency threshold: the reheat gain scales roughly with burner efficiency (ASSUMED linear), design 0.80
out["eta_note"] = "rh_scale ~ eta_b/0.80 (assumed)"
# ground-test predicted wet/dry thrust ratio at the throttled state (closed form, same flow, unchoked exit at pa = 101.3 kPa)
e = P1000(duct=duct_revE); S = 0.5; h = 9000; w = wet(e, 1.1, h, 2000.0, 0.8); pt = e.point(1.1, h); m5 = S*(pt["md"]+pt["mf"]); mw = m5+S*w["mf_ab"]
g = 1.33; R = 287.0; ff = lambda M: M*math.sqrt(g/R)*(1+(g-1)/2*M*M)**(-(g+1)/(2*(g-1)))
def static_thrust(m, Tt, A, pa=101325.0):
    from scipy.optimize import brentq
    f = lambda Me: m*math.sqrt(Tt)/(A*ff(Me)*pa*(1+(g-1)/2*Me*Me)**(g/(g-1))) - 1.0
    Me = brentq(f, 0.05, 1.0) if f(1.0) < 0 and f(0.05) > 0 else 1.0
    pt_ = pa*(1+(g-1)/2*Me*Me)**(g/(g-1)); Te = Tt/(1+(g-1)/2*Me*Me); Ue = Me*math.sqrt(g*R*Te); return m*Ue, pt_, Me
Fd_g, ptd, Med = static_thrust(m5, w["Tt5"], S*w["A8_dry_m2"]); Fw_g, ptw, Mew = static_thrust(mw, 2000.0, S*w["A8_wet_m2"])
out["ground_ratio"] = dict(F_dry=Fd_g, F_wet=Fw_g, ratio=Fw_g/Fd_g, pt5_dry_kPa=ptd/1e3, pt5_wet_kPa=ptw/1e3, Me_dry=Med, Me_wet=Mew, flight_ratio_deck=w["ratio"], note="closed form, same flow and Tt as the 9 km M1.1 point; wet nozzle at design area; pa 101.3 kPa; sets the number to compare with the bench thrust ratio")
# burst margin of the centrifugal wheel (ASSUMED materials and hub-stress factor)
U2 = 521.0; res = {}
for nm, rho, uts in (("Ti-6Al-4V", 4430.0, 950e6), ("2618 aluminium", 2760.0, 450e6), ("Inconel 718 (hot wheel)", 8190.0, 1240e6)):
    for ob in (0.0, 0.04, 0.06, 0.08):
        sig = 0.40*rho*(U2*(1+ob))**2; res[f"{nm}|{ob}"] = dict(sigma_MPa=sig/1e6, burst_speed_margin=math.sqrt(0.9*uts/sig))
out["burst"] = res
# fallback: twin TJ40 + 1400 K reheat at M1.05 and the rating-limited P550
rb = math.sqrt(2*.147**2/4/0.82)+0.045; dfac = max(1+0.55*(max((rb/0.162)**2, 0.85)-1), 1.0)
tw = dict(tt7=1400, ob=0.0, xs=0.04, Fe=425, me=3.4, d=.147, sfc=.147, n=2, acc=0.5)
rt = revg.evaluate(dict(id="x", name="x", tt7=1400, extra_mass=0.30, **{k: v for k, v in tw.items() if k not in ("tt7", "ob")}), dict(td=30.0))
out["twin"] = dict(mtow=rt["mtow"], p90=rt["mtow_p"][3], p25=rt["p25"], dfac=dfac, dash={h: pd(tw, 1.05, h, S_=2*425/1100, dfac=dfac, nn=2) for h in (8000, 9000, 10000)})
out["twin"]["joint"] = {h: v*rt["p25"] for h, v in out["twin"]["dash"].items()}
# P550 at limited ratings, M1.05 and M1.03, 8/9/10 km, 2000 K, 30 s (cap 45 s for 0/4 %)
lim = {}
for ob in (0.0, 0.04, 0.06):
    td = 30.0 if ob == 0.06 else 45.0; ex = T.extra0+0.30+(0.25 if ob else 0.0)
    pm = revg.evaluate(dict(id="x", name="x", tt7=2000, ob=ob, extra_mass=ex, **base), dict(td=td))["p25"]
    for M in (1.03, 1.05): lim[f"{ob}|{M}"] = dict(p25=pm, td=td, dash={h: pd(dict(tt7=2000, ob=ob, **base), M, h) for h in (8000, 9000, 10000)})
out["limited"] = lim
json.dump(out, open(os.path.join(HERE, "out", "p550d.json"), "w"), indent=1, default=float)
print(json.dumps(out["joint_M105_9km"])); print(out["ground_ratio"]); print({k: (round(v["sigma_MPa"]), round(v["burst_speed_margin"], 2)) for k, v in out["burst"].items()}); print(out["twin"]); print({k: {h: round(x, 2) for h, x in v["dash"].items()} for k, v in lim.items()}, p25)
