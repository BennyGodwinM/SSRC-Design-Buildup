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
