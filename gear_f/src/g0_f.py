"""Rev G.0 gear and chute: stations, brake/chute, rating, stroke, mass. SSRC_REV=G PYTHONPATH=src python3 gear_f/src/g0_f.py"""
import json, os, sys, math, itertools
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src")); sys.path.insert(0, os.path.dirname(__file__))
from ssrc.gear import loads, common as C
from ssrc.atmos import G0
from geom_f import evaluate, scrape_fin
from rotation_f import vn
import mass_f
OUT = os.path.join(os.path.dirname(__file__), "..", "out"); KT = 0.514444; FT = 3.28084; RHO = 1.225
M_LAND = 20.0; MTOW = 24.94; S = 0.20; CDA_CH = 0.31; V_TD = 117.0
res = dict(inputs=dict(M_land=M_LAND, MTOW=MTOW, S=S, CdA_chute=CDA_CH, V_td_kt=V_TD))
a1 = C.aircraft(1.0); a0 = C.aircraft(0.15); res["cg"] = dict(full=a1["x_cg"], light=a0["x_cg"], m_full=a1["m"], m_light=a0["m"])
cmd = json.load(open(os.path.join(OUT, "rotation_f.json")))["cmd_scale"]
# stations
XN = 0.34; rows = []
for xm, H in itertools.product(np.arange(1.62, 1.731, 0.01), (0.30, 0.32, 0.33, 0.34)):
    g = evaluate(float(xm), XN, float(H)); r = vn(float(xm), float(H), 1.0, cmd, xn=XN, m_gear=1.5)
    rows.append(dict(xm=round(float(xm), 3), H=H, V_nose_kt=r["V_nose_lift"]/KT if r["V_nose_lift"] else None, V_lof_kt=r["V_lof"]/KT if r["V_lof"] else None, tipback=g["tipback"], nose_min=g["nose_min"], nose_max=g["nose_max"], scrape=min(g["ts_body"], g["ts_fin"]), turn=g["turn"], pod_clear=g["pod_clear"], bay_lo=g["bay_lo"]))
res["stations"] = [r for r in rows if r["tipback"] >= 15 and r["nose_max"] <= 0.20 and r["nose_min"] >= 0.03 and r["scrape"] >= 14 and r["turn"] <= 63 and r["pod_clear"]]
# braking and chute
def roll(Vkt, mu=0.35, t_delay=0.5, chute=CDA_CH, t_ch=1.0, E_cap=None, mu_fade=0.10, m=M_LAND, dt=0.005, idle=30.0):
    V = Vkt*KT; x = t = E = 0.0; W = m*G0
    while V > 0.5:
        q = 0.5*RHO*V*V; N = max(W-q*S*0.05, 0); faded = E_cap is not None and E >= E_cap
        Fb = (mu_fade if faded else mu)*N if t >= t_delay else 0.015*N
        Dch = q*chute*min(1.0, max(0.0, t-t_ch)) if chute else 0.0
        dec = (q*S*0.026+idle+Fb+Dch)/m; E += Fb*V*dt; V -= dec*dt; x += V*dt; t += dt
    return x*FT, E/1e3
cases = [(mu, td) for mu in (0.35, 0.25) for td in (0.5, 1.5)]
res["chute_cases"] = [dict(mu=mu, delay=td, roll_ft=r[0], E_kJ=r[1]) for mu, td in cases for r in [roll(V_TD, mu, td)]]
res["nochute_cases"] = [dict(mu=mu, delay=td, roll_ft=r[0], E_kJ=r[1]) for mu, td in cases for r in [roll(V_TD, mu, td, chute=0.0)]]
Ec = max(r["E_kJ"] for r in res["chute_cases"]); En = max(r["E_kJ"] for r in res["nochute_cases"])
rot = lambda E, mg=1.25: E*1e3*mg/(500*500)*1.2
res["rotor_chute_kg"] = rot(Ec); res["rotor_nochute_kg"] = rot(En, 1.0)
E_cap = res["rotor_chute_kg"]/1.2*500*830
res["E_cap_kJ"] = E_cap/1e3
res["overrun"] = [dict(mu=mu, delay=td, roll_ft=r[0], E_kJ=r[1]) for mu, td in cases for r in [roll(V_TD, mu, td, chute=0.0, E_cap=E_cap)]]
q = 0.5*RHO*(V_TD*KT-5)**2; res["chute_load_N"] = dict(F_steady=q*CDA_CH, F_limit=q*CDA_CH*1.7, F_ult=q*CDA_CH*1.7*1.5)
# rating and stroke
res["rating"] = dict(ER150_kg=20.0, ER200_kg=30.0, ratio_landing_ER150=M_LAND/20.0, ratio_MTOW_ER150=MTOW/20.0, ratio_MTOW_ER200=MTOW/30.0)
res["stroke_m"] = {f"n{n}": loads.energy_stroke(M_LAND, 2.13, n) for n in (3, 4, 5)}
# wing/body fit
d = a1["design"]; xm_c = 1.67
res["body_r_at_main_m"] = float(np.interp(xm_c, d.x, d.r)); res["body_r_at_nose_m"] = float(np.interp(0.34, d.x, d.r)); res["body_r_at_bay_lo_m"] = float(np.interp(0.08, d.x, d.r))
# mass (kg lo/nom/hi)
Sx = loads.size_main(m_to=MTOW, leg_len=0.33-0.05)
bays = [dict(name="main", l=0.39, w=0.092, hh=0.042, n=2), dict(name="nose", l=0.26, w=0.06, hh=0.034, n=1)]
Sw = sum(b["n"]*0.5*math.pi*(3*(b["w"]/2+b["hh"])-math.sqrt((3*b["w"]/2+b["hh"])*(b["w"]/2+3*b["hh"])))*b["l"]*2 for b in bays); doors = mass_f.SKIN_KGM2*Sw
def row(n, lo, nom, hi): return (n, lo, nom, hi)
common = [row("Controller + brake module ER-150JP (50 g, gator-rc.com)", 0.050, 0.050, 0.055),
          row("Main brake wheels x2, 82.5 mm, magnetic brakes (mass ASSUMED)", 0.22, 0.28, 0.36), row("Nose wheel 50 mm + fork + steering servo", 0.10, 0.15, 0.24),
          row("Main oleo struts x2, 90 mm stroke, custom 7075", 0.17, 0.237, 0.30), row("Brake rotors, steel (sized for the chute case)", res["rotor_chute_kg"]*0.9, res["rotor_chute_kg"], res["rotor_chute_kg"]*1.3),
          row("Bay fairings + doors (hand layup)", 0.7*doors, doors, 1.5*doors), row("Mount hardpoints, wing-root and fuselage frames", 0.09, 0.14, 0.22), row("Gear wiring", 0.03, 0.05, 0.08)]
opts = {"all ER-150 (units 3 x 144 g)": 3*0.144, "mixed: mains ER-200, nose ER-150 (2 x 234 + 144 g)": 2*0.234+0.144, "all ER-200 (3 x 234 g)": 3*0.234}
res["options"] = {}
chute = [row("Canopy + pilot chute + bag (CdA 0.31 m2 class)", 0.06, 0.08, 0.13), row("Riser 1,000 lb Spectra + eye", 0.03, 0.04, 0.06), row("Canister + door (PA-CF)", 0.035, 0.05, 0.08), row("Release servo", 0.015, 0.02, 0.03), row("Tail hardpoint", 0.02, 0.03, 0.05)]
res["chute_items"] = chute; res["chute_kg"] = [sum(r[i] for r in chute) for i in (1, 2, 3)]
for n, u in opts.items():
    items = [row("Retract units: "+n, u*0.98, u, u*1.02)]+common
    tot = [sum(r[i] for r in items) for i in (1, 2, 3)]; rng = np.random.default_rng(5); mc = np.zeros(20000)
    for r in items+chute: mc += rng.triangular(r[1], r[2], r[3], 20000)
    res["options"][n] = dict(gear_lo=tot[0], gear_nom=tot[1], gear_hi=tot[2], net_nom=tot[1]+res["chute_kg"][1], net_p50=float(np.percentile(mc, 50)), net_p10=float(np.percentile(mc, 10)), net_p90=float(np.percentile(mc, 90)))
res["items_mixed"] = [row("Retract units: mixed", 0.0, 2*0.234+0.144, 0.0)]+common
json.dump(res, open(os.path.join(OUT, "g0_f.json"), "w"), indent=1, default=float)
print("cg", res["cg"]); [print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}) for r in res["stations"][:12]]
print("chute", [(round(r["roll_ft"]), round(r["E_kJ"], 1)) for r in res["chute_cases"]], "nochute", [(round(r["roll_ft"]), round(r["E_kJ"], 1)) for r in res["nochute_cases"]])
print("rotor", res["rotor_chute_kg"], res["rotor_nochute_kg"], "overrun", [round(r["roll_ft"]) for r in res["overrun"]], res["E_cap_kJ"])
print(res["chute_load_N"], res["rating"], res["stroke_m"], res["body_r_at_main_m"], res["body_r_at_nose_m"], res["body_r_at_bay_lo_m"])
for n, v in res["options"].items(): print(n, {k: round(x, 3) for k, x in v.items()})
print("chute kg", res["chute_kg"])
