"""Outer-envelope study for ABM-1 in the Rev G.0 tail (CAD finding): skin radius from two published CAD points (r 72.6 mm at x 2.05 m, 51.5 mm at x 2.45 m, linear, extrapolated), engine exit x 1.85 m, fuselage end 2.50 m.
Required skin radius = liner radius + 0.5 liner + insulation + 0.2 shield + gap.  Mach profile with area change and heat addition (Shapiro influence coefficients, gamma 1.30).  -> out/envelope.json, out/envelope_profiles.csv, figs/figE1.png"""
import json, math, csv, os
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from burner import *
from abm_sweep import _gas
import thermal as TH
FIG = os.path.join(HERE, "figs"); BL, AM, TE, CO, VI, INK, MU = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.grid": True, "grid.color": "#E3E5E9", "axes.edgecolor": MU})
X0, XEND = 1.85, 2.50
def r_skin(x): return 72.6+(51.5-72.6)*(x-2.05)/0.40          # mm, linear, extrapolated both ends (ASSUMED between and beyond the two CAD points)
D0 = 104.0                                                       # gas-path ID at the engine flange (ASSUMED: published tail pipe OD about 107 mm; wall and cone unknown)
def profile(Dg, L_const, De, Lb, Ln=0.12, Ld=0.10, Dthr=91.5):
    s = np.linspace(0, Ld+Lb+Ln, 400); D = np.zeros_like(s)
    for i, v in enumerate(s):
        if v <= Ld: D[i] = D0+(Dg-D0)*v/Ld
        elif v <= Ld+L_const: D[i] = Dg
        elif v <= Ld+Lb: D[i] = Dg+(De-Dg)*(v-Ld-L_const)/(Lb-L_const)
        else: D[i] = De+(Dthr-De)*(v-Ld-Lb)/Ln
    return s, D
def mach(s, D, Ld, Lb, Tt5=1216.0, Tt7=2000.0, eta=0.85, M0=None, g=1.30):
    # integrate from the gutter plane; Tt rises with burnout
    xb = s-Ld; i0 = int(np.searchsorted(s, Ld)); A = math.pi/4*(D/1e3)**2; M = mach_from_D(D[i0]/1e3, 1131.0, 0.03); out = np.full_like(s, np.nan); out[i0] = M
    Tt = lambda x: Tt5+(Tt7-Tt5)*eta*(1-math.exp(-max(x, 0)/0.10))
    for i in range(i0+1, len(s)):
        dA = (A[i]-A[i-1])/A[i-1]; dT = (Tt(xb[i])-Tt(xb[i-1]))/Tt(xb[i-1]); M2 = M*M
        dM2 = M2*((1+(g-1)/2*M2)/(1-M2))*(-2*dA+(1+g*M2)*dT)
        M2n = M2+dM2
        if M2n >= 0.98 or not np.isfinite(M2n): out[i:] = 1.0; return out
        M = math.sqrt(max(M2n, 1e-4)); out[i] = M
    return out
INS_GAP = {"booked: 6 mm fibre + 0.2 shield + 15 mm gap": 6+0.2+15, "hybrid 4 mm fibre + 2 mm aerogel + 0.2 + 5 mm gap": 6+0.2+5, "hybrid + 3 mm gap (skin touching blanket tolerance)": 6+0.2+3}
variants = {"A as booked: D 127 const, L 0.40": (127, 0.40, 127, 0.40), "B D 127 for 0.15 m then taper to 100": (127, 0.15, 100, 0.40), "C D 115 for 0.15 m then taper to 100": (115, 0.15, 100, 0.40), "D D 110 for 0.10 m then taper to 95, L 0.35": (110, 0.10, 95, 0.35), "E D 100 constant, L 0.35": (100, 0.35, 100, 0.35)}
res = {}; prof = {}
for vn, (Dg, Lc, De, Lb) in variants.items():
    s, D = profile(Dg, Lc, De, Lb); Mx = mach(s, D, 0.10, Lb); xs = X0+s
    row = dict(Dg=Dg, De=De, Lb=Lb, L_total_m=float(s[-1]), x_end_m=float(xs[-1]), M_burner_exit=float(np.nanmax(Mx[:len(s)-int(0.12/s[-1]*len(s))])), choked=bool(np.any(Mx >= 0.98)))
    for gn, ig in INS_GAP.items():
        req = D/2+0.5+np.where(s <= 0.10+Lb, ig, 3.0); marg = r_skin(xs)-req; row[gn] = dict(worst_margin_mm=float(marg.min()), x_worst_m=float(xs[marg.argmin()]), req_at_gutter_mm=float(req[int(0.10/s[-1]*len(s))+1]), req_at_burner_exit_mm=float(req[int((0.10+Lb)/s[-1]*len(s))]), req_nozzle_exit_mm=float(req[-1]), skin_at_nozzle_exit_mm=float(r_skin(xs[-1])))
    # flame-hold with the gutter diameter, wall temperature with mean D
    fl = flow(Dg/1e3, 0.30, 1216.0); kc = 0.0
    lo, hi = 0.03, 30.0
    for _ in range(40):
        mid = (lo*hi)**0.5
        if phi_lbo_psr(0.026, fl["u_lip"], 1216.0, mid)[0] <= 0.79*1.4: hi = mid
        else: lo = mid
    row["k_crit_26mm_staged"] = hi; row["u_lip"] = fl["u_lip"]
    Dm = float(np.mean(D[(s > 0.10) & (s < 0.10+Lb)]))/1e3; TH.D = Dm; TH.A = math.pi/4*Dm**2; TH.GMASS = MD/TH.A; TH.L = Lb
    TH.gas_T = (lambda x, eta: TH.TT5+0.6*(_gas(x, eta)-TH.TT5))
    try: row["wall_nom_K"] = float(TH.run(dict(t=0.5), 1, t_burn=15.0)[1].max()); row["wall_hot_K"] = float(TH.run(dict(t=0.5), 1, t_burn=15.0, eta_b=1.0, hmul=1.25, eps_g=0.18)[1].max())
    finally: TH.gas_T = _gas
    res[vn] = row; prof[vn] = (xs, D, Mx)
json.dump(res, open(os.path.join(HERE, "out", "envelope.json"), "w"), indent=1, default=float)
with open(os.path.join(HERE, "out", "envelope_profiles.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["variant", "x_m", "liner_ID_mm", "skin_r_available_mm", "req_r_hybrid_5mm_gap_mm", "Mach"])
    for vn, (xs, D, Mx) in prof.items():
        for i in range(0, len(xs), 8): w.writerow([vn, round(xs[i], 4), round(D[i], 1), round(r_skin(xs[i]), 1), round(D[i]/2+0.5+11.2, 1), "" if np.isnan(Mx[i]) else round(Mx[i], 3)])
f, ax = plt.subplots(1, 2, figsize=(9.6, 3.8)); xx = np.linspace(X0, XEND, 50); ax[0].plot(xx, r_skin(xx), color=INK, lw=2, label="available skin radius (CAD G.0, linear fit)")
for (vn, (xs, D, Mx)), c in zip(prof.items(), (CO, BL, TE, AM, VI)):
    ax[0].plot(xs, D/2+0.5+11.2, color=c, lw=1.6, label=vn[:34]); ax[1].plot(xs, Mx, color=c, lw=1.6)
ax[0].axvline(XEND, color=MU, ls=":"); ax[0].text(XEND+0.003, 90, "fuselage end", fontsize=6.5, rotation=90, color=MU); ax[0].set_xlabel("x (m)"); ax[0].set_ylabel("radius (mm)"); ax[0].legend(fontsize=5.8); ax[0].set_title("required outer radius (hybrid insulation, 5 mm gap)", fontsize=8)
ax[1].set_xlabel("x (m)"); ax[1].set_ylabel("Mach in burner (heat addition + area change)"); ax[1].set_ylim(0, 1.05)
f.text(0.01, 0.005, "Skin: linear through (2.05 m, 72.6 mm) and (2.45 m, 51.5 mm), assumed beyond. Flange ID 104 mm ASSUMED. Source: abm/envelope.py.", fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(FIG, "figE1_envelope.png"), dpi=170); plt.close(f)
for vn, r in res.items(): print(vn, "Mexit", round(r["M_burner_exit"], 2), "choked", r["choked"], "end x", round(r["x_end_m"], 3), {g: round(r[g]["worst_margin_mm"], 1) for g in INS_GAP}, "kcrit", round(r["k_crit_26mm_staged"], 2), "wall", round(r["wall_nom_K"]), round(r["wall_hot_K"]))
