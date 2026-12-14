"""Run Benny's Constraint-Optimization (ACD) tool for every layout: project files trade/acd/<key>.toml are generated from the layout results
(analysis/layout_trade.json): CD0 and K1 at M1.1/3 km from our drag model, CLmax from the trim-limited analysis, masses from the roll-up,
engine lapse calibrated to our cycle model. ACD returns the constraint diagram, the minimum-weight design point, the wing-loading limits and a Pareto front.
Env ACD_BIN = path to the built `acd` binary. Output: analysis/acd_trade.json, trade/acd/<key>/*"""
import json, os, subprocess, numpy as np, copy
from .design import ROOT, load
from .layout_trade import SPEC, Layout, flutter
from .aero import Aero
from .atmos import isa, G0
ACD = os.environ.get("ACD_BIN", "/home/user/bennygodwinm/constraint-optimization/target/release/acd")
ALPHA_ACD = 0.9501     # ACD turbojet lapse at M1.1, 3 km (measured with a probe project)
V_APP_REQ_KT = 100.0   # approach-speed requirement used as the wing-loading (stall) constraint

def toml(key, r, L):
    P = L.P; d = L.d; A = Aero(d); S = d.wing["area"]; M, h = 1.1, 3000.0
    T_, p, rho, a_, mu = isa(h); q = 0.5*float(rho)*(M*float(a_))**2
    cp = A.cd_parts(M, 0.0); cd0 = cp["total"]; K1 = 1.2/A.CLalpha_total(M)
    K1 += r["perf"][f"3000_{M}"] and (r["perf"][f"Dtrim_3000_{M}"]/(q*S*((r["mass"]-0.5*P["mass_kg"]["fuel"])*G0/(q*S))**2))
    inst = P["engine"]["install_loss"]; Tm = d.engine.perf(M, h, install=inst)[0]; thr = (Tm/d.engine.thrust_sl)/ALPHA_ACD
    rows = {x[0]: x[1] for x in L.ms["rows"]}; mass = r["mass"]; fuel = P["mass_kg"]["fuel"]
    wing = sum(v for k, v in rows.items() if k.startswith("Wing")); eng = sum(v for k, v in rows.items() if k.startswith("Engine"))
    payload = sum(v for k, v in rows.items() if k.startswith(("Avionics", "Recovery", "Control servos", "Fuel system", "Fasteners", "Firewall")))
    payload += r["flutter"]["mass_add"]
    fixed = mass-fuel-wing-eng-payload
    mw = wing/S; es = d.engine.thrust_sl/(eng*G0); CLm = r["landing"]["CLmax_trim"]
    Vs = V_APP_REQ_KT/1.3
    return f'''name = "SSRC-1 layout {key}: {r['name']}"
units = "si"
objective = "takeoff_weight"
[aero]
cd0 = {cd0:.5f}
k1 = {K1:.5f}
cl_max_clean = {CLm:.3f}
cl_max_takeoff = {CLm:.3f}
cl_max_landing = {CLm:.3f}
[propulsion]
kind = "turbojet"
throttle_ratio = {thr:.4f}
[masses]
payload = "{payload:.3f} kg"
fixed_fraction = {fixed/mass:.4f}
wing_mass_per_area = {mw:.3f}
engine_specific = {es:.3f}
fuel_reserve_factor = 1.1
[[mission]]
type = "fixed"
name = "mission fuel fraction (from the SSRC-1 mission roll-up)"
fraction = {1-fuel/mass/1.1:.4f}
[[constraints]]
name = "M1.1 at 3 km"
type = "cruise"
altitude = "3000 m"
mach = 1.1
beta = 0.9
[[constraints]]
name = "M1.02 at 3 km"
type = "cruise"
altitude = "3000 m"
mach = 1.02
beta = 0.9
[[constraints]]
name = "2 g turn M1.1 at 3 km"
type = "turn"
altitude = "3000 m"
mach = 1.1
n = 2.0
beta = 0.9
[[constraints]]
name = "Approach {V_APP_REQ_KT:.0f} kt (stall {Vs:.0f} kt)"
type = "stall"
altitude = "0 m"
speed = "{Vs:.1f} kt"
beta = 0.85
[sweep]
ws_min = "500 Pa"
ws_max = "3500 Pa"
n_ws = 120
n_loading = 80
''', dict(cd0=cd0, K1=K1, thr=thr, payload=payload, fixed=fixed, wing=wing, eng=eng, mass=mass, mw=mw, es=es, CLm=CLm, S=S)

def run():
    base = load(); tr = {r["key"]: r for r in json.load(open(os.path.join(ROOT, "analysis", "layout_trade.json")))}; out = {}
    for s in SPEC:
        if s["key"] not in tr: continue
        r = tr[s["key"]]; L = Layout(base, s); txt, par = toml(s["key"], r, L)
        dd = os.path.join(ROOT, "trade", "acd", s["key"]); os.makedirs(dd, exist_ok=True); tp = os.path.join(ROOT, "trade", "acd", s["key"]+".toml"); open(tp, "w").write(txt)
        p = subprocess.run([ACD, "run", tp, "--out", dd, "--format", "json,csv", "--units", "si"], capture_output=True, text=True); sol = json.load(open(os.path.join(dd, "solution.json")))
        pp = subprocess.run([ACD, "pareto", tp, "--objectives", "w0,thrust", "--sweep", "0", "--out", dd, "--si"], capture_output=True, text=True)
        des = sol["design"]; W = r["mass"]*G0; ws_act = W/par["S"]; tw_av = L.d.engine.thrust_sl*L.P["engine"]["install_loss"]/W   # installed static
        # required T_sl/W0 per constraint at the actual wing loading
        cur = sol["curve"]; wsv = np.array([c["ws"] for c in cur]); req = {}
        for i, nm in enumerate(sol["constraint_names"]): req[nm] = float(np.interp(ws_act, wsv, [c["per_constraint"][i] for c in cur]))
        tw_sl = L.d.engine.thrust_sl/W; lim = {n: v for n, v in sol["wing_loading_limits"]}
        marg_tw = {n: tw_sl/v-1 for n, v in req.items()}
        marg_ws = {n: v/ws_act-1 for n, v in lim.items()}
        out[s["key"]] = dict(par=par, w0_opt=des["sized"]["w0"], ws_opt=des["ws"], tw_opt=des["loading"], sized=des["sized"], ws_act=ws_act, tw_act_sl=tw_sl, req_tw=req, lim_ws=lim, marg_tw=marg_tw, marg_ws=marg_ws,
                         min_tw_margin=min(marg_tw.values()), min_ws_margin=min(marg_ws.values()), constraint_names=sol["constraint_names"], active=sol.get("wing_loading_driver"), acd_stdout=p.stdout[-300:])
        print(s["key"], "W0opt %.2f kg (actual %.2f) ws_opt %.0f act %.0f | T/W opt %.2f act %.2f | tw margin %.2f ws margin %.2f" % (des["sized"]["w0"], r["mass"], des["ws"], ws_act, des["loading"], tw_sl, out[s["key"]]["min_tw_margin"], out[s["key"]]["min_ws_margin"]))
    json.dump(out, open(os.path.join(ROOT, "analysis", "acd_trade.json"), "w"), indent=1, default=float)
if __name__ == "__main__": run()
