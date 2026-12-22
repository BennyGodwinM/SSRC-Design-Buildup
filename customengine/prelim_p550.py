"""Preliminary design of the P550 + dash reheat + rpm rating route -> out/p550.json, figs/figP1-4"""
import json, math, os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/reheat", "customengine"): sys.path.insert(0, os.path.join(ROOT, p))
import revg
from p1000_deck import P1000, duct_revE
from reheat_calc import wet
base = dict(Fe=550, me=4.9, d=.1786, sfc=.144, xs=0.04); S = 0.5; out = {}
BL, AM, TE, CO = "#2F6FEB", "#E0900A", "#139C84", "#D8492F"
# ---- 1. dash probability vs Tt7 and rating, 9 km (and 8, 10)
Ts = (1300, 1400, 1550, 1800, 2000); rats = (0.0, 0.04, 0.06, 0.08); grid = {}
for ob in rats:
    for T in Ts:
        r = revg.evaluate(dict(id="x", name="x", tt7=T, ob=ob, **base)); grid[f"{T}_{ob}"] = dict(p={h: r["p"][f"1.1_{h}"] for h in (7000, 8000, 9000, 10000)}, p102_9=r["p"]["1.02_9000"], mtow=r["mtow"], p25=r["p25"])
out["grid"] = grid
def interp(ob, h, T):  # linear between 1800 and 2000 K (1900/1950 K are interpolated, not computed)
    a, b = grid[f"1800_{ob}"]["p"][h], grid[f"2000_{ob}"]["p"][h]; return a+(b-a)*(T-1800)/200
out["interp"] = {f"{ob}_{T}": {h: interp(ob, h, T) for h in (8000, 9000, 10000)} for ob in (0.04, 0.06, 0.08) for T in (1900, 1950)}
# coolest T with P>=0.90 at 9 km per rating
cool = {}
for ob in (0.04, 0.06, 0.08):
    ok = [T for T in range(1800, 2001, 10) if interp(ob, 9000, T) >= 0.90]; cool[ob] = ok[0] if ok else None
out["coolest_T_for_90pct_9km"] = cool
# sensitivities of the chosen design (2000 K, 6 %)
ch = dict(id="D", name="x", tt7=2000, ob=0.06, **base); sens = {}
for nm, Q in (("nominal", {}), ("film bleed -2 % thrust", dict(thrust_scale=0.98)), ("film bleed -3 % thrust", dict(thrust_scale=0.97)), ("reheat gain x0.85", dict(rh_scale=0.85)), ("reheat gain x0.7", dict(rh_scale=0.7)), ("rating only 50 % realised", dict(rating_scale=0.5)), ("drag +10 %", dict(drag_scale=1.10)), ("Reynolds loss full", dict(re_weight=1.0)), ("Reynolds loss none", dict(re_weight=0.0))):
    r = revg.evaluate(ch, Q); sens[nm] = {h: r["p"][f"1.1_{h}"] for h in (8000, 9000, 10000)}
out["sens"] = sens
# ---- 2. burner geometry at M1.1, 9 km, P550 = 0.5 x P1000 deck
e = P1000(duct=duct_revE); R = 287.0; geo = {}
def ff(M, g): return M*math.sqrt(g/R)*(1+(g-1)/2*M*M)**(-(g+1)/(2*(g-1)))
for h, pa in ((8000, 35.6e3), (9000, 30.8e3), (10000, 26.5e3)):
    w = wet(e, 1.1, h, 2000.0, 0.8); p = e.point(1.1, h); md = S*p["md"]; mfd = S*p["mf"]; maw = S*w["mf_ab"]; Tt5 = w["Tt5"]
    pt7 = w["NPR"]*pa; pt5 = pt7/w["pt7_pt5"]; m5 = md+mfd
    A_duct = m5*math.sqrt(Tt5)/(pt5*ff(w["M1"], 1.33)); D = math.sqrt(4*A_duct/math.pi)
    A8w = S*w["A8_wet_m2"]; A8d = S*w["A8_dry_m2"]
    geo[h] = dict(md=md, m5=m5, mf_ab=maw, Tt5=Tt5, pt5_kPa=pt5/1e3, pt7_kPa=pt7/1e3, NPR=w["NPR"], M1=w["M1"], M2=w["M2"], A_duct_cm2=A_duct*1e4, D_duct_mm=D*1e3, A8_wet_cm2=A8w*1e4, A8_dry_cm2=A8d*1e4, D8w_mm=math.sqrt(4*A8w/math.pi)*1e3, D8d_mm=math.sqrt(4*A8d/math.pi)*1e3, area_ratio=w["area_ratio"], ratio=w["ratio"], sfc_wet=w["sfc_wet"])
out["geo"] = geo
g = geo[9000]; Dd = g["D_duct_mm"]/1e3
# ground static check: same A8_wet choked at sea level
wsl = wet(e, 0.0001, 0.0, 2000.0, 0.8) if False else None
A8 = g["A8_wet_cm2"]/1e4; m_sl = 1.10+0.075; pt7_sl = m_sl*math.sqrt(2000)/(0.0397*A8)
out["ground_static"] = dict(m_kg_s=m_sl, pt7_kPa=pt7_sl/1e3, pt5_kPa=pt7_sl/1e3/0.8746, note="same wet throat choked at sea level: burner pressure and mass flow about twice the flight values")
# burner length from residence time; flameholder
Tm = 1700.0; u = 0.5*(0.35*math.sqrt(1.33*R*g["Tt5"])+0.555*math.sqrt(1.3*R*2000))
tau = (2.5e-3, 3.5e-3, 5e-3); out["burner"] = dict(u_mean=u, L_for_tau_mm=[u*t*1e3 for t in tau], tau_ms=[t*1e3 for t in tau])
# V-gutter ring: blockage 35 %, 2 rings; blockage area and flameholder static pressure
a1 = math.sqrt(1.33*R*g["Tt5"]); ps = g["pt5_kPa"]/(1+0.165*0.35**2)**(1.33/0.33); out["flameholder"] = dict(blockage=0.35, M=0.35, p_static_kPa=ps, u_m_s=0.35*a1, ring_dias_mm=[0.45*Dd*1e3, 0.80*Dd*1e3], gutter_width_mm=0.35*0.06*Dd*1e3+4)
# fuel: 42 g/s
rho_f = 800.0; out["fuel"] = dict(mf_ab_g_s=g["mf_ab"]*1e3, flow_L_min=g["mf_ab"]/rho_f*1e3*60, flow_20s_kg=g["mf_ab"]*20, bar_holes=dict(n_bars=4, n_holes_each=8, d_mm=0.45))
dA = out["fuel"]["bar_holes"]; Ah = dA["n_bars"]*dA["n_holes_each"]*math.pi*(dA["d_mm"]/1e3)**2/4; dp = (g["mf_ab"]/(0.7*Ah))**2/(2*rho_f); out["fuel"]["inj_dp_bar"] = dp/1e5
# ---- 3. liner transient: lumped wall, convective + radiative from gas, film bleed
def wall(t_mm, film, Tg=2000.0, tmax=22.0, eps_g=0.2):
    rhoc = 8440*t_mm/1e3*580; Tw = 600.0; ts = []; Tws = []; dt = 0.02; Tf0 = 650.0   # bleed air ~ 650 K (PR 3.9 delivery)
    for i in range(int(tmax/dt)):
        t = i*dt; ramp = min(t/2.0, 1.0); Tgg = 1131+(Tg-1131)*ramp
        Taw = Tgg if not film else Tf0+0.40*(Tgg-Tf0)    # film effectiveness ~0.4 (assumed, slot film at moderate x/s)
        h = 213*(1 if not film else 0.8); q = h*(Taw-Tw)+0.85*5.67e-8*(eps_g*(1 if not film else 0.6)*Tgg**4-Tw**4)
        Tw += q/rhoc*dt; ts.append(t); Tws.append(Tw)
    return np.array(ts), np.array(Tws)
tw = {}
for lab, t_mm, film in (("0.3 mm no film", 0.3, False), ("0.8 mm no film", 0.8, False), ("0.8 mm + film", 0.8, True), ("0.5 mm + film", 0.5, True)):
    ts, T = wall(t_mm, film); tw[lab] = dict(t=ts[::25].tolist(), T=T[::25].tolist(), T20=float(np.interp(20, ts, T)), tmax=float(T.max()))
out["liner"] = tw
out["liner_limits"] = dict(IN625_cont_K=1250, IN625_short_K=1350, ss310_cont_K=1300)
# ---- 4. mass breakdown (bottom-up, kg), triangular
Lb = 0.70; Dm = Dd; rho = 8440.0
liner_area = math.pi*Dm*Lb; mass = {
 "transition diffuser (SS, 0.5 mm)": (0.10, 0.14, 0.22),
 "liner (IN625 0.8 mm, heat-sink + film slots)": tuple(f*liner_area*0.8e-3*rho for f in (0.9, 1.0, 1.25)),
 "outer shell / mounting tube (304 SS 0.9 mm or Ti)": (0.18, 0.26, 0.40),
 "flameholder rings (310 SS 1.0 mm)": (0.05, 0.08, 0.14),
 "spray bars, manifold, fittings": (0.08, 0.12, 0.20),
 "igniter, harness, spark unit": (0.05, 0.08, 0.15),
 "variable nozzle (petals/plug, rod, servo)": (0.30, 0.45, 0.80),
 "fuel pump + valves + filter (dash circuit)": (0.20, 0.30, 0.45),
 "film-cooling bleed line + valve": (0.05, 0.08, 0.15),
 "reheat controller, sensors (EGT, pressure, burn-through)": (0.06, 0.10, 0.18),
 "blanket insulation and aft heat shield": (0.15, 0.25, 0.45),
 "brackets, fasteners, sealant": (0.10, 0.16, 0.30)}
rng = np.random.default_rng(3); tot = sum(rng.triangular(*v, 20000) for v in mass.values())
credit = 0.27*0+0.50*S**0.5   # stock P550 nozzle/tailpipe the module replaces (as in the 0.50*s^0.5 term of the composer)
out["mass"] = dict(items={k: v[1] for k, v in mass.items()}, gross_mode=sum(v[1] for v in mass.values()), gross_p10=float(np.percentile(tot, 10)), gross_p50=float(np.percentile(tot, 50)), gross_p90=float(np.percentile(tot, 90)), stock_nozzle_credit=credit)
form = (2.42*S**0.75*(1+0.0005*450)) ; net = float(np.percentile(tot, 50)) - credit
out["mass"]["net_p50"] = net; out["mass"]["formula_gross"] = form
# re-run MTOW with bottom-up module mass in place of the formula (formula net = form - 0.50*S^.5)
extra = net - (form - 0.50*S**0.5)
dsn = dict(id="D", name="P550 + 2000 K reheat + 6 % rating", tt7=2000, ob=0.06, extra_mass=max(extra, 0.0), **base); r = revg.evaluate(dsn)
out["design"] = dict(mtow=r["mtow"], mtow_p=r["mtow_p"], p25=r["p25"], p=r["p"], items=r["items"], tank=r["tank"], mf_ab=r["mf_ab"], extra_mass=extra)
d4 = revg.evaluate(dict(id="D4", name="x", tt7=2000, ob=0.04, extra_mass=max(extra, 0.0), **base)); out["design4"] = dict(mtow=d4["mtow"], p=d4["p"])
# mass margin allocation: reheat on-time budget, relight hardware, own controller/metering
alloc = {}
for lab, td, ex in (("20 s reheat", 20, 0.0), ("45 s reheat", 45, 0.0), ("45 s + relight 0.30 + own ECU/metering 0.25 kg", 45, 0.55), ("90 s (two dashes in one flight)+ relight + ECU", 90, 0.55)):
    rr = revg.evaluate(dict(id="A", name="x", tt7=2000, ob=0.06, extra_mass=max(extra, 0.0)+ex, **base), dict(td=float(td))); alloc[lab] = dict(mtow=rr["mtow"], p90=rr["mtow_p"][3], p25=rr["p25"], tank=rr["tank"])
out["alloc"] = alloc
json.dump(out, open(os.path.join(HERE, "out", "p550.json"), "w"), indent=1, default=float)
# ---- figures
os.makedirs(os.path.join(HERE, "figs"), exist_ok=True); plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.grid": True, "grid.color": "#E3E5E9"})
f, a = plt.subplots(figsize=(6.4, 3.8)); Tt = np.arange(1300, 2001, 50)
for ob, c in zip(rats, (BL, AM, TE, CO)):
    ys = []
    for T in Tt:
        if T in Ts: ys.append(grid[f"{T}_{ob}"]["p"][9000])
        else:
            lo = max(t for t in Ts if t <= T); hi = min(t for t in Ts if t >= T); a_, b_ = grid[f"{lo}_{ob}"]["p"][9000], grid[f"{hi}_{ob}"]["p"][9000]; ys.append(a_+(b_-a_)*(T-lo)/(hi-lo))
    a.plot(Tt, np.array(ys)*100, color=c, lw=2, label=f"rpm rating +{int(ob*100)} %"); a.plot(Ts, [grid[f"{T}_{ob}"]["p"][9000]*100 for T in Ts], "o", color=c, ms=4)
a.axhline(90, color="#0B0C0E", lw=1, ls="--"); a.set_xlabel("Reheat exit temperature Tt7 (K)"); a.set_ylabel("P(dash) at M1.1, 9 km (%)"); a.legend(); a.set_ylim(0, 102)
f.text(0.01, 0.01, "Points computed; lines between points interpolated. Source: customengine/prelim_p550.py (Rev G model).", fontsize=6.5, color="#5B6068"); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(HERE, "figs", "figP1_dash_vs_T.png"), dpi=170); plt.close(f)
f, a = plt.subplots(figsize=(6.4, 3.4))
for (lab, v), c in zip(tw.items(), (CO, AM, BL, TE)): a.plot(v["t"], v["T"], color=c, lw=2, label=lab)
a.axhline(1250, color="#0B0C0E", ls="--", lw=1); a.text(0.3, 1262, "IN625 continuous limit ~1250 K", fontsize=7); a.set_xlabel("Time from reheat light (s)"); a.set_ylabel("Liner wall temperature (K)"); a.legend(fontsize=7)
f.text(0.01, 0.01, "Lumped wall; h = 213 W/m2K, gas emissivity 0.2, film effectiveness 0.4 (all ASSUMED).", fontsize=6.5, color="#5B6068"); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(HERE, "figs", "figP3_liner.png"), dpi=170); plt.close(f)
f, a = plt.subplots(figsize=(6.4, 3.6)); ks = list(mass); vs = [mass[k][1] for k in ks]; a.barh(range(len(ks)), vs, color=BL); a.set_yticks(range(len(ks))); a.set_yticklabels([k[:46] for k in ks], fontsize=6.5); a.invert_yaxis(); a.set_xlabel("Mass, mode (kg)"); f.tight_layout(); f.savefig(os.path.join(HERE, "figs", "figP4_mass.png"), dpi=170); plt.close(f)
# layout schematic (to scale in x from geometry)
f, a = plt.subplots(figsize=(7.2, 2.6)); L0 = 0.0; Lt = 0.18; Lbn = Lb; Ln = 0.28; r = Dd/2*1e3
x = lambda m: m*1e3
a.fill([0, x(0.1), x(0.1), 0], [-45, -45, 45, 45], color="#E3E5E9"); a.text(5, 0, "P550\nturbine exit", fontsize=6)
a.plot([x(.1), x(.1+Lt), x(.1+Lt)], [45, r, r], color="#0B0C0E"); a.plot([x(.1), x(.1+Lt), x(.1+Lt)], [-45, -r, -r], color="#0B0C0E")
xs0 = x(.1+Lt); a.plot([xs0, xs0+x(Lbn)], [r, r], color="#0B0C0E", lw=2); a.plot([xs0, xs0+x(Lbn)], [-r, -r], color="#0B0C0E", lw=2)
a.plot([xs0, xs0+x(Lbn)], [r-6, r-6], color=CO, lw=1.2); a.plot([xs0, xs0+x(Lbn)], [-r+6, -r+6], color=CO, lw=1.2)
for fr, xx in ((0.45, xs0+60), (0.8, xs0+60)):
    for s in (1, -1): a.plot([xx, xx+14], [s*fr*r, s*fr*r], color=AM, lw=4)
for xx in (xs0+25,):
    for yy in (-0.6*r, -0.2*r, 0.2*r, 0.6*r): a.plot([xx, xx], [yy-8, yy+8], color=BL, lw=3)
xe = xs0+x(Lbn); rn = g["D8w_mm"]/2; a.plot([xe, xe+x(Ln), xe+x(Ln)], [r, rn, rn], color="#0B0C0E", lw=2); a.plot([xe, xe+x(Ln), xe+x(Ln)], [-r, -rn, -rn], color="#0B0C0E", lw=2)
a.fill([xe+60, xe+x(Ln), xe+60], [0, 0, 0], color=CO); a.annotate("spray bars", (xs0+25, 0.6*r), (xs0-60, r+25), fontsize=7, arrowprops=dict(arrowstyle="-", color="#5B6068")); a.annotate("V-gutter rings", (xs0+66, 0.8*r), (xs0+120, r+25), fontsize=7, arrowprops=dict(arrowstyle="-", color="#5B6068")); a.annotate("igniter", (xs0+120, -r+6), (xs0+120, -r-30), fontsize=7, arrowprops=dict(arrowstyle="-", color="#5B6068")); a.annotate("film-cooled heat-sink liner", (xs0+300, r-6), (xs0+330, r+28), fontsize=7, arrowprops=dict(arrowstyle="-", color="#5B6068")); a.annotate("2-position nozzle", (xe+150, rn), (xe+90, r+28), fontsize=7, arrowprops=dict(arrowstyle="-", color="#5B6068"))
a.set_aspect("equal"); a.set_xlabel("mm"); a.set_ylim(-r-50, r+50); a.grid(False); a.set_yticks([]); f.tight_layout(); f.savefig(os.path.join(HERE, "figs", "figP2_layout.png"), dpi=170); plt.close(f)
print(json.dumps({k: out[k] for k in ("coolest_T_for_90pct_9km", "sens", "burner", "flameholder", "fuel", "ground_static")}, indent=0, default=float)[:2500]); print({h: {k: round(v, 3) for k, v in geo[h].items()} for h in (9000,)}); print({k: round(v["T20"]) for k, v in tw.items()}, {k: round(v["tmax"]) for k, v in tw.items()}); print(out["mass"]["gross_p10"], out["mass"]["gross_p50"], out["mass"]["gross_p90"], net, form, extra); print(out["design"]["mtow"], out["design"]["mtow_p"], out["design"]["p25"], out["design"]["p"], out["design4"])
