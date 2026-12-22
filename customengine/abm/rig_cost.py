"""Throttled-inlet static stand for the ABM: flow/throttle sizing, loads, containment screen, instrumentation BOM, controller sequence simulation, cost and schedule Monte-Carlo.  -> out/rig.json, figs/figR*.png, rig_bom.csv"""
import json, math, os, csv
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "figs")
BL, AM, TE, CO, VI, INK, MU = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.grid": True, "grid.color": "#E3E5E9", "axes.edgecolor": MU})
out = {}
# ---------- 1. inlet throttle (perforated plate) sizing, compressible orifice
g, R = 1.4, 287.0; p1, T1 = 101325.0, 288.0
def plate_area(mdot, p2, Cd=0.65):
    r = p2/p1; psi = math.sqrt(r**(2/g)-r**((g+1)/g)); k = math.sqrt(2*g/((g-1)*R*T1)); return mdot/(Cd*p1*k*psi)
cases = {"flight state (0.64 bar, rated mdot 0.58)": (0.58, 0.64e5), "dry corrected 0.64 bar": (0.55, 0.64e5), "M0.8 light-off 0.45 bar": (0.42, 0.45e5), "M0.8 dash start 0.55 bar": (0.50, 0.55e5)}
out["plate"] = {}
for k, (m, p2) in cases.items():
    Ao = plate_area(m, p2); out["plate"][k] = dict(mdot=m, p2_kPa=p2/1e3, open_area_cm2=Ao*1e4, holes_6mm=int(round(Ao/(math.pi*0.003**2))), dp_kPa=(p1-p2)/1e3)
Dpipe = 0.15; Apipe = math.pi/4*Dpipe**2; out["pipe"] = dict(D_mm=150, open_fraction_flight=out["plate"]["flight state (0.64 bar, rated mdot 0.58)"]["open_area_cm2"]*1e-4/Apipe, settle_length_mm=1500, honeycomb="6 mm cell, 40 mm long, 20 % blockage", plate_dp_kPa=37)
# thrust at the bench (nozzle ambient, not choked) and loads on cells
out["loads"] = dict(thrust_dry_N=230, thrust_wet_N=279, cell_range_N=2*500, cell_load_pct=100*279/1000, note="engine, duct and throttle plate ride on the stand together; air enters from still ambient air through a bellmouth, so inlet pressure drop is an internal force and the cells read net thrust directly (tare: duct mass, drag of the bellmouth in still air ~0)")
# ---------- 2. containment screen for the rating (Gate B): fragment energy
m_w, r_w, rpm = 0.07, 0.040, 115000.0; w = rpm*2*math.pi/60; I = 0.5*m_w*r_w**2; KE = 0.5*I*w**2; frag = 1/3*m_w; v_tip = w*r_w; E_frag = 0.5*frag*(0.6*v_tip)**2
out["containment"] = dict(assumed=dict(wheel_mass_kg=m_w, wheel_radius_m=r_w, rpm=rpm), rotor_KE_kJ=KE/1e3, v_tip_m_s=v_tip, fragment_mass_kg=frag, fragment_energy_kJ=E_frag/1e3, ring="10 mm A36 steel ring, 300 mm ID, 60 mm wide, over the compressor plane + 25 mm gap + 6 mm backup; verify by a drop of a 25 g slug at 250 m/s on a coupon before use",
    exclusion_m=30, remote_m=50, note="wheel mass, radius and rpm are ASSUMED (P550 rotor data unpublished); the ring is sized from fragment energy with a 3x margin on penetration energy (DeMarre-type), not from a burst test")
# ---------- 3. instrumentation list (ESTIMATE prices; only Loadstar and LabJack are tied to a published page in PR #82)
bom = [("Load cell, 500 N, 162 Hz stand (2 off, parallel)", "Loadstar RAS1-500S (reuse PR #82 stand)", 2, 1400.0, "PR #82 published page"), ("DAQ, 24-bit, 14 ch + expansion", "LabJack T7-Pro + 2 x CB37/ thermocouple board", 1, 900.0, "PR #82 published page"),
 ("Pressure transducer, 0-3 bar abs, 0.1 %, burner pt5, pt7, inlet plenum (4 off)", "Honeywell/ Omega PX series class", 4, 380.0, "ESTIMATE"), ("Pressure transducer, 0-25 bar, fuel manifold, pump out (2 off)", "Omega PX309-class", 2, 300.0, "ESTIMATE"),
 ("Pitot-static rake, 5 point, inlet duct (flow)", "custom, 3 mm SS tube", 1, 150.0, "custom"), ("Type K sheathed thermocouples 1.5 mm, liner skin (10 off), inlet Tt5 (2 off)", "Omega KMQSS-class", 12, 40.0, "ESTIMATE"),
 ("Type B thermocouple 0.5 mm bare bead, Tt7 rake (3 off) with radiation correction", "Omega Type B class", 3, 180.0, "ESTIMATE"), ("Fuel flow meter, turbine/ gear, 0.5-3 L/min, 0.5 % (2 off: core, reheat)", "Max Machinery / Flowmetrics class", 2, 450.0, "ESTIMATE"),
 ("Fuel pump, brushless gear, 2 L/min, 12 bar (reheat circuit)", "Fuel pump class used for RC turbines / aircraft", 1, 350.0, "ESTIMATE"), ("Solenoid valves, 316, 1/4 in, normally closed (3 off: reheat main, purge, bleed)", "Parker/ Burkert class", 3, 90.0, "ESTIMATE"),
 ("Perforated throttle plates (3 off) + honeycomb + 150 mm duct 1.5 m", "laser-cut 304, tube", 1, 600.0, "ESTIMATE"), ("Bellmouth + 2 m intake silencer", "spun aluminium", 1, 250.0, "ESTIMATE"), ("Sound/ muffler on exhaust (engine runs ~120 dB)", "Tailpipe silencer class", 1, 400.0, "ESTIMATE"),
 ("Containment ring 10 mm A36 + frame", "water-jet cut, local fab", 1, 700.0, "ESTIMATE"), ("Fire suppression: 2 x CO2 5 lb, remote shut-off fuel valve, UV/IR flame camera", "class", 1, 650.0, "ESTIMATE"), ("High-speed camera / borescope for burner viewing (exit plane)", "action-camera in cooled housing", 1, 300.0, "ESTIMATE"),
 ("Dynamic pressure transducer for screech/ instability, 100 kHz", "PCB 112/ Kistler class (or piezoresistive)", 1, 1200.0, "ESTIMATE"), ("Spark ignition CDI unit + plug", "RC engine class", 1, 90.0, "ESTIMATE"), ("Rebuilt controller dev board (STM32, 2 kHz loop) + drivers", "own PCB", 1, 400.0, "ESTIMATE"),
 ("Engine P550 (stand) + P550 (sacrificial for Gate B)", "JetCat P550 class: price NOT in published lists reviewed", 2, 6000.0, "ESTIMATE, not sourced"), ("Fuel (Jet-A/ kerosene) per test day, 40 L, 20 days", "", 20, 90.0, "ESTIMATE"),
 ("Prototype module hardware, 3 builds (sheet, tube, laser cutting, bars, orifices)", "IN625 0.5-1.2 mm sheet, 316 tube, laser-drilled 0.2 mm orifices", 3, 900.0, "ESTIMATE")]
tot = sum(q*c for _, _, q, c, _ in bom); out["bom_total_usd"] = tot
with open(os.path.join(HERE, "rig_bom.csv"), "w", newline="") as fh:
    wr = csv.writer(fh); wr.writerow(["item", "part class / example", "qty", "unit_usd", "price basis"]); [wr.writerow(r) for r in bom]; wr.writerow(["TOTAL", "", "", tot, "excl. 25 % contingency"])
# ---------- 4. controller sequence (reduced model of states during dash)
t = np.arange(0, 120, 0.05); rpm = np.zeros_like(t); egt = np.zeros_like(t); fuel = np.zeros_like(t); noz = np.zeros_like(t); sp = np.zeros_like(t); pt7 = np.zeros_like(t); state = []
t_arm, t_rate, t_noz, t_lite, t_end = 10.0, 15.0, 30.0, 30.4, 30.4+15.0
for i, tt in enumerate(t):
    r = 1.0
    if tt >= t_rate: r = 1.0+0.06*(1-math.exp(-(tt-t_rate)/1.5))
    if tt >= t_end+2: r = 1.0+0.06*math.exp(-(tt-t_end-2)/3.0)
    rpm[i] = r; egt[i] = 100*(r-1)*14.2+ (0 if tt < t_noz else -25 if tt < t_end else -10)         # K above dry rating, ~85 K at +6 %
    noz[i] = 1.0 if tt >= t_noz else 0.0; sp[i] = 1.0 if t_lite-0.6 <= tt < t_lite+1.0 else 0.0
    fuel[i] = 0 if tt < t_lite-0.4 else (0.15 if tt < t_lite else min(1.0, 0.15+0.85*(tt-t_lite)/2.0)) if tt < t_end else max(0.0, 1.0-(tt-t_end)/0.3)
    pt7[i] = 1.0+0.0 if tt < t_lite else 1.0+0.45*min(1, (tt-t_lite)/1.0) if tt < t_end else 1.0
f, ax = plt.subplots(5, 1, figsize=(7.6, 6.2), sharex=True)
ax[0].plot(t, rpm*100, color=BL, lw=1.6); ax[0].set_ylabel("rpm (% of rated)"); ax[0].axhline(109, color=CO, ls="--", lw=0.8); ax[0].text(1, 109.5, "overspeed trip 109 %", fontsize=6.5, color=CO)
ax[1].plot(t, egt, color=AM, lw=1.6); ax[1].set_ylabel("EGT above dry full (K)"); ax[1].axhline(120, color=CO, ls="--", lw=0.8); ax[1].text(1, 123, "EGT trip +120 K", fontsize=6.5, color=CO)
ax[2].plot(t, noz, color=TE, lw=1.6); ax[2].set_ylabel("nozzle open"); ax[3].plot(t, fuel, color=VI, lw=1.6); ax[3].plot(t, sp*0.5, color=INK, lw=1.0); ax[3].set_ylabel("reheat fuel (frac)\nspark (0.5)")
ax[4].plot(t, pt7, color=INK, lw=1.6); ax[4].set_ylabel("pt7/pt5 rise"); ax[4].set_xlabel("Time (s)")
for a_, (x_, lab) in zip((ax[0],), ((t_rate, "RATING +6 %"),)): pass
for xx, lab in ((t_rate, "rating on"), (t_noz, "nozzle release"), (t_lite, "fuel + spark"), (t_end, "terminate")): [a_.axvline(xx, color=MU, lw=0.5, ls=":") for a_ in ax]; ax[0].text(xx+0.3, 100.6, lab, fontsize=6, rotation=90, va="bottom")
f.suptitle("FIG C1  Reheat sequence (reduced model of the controller timeline; light check 0.5 s, 15 s burn, abort path not shown)", x=0.01, ha="left", fontsize=8.5); f.text(0.01, 0.005, "Times are controller design values; engine response (first-order, 1.5 s rating spool) is ASSUMED. Source: abm/rig_cost.py.", fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.02, 1, 0.97)); f.savefig(os.path.join(FIG, "figC1_sequence.png"), dpi=170); plt.close(f)
# ---------- 5. rig schematic
f, a = plt.subplots(figsize=(9.4, 3.3)); a.set_xlim(0, 100); a.set_ylim(0, 30); a.axis("off")
def box(x, y, w, h, c, t, fs=6.5): a.add_patch(Rectangle((x, y), w, h, fc=c, ec=INK, lw=0.8)); a.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=fs)
box(2, 11, 9, 8, "#E3E5E9", "bellmouth\n+ silencer"); box(12, 12, 20, 6, "white", "150 mm duct 1.5 m\nhoneycomb, pitot rake"); box(33, 9, 3, 12, AM, "plate", 6); box(37, 12, 11, 6, "white", "settling 0.6 m\npt, Tt2 rake"); box(49, 10, 10, 10, "#BFE6DE", "P550\nengine"); box(60, 11, 24, 8, "#F6F7F9", "ABM-1: diffuser, burner,\nnozzle (shroud-free)")
box(86, 11, 10, 8, "#E3E5E9", "exhaust\nsilencer"); a.add_patch(Rectangle((1, 7), 86, 2, fc=MU, ec="none")); a.text(44, 4.2, "stand frame on 2 x 500 N load cells (engine + duct + plate move together)", ha="center", fontsize=6.8)
a.add_patch(Rectangle((46, 8), 16, 14, fc="none", ec=CO, lw=1.2, ls="--")); a.text(54, 23, "10 mm steel containment (Gate B)", ha="center", fontsize=6.5, color=CO)
a.text(60, 26.5, "fuel: core ECU + reheat pump/valves | DAQ + controller 50 m away, fuel shut-off + CO2 remote", fontsize=6.5, color=MU); a.set_title("FIG R1  Throttled-inlet static stand for the reheat burner (plan, schematic, not to scale)", loc="left", fontsize=8.5)
f.savefig(os.path.join(FIG, "figR1_rig.png"), dpi=170, bbox_inches="tight"); plt.close(f)
# ---------- 6. cost and schedule Monte-Carlo (team of 3 x 20 h/week, productivity 0.75)
tasks = {"ABM-1 detailed design, CAD hand-off, drawings review": (90, 140, 260, 1), "Cold-flow diffuser + plate-flow test on a blower": (40, 70, 130, 1), "Throttled-inlet stand build (reuse PR #82 stand, add duct/plate/containment)": (120, 200, 380, 1), "DAQ + safety interlocks + remote operation": (100, 160, 300, 1),
         "Own engine/reheat controller (software, drivers, HIL bench)": (200, 330, 650, 1), "Module prototype fabrication x3 (rolling, welding, laser parts)": (110, 190, 360, 1), "Gate A campaign, 12-20 test days incl. data reduction": (160, 260, 520, 2), "Redesign after Gate A (1-2 loops)": (80, 200, 520, 2),
         "Gate B stepped rating on sacrificial engine + wheel identification": (80, 150, 320, 3), "Back-to-back dry thrust Reynolds test (0.64 bar vs ambient)": (30, 50, 110, 2), "Flight-weight module build + proof (ground reheat x20)": (120, 200, 380, 4), "Reports, deck inputs, reviews": (50, 80, 160, 4)}
cap = 3*20*0.75; rng = np.random.default_rng(2); N = 6000; H = np.zeros((N, len(tasks)))
for j, (k, (a_, m_, b_, ph)) in enumerate(tasks.items()): H[:, j] = rng.triangular(a_, m_, b_, N)
common = np.exp(rng.normal(0, 0.25, N)); H = H*common[:, None]       # correlated estimate error (all tasks run long together)
Htot = H.sum(1); weeks = Htot/cap; lead = rng.triangular(6, 10, 18, N)          # procurement lead time in weeks, overlapped for the first 10 weeks
months = (weeks+np.maximum(lead-10, 0)+4)/4.345                                   # +4 weeks for test-site and permitting
matc = np.array([sum(q*c for _, _, q, c, _ in bom)]*N)*rng.triangular(0.85, 1.0, 1.7, N)+Htot*0.0
travel = rng.triangular(1500, 3500, 8000, N); cost = matc+travel+rng.triangular(1000, 3000, 9000, N)       # + insurance/ range fees ESTIMATE
out["schedule"] = dict(hours_P10=float(np.percentile(Htot, 10)), hours_P50=float(np.percentile(Htot, 50)), hours_P90=float(np.percentile(Htot, 90)), weeks_P50=float(np.percentile(weeks, 50)), months_P10=float(np.percentile(months, 10)), months_P50=float(np.percentile(months, 50)), months_P90=float(np.percentile(months, 90)),
    cost_P10=float(np.percentile(cost, 10)), cost_P50=float(np.percentile(cost, 50)), cost_P90=float(np.percentile(cost, 90)), capacity_h_per_week=cap, gateA_decision_month_P50=float(np.percentile((H[:, :8].sum(1)/cap+8)/4.345, 50)), gateA_stock_ecu_month_P50=float(np.percentile(((H[:, [0,1,2,3,5,6]].sum(1))/cap+max(10,0)+4)/4.345, 50)),
    tasks={k: dict(P50=float(np.percentile(H[:, j], 50)), mode=v[1]) for j, (k, v) in enumerate(tasks.items())})
f, ax = plt.subplots(1, 2, figsize=(9.2, 3.4)); xs = np.sort(months); ax[0].plot(xs, np.arange(N)/N*100, color=BL, lw=2); ax[0].set_xlabel("Months to Gate A+B complete (3 x 20 h/week, productivity 0.75)"); ax[0].set_ylabel("Cumulative probability (%)")
for q, ls in ((10, ":"), (50, "-"), (90, ":")): ax[0].axvline(np.percentile(months, q), color=MU, ls=ls, lw=0.8)
xs = np.sort(cost); ax[1].plot(xs/1e3, np.arange(N)/N*100, color=AM, lw=2); ax[1].set_xlabel("Programme cost, de-risk + flight module ($k)"); [ax[1].axvline(np.percentile(cost, q)/1e3, color=MU, ls=ls, lw=0.8) for q, ls in ((10, ":"), (50, "-"), (90, ":"))]
f.text(0.01, 0.005, "Triangular hours per task (ASSUMED, no historical data); prices ESTIMATE except Loadstar and LabJack. Excludes the flight airframe. Source: abm/rig_cost.py.", fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(FIG, "figR2_cost.png"), dpi=170); plt.close(f)
json.dump(out, open(os.path.join(HERE, "out", "rig.json"), "w"), indent=1, default=float); print(json.dumps({k: out[k] for k in ("plate", "pipe", "containment", "bom_total_usd", "schedule")}, indent=0, default=float)[:2600])
