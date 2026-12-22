"""Lever Monte-Carlo, walls, fuel, Cantera chemical loss for rich local phi.  -> out/levers.json, figs/figL1_levers.png"""
import json, math, os, io, contextlib, numpy as np
import thrust_levers as T
with contextlib.redirect_stdout(io.StringIO()):
    import final as F
    import thermal as TH
HERE = T.HERE; H = int(os.environ.get("H", 9000)); TAG = "" if H == 9000 else f"_{H}"; rng = np.random.default_rng(21); N = 400
# ---- Cantera: chemical energy left as CO + H2 (+ unburnt fuel) in the fuelled core when the outer 19 % of the area is unfuelled (local phi), frozen on mixing
import chem_common as C
import cantera as ct
def chem_loss(f_burnt_overall, frac_fuelled):
    f = f_burnt_overall/frac_fuelled; g = C.mix(f); g.equilibrate("HP")
    co, h2 = g.Y[g.species_index("CO")], g.Y[g.species_index("H2")]; lost = co*10.1e6+h2*120e6        # J per kg of fuelled gas, LHV of CO and H2
    return lost*frac_fuelled/(f_burnt_overall*43.0e6), g.T
cl = {}
for nm, Tt in (("2000", 2000.0), ("2100", 2100.0), ("2200", 2200.0)):
    fb = T.fb_of(Tt); cl[nm] = {str(fr): chem_loss(fb, fr) for fr in (1.0, 0.806)}
print("chem loss", cl, flush=True)
# ---- walls and fuel
def wall(Tt7, t=0.5, w=0.7, burn=15.0, D=0.127, L=0.40):
    TH.TAD = Tt7
    try: nom = F.wall_peak(D, L, t, w, burn, 0.0, 1.0, 0.12, 0.89); hot = F.wall_peak(D, L, t, w, burn, 0.0, 1.25, 0.18, 1.0)
    finally: TH.TAD = 2000.0
    return nom, hot
walls = {}
for Tt in (2000, 2100, 2200):
    for t in (0.5, 0.8, 1.0, 1.5): walls[f"{Tt}|{t}"] = wall(float(Tt), t)
print("walls", {k: [round(x) for x in v] for k, v in walls.items()}, flush=True)
def t_needed(Tt, lim=1400.0):
    for t in (0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0):
        if wall(float(Tt), t)[1] <= lim: return t
    return None
tn = {Tt: t_needed(Tt) for Tt in (2000, 2100, 2200)}; print("t needed hot<=1400", tn, flush=True)
LINER = lambda t: math.pi*0.127*0.40*t*1e-3*8440.0
# ---- samples
S = []
for i in range(N):
    S.append(dict(k=rng.uniform(2.6, 3.5), eta=float(np.clip(rng.normal(0.88, 0.075), 0.6, 0.98)), cold=rng.uniform(0.012, 0.035), Cv=rng.uniform(0.955, 0.99), re_w=rng.uniform(0, 1), inst=rng.normal(0.937, 0.02),
                  unf=rng.uniform(0.5, 1.5), Cvd=rng.uniform(0.95, 0.985), cp_b=rng.uniform(-0.15, -0.05), frac=rng.uniform(0.3, 0.9), cold_f=rng.uniform(0.45, 0.7), d_eta=rng.uniform(0.04, 0.08), dTt=rng.uniform(60, 110)))
P0H = T.atm(H)[1]; q0 = 0.7*P0H*1.05**2; A_base = math.pi*(0.0598**2-0.0458**2)
SHARE = 0.38      # reheat share of gross thrust (wet gross minus dry gross, over wet gross), from the model at 2000 K
def unf_loss(Tt7, s): 
    key = str(int(round(Tt7/100)*100)); d = cl[key]["0.806"][0]-cl[key]["1.0"][0]; return d*SHARE*s["unf"]
def cfg(s, **kw):
    c = dict(T.BASE, h=H, k=s["k"], eta=s["eta"], cold=s["cold"], Cv=s["Cv"], re_w=s["re_w"], inst=s["inst"], Cvd=s["Cvd"]); c["unfuel_loss"] = unf_loss(kw.get("Tt7", 2000.0), s); c.update(kw); return c
def run(c):
    r = T.net(c); return r[0] if isinstance(r, tuple) else r
ARD = {}
def ar_ideal(Tt7, s):
    r = T.reheat(*(lambda st, b: (lambda md, m5, pt5, Tt5: (m5, Tt5, pt5))(*T.core(st, b)))(T.state(H, 1.05, 0.06, s["k"]), T.calibrate_b(s["k"], H)), Tt7, s["eta"], s["cold"], 0.127, 0.89)
    NPR = r["pt7"]/P0H; g = r["gam"]; Me = math.sqrt(2/(g-1)*(NPR**((g-1)/g)-1)); return (1/Me)*((2/(g+1))*(1+(g-1)/2*Me*Me))**((g+1)/(2*(g-1))), NPR
levers = {
 "L0 baseline: 2000 K, 6 %, conv. nozzle, eta 0.88": lambda s: cfg(s),
 "L1a reheat 2100 K": lambda s: cfg(s, Tt7=2100.0),
 "L1b reheat 2200 K": lambda s: cfg(s, Tt7=2200.0),
 "L1a+L5 2100 K with outer layer fuelled": lambda s: cfg(s, Tt7=2100.0, unfuel_loss=0.0),
 "L1b+L5 2200 K with outer layer fuelled": lambda s: cfg(s, Tt7=2200.0, unfuel_loss=0.0),
 "L2 fixed C-D nozzle at dash NPR (AR ideal)": lambda s: cfg(s, AR=ar_ideal(2000.0, s)[0]),
 "L3 nozzle Cv 0.975 -> 0.99 (smooth petals, sealed, no distortion)": lambda s: cfg(s, Cv=0.99),
 "L4 cold loss halved (shaped gutter, longer diffuser)": lambda s: cfg(s, cold=s["cold"]*s["cold_f"]),
 "L5 fuel the outer layer late in the burn": lambda s: cfg(s, unfuel_loss=0.0),
 "L6a rating 8 % dash seconds": lambda s: cfg(s, rate=0.08),
 "L6b rating 10 % dash seconds": lambda s: cfg(s, rate=0.10),
 "L7a inlet / duct recovery +1 point": lambda s: cfg(s, inlet=1.01),
 "L7b inlet / duct recovery +2 points": lambda s: cfg(s, inlet=1.02),
 "L8 base / boat-tail recovery, plume fills tail": lambda s: cfg(s, base_rec=-s["cp_b"]*q0*A_base*s["frac"]),
 "L9 burner efficiency +d_eta at fixed fuel (0.50 m, better spray)": lambda s: cfg(s, eta=min(0.99, s["eta"]+s["d_eta"])),
 "R recommended: 2100 K + 8 % + C-D + Cv 0.99 + cold/2 + outer fuel + base": lambda s: cfg(s, Tt7=2100.0, rate=0.08, AR=ar_ideal(2100.0, s)[0], Cv=0.99, cold=s["cold"]*s["cold_f"], unfuel_loss=0.0, base_rec=-s["cp_b"]*q0*A_base*0.73*s["frac"]),
 "R2 max: 2200 K + 10 % + C-D + all": lambda s: cfg(s, Tt7=2200.0, rate=0.10, AR=ar_ideal(2200.0, s)[0], Cv=0.99, cold=s["cold"]*s["cold_f"], unfuel_loss=0.0, base_rec=-s["cp_b"]*q0*A_base*0.73*s["frac"], eta=min(0.99, s["eta"]+s["d_eta"])),
}
res = {}; base = None
for nm, fn in levers.items():
    v = np.array([run(fn(s)) for s in S]); res[nm] = v
b0 = res["L0 baseline: 2000 K, 6 %, conv. nozzle, eta 0.88"]
out = {}
def pc(x): return [float(np.percentile(x, p)) for p in (10, 50, 90)]
for nm, v in res.items(): out[nm] = dict(net_N=pc(v), delta_N=pc(v-b0))
# fuel flows and masses
fuel = {}
for Tt in (2000.0, 2100.0, 2200.0):
    st = T.state(9000, 1.05, 0.06, 3.0); b = T.calibrate_b(3.0); md, m5, pt5, Tt5 = T.core(st, b); r = T.reheat(m5, Tt5, pt5, Tt, 0.89, 0.02, 0.127); fuel[str(int(Tt))] = r["mf"]*1e3
print("fuel g/s", fuel)
for ob in (0.06, 0.08, 0.10):
    st = T.state(9000, 1.05, ob, 3.0); b = T.calibrate_b(3.0); md, m5, pt5, Tt5 = T.core(st, b); r = T.reheat(m5, Tt5, pt5, 2000.0, 0.89, 0.02, 0.127); fuel[f"rate{ob}"] = (r["mf"]*1e3, Tt5, pt5/1e3)
out["_fuel_gps"] = fuel; out["_walls_nom_hot_K"] = walls; out["_t_needed_mm"] = tn; out["_chem_loss"] = cl; out["_liner_kg_by_t"] = {str(t): LINER(t) for t in (0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0)}
out["_drag_for_comparison_N"] = dict(clean=440.0, with_externals=470.0)
# probability net >= drag (installed net thrust vs 470 N, drag uncertainty sd 6 %) for each lever
dr = rng.normal(470.0, 0.06*470, N)
for nm, v in res.items(): out[nm]["P_thrust_ge_drag470"] = float((v >= dr).mean()); out[nm]["P_thrust_ge_drag440"] = float((v >= rng.normal(440.0, 0.06*440, N)).mean())
json.dump(out, open(os.path.join(HERE, "out", f"levers{TAG}.json"), "w"), indent=1, default=float)
for nm in out:
    if not nm.startswith("_"): print(nm[:60], [round(x) for x in out[nm]["net_N"]], [round(x, 1) for x in out[nm]["delta_N"]], round(out[nm]["P_thrust_ge_drag470"], 2))

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BL, AM, TE, CO, INK, MU = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#0B0C0E", "#5B6068"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.grid": True, "grid.color": "#E3E5E9", "axes.edgecolor": MU})
nm = [k for k in out if not k.startswith("_") and not k.startswith("L0")]; fig, ax = plt.subplots(figsize=(8.8, 5.2))
for i, k in enumerate(nm[::-1]):
    lo, md, hi = out[k]["delta_N"]; ax.barh(i, md, color=BL if k[0] == "L" else AM, alpha=0.9); ax.plot([lo, hi], [i, i], color=INK, lw=1.2)
ax.set_yticks(range(len(nm))); ax.set_yticklabels([k[:58] for k in nm[::-1]], fontsize=7); ax.set_xlabel(f"net thrust change vs baseline, N (bar P50, line P10-P90), M1.05, {H/1000:.0f} km")
ax.set_title("Thrust levers, installed net thrust (Reynolds weight 0.5)", fontsize=9); fig.text(0.01, 0.005, "Source: thrust_levers.py, levers_mc.py; assumptions flagged in REPORT_ABM_R3.md", fontsize=6.5, color=MU)
fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(os.path.join(HERE, "figs", f"figL1_levers{TAG}.png"), dpi=170)
