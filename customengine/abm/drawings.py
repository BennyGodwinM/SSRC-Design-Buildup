"""ABM-1 drawings (matplotlib, mm): GA section, flameholder/spray-bar face, one-shot nozzle, mount and thermal isolation.  These are dimensioned CAD-input drawings, not CAD; geometry numbers in design.json feed 'Model Rev G in CAD'."""
import json, os, numpy as np, math
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, Wedge, FancyArrowPatch
HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "figs"); os.makedirs(FIG, exist_ok=True)
BL, AM, TE, CO, VI, INK, MU = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.grid": False})
# ---- design parameters (mm)
P = dict(D=127.0, t_liner=0.5, L_diff=200.0, L_burn=400.0, L_noz=120.0, D_eng=72.5, D8_dry=72.5, D8_wet=91.5, gutter_w=18.0, gutter_ring_dia=67.2, gutter_depth=14.0, n_struts=3, n_bars=6, n_orif=5, orif_d=0.20, bar_od=3.2, bar_x=-26.0,
         fuel_r_max=0.9*63.5, blanket_t=6.0, shield_t=0.2, gap_to_skin=15.0)
json.dump(P, open(os.path.join(HERE, "out", "geometry.json"), "w"), indent=1)
R = P["D"]/2; x0 = 0.0; xd = P["L_diff"]; xb = xd+P["L_burn"]; xn = xb+P["L_noz"]
def foot(ax, txt): ax.text(0.0, -0.13, txt, transform=ax.transAxes, fontsize=6.3, color=MU)
def dim(ax, x1, y1, x2, y2, txt, off=0, vert=False):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="<->", color=MU, lw=0.7)); 
    ax.text((x1+x2)/2+(off if vert else 0), (y1+y2)/2+(0 if vert else off), txt, fontsize=6.5, color=INK, ha="center", va="center", rotation=90 if vert else 0, bbox=dict(fc="white", ec="none", pad=0.5))
# ===== D1 general arrangement
f, a = plt.subplots(figsize=(9.2, 3.9)); 
a.add_patch(Rectangle((-60, -P["D_eng"]/2-8), 60, P["D_eng"]+16, fc="#E3E5E9", ec=INK, lw=0.8)); a.text(-30, 0, "P550\nexhaust\ncone", ha="center", va="center", fontsize=6.5)
wall = lambda xs, ys, **k: a.plot(xs, ys, color=INK, lw=1.6, **k)
wall([0, xd, xb], [P["D_eng"]/2+3, R, R]); wall([0, xd, xb], [-P["D_eng"]/2-3, -R, -R])       # diffuser + liner
a.plot([xb, xn, xn], [R, P["D8_dry"]/2, P["D8_dry"]/2], color=INK, lw=1.6); a.plot([xb, xn, xn], [-R, -P["D8_dry"]/2, -P["D8_dry"]/2], color=INK, lw=1.6)
for s in (1, -1): a.plot([xb+0, xn], [s*R, s*P["D8_wet"]/2], color=CO, lw=1.0, ls="--")
a.text(xn+4, P["D8_wet"]/2, "wet throat Ø%.1f" % P["D8_wet"], fontsize=6.5, color=CO); a.text(xn+4, -P["D8_dry"]/2-6, "dry throat Ø%.1f (petals closed)" % P["D8_dry"], fontsize=6.5)
# gutter ring (V cross-section) and spray bars
xg = xd+40; rg = P["gutter_ring_dia"]/2
for s in (1, -1): a.add_patch(Polygon([(xg, s*(rg-P["gutter_w"]/2)), (xg, s*(rg+P["gutter_w"]/2)), (xg+P["gutter_depth"], s*rg)], fc=AM, ec=INK, lw=0.6))
xs = xg+P["bar_x"]
for s in (1, -1): a.plot([xs, xs], [s*8, s*P["fuel_r_max"]], color=BL, lw=3.0)
a.text(xs-3, R+9, "spray bars ×6", ha="right", fontsize=6.5, color=BL); a.text(xg+6, R+9, "V-gutter ring + 3 struts", fontsize=6.5, color="#A85F00")
a.annotate("spark plug in gutter wake", (xg+P["gutter_depth"]+4, -rg), (xg+60, -R-18), fontsize=6.5, arrowprops=dict(arrowstyle="-", color=MU, lw=0.6))
a.plot([xd+P["L_burn"]*0.0, xb], [R+P["blanket_t"], R+P["blanket_t"]], color=TE, lw=3, alpha=0.6); a.plot([xd, xb], [-R-P["blanket_t"], -R-P["blanket_t"]], color=TE, lw=3, alpha=0.6); a.text(xd+170, R+16, "ceramic blanket 6 mm + 0.2 mm Ti shield", fontsize=6.5, color=TE)
a.add_patch(Rectangle((xd-4, R-2), 8, 4, fc=VI, ec="none")); a.text(xd-6, R-12, "V-band 1", fontsize=6, color=VI, ha="right"); a.add_patch(Rectangle((xb-4, R-2), 8, 4, fc=VI, ec="none")); a.text(xb, R-12, "V-band 2", fontsize=6, color=VI, ha="center")
a.text(xd+P["L_burn"]*0.5, -R-30, "unfueled outer layer: no orifice beyond r = %.0f mm" % P["fuel_r_max"], fontsize=6.5, color=CO, ha="center")
dim(a, 0, R+34, xd, R+34, "diffuser %d" % xd); dim(a, xd, R+34, xb, R+34, "burner %d" % P["L_burn"]); dim(a, xb, R+34, xn, R+34, "nozzle %d" % P["L_noz"]); dim(a, -90, -R, -90, R, "ID %.0f" % P["D"], off=-6, vert=True)
a.set_xlim(-100, xn+160); a.set_ylim(-R-45, R+45); a.set_aspect("equal"); a.axis("off"); a.set_title("FIG D1  ABM-1 general arrangement (section, mm, to scale).  Liner IN625 %.1f mm, total module length %d mm" % (P["t_liner"], xn), loc="left", fontsize=8.5)
foot(a, "Source: customengine/abm/drawings.py, geometry.json.  Diffuser half-angle %.1f deg (separation not verified).  Nozzle petals shown closed; dashed = open." % math.degrees(math.atan((R-P["D_eng"]/2)/P["L_diff"])))
f.savefig(os.path.join(FIG, "figD1_ga.png"), dpi=170, bbox_inches="tight"); plt.close(f)
# ===== D2 face view: gutter ring, struts, spray bars, orifices
f, a = plt.subplots(figsize=(5.2, 5.2)); a.add_patch(Circle((0, 0), R, fc="white", ec=INK, lw=1.6)); a.add_patch(Circle((0, 0), P["fuel_r_max"], fc="none", ec=CO, ls="--", lw=0.9))
a.add_patch(Wedge((0, 0), rg+P["gutter_w"]/2, 0, 360, width=P["gutter_w"], fc=AM, ec=INK, lw=0.6, alpha=0.9))
for k in range(P["n_struts"]):
    th = math.radians(90+120*k); a.plot([(rg+P["gutter_w"]/2)*math.cos(th), R*math.cos(th)], [(rg+P["gutter_w"]/2)*math.sin(th), R*math.sin(th)], color=AM, lw=4, solid_capstyle="butt")
orr = np.linspace(14, P["fuel_r_max"]-4, P["n_orif"])
for k in range(P["n_bars"]):
    th = math.radians(30+60*k); a.plot([0, P["fuel_r_max"]*math.cos(th)], [0, P["fuel_r_max"]*math.sin(th)], color=BL, lw=2.4, zorder=3)
    for r in orr: a.plot(r*math.cos(th), r*math.sin(th), "o", color="white", mec=INK, ms=2.2, mew=0.5, zorder=4)
a.annotate("V-gutter ring Ø%.1f centreline, %.0f wide (blockage %.0f %%)" % (P["gutter_ring_dia"], P["gutter_w"], 100*2*math.pi*rg*P["gutter_w"]/(math.pi*R*R)), (rg, 0), (-R-8, -R-14), fontsize=6.5, arrowprops=dict(arrowstyle="-", color=MU, lw=0.6))
a.text(0, -R-24, "%d spray bars Ø%.1f, %d orifices of Ø%.2f each (%d total) to r = %.0f mm" % (P["n_bars"], P["bar_od"], P["n_orif"], P["orif_d"], P["n_bars"]*P["n_orif"], P["fuel_r_max"]), ha="center", fontsize=6.5, color=BL)
a.set_xlim(-R-14, R+14); a.set_ylim(-R-30, R+14); a.set_aspect("equal"); a.axis("off"); a.set_title("FIG D2  Flameholder and fuel injection, view from the engine", loc="left", fontsize=8.5)
f.savefig(os.path.join(FIG, "figD2_face.png"), dpi=170, bbox_inches="tight"); plt.close(f)
# ===== D3 one-shot nozzle: petals closed / open, latch
f, ax = plt.subplots(1, 2, figsize=(8.4, 3.8))
for a_, st in zip(ax, ("closed (dry, on the ground and in climb)", "open (released before reheat)")):
    a_.add_patch(Circle((0, 0), R, fc="none", ec=INK, lw=1.6)); n = 8; rr = P["D8_dry"]/2 if "closed" in st else P["D8_wet"]/2
    for k in range(n):
        th = 2*math.pi*k/n; w = 2*math.pi*rr/n; ang = th
        a_.add_patch(Polygon([(rr*math.cos(th-math.pi/n), rr*math.sin(th-math.pi/n)), (rr*math.cos(th+math.pi/n), rr*math.sin(th+math.pi/n)), (R*math.cos(th+math.pi/n), R*math.sin(th+math.pi/n)), (R*math.cos(th-math.pi/n), R*math.sin(th-math.pi/n))], fc=TE if "closed" in st else "#BFE6DE", ec=INK, lw=0.6))
    a_.add_patch(Circle((0, 0), rr, fc="none", ec=CO, lw=1.2, ls="--")); a_.set_aspect("equal"); a_.axis("off"); a_.set_title("8 petals, %s\nthroat Ø%.1f mm" % (st, 2*rr), fontsize=7.5)
ax[0].text(0, -R-16, "latch: Ø1.5 pin through petal-ring lug, pulled by 9 g servo (COTS), spring-return pin; garter spring torsion hinges (8x) open the petals;\nground reset: push petals closed with a conical tool, re-seat pin (about 2 min).  Nothing is jettisoned.", fontsize=6.3, color=MU, ha="left")
f.suptitle("FIG D3  One-shot nozzle", x=0.02, ha="left", fontsize=8.5); f.savefig(os.path.join(FIG, "figD3_nozzle.png"), dpi=170, bbox_inches="tight"); plt.close(f)
# ===== D4 mounting and thermal isolation (side)
f, a = plt.subplots(figsize=(8.6, 3.2)); L = xn
a.add_patch(Rectangle((0, -R-P["blanket_t"]-P["shield_t"]), xb, 2*(R+P["blanket_t"]+P["shield_t"]), fc="#F6F7F9", ec=INK, lw=0.8))
a.add_patch(Rectangle((0, -R), xb, 2*R, fc="white", ec=INK, lw=1.4)); a.text(xb/2, 0, "hot gas path", ha="center", fontsize=7, color=MU)
a.add_patch(Rectangle((-20, -R-P["gap_to_skin"]-18), L+60, 4, fc=MU, ec="none")); a.text(L/2, -R-P["gap_to_skin"]-30, "aft Ti skin / frame (CAD thread owns), clearance %.0f mm to heat shield" % P["gap_to_skin"], ha="center", fontsize=6.5)
for xm, lab, fixed in ((xd/2, "fixed mount at engine flange (V-band 1)", True), (xb-20, "sliding mount (thermal growth %.1f mm)" % (1.7e-5*850*xb), False)):
    a.plot([xm, xm], [-R-P["blanket_t"], -R-P["gap_to_skin"]-18], color=VI, lw=2); a.text(xm, R+14, lab, ha="center", fontsize=6.5, color=VI)
a.set_xlim(-40, L+60); a.set_ylim(-R-70, R+30); a.axis("off"); a.set_aspect("equal"); a.set_title("FIG D4  Mounts and thermal isolation (concept; loads and post-burn soak in the report)", loc="left", fontsize=8.5)
f.savefig(os.path.join(FIG, "figD4_mounts.png"), dpi=170, bbox_inches="tight"); plt.close(f)
print("ok")
