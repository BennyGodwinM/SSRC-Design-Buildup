"""Figures for the ABM report: tornado, thermal, efficiency, stability map, sweep, chemistry."""
import json, math, os, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from burner import *
import thermal as TH
from abm_sweep import _gas
HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "figs")
BL, AM, TE, CO, VI, INK, MU = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.grid": True, "grid.color": "#E3E5E9", "axes.edgecolor": MU})
def save(f, n, foot): f.text(0.01, 0.005, foot, fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(FIG, n), dpi=170); plt.close(f)
FN = json.load(open(os.path.join(HERE, "out", "final.json"))); SW = json.load(open(os.path.join(HERE, "out", "sweep.json")))
# T1 tornado
tor = FN["tornado"]; base = FN["base"]["joint"]; names = sorted(tor, key=lambda k: -abs(tor[k][0]-tor[k][1])); f, a = plt.subplots(figsize=(7.4, 3.9))
for i, n in enumerate(names):
    lo, hi = tor[n]; a.barh(i, lo-base, left=base, color=CO, height=0.55); a.barh(i, hi-base, left=base, color=BL, height=0.55)
a.axvline(base, color=INK, lw=1); a.set_yticks(range(len(names))); a.set_yticklabels(names, fontsize=7); a.invert_yaxis(); a.set_xlabel("Joint probability (stable flame, wall <= 1400 K, dash, MTOW <= 25 kg)"); a.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=CO), plt.Rectangle((0, 0), 1, 1, color=BL)], labels=["first value in label", "second value"], loc="lower right", fontsize=7)
save(f, "figA1_tornado.png", "ABM-1 baseline joint %.2f (MC n=240; tornado n=120 per bar, so +/-0.03 noise). Wake-factor prior and mass sd 1.2 kg are ASSUMED. Source: abm/final.py." % base)
# T2 thermal: wall temperature histories at the hottest station
def hist(cfg, D, L, w, **kw):
    TH.D = D; TH.A = math.pi/4*D*D; TH.GMASS = MD/TH.A; TH.L = L; TH.gas_T = (lambda x, eta: TH.TT5+w*(_gas(x, eta)-TH.TT5))
    try: x, pk, h = TH.run(cfg, 1, ret_hist=True, **kw)
    finally: TH.gas_T = _gas
    return x, pk, h
f, ax = plt.subplots(1, 2, figsize=(9.4, 3.6))
cases = (("M5 as specified: D 97, 0.5 mm, 2 % film, 18 s", dict(t=0.5, bleed=0.02, Tc=466), 0.097, 0.50, 1.0, dict(t_burn=18.0), CO), ("same, no film", dict(t=0.5), 0.097, 0.50, 1.0, dict(t_burn=18.0), AM), ("ABM-1: D 127, L 0.40, 0.5 mm, w 0.7, 15 s", dict(t=0.5), 0.127, 0.40, 0.7, dict(t_burn=15.0), BL), ("ABM-1 hot case (eta 1, h x1.25, eps 0.18)", dict(t=0.5), 0.127, 0.40, 0.7, dict(t_burn=15.0, eta_b=1.0, hmul=1.25, eps_g=0.18), VI))
for lab, cfg, D, L, w, kw, c in cases:
    x, pk, h = hist(cfg, D, L, w, **kw); ts = [t for t, _ in h]; Tm = [Tw.max() for _, Tw in h]; ax[0].plot(ts, Tm, color=c, lw=2, label=lab); ax[1].plot(x/L, pk, color=c, lw=2)
ax[0].axhline(1300, color=INK, ls="--", lw=0.8); ax[0].text(0.3, 1310, "IN625 nominal limit 1300 K", fontsize=6.5); ax[0].axhline(1563, color=CO, ls=":", lw=0.8); ax[0].text(0.3, 1570, "solidus 1563 K", fontsize=6.5, color=CO)
ax[0].set_xlabel("Time from light (s)"); ax[0].set_ylabel("Hottest liner station (K)"); ax[0].legend(fontsize=6.3, loc="lower right"); ax[1].set_xlabel("Position along burner / length"); ax[1].set_ylabel("Peak wall temperature (K)")
save(f, "figA2_thermal.png", "Lumped wall with Stollery-type film (method 1); entrainment film (method 2) differs by < 5 K. h from Dittus-Boelter, gas emissivity 0.12 (0.18 hot). Source: abm/thermal.py, final.py.")
# T3 efficiency vs L, D; NASA points
f, ax = plt.subplots(1, 2, figsize=(9.4, 3.5)); Ls = np.linspace(0.15, 0.7, 24)
for D, c in ((0.097, CO), (0.127, BL)):
    for d32, ls in ((20e-6, ":"), (35e-6, "-"), (60e-6, "--")): ax[0].plot(Ls, [eta_A(D, L, d32, 1216.0, 0.30)[0] for L in Ls], color=c, ls=ls, lw=1.6, label=f"D {D*1e3:.0f} mm, d32 {d32*1e6:.0f} um")
    ax[0].plot(Ls, [eta_B(D, L, 1216.0, 0.30)[0] for L in Ls], color=c, lw=0.8, alpha=0.6)
ax[0].axhline(0.72, color=INK, ls="--", lw=0.8); ax[0].text(0.16, 0.73, "Gate A go 0.72", fontsize=6.5); ax[0].set_xlabel("Burner length L (m)"); ax[0].set_ylabel("Combustion efficiency"); ax[0].legend(fontsize=5.8, ncol=2, loc="lower right"); ax[0].set_ylim(0.2, 1.02)
Tn = np.array([920, 1090, 1255]); en = np.array([0.88, 0.97, 1.00]); Tl = np.linspace(900, 1300, 40); ax[1].plot(Tn, en, "o", color=INK, label="NASA TN D-7212 Fig 11a (read off the plot, +/-0.02)"); ax[1].plot(Tl, 1-np.exp(-6.1e-3/(2.9e-3*(920/Tl)**2.6)), color=BL, lw=2, label="method B fit tau_c = 2.9 ms (920/T)^2.6")
ax[1].set_xlabel("Inlet total temperature (K)"); ax[1].set_ylabel("Efficiency at f/a 0.03, L 0.92 m, 150 m/s"); ax[1].legend(fontsize=6.3); ax[1].set_ylim(0.8, 1.02)
save(f, "figA3_efficiency.png", "Method A = Rosin-Rammler spray evaporation x flame spread; method B = NASA-calibrated first-order burnout (thin lines). d32 = Sauter mean diameter (ASSUMED 35 um for plain orifices). Source: abm/burner.py.")
# T4 stability map
f, ax = plt.subplots(1, 2, figsize=(9.4, 3.5)); dgs = np.linspace(0.006, 0.026, 21)
for D, c in ((0.097, CO), (0.110, AM), (0.127, BL), (0.140, TE)):
    fl = flow(D, 0.30, 1216.0); lo = [min(phi_lbo_psr(d, fl["u_lip"], 1216.0, 3.64)[0], 1.1) for d in dgs]; mid = [min(phi_lbo_psr(d, fl["u_lip"], 1216.0, 1.2)[0], 1.1) for d in dgs]
    ax[0].plot(dgs*1e3, lo, color=c, lw=2, label=f"D {D*1e3:.0f} mm (lip {fl['u_lip']:.0f} m/s), k 3.6"); ax[0].plot(dgs*1e3, mid, color=c, lw=1, ls="--")
ax[0].axhline(0.79, color=INK, ls="--", lw=0.8); ax[0].text(6.2, 0.80, "lowest operating phi 0.79", fontsize=6.5); ax[0].axhline(0.944, color=CO, ls=":", lw=0.8); ax[0].text(6.2, 0.955, "full reheat phi 0.944", fontsize=6.5, color=CO); ax[0].set_ylim(0.4, 1.12)
ax[0].set_xlabel("V-gutter width (mm)"); ax[0].set_ylabel("Predicted lean-blowout phi (total)"); ax[0].legend(fontsize=6); ax[0].set_title("solid k = 3.6 (optimistic), dashed k = 1.2; k <= 0.6 does not hold at any width", fontsize=7)
CC = json.load(open(os.path.join(HERE, "out", "chemC.json"))); phis = PHI
for T, c in zip((1050, 1131, 1216, 1300), (CO, AM, BL, TE)):
    d = CC["tau_ext_ms"][str(T)]; ys = [d.get(f"{p:.3f}") for p in phis]; ax[1].semilogy([p for p, y in zip(phis, ys) if y], [y for y in ys if y], "o-", color=c, label=f"{T} K, ignition delay {CC['tau_ign_ms'][str(T)]:.2f} ms")
ax[1].set_xlabel("Total equivalence ratio"); ax[1].set_ylabel("PSR extinction time (ms)"); ax[1].legend(fontsize=6.5)
save(f, "figA4_stability.png", "Longwell PSR (Cantera, n-dodecane Reitz mechanism, vitiated gas, 1.06 bar) with wake time k d/U_lip; k bracket from NASA TN D-7212 blowout points (0.2-3.6). Source: abm/chemC.py, stability.py.")
# T5 sweep scatter
f, a = plt.subplots(figsize=(6.6, 3.8)); col = {"sink": CO, "sink_w": BL, "jacket": TE}
for r in SW:
    a.scatter(r["net"], r["joint_9km"], s=16+r["D"]*400, color=col[r["liner"]], alpha=0.75, marker="o" if r["atom"] == "plain" else "^")
a.set_xlabel("Module net mass incl. relight (kg)"); a.set_ylabel("Joint (stable x dash x MTOW<=25 kg)"); a.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=c, label=n) for n, c in col.items()], fontsize=7)
save(f, "figA5_sweep.png", "Sweep of D 97/110/127 mm, gutter 10/14 mm, liner concept, atomiser (L 0.5 m). Marker size grows with D. Source: abm/sweep.py.")
print("figs ok")
