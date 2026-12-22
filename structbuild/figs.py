"""Figures for the build-ready structure sections (benny-brand, light mode). SSRC_REV=F2 PYTHONPATH=src:. python3 -m structbuild.figs -> structbuild/figs/*.png"""
import json, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyBboxPatch
from wingstruct.geometry import WingGeom
BG, TX, MU, BL, AM, TE, CO, VI, BD = "#FFFFFF", "#0B0C0E", "#5B6068", "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#E3E5E9"
plt.rcParams.update({"font.family": ["IBM Plex Sans", "DejaVu Sans"], "axes.edgecolor": BD, "axes.labelcolor": TX, "xtick.color": MU, "ytick.color": MU, "text.color": TX, "axes.facecolor": BG, "figure.facecolor": BG, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs"); os.makedirs(D, exist_ok=True)
def tag(ax, t, s): ax.text(0, 1.06, t, transform=ax.transAxes, fontfamily=["IBM Plex Mono", "DejaVu Sans Mono"], fontsize=8, color=BL); ax.text(0, 1.0, s, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")
def foot(fig, src): fig.text(0.01, 0.005, src, fontsize=6.5, color=MU, fontfamily=["IBM Plex Mono", "DejaVu Sans Mono"])
IN = 39.3701

def fig_planform():
    g = WingGeom(); ws = g.ws; tf = ws["structure"]["tipfin"]; fig, ax = plt.subplots(figsize=(7.4, 4.6)); semi = g.semi; yb = g.y_b
    def xy(y, xi): return (y*IN, (g.xle(y)+xi*g.chord(y)-g.x0)*IN)
    ys = np.linspace(yb, semi, 40)
    out = [xy(y, 0) for y in ys]+[xy(y, 1) for y in ys[::-1]]
    ax.add_patch(Polygon(out, closed=True, fc="#F6F7F9", ec=TX, lw=1))
    def band(y0, y1, x0, x1, **kw):
        yy = np.linspace(y0, y1, 12); p = [xy(y, x0) for y in yy]+[xy(y, x1) for y in yy[::-1]]; ax.add_patch(Polygon(p, closed=True, **kw))
    p = tf["patch"]; band(p["y0"], p["y1"], p["xi0"], p["xi1"], fc=BL, alpha=0.30, ec=BL, lw=1)
    band(g.slot[0], g.slot[1], tf["xi_lo"], tf["xi_hi"], fc=AM, ec=AM)
    for xi, lab in ((0.30, "front spar 30 %c"), (0.62, "rear spar 62 %c"), (0.75, "pivot beam 75 %c")):
        ax.plot([xy(y, xi)[0] for y in ys], [xy(y, xi)[1] for y in ys], color=TX if xi != 0.75 else CO, lw=1.1, ls="-" if xi != 0.75 else "--")
        ax.plot([], [], color=TX if xi != 0.75 else CO, ls="-" if xi != 0.75 else "--", label=lab)
    for y in [yb]+list(g.y_hinge)+[g.slot[0]-0.001, g.slot[1]+0.001, semi-0.004]: ax.plot([xy(y, 0.30)[0], xy(y, 0.62)[0]], [xy(y, 0.30)[1], xy(y, 0.62)[1]], color=TE, lw=1.3)
    ax.add_patch(Rectangle((0, 0), 0, 0, fc=BL, alpha=0.3, label="patch +8 plies 0 deg (14 ply, 1.75 mm)")); ax.add_patch(Rectangle((0, 0), 0, 0, fc=AM, label="fin fitting slot 0.55 in (14 mm)")); ax.plot([], [], color=TE, lw=1.3, label="ribs"); ax.legend(frameon=False, fontsize=7, loc="upper right", bbox_to_anchor=(2.1, 1.0))
    ax.set_aspect("equal"); ax.invert_yaxis(); ax.set_xlabel("span y (in)"); ax.set_ylabel("chord from root LE (in)"); tag(ax, "FIG 3.1", "Wing panel plan view: spars, ribs (green), patch and fin slot")
    foot(fig, "Source: wingstruct/params_ws.json, geometry.py (Rev F.2). 1 in = 25.4 mm. Ribs at root, hinge stations, slot edges and tip."); fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(os.path.join(D, "fig3_1_planform.png"), dpi=200); plt.close(fig)

def stack(ax, x0, layers, w=1.0, title=""):
    y = 0
    for (lab, t, c) in layers:
        ax.add_patch(Rectangle((x0, y), w, t, fc=c, ec=BG, lw=0.6)); ax.text(x0+w+0.05, y+t/2, lab, fontsize=6.5, va="center", color=TX); y += t
    ax.text(x0+w/2, y+0.12, title, fontsize=7.5, ha="center", fontweight="bold")
def fig_stacks():
    fig, ax = plt.subplots(figsize=(7.4, 4.2)); ang = [45, -45, 0, 0, -45, 45]; cc = {45: BL, -45: VI, 0: TE}
    sk = [(f"{a:+d} deg" if a else "0 deg (span)", 0.125, cc[a]) for a in ang]
    stack(ax, 0.0, sk, title="Wing skin\n6 ply, 0.030 in (0.75 mm)")
    patch = [(f"{a:+d}", 0.125, cc[a]) for a in ang[:3]]+[("0 x8 (patch)", 1.0, AM)]+[(f"{a:+d}", 0.125, cc[a]) for a in ang[3:]]
    stack(ax, 2.2, patch, title="Wing patch (fin zone)\n14 ply, 0.069 in (1.75 mm)")
    stack(ax, 4.4, [("face ply 0.14 mm", 0.14, BL), ("Rohacell core 1.0-1.2 mm", 1.1, "#E3E5E9"), ("face ply 0.14 mm", 0.14, BL)], title="Fuselage sandwich Z2-Z4\n1-ply faces")
    stack(ax, 6.6, [("skin 1.5 mm (12 ply, solid)", 0.75, BL)], title="Tip fin 3 % t/c\n(root 4.8 mm, no core)")
    ax.set_xlim(-0.2, 9.9); ax.set_ylim(-0.1, 2.3); ax.axis("off"); ax.text(0, 2.3, "FIG 4.1", fontfamily="DejaVu Sans Mono", fontsize=8, color=BL); ax.text(0, 2.15, "Laminate stacks (not to one scale: ply t = 0.005 in / 0.125 mm)", fontsize=10, fontweight="bold")
    foot(fig, "Source: wingstruct/params_ws.json layup; fus_size.DESIGN (lean2); fin/final_b.py. Fin ply count is 1.5 mm / 0.125 mm = 12 plies."); fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(os.path.join(D, "fig4_1_stacks.png"), dpi=200); plt.close(fig)

def fig_cure():
    t = np.array([0, 20, 70, 130, 150, 270, 300, 330]); T = np.array([68, 68, 250, 250, 356, 356, 250, 68])      # F
    fig, ax = plt.subplots(figsize=(6.6, 3.2)); ax.plot(t, T, color=BL, lw=2)
    ax.axhline(300, color=CO, lw=0.8, ls="--"); ax.text(2, 305, "wet Tg required >= 262 F (128 C): skin recovery 192 F (89 C) + 28 C... see 6.1", fontsize=6.5, color=CO)
    ax.fill_between(t, T, 0, color=BL, alpha=0.12); ax.set_xlabel("time (min)"); ax.set_ylabel("part temperature (F)"); ax.set_ylim(0, 420)
    for x, y, s in ((45, 160, "2-3 F/min"), (100, 262, "dwell 250 F, 60 min"), (210, 365, "cure 356 F, 120 min")): ax.text(x, y, s, fontsize=7, color=TX)
    tag(ax, "FIG 6.1", "Cure schedule for a 356 F (180 C) epoxy prepreg, vacuum bag only")
    foot(fig, "ASSUMED generic OOA cycle; the supplier data sheet cycle governs. Bag at 1 atm (>= 25 inHg), witness thermocouple on part."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(D, "fig6_1_cure.png"), dpi=200); plt.close(fig)

def fig_tooling():
    fig, axs = plt.subplots(1, 3, figsize=(7.6, 3.1))
    a = axs[0]; a.add_patch(Rectangle((0, 1.6), 4, 0.5, fc="#E3E5E9", ec=TX)); a.add_patch(Rectangle((0, 0), 4, 0.5, fc="#E3E5E9", ec=TX)); a.add_patch(Polygon([(0.2, 0.5), (3.8, 0.75), (3.8, 1.35), (0.2, 1.6)], fc="#F6F7F9", ec=TX))
    a.add_patch(Polygon([(0.2, 0.5), (3.8, 0.75), (3.8, 0.82), (0.2, 0.58)], fc=BL)); a.add_patch(Polygon([(0.2, 1.6), (3.8, 1.35), (3.8, 1.28), (0.2, 1.52)], fc=BL))
    a.text(2, 1.1, "Rohacell 71\n(hot-wire)", ha="center", fontsize=7); a.text(2, 2.3, "upper tooling-board half", ha="center", fontsize=7); a.text(2, -0.35, "lower half + vac. bag over both", ha="center", fontsize=7); a.set_xlim(-0.2, 4.2); a.set_ylim(-0.6, 2.9); a.axis("off"); a.set_title("A  wing panel", fontsize=8, loc="left")
    a = axs[1]; a.add_patch(Rectangle((0, 1.4), 4, 0.35, fc="#E3E5E9", ec=TX)); a.add_patch(Rectangle((0, 0.2), 4, 0.35, fc="#E3E5E9", ec=TX)); a.add_patch(Rectangle((0.3, 0.55), 3.4, 0.85, fc=BL, alpha=0.4, ec=BL)); a.text(2, 0.97, "fin laminate, no core\n(2 skins + 1.5 mm)", ha="center", fontsize=7)
    for x in (0.1, 3.9): a.plot([x, x], [0.2, 1.75], color=AM, lw=2)
    a.text(2, 2.05, "machined tooling plates, clamp bolts (amber)", ha="center", fontsize=7); a.set_xlim(-0.2, 4.2); a.set_ylim(-0.3, 2.5); a.axis("off"); a.set_title("B  tip fin press", fontsize=8, loc="left")
    a = axs[2]; th = np.linspace(np.pi*0.15, np.pi*0.85, 50); a.plot(2+1.8*np.cos(th), 1.8*np.sin(th), color=TX, lw=2); a.plot(2+1.62*np.cos(th), 1.62*np.sin(th), color=BL, lw=2)
    a.text(2, 0.95, "female half-shell mould\nface ply + core + face ply", ha="center", fontsize=7); a.text(2, 2.15, "2 halves, bonded at longerons", ha="center", fontsize=7); a.set_xlim(-0.2, 4.2); a.set_ylim(-0.2, 2.5); a.axis("off"); a.set_title("C  fuselage shell", fontsize=8, loc="left")
    fig.suptitle("FIG 5.1  Tooling concepts for an amateur shop", x=0.01, ha="left", fontsize=10, fontweight="bold"); foot(fig, "Schematic, not to scale. Tooling board: density 50-70 lb/ft3 epoxy block; mould tolerance about 0.008 in (0.2 mm)."); fig.tight_layout(rect=(0, 0.03, 1, 0.92)); fig.savefig(os.path.join(D, "fig5_1_tooling.png"), dpi=200); plt.close(fig)

def fig_fin():
    r = {m: json.load(open(f"structlight/out/finfit_{m}F2_3mm.json")) for m in ("bond",)}; b1 = json.load(open("structlight/out/finfit_bolts2F2_3mm.json")) if os.path.exists("structlight/out/finfit_bolts2F2_3mm.json") else None
    fig, ax = plt.subplots(figsize=(6.8, 3.4)); lab = ["wing patch", "double rib", "7075 angle", "fin block"]; keys = ["skin_patch", "rib", "angle", "block"]
    cases = list(r["bond"].keys()); w = 0.25
    for i, c in enumerate(cases):
        ax.bar(np.arange(4)+(i-1)*w, [r["bond"][c]["FI_by_kind"][k] for k in keys], w, color=[BL, TE, AM][i], label=c[:3])
    ax.axhline(1.0, color=CO, lw=1); ax.text(3.45, 1.03, "FI = 1", color=CO, fontsize=7, ha="right"); ax.set_xticks(range(4)); ax.set_xticklabels(lab); ax.set_ylabel("failure index (ultimate / allowable)"); ax.set_ylim(0, 1.2); ax.legend(frameon=False, fontsize=7, ncol=3, loc="center right")
    tag(ax, "FIG 3.4", "Fin fitting solid sub-model, bonded angles (3 mm mesh)"); foot(fig, "Source: structlight/finfit.py, out/finfit_bondF2_3mm.json. Shell model patch FI 0.90 at the same load (see TBL 3.2)."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(D, "fig3_4_finfit.png"), dpi=200); plt.close(fig)

def fig_canard():
    d = json.load(open("structbuild/out/canard_stub.json")); fig, ax = plt.subplots(figsize=(6.2, 3.2)); Ls = np.linspace(25, 70, 50)
    N, ov = d["N_ult"], d["overhang_m"]*1e3
    ax.plot(Ls, N*(ov+Ls)/Ls, color=BL, lw=2, label="outer bearing reaction"); ax.plot(Ls, N*ov/Ls, color=TE, lw=2, label="inner bearing reaction")
    ax.axhline(585, color=CO, ls="--", lw=1); ax.text(70, 600, "SKF 61800 C0 585 N (fails)", color=CO, fontsize=7, ha="right"); ax.axhline(1960, color=TE, ls="--", lw=1); ax.text(70, 1990, "SKF 6000 C0 1960 N (selected)", color=TE, fontsize=7, ha="right"); ax.axvline(26, color=AM, lw=1.2); ax.text(26.5, 1500, "L = 26 mm in 34 mm annulus", color=AM, fontsize=7); ax.set_ylim(0, 2300)
    ax.set_xlabel("bearing spacing (mm)"); ax.set_ylabel("ultimate reaction (N)"); ax.legend(frameon=False, fontsize=7); tag(ax, "FIG 3.6", "Canard stub bearing pair reactions (per panel, 0.068 m2)")
    foot(fig, "Source: structbuild/canard_stub.py; N_ult 295 N per panel, overhang 2.4 in (60.8 mm) from the Rev E sizing scaled by area."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(D, "fig3_6_canard_stub.png"), dpi=200); plt.close(fig)

def fig_zones():
    z = [("Z1 nose + lip", 0, 0.35, "2 ply QI + Al lip ring", BL), ("Z2 avionics + canard + pod", 0.35, 1.0, "1-ply faces, 1.0 mm core", TE), ("Z3 fuel bay", 1.0, 1.45, "1-ply faces, 1.2 mm core", TE), ("Z4 engine bay", 1.45, 2.2, "1-ply faces, 1.2 mm core, BMI + aerogel", AM), ("Z5 Ti tube", 2.2, 2.348, "Ti 0.4 mm", CO), ("Z6 Inconel", 2.348, 2.5, "IN625 0.4 mm", VI)]
    fig, ax = plt.subplots(figsize=(7.6, 2.8))
    for n, a, b, s, c in z: ax.add_patch(Rectangle((a, 0.2), b-a, 0.5, fc=c, alpha=0.35, ec=TX, lw=0.8)); ax.text((a+b)/2, 0.45, n.split(" ")[0], ha="center", fontsize=8, fontweight="bold"); ax.text((a+b)/2, 0.05, s, ha="center", fontsize=5.8, rotation=0 if b-a > 0.4 else 90, va="center" if b-a <= 0.4 else "bottom")
    marks = [(0.70, "canard stub frame"), (0.40, "pod rim 16x4 start"), (0.92, "pod rim end"), (1.72, "main gear (x 1.72)"), (1.86, "front spar frame"), (2.09, "rear spar frame"), (2.35, "chute hardpoint 1.8 kN ult"), (2.20, "hot slip joint")]
    for i, (x, s) in enumerate(marks): ax.plot([x, x], [0.7, 0.9+0.12*(i % 3)], color=TX, lw=0.8); ax.text(x, 0.92+0.12*(i % 3), s, fontsize=6, ha="center", va="bottom")
    ax.set_xlim(-0.05, 2.6); ax.set_ylim(-0.15, 1.5); ax.set_xlabel("x (m); 1 m = 39.4 in"); ax.get_yaxis().set_visible(False); ax.spines["left"].set_visible(False)
    ax.text(0, 1.45, "FIG 4.2", fontfamily="DejaVu Sans Mono", fontsize=8, color=BL, va="top"); ax.text(0.2, 1.45, "Fuselage zones and major load introductions (Rev F.2, 2.5 m)", fontsize=10, fontweight="bold", va="top")
    foot(fig, "Source: fus_size.DESIGN lean2 shifted 0.30 m (structlight/fusF.py); PR #74 F.2 inputs."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(D, "fig4_2_zones.png"), dpi=200); plt.close(fig)

def fig_whiffle():
    s = 0.3162; yb = 0.12; Lw = 0.85*6*27.5*9.81/2; edges = np.linspace(yb, s, 7)
    ell = lambda y: np.sqrt(np.maximum(1-(y/s)**2, 0)); yy = np.linspace(yb, s, 2000); cum = np.cumsum(ell(yy)); cum /= cum[-1]
    fr = np.diff(np.interp(edges, yy, cum)); P = Lw*fr
    fig, ax = plt.subplots(figsize=(6.4, 3.0)); ax.bar(np.arange(1, 7), P, color=BL); [ax.text(i+1, P[i]+4, f"{P[i]:.0f} N\n{P[i]*0.2248:.0f} lbf", ha="center", fontsize=7) for i in range(6)]
    ax.set_xlabel("whiffle-tree pad (root to tip)"); ax.set_ylabel("limit load per pad (N)"); ax.set_ylim(0, P.max()*1.35); tag(ax, "FIG 7.1", f"Wing proof test: 6 pads, limit {Lw:.0f} N ({Lw*0.2248:.0f} lbf) per wing")
    foot(fig, "ASSUMED: 6 g limit, 27.5 kg, 85 % of lift on the wings, elliptic spanwise load on the exposed panel y 0.12-0.316 m. Proof = 100 % limit, spare article to 150 %."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(D, "fig7_1_whiffle.png"), dpi=200); plt.close(fig); return P
if __name__ == "__main__":
    fig_planform(); fig_stacks(); fig_cure(); fig_tooling(); fig_fin(); fig_canard(); fig_zones(); P = fig_whiffle(); print([round(float(x)) for x in P])
