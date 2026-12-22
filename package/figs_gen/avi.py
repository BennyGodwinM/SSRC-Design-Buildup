"""Avionics figures (section 14): servo torque margin, power and energy budget, link budget, harness. Data: avionics_f/out/*.json (PR #78) and datasheet constants from avionics_f/PARTS.md."""
import math
import numpy as np
from ._style import *
from lib import facts
LV = "avi:avionics_f/out/levers.json"; FP = "avi:avionics_f/out/fpv.json"
# datasheet / listing peak torques, N m (avionics_f/PARTS.md): HV70 65 kg cm at 12 V; Volz DA 15-N 0.6 N m; Volz DA 26 5.0 N m
HV70, DA15, DA26 = 65*0.0980665, 0.60, 5.0
# wing-panel hinge-moment model (avionics_f/src/model.py PANELS): 7.3 N m per side at 5 deg and 52.2 kPa, shares inboard 0.8455 / outboard 0.1545
K_PANEL = 7.3/5/52.2; SH_IN, SH_OUT = 0.8455, 0.1545; SF = 1.25

def make(which):
    style(); return globals()["_" + which]()

def _servo():
    req = facts.js(LV)["req"]; fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.8))
    q = np.linspace(0, 65, 60)
    a.plot(q, SF*K_PANEL*SH_IN*3.0*q, color=BL, lw=2, label="inboard elevon, 3° (×1.25)"); a.plot(q, SF*K_PANEL*SH_OUT*3.0*q, color=AM, lw=2, label="outboard elevon, 3° (×1.25)")
    a.axhline(HV70, color=BL, ls="--", lw=1); a.text(1, HV70+0.1, "9imod HV70 peak 6.4 N·m (listing)", fontsize=7, color=BL); a.axhline(DA15, color=AM, ls="--", lw=1); a.text(1, DA15+0.1, "Volz DA 15-N peak 0.60 N·m", fontsize=7, color=AM)
    a.axvline(52.2, color=MU, lw=1); a.text(52.8, 0.3, "M1.1, 4 km (52 kPa)", fontsize=7, color=MU, rotation=90)
    a.set_xlabel("dynamic pressure q, kPa  (1 kPa = 20.9 psf)"); a.set_ylabel("hinge torque per servo, N·m  (×0.738 = lbf·ft)"); a.legend(frameon=False, fontsize=7, loc="center left"); a.set_title("Hinge torque H = k q δ against servo capability", fontsize=9, color=MU)
    names = ["Canard\n(6° limit)", "Inboard\nelevon", "Outboard\nelevon"]; need = [req["canard"], req["elevon_in"], req["elevon_out"]]; have = [HV70, HV70, DA15]; x = np.arange(3); w = 0.36
    b.bar(x-w/2, need, w, color=CO, label="required (incl. 1.25 factor)"); b.bar(x+w/2, have, w, color=TE, label="servo peak")
    for i in range(3): b.text(x[i], max(need[i], have[i])+0.12, f"margin {have[i]/need[i]:.2f}×", ha="center", fontsize=8, color=TX)
    b.set_xticks(x); b.set_xticklabels(names, fontsize=8); b.set_ylabel("torque, N·m"); b.legend(frameon=False, fontsize=8); b.grid(axis="x", visible=False); b.set_title("Torque margin at the worst case", fontsize=9, color=MU)
    fig.tight_layout(); return save(fig, "avi_servo")

def _power():
    L = facts.js(LV); e = L["energy"]; fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.6), gridspec_kw={"width_ratios": [1, 1.2]})
    parts = [("HV70 servos (4)", e["servo_hv70_W"], BL), ("DA 15-N servos (2)", e["servo_da15_W"], AM), ("Logic, FC, GNSS, RX, FPV, FTS", e["logic_W"], TE)]; bot = 0
    for n, v, c in parts: a.bar(0, v, bottom=bot, color=c, label=f"{n}: {v:.1f} W"); bot += v
    a.bar(1, e["P_pk"], color=CO, label=f"peak (stall-weighted): {e['P_pk']:.0f} W"); a.text(0, bot+2, f"{bot:.1f} W", ha="center", fontsize=8); a.text(1, e["P_pk"]+2, f"{e['P_pk']:.0f} W", ha="center", fontsize=8)
    a.set_xticks([0, 1]); a.set_xticklabels(["average", "peak"]); a.set_ylabel("electrical power, W"); a.legend(frameon=False, fontsize=7, loc="upper left"); a.grid(axis="x", visible=False); a.set_ylim(0, e["P_pk"]*1.35); a.set_title("Power budget", fontsize=9, color=MU)
    # pack energy: need vs candidates (P42A from levers.json; 35E and P28A from avionics_f/HANDOFF.md)
    c = [("P28A 2.8 Ah\n(HANDOFF)", 27.2), ("Samsung 35E\n(HANDOFF)", 33.0), ("P42A 3S1P\nusable", L["packs"]["(3, 1)"]["Wh_use"])]
    b.bar(range(3), [x[1] for x in c], color=[MU, MU, TE]); b.set_xticks(range(3)); b.set_xticklabels([x[0] for x in c], fontsize=8)
    b.axhline(L["E_need"], color=CO, ls="--"); b.text(-0.4, L["E_need"]+0.8, f"need {L['E_need']:.1f} Wh = {e['P_avg']:.0f} W × {L['T_flight_h']*60:.0f} min × 1.5", fontsize=8, color=CO)
    b.axhline(L["E_flight"], color=AM, ls=":"); b.text(-0.4, L["E_flight"]+0.8, f"flight use {L['E_flight']:.1f} Wh", fontsize=8, color=AM)
    for i, x in enumerate(c): b.text(i, x[1]+0.6, f"{x[1]:.1f}", ha="center", fontsize=8)
    b.set_ylabel("energy per pack, Wh"); b.grid(axis="x", visible=False); b.set_title("Pack energy against need (one pack carries the full load)", fontsize=9, color=MU); fig.tight_layout(); return save(fig, "avi_power")

def _link():
    f = facts.js(FP); d = np.logspace(0, math.log10(25), 80); ref, der = f["ref_km"], f["derate_dB"]; m = 20*np.log10(ref/d) - der
    fig, ax = plt.subplots(figsize=(7.2, 3.5)); ax.semilogx(d, m, color=BL, lw=2, label="margin = 20 log(15 km / d) − 10 dB derate")
    for r in f["link"]: ax.plot([r["d_km"]], [r["margin_dB"]], "o", color=AM); ax.annotate(r["case"].split("(")[0].strip()[:34], (r["d_km"], r["margin_dB"]), (r["d_km"]*1.07, r["margin_dB"]+1.2), fontsize=7, color=TX)
    ax.axhline(0, color=MU, lw=1); ax.axhline(10, color=CO, ls="--"); ax.text(1.05, 10.8, "BT-10 pass: ≥ 10 dB margin at 11 km", fontsize=8, color=CO); ax.axvline(11.0, color=CO, ls=":", lw=1)
    ax.set_xlabel("slant range, km  (1 km = 0.62 mi)"); ax.set_ylabel("link margin, dB"); ax.legend(frameon=False, fontsize=8); ax.set_xticks([1, 2, 5, 10, 20]); ax.set_xticklabels(["1", "2", "5", "10", "20"]); return save(fig, "avi_link")

def _harness():
    h = facts.js(LV)["harness"]["rows"]; h = sorted(h, key=lambda r: r["kg"]); fig, ax = plt.subplots(figsize=(7.4, 4.6))
    ax.barh(range(len(h)), [r["kg"]*1000 for r in h], color=BL); ax.set_yticks(range(len(h))); ax.set_yticklabels([f"{r['id']} {r['to'][:34]}" for r in h], fontsize=7); ax.grid(axis="y", visible=False)
    ax.set_xlabel("run mass, g  (incl. 20 % for splices and sleeving)"); tot = facts.js(LV)["harness"]; ax.set_title("Harness bottom-up: wire %.0f g, coax %.0f g, connectors %.0f g, sleeve %.0f g" % (tot["wire_kg"]*1e3, tot["coax_kg"]*1e3, tot["conn_kg"]*1e3, tot["sleeve_kg"]*1e3), fontsize=9, color=MU); return save(fig, "avi_harness")

# ================= Rev G additions (data: avionics_f/G0_package_dims.json, gear_f/gear_fairings_G0.json, cad_input.json; hand-typed numbers labelled) =================
PK = "avi:avionics_f/G0_package_dims.json"; GF = "gear:gear_f/gear_fairings_G0.json"; GC = "gear:gear_f/cad_input.json"

def _ctrl():
    """Engine-controller mass rows C1..C7 and the links/battery savings, hand-typed from avionics_f/G0_AVIONICS.md section 1 (all ASSUMED COTS-class)."""
    rows = [("C1 controller boards", 0.100), ("C2 stock ECU removed", -0.100), ("C3 reheat pump + valves", 0.135), ("C4 igniters + exciter", 0.060), ("C5 nozzle actuator", 0.115), ("C6 sensors + comparator", 0.045), ("C7 high-temp wiring", 0.040),
            ("L1 15 km link kit (vs 20 km)", -0.150), ("E1 engine pack P28A", -0.096)]
    fig, ax = plt.subplots(figsize=(7.6, 3.8)); y = np.arange(len(rows))[::-1]
    ax.barh(y, [r[1] * 1000 for r in rows], color=[CO if r[1] > 0 else TE for r in rows]); ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    for yy, r in zip(y, rows): ax.text(r[1] * 1000 + (4 if r[1] > 0 else -4), yy, f"{r[1]*1000:+.0f} g", va="center", ha="left" if r[1] > 0 else "right", fontsize=8)
    ax.axvline(0, color=TX, lw=.8); ax.set_xlim(-230, 200); ax.set_xlabel("mass change, g  (engine control subtotal +395 g, booked 300 g, net −151 g)"); ax.grid(axis="y", visible=False)
    ax.set_title("Rev G.0 avionics and engine-control deltas (G0_AVIONICS.md, ASSUMED masses)", fontsize=9, color=MU); return save(fig, "avi_ctrl")

def _hilink():
    """Link margin against slant range at the Rev G racetrack. Anchor margins hand-typed from avionics_f/G0_AVIONICS.md (15 km: ELRS 900 +32 dB, O4 + 14 dBi patch +5 dB after derate) and HIGH_ALT_LINKS.md (20 km free space: ELRS 900 +30 dB, O4 stock -3.7 dB, O4 + patch +7 dB before derate, 1.3 GHz +11 dB). Range scaling is the free-space 20 log d law."""
    d = np.logspace(0, math.log10(25), 80); fig, ax = plt.subplots(figsize=(7.6, 3.8))
    for lab, d0, m0, c in (("ELRS 900 MHz 1 W (+32 dB at 15 km)", 15, 32, BL), ("O4 + 14 dBi tracker patch (+5 dB at 15 km, after derate)", 15, 5, TE), ("O4 stock ground antenna (−1 dB at 15 km)", 15, -1, CO)):
        ax.semilogx(d, m0 + 20 * np.log10(d0 / d), color=c, lw=2, label=lab)
    ax.axvline(15, color=MU, ls=":"); ax.text(15.5, 28, "racetrack\n15 km", fontsize=7, color=MU); ax.axvline(20, color=MU, ls=":"); ax.text(20.6, 10, "20 km\nslant", fontsize=7, color=MU)
    ax.axhline(0, color=TX, lw=.8); ax.axhline(10, color=AM, ls="--"); ax.text(1.05, 10.8, "10 dB design margin", fontsize=7, color=AM)
    ax.set_xlabel("slant range, km  (1 km = 0.62 mi)"); ax.set_ylabel("link margin, dB"); ax.set_xticks([1, 2, 5, 10, 20]); ax.set_xticklabels(["1", "2", "5", "10", "20"]); ax.set_ylim(-15, 60); ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.set_title("Rev G links at 8 to 9 km altitude (free-space law anchored to G0 numbers)", fontsize=9, color=MU); return save(fig, "avi_hilink")

def _servo28():
    """Servo margins when the 28 kPa cap holds, using the same linear hinge-moment model as _servo (derived here, ASSUMED linear in q; no new servo test)."""
    req = facts.js(LV)["req"]; q = np.linspace(0, 65, 60); fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.8), gridspec_kw={"width_ratios": [1.25, 1]})
    a.plot(q, SF*K_PANEL*SH_OUT*3.0*q, color=AM, lw=2, label="outboard elevon, 3° (×1.25)"); a.plot(q, SF*K_PANEL*SH_IN*3.0*q, color=BL, lw=2, label="inboard elevon, 3° (×1.25)")
    a.axhline(DA15, color=AM, ls="--", lw=1); a.text(1, DA15 + .1, "Volz DA 15-N peak 0.60 N·m", fontsize=7, color=AM); a.axhline(HV70, color=BL, ls="--", lw=1); a.text(1, HV70 + .1, "9imod HV70 peak 6.4 N·m", fontsize=7, color=BL)
    a.axvline(28, color=CO, ls="--"); a.text(28.8, 3.0, "Rev G cap 28 kPa", fontsize=7, color=CO, rotation=90); a.axvline(52.2, color=MU, ls=":"); a.text(52.9, 3.0, "F.2 case 52 kPa", fontsize=7, color=MU, rotation=90)
    a.set_xlabel("dynamic pressure q, kPa"); a.set_ylabel("hinge torque per servo, N·m"); a.legend(frameon=False, fontsize=7, loc="center left"); a.set_title("Hinge torque H = k q δ", fontsize=9, color=MU)
    t28 = {"Outboard": SF*K_PANEL*SH_OUT*3.0*28, "Inboard": SF*K_PANEL*SH_IN*3.0*28}; t52 = {"Outboard": req["elevon_out"], "Inboard": req["elevon_in"]}; hv = {"Outboard": DA15, "Inboard": HV70}; x = np.arange(2); w = .27
    b.bar(x - w, [t52[k] for k in t28], w, color=MU, label="at F.2 q (avionics output)"); b.bar(x, [t28[k] for k in t28], w, color=CO, label="at 28 kPa (derived)"); b.bar(x + w, [hv[k] for k in t28], w, color=TE, label="servo peak")
    for i, k in enumerate(t28): b.text(i, max(t52[k], hv[k]) + .12, f"margin {hv[k]/t52[k]:.2f} → {hv[k]/t28[k]:.2f}", ha="center", fontsize=8)
    b.set_xticks(x); b.set_xticklabels(list(t28)); b.set_ylabel("torque, N·m"); b.legend(frameon=False, fontsize=7, loc="upper left"); b.grid(axis="x", visible=False); b.set_ylim(0, 8); b.set_title("Margin before and after the cap", fontsize=9, color=MU)
    fig.tight_layout(); return save(fig, "avi_servo28")

def _pkg():
    """Side view of the G.0 packaging options along the body: duct, pod A', swell B', gear fairings and nose gear (G0_package_dims.json, gear_fairings_G0.json). Lengths mm along x from the nose."""
    from matplotlib.patches import Polygon, Rectangle
    P = facts.js(PK); g = facts.js(GF); n = P["nose_gear_sharing"]; A = n["optionA_prime_ventral_pod"]; B = n["optionB_prime_swell"]; m = g["main_fairing_each_side"]
    fig, ax = plt.subplots(figsize=(9.6, 3.6)); xs = np.linspace(0, 2500, 200); r = np.interp(xs, [0, 80, 400, 1670, 2500], [30, 40.6, 97, 100.8, 89])
    ax.fill_between(xs, -r, r, color="#E9ECF1", zorder=0); ax.plot(xs, r, color=MU, lw=1); ax.plot(xs, -r, color=MU, lw=1)
    xa = [A["x_start"], A["gear_section_x"][0], A["gear_section_x"][1], A["avionics_section_x"][1], A["x_end"]]
    ax.add_patch(Polygon([(xa[0], -np.interp(xa[0], xs, r)), (xa[1], -np.interp(xa[1], xs, r) - 35), (xa[2], -np.interp(xa[2], xs, r) - 35), (xa[2], -np.interp(xa[2], xs, r) - 26), (xa[3], -np.interp(xa[3], xs, r) - 26), (xa[4], -np.interp(xa[4], xs, r))], color=BL, alpha=.55, label="Option A' ventral pod (gear 35 mm deep, avionics 26 mm)"))
    xb = [B["x_start"], B["plateau_start"], B["plateau_end"], B["x_end"]]; ax.plot(xb, [np.interp(xb[0], xs, r), np.interp(xb[1], xs, r) + B["delta_r_peak"], np.interp(xb[2], xs, r) + B["delta_r_peak"], np.interp(xb[3], xs, r)], color=AM, lw=2, label="Option B' swell (+30 mm peak)")
    x0, x1, x2, x3 = m["x_start"] * 1000, m["x_plateau_start"] * 1000, m["x_plateau_end"] * 1000, m["x_end"] * 1000; rm = np.interp(x1, xs, r)
    ax.add_patch(Polygon([(x0, -np.interp(x0, xs, r)), (x1, -rm - 40), (x2, -rm - 40), (x3, -np.interp(x3, xs, r))], color=TE, alpha=.6, label="main gear fairing, 5:1 ramps (751 mm)"))
    ax.add_patch(Rectangle((1670 - 40, -330), 80, 4, color=TX)); ax.plot([1670, 1670], [-60, -330], color=TX, lw=1.5)
    ax.plot([450, 450], [-50, -330], color=TX, lw=1.5); ax.text(300, -345, "nose gear x 0.45 m", fontsize=7); ax.text(1480, -345, "main gear x 1.67 m", fontsize=7)
    ax.axvspan(1850, 2500, color=CO, alpha=.12); ax.text(1900, 60, "hot module\nno avionics aft of 1.80 m", fontsize=7, color=CO)
    ax.axhline(-330, color=MU, lw=.8, ls=":"); ax.set_xlim(0, 2500); ax.set_ylim(-360, 150); ax.set_aspect(1.4); ax.set_xlabel("x aft of nose tip, mm  (25.4 mm = 1 in)"); ax.set_ylabel("z, mm"); ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1); ax.set_title("G.0 packaging: body radius, avionics options and gear fairings (z scale stretched)", fontsize=9, color=MU)
    return save(fig, "avi_pkg")

def _fair():
    """Main-gear blister ramp trade from gear_fairings_G0.json: screening drag and door mass against ramp ratio. The drag is a Sears-Haack plus flat-plate screening LOWER BOUND (the source warns CFD gave about +1,700 N for a 1.3:1 ramp)."""
    a = facts.js(GF)["alternatives"]["L82_ramp_1p3_to_6"]; ks = sorted(a, key=lambda k: float(k.split("ramp ")[1].split(":")[0])); rr = [float(k.split("ramp ")[1].split(":")[0]) for k in ks]
    fig, ax = plt.subplots(figsize=(7.4, 3.6)); ax.plot(rr, [a[k]["D3_N_screening"] for k in ks], "-o", color=CO, label="screening drag at the dash, N (lower bound)"); ax.set_xlabel("fore and aft ramp ratio (length : depth)"); ax.set_ylabel("screening drag, N  (×0.225 = lbf)", color=CO)
    c = ax.twinx(); c.plot(rr, [a[k]["doors_kg"] * 1000 for k in ks], "-s", color=BL, label="door mass, g"); c.set_ylabel("door mass, g", color=BL); c.grid(False); c.spines["right"].set_visible(True)
    for r_, k in zip(rr, ks): ax.text(r_, a[k]["D3_N_screening"] + 0.7, f"{a[k]['length']*1000:.0f} mm", fontsize=7, ha="center")
    ax.set_title("Main-gear blister: longer ramps cut screening drag but flatten out at 5:1", fontsize=9, color=MU); ax.set_ylim(20, 40); h1, l1 = ax.get_legend_handles_labels(); h2, l2 = c.get_legend_handles_labels(); ax.legend(h1 + h2, l1 + l2, frameon=False, fontsize=7, loc="upper right"); return save(fig, "avi_fair")
