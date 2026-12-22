"""G.2 rc1 tail (skin 75.6 mm over x 2.1-2.3 m, 59.8 mm at x 2.57 m; skin ahead of 2.1 m ASSUMED >= 75.6) vs ABM-1 127 mm + O6 + Cv 0.99 nozzle.
Required radius = liner r + 0.5 wall + (4 mm fibre + 2 mm aerogel + 0.2 shield + 5 mm gap = 11.2 mm) on burner and diffuser; nozzle bare (r + 0.5 + 3.0) or blanketed (r + 11.7).
Outputs: out/g2_geometry.json, out/g2_profiles.csv (liner and required-envelope radius vs x for CAD), figs/figG1_g2_tail.png, figs/figG2_details.png."""
import json, csv, math, os, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "figs")
BL, AM, TE, CO, VI, INK, MU = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.grid": True, "grid.color": "#E3E5E9", "axes.edgecolor": MU})
import csv as _csv
_T = list(_csv.DictReader(open("/mnt/project-files/cadasm/g2/oml_table_G2_long.csv"))); _X = np.array([float(r["x_m"]) for r in _T]); _R = np.array([float(r["r_oml_mm"]) for r in _T])
def skin(x): return np.interp(x, _X, _R)-0.4                                   # mm, available INNER radius = actual G.2 long OML table minus 0.4 mm skin (CAD adds +2 mm build tolerance over x 2.05-2.45 m in its next pass)
G = dict(D=127.0, r0=52.0, L_diff=0.15, L_burn=0.40, L_noz=0.17, D_throat=90.0, t=0.5, ins=11.2, noz_bare_gap=3.0, half_angle_deg=math.degrees(math.atan((63.5-45.0)/170.0)))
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
for xe in (1.78, 1.85):
    for bare in (True, False):
        m, xw, *_ = margin(xe, bare); out["cases"][f"xe{xe}|{'bare' if bare else 'blanketed'}"] = dict(worst_margin_mm=m, x_worst=xw, module_end_x=xe+0.72)
json.dump(out, open(os.path.join(HERE, "out", "g2_geometry.json"), "w"), indent=1)
xe = 1.85
for k, v in out["cases"].items(): print(k, {a: round(b, 2) for a, b in v.items()})
# profiles CSV for CAD at xe = max blanketed
with open(os.path.join(HERE, "out", "g2_profiles.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["x_m (fuselage station)", "liner_inner_radius_mm", "liner_outer_radius_mm", "required_envelope_blanketed_mm", "required_envelope_bare_nozzle_mm", "skin_radius_mm"])
    m, xw, xr, r, req_b = margin(xe, False); _, _, _, _, req_n = margin(xe, True)
    for i in range(0, len(xr), 6): w.writerow([round(xe+xr[i], 4), round(r[i], 2), round(r[i]+G["t"], 2), round(req_b[i], 2), round(req_n[i], 2), round(float(skin(xe+xr[i])), 2)])
f, a = plt.subplots(figsize=(9.4, 3.6)); xs = np.linspace(2.0, 2.57, 200); a.plot(xs, skin(xs), color=INK, lw=2, label="G.2 skin inner radius (OML - 0.4 mm)"); a.plot(xs, skin(xs)+np.where((xs >= 2.05) & (xs <= 2.45), 2.0, 0.0), color=INK, lw=1, ls=":", label="+2 mm build tolerance (CAD next pass)")
for x_e, c, lab in ((1.85, TE, "x_e 1.85 m: diffuser 0.15, burner 0.40, nozzle 0.17"), (1.78, AM, "x_e 1.78 m (engine 0.07 m forward)")):
    _, _, xr, r, rq = margin(x_e, False); a.plot(x_e+xr, rq, color=c, lw=1.4, label=lab+": required")
a.set_xlabel("fuselage station x, m"); a.set_ylabel("radius, mm"); a.set_xlim(1.8, 2.6); a.set_ylim(40, 90); a.legend(fontsize=6.5, loc="lower left"); a.set_title("FIG G.1  ABM-1 127 mm + O6 + Cv 0.99 nozzle in the G.2 tail", fontsize=8.5)
f.text(0.01, 0.01, "Skin from the actual G.2 long OML table; required = liner r + 0.5 + 11.2 mm insulation stack (bare nozzle: + 3.0). Source: g2_geometry.py", fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(FIG, "figG1_g2_tail.png"), dpi=170)
# details: flameholder face (26 mm V-gutter ring, three struts, staged fuel bars) and Cv 0.99 nozzle petal
f, ax = plt.subplots(1, 2, figsize=(9.8, 4.8)); a = ax[0]; a.set_aspect("equal"); a.set_xlim(-75, 75); a.set_ylim(-80, 80); a.grid(False)
a.add_patch(Circle((0, 0), 63.5, fc="none", ec=INK, lw=1.6)); ring_r = 63.5-13.0-0.0                               # gutter ring: 26 mm wide V, 30 % blockage -> mean radius
Rm = 63.5*0.55
a.add_patch(Circle((0, 0), Rm+13, fc="none", ec=CO, lw=2.2)); a.add_patch(Circle((0, 0), Rm-13, fc="none", ec=CO, lw=2.2)); a.text(0, 76, "V-gutter ring, 26 mm wide, mean Ø%.0f mm (5.0 in bore Ø127 mm)" % (2*Rm), ha="center", va="top", fontsize=6.3, color=CO)
for ang in (90, 210, 330): a.plot([0, 63.5*math.cos(math.radians(ang))], [0, 63.5*math.sin(math.radians(ang))], color=CO, lw=1.5)
for i in range(6):
    ang = math.radians(30+60*i); a.plot([0, 57*math.cos(ang)], [0, 57*math.sin(ang)], color=BL, lw=2.0)
    for j in range(5): rr = 57*(j+1)/5.5; a.add_patch(Circle((rr*math.cos(ang), rr*math.sin(ang)), 1.4, fc=AM, ec="none"))
a.text(0, -88, "6 spray bars x 5 orifices (0.20 mm; 0.28 mm at r 31 and 41 mm if staged)\nfuel only to r 57 mm; two manifolds if staging kept", ha="center", va="top", fontsize=6.3, color=INK); a.set_title("FIG G.2a  flameholder / spray face, view aft (Ø127 mm)", fontsize=8)
a = ax[1]; a.set_xlim(-10, 190); a.set_ylim(-95, 95); a.grid(False); a.set_aspect("equal")
xs = np.linspace(0, 170, 60); rr = 63.5+(45.0-63.5)*xs/170.0
a.plot(xs, rr, color=INK, lw=1.8); a.plot(xs, -rr, color=INK, lw=1.8); a.plot(xs, rr+0.5+3.0, color=MU, lw=0.8, ls="--"); a.plot(xs, -rr-3.5, color=MU, lw=0.8, ls="--")
for x0 in (40, 100): a.plot([x0, x0], [-(63.5+(45-63.5)*x0/170)-3, (63.5+(45-63.5)*x0/170)+3], color=VI, lw=0.8)
a.annotate("", (175, 45), (175, -45), arrowprops=dict(arrowstyle="<->", color=MU)); a.text(178, 0, "Ø90\nthroat", fontsize=6.5, va="center")
a.text(-8, 92, "convergent half-angle %.1f deg, throat radius of curvature >= 45 mm\n8 overlapped petals, total leak gap < 36 mm2 (0.06 in2)" % G["half_angle_deg"], fontsize=6.0, va="top")
a.text(-8, -78, "bare outside, 0.2 mm radiation shield 3 mm off petals\nthroat set to +-2 % at reset; length 170 mm (6.7 in)", fontsize=6.0, color=MU, va="top"); a.set_title("FIG G.2b  Cv 0.99 one-shot nozzle, side section", fontsize=8)
f.text(0.01, 0.01, "Dimensioned CAD input, not CAD. Source: g2_geometry.py", fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(FIG, "figG2_details.png"), dpi=170)
# ---- FIG G.3 general arrangement on the G.2 layout (mm, in)
f, a = plt.subplots(figsize=(9.8, 4.0)); a.grid(False)
xr = np.linspace(0, 720, 300); r = np.interp(xr, [0, 150, 550, 720], [52.0, 63.5, 63.5, 45.0]); sk = skin(1.85+xr/1000.0)
a.fill_between(xr, r+0.5, r+11.7, color="#6fc1b2", alpha=0.55, lw=0); a.fill_between(xr, -r-0.5, -r-11.7, color="#6fc1b2", alpha=0.55, lw=0)
a.plot(xr, r, color=INK, lw=1.8); a.plot(xr, -r, color=INK, lw=1.8); a.plot(xr, sk, color=MU, lw=1.0, ls="--"); a.plot(xr, -sk, color=MU, lw=1.0, ls="--"); a.text(722, sk[-1], "G.2 skin", fontsize=6.3, color=MU)
a.add_patch(Rectangle((-70, -57), 70, 114, fc="#E3E5E9", ec=INK, lw=0.8)); a.text(-35, 0, "P550\ntail\n(Ø175)", ha="center", va="center", fontsize=6.5)
a.plot([124, 124], [-57, 57], color=BL, lw=3); a.text(95, 100, "6 spray bars", color=BL, fontsize=6.5, ha="center")
for yy in (35, -35): a.add_patch(Polygon([(150, yy), (176, yy+9), (176, yy-9)], fc=AM, ec="none"))
a.text(290, 96, "V-gutter ring 26 mm (1.0 in) + 3 struts", color=AM, fontsize=6.5, ha="center")
a.plot([200, 215], [-63.5, -75], color=INK, lw=0.7); a.text(215, -84, "spark plug in the gutter wake", fontsize=6.3)
for x0, x1, lab in ((0, 150, "diffuser 150 mm (5.9 in)"), (150, 550, "burner 400 mm (15.7 in), Ø127 mm (5.0 in)"), (550, 720, "nozzle 170 mm (6.7 in)")):
    a.annotate("", (x1, 118), (x0, 118), arrowprops=dict(arrowstyle="<->", color=MU, lw=0.7)); a.text((x0+x1)/2, 123, lab, fontsize=6.5, ha="center")
a.text(640, -88, "Ø90 mm (3.5 in) wet throat,\n8 petals, 6.2 deg", fontsize=6.3, color=CO, va="top"); a.text(260, -100, "0.5 mm (0.020 in) IN625 liner; insulation stack 11.2 mm (0.44 in) radial; +2 mm tail-skin tolerance from CAD", fontsize=6.3, color=TE, ha="center")
a.set_xlim(-80, 800); a.set_ylim(-112, 135); a.set_aspect("equal"); a.set_title("FIG G.3  ABM-1 general arrangement, G.2 layout (exit plane x 1.85 m, module ends x 2.57 m)", fontsize=8.5)
a.set_xlabel("x from the engine flange plane, mm", fontsize=7); f.text(0.01, 0.01, "Dimensioned CAD input, not CAD. Source: g2_geometry.py", fontsize=6.3, color=MU); f.tight_layout(rect=(0, 0.03, 1, 1)); f.savefig(os.path.join(FIG, "figG3_ga.png"), dpi=170)
