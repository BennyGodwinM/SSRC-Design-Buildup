"""G.2 rc1 tail (skin 75.6 mm over x 2.1-2.3 m, 59.8 mm at x 2.57 m; skin ahead of 2.1 m ASSUMED >= 75.6) vs ABM-1 127 mm + O6 + Cv 0.99 nozzle.
Required radius = liner r + 0.5 wall + (4 mm fibre + 2 mm aerogel + 0.2 shield + 5 mm gap = 11.2 mm) on burner and diffuser; nozzle bare (r + 0.5 + 3.0) or blanketed (r + 11.7).
Outputs: out/g2_geometry.json, out/g2_profiles.csv (liner and required-envelope radius vs x for CAD), figs/figG1_g2_tail.png, figs/figG2_details.png."""
import json, csv, math, os, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "figs")
BL, AM, TE, CO, VI, INK, MU = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.grid": True, "grid.color": "#E3E5E9", "axes.edgecolor": MU})
def skin(x): return np.interp(x, [2.0, 2.1, 2.3, 2.57], [75.6, 75.6, 75.6, 59.8])           # mm; ahead of 2.1 m held at 75.6 (ASSUMED)
G = dict(D=127.0, r0=52.0, L_diff=0.20, L_burn=0.40, L_noz=0.12, D_throat=90.0, t=0.5, ins=11.2, noz_bare_gap=3.0, half_angle_deg=math.degrees(math.atan((63.5-45.0)/120.0)))
def liner_r(x_rel):
    Ld, Lb, Ln = G["L_diff"], G["L_burn"], G["L_noz"]
    return np.where(x_rel <= Ld, G["r0"]+(63.5-G["r0"])*x_rel/Ld, np.where(x_rel <= Ld+Lb, 63.5, 63.5+(G["D_throat"]/2-63.5)*(x_rel-Ld-Lb)/Ln))
def margin(xe, bare_nozzle=True, taper=None):
    xr = np.linspace(0, G["L_diff"]+G["L_burn"]+G["L_noz"], 361); r = liner_r(xr)
    if taper:                                                                  # burner radius reduced over the last `taper` m of the burner (mm per end: 63.5 -> 63.5-dr)
        L0, dr = taper; sel = (xr > G["L_diff"]+G["L_burn"]-L0) & (xr <= G["L_diff"]+G["L_burn"]); r = np.where(sel, 63.5-dr*(xr-(G["L_diff"]+G["L_burn"]-L0))/L0, r)
        sel2 = (xr > G["L_diff"]+G["L_burn"]) & (xr <= G["L_diff"]+G["L_burn"]+G["L_noz"]); r = np.where(sel2, (63.5-dr)+(G["D_throat"]/2-(63.5-dr))*(xr-G["L_diff"]-G["L_burn"])/G["L_noz"], r)
    nozzle = xr > G["L_diff"]+G["L_burn"]; req = r+G["t"]+np.where(nozzle & bare_nozzle, G["noz_bare_gap"], G["ins"]); m = skin(xe+xr)-req
    return float(m.min()), float(xe+xr[m.argmin()]), xr, r, req
out = {"G": G, "cases": {}}
for xe in (1.70, 1.707, 1.75, 1.78, 1.85):
    for bare in (True, False):
        m, xw, *_ = margin(xe, bare); out["cases"][f"xe{xe}|{'bare' if bare else 'blanketed'}"] = dict(worst_margin_mm=m, x_worst=xw, module_end_x=xe+0.72)
# max x_e that fits (blanketed nozzle), and burner taper needed at x_e 1.78 and 1.85
for bare in (True, False):
    xe = 1.60
    while margin(xe+0.001, bare)[0] >= 0 and xe < 2.0: xe += 0.001
    out[f"max_xe_{'bare' if bare else 'blanketed'}"] = xe
for xe in (1.78, 1.85):
    for L0 in (0.08, 0.15, 0.25):
        dr = 0.0
        while margin(xe, False, (L0, dr))[0] < 0 and dr < 25: dr += 0.25
        out["cases"][f"xe{xe}|taper over last {L0} m, blanketed nozzle"] = dict(radius_reduction_mm=dr, liner_D_at_burner_end_mm=2*(63.5-dr))
json.dump(out, open(os.path.join(HERE, "out", "g2_geometry.json"), "w"), indent=1)
xe = out["max_xe_blanketed"]
for k, v in out["cases"].items(): print(k, {a: round(b, 2) for a, b in v.items()})
print("max xe bare/blanketed", out["max_xe_bare"], out["max_xe_blanketed"])
# profiles CSV for CAD at xe = max blanketed
with open(os.path.join(HERE, "out", "g2_profiles.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["x_m (fuselage station)", "liner_inner_radius_mm", "liner_outer_radius_mm", "required_envelope_blanketed_mm", "required_envelope_bare_nozzle_mm", "skin_radius_mm"])
    m, xw, xr, r, req_b = margin(xe, False); _, _, _, _, req_n = margin(xe, True)
    for i in range(0, len(xr), 6): w.writerow([round(xe+xr[i], 4), round(r[i], 2), round(r[i]+G["t"], 2), round(req_b[i], 2), round(req_n[i], 2), round(float(skin(xe+xr[i])), 2)])
f, a = plt.subplots(figsize=(9.4, 3.6)); xs = np.linspace(2.0, 2.57, 200); a.plot(xs, skin(xs), color=INK, lw=2, label="G.2 rc1 skin radius")
for x_e, c, lab in ((xe, TE, f"x_e {xe:.3f} m (max, blanketed nozzle)"), (1.78, AM, "x_e 1.78 m (engine 0.07 m forward of 1.85)"), (1.85, CO, "x_e 1.85 m (as G.0)")):
    _, _, xr, r, rq = margin(x_e, False); a.plot(x_e+xr, rq, color=c, lw=1.4, label=lab+": required")
a.set_xlabel("fuselage station x, m"); a.set_ylabel("radius, mm"); a.set_xlim(1.7, 2.6); a.legend(fontsize=6.5, loc="lower left"); a.set_title("FIG G.1  ABM-1 127 mm + O6 + Cv 0.99 nozzle in the G.2 tail: required radius vs skin", fontsize=8.5)
f.text(0.01, 0.01, "Skin ahead of x 2.1 m assumed 75.6 mm; required = liner r + 0.5 + 11.2 mm insulation stack (bare nozzle: + 3.0). Source: g2_geometry.py", fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(FIG, "figG1_g2_tail.png"), dpi=170)
# details: flameholder face (26 mm V-gutter ring, three struts, staged fuel bars) and Cv 0.99 nozzle petal
f, ax = plt.subplots(1, 2, figsize=(9.4, 4.2)); a = ax[0]; a.set_aspect("equal"); a.set_xlim(-75, 75); a.set_ylim(-75, 75); a.grid(False)
a.add_patch(Circle((0, 0), 63.5, fc="none", ec=INK, lw=1.6)); ring_r = 63.5-13.0-0.0                               # gutter ring: 26 mm wide V, 30 % blockage -> mean radius
Rm = 63.5*0.55
a.add_patch(Circle((0, 0), Rm+13, fc="none", ec=CO, lw=2.2)); a.add_patch(Circle((0, 0), Rm-13, fc="none", ec=CO, lw=2.2)); a.text(0, Rm+16, "V-gutter ring, 26 mm wide, mean Ø%.0f" % (2*Rm), ha="center", fontsize=6.5, color=CO)
for ang in (90, 210, 330): a.plot([0, 63.5*math.cos(math.radians(ang))], [0, 63.5*math.sin(math.radians(ang))], color=CO, lw=1.5)
for i in range(6):
    ang = math.radians(30+60*i); a.plot([0, 57*math.cos(ang)], [0, 57*math.sin(ang)], color=BL, lw=2.0)
    for j in range(5): rr = 57*(j+1)/5.5; a.add_patch(Circle((rr*math.cos(ang), rr*math.sin(ang)), 1.4, fc=AM, ec="none"))
a.text(0, -70, "6 spray bars x 5 orifices (0.20 mm), fuel only to r 57 mm; two manifolds (core + gutter zone) if staging kept", ha="center", fontsize=6, color=INK); a.set_title("FIG G.2a  flameholder / spray face, view aft (Ø127 mm)", fontsize=8)
a = ax[1]; a.set_xlim(-10, 135); a.set_ylim(-75, 75); a.grid(False); a.set_aspect("equal")
xs = np.linspace(0, 120, 60); rr = 63.5+(45.0-63.5)*xs/120.0
a.plot(xs, rr, color=INK, lw=1.8); a.plot(xs, -rr, color=INK, lw=1.8); a.plot(xs, rr+0.5+3.0, color=MU, lw=0.8, ls="--"); a.plot(xs, -rr-3.5, color=MU, lw=0.8, ls="--")
for x0 in (30, 70): a.plot([x0, x0], [-(63.5+(45-63.5)*x0/120)-3, (63.5+(45-63.5)*x0/120)+3], color=VI, lw=0.8)
a.annotate("", (125, 45), (125, -45), arrowprops=dict(arrowstyle="<->", color=MU)); a.text(128, 0, "Ø90\nthroat", fontsize=6.5, va="center")
a.text(5, 70, "convergent half-angle %.1f deg, throat radius of curvature >= 45 mm, 8 petals overlapped, leak gap total < 36 mm2" % G["half_angle_deg"], fontsize=5.8)
a.text(5, -72, "bare outside, 0.2 mm radiation shield 3 mm off petals; throat set to +-2 % at reset", fontsize=6, color=MU); a.set_title("FIG G.2b  Cv 0.99 one-shot nozzle, side section", fontsize=8)
f.text(0.01, 0.01, "Dimensioned CAD input, not CAD. Source: g2_geometry.py", fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(FIG, "figG2_details.png"), dpi=170)
