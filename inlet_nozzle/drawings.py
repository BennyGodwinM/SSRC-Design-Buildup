"""Dimensioned drawings (US customary, SI in brackets) from the same parametric geometry as the CAD. Output: drawings/*.pdf, *.png"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gd import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, "drawings"); os.makedirs(OUTD, exist_ok=True)
P = load_params(); d = Design(P); x = d.x; rout = d.r; rd = d.duct_radius(); xf = d.x_eng_face; xt = xf+d.engine.length
IN = 39.3701
BLUE, AMB, TXT, MUT, BOR = "#1F5FD0", "#A85F00", "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": BOR, "text.color": TXT, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})
def frame(fig, title, tag, sheet):
    fig.text(0.04, 0.965, tag, fontsize=8, color=BLUE, family="DejaVu Sans Mono"); fig.text(0.04, 0.93, title, fontsize=15, family="DejaVu Serif")
    fig.text(0.04, 0.02, "Benny   2026-12-18   REV E   DRAFT   " + sheet, fontsize=7.5, color=MUT, family="DejaVu Sans Mono")
def dim(ax, x0, x1, y, txt, off=0.0):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=AMB, lw=0.9)); ax.text((x0+x1)/2, y+off, txt, color=AMB, fontsize=7.5, ha="center", va="bottom", family="DejaVu Sans Mono")
def sym(ax, x, r, **kw):
    ax.plot(x, r, **kw); ax.plot(x, -r, **kw)
def inch(v): return "%.2f in [%.0f mm]" % (v*IN, v*1000)
# sheet 1 -- general arrangement
fig, axs = plt.subplots(2, 1, figsize=(11, 8.5), gridspec_kw=dict(height_ratios=[1, 1], hspace=0.55)); fig.subplots_adjust(top=0.86, bottom=0.08, left=0.07, right=0.97)
for ax, (a, b) in zip(axs, ((0, 1.45), (1.35, 2.8))):
    m = (x >= a) & (x <= b)
    sym(ax, x[m]*IN, rout[m]*IN, color=TXT, lw=1.4); sym(ax, x[m]*IN, rd[m]*IN, color=BLUE, lw=1.0)
    ax.fill_between(x[m]*IN, rd[m]*IN, rout[m]*IN, color="#F6F7F9"); ax.fill_between(x[m]*IN, -rout[m]*IN, -rd[m]*IN, color="#F6F7F9")
    ax.axhline(0, color=MUT, lw=0.5, ls="-."); ax.set_aspect("equal"); ax.set_xlim(a*IN-1, b*IN+1); ax.set_ylim(-6, 6); ax.set_xlabel("x from nose [in]"); ax.set_ylabel("r [in]")
    ax.grid(color=BOR, lw=0.4)
ax = axs[0]; dim(ax, 0, xf*0+1.7, 5.2, "sharp pitot lip, throat dia %.2f in [%.0f mm]" % (2*rd[0]*IN, 2000*rd[0]), 0.1)
ax.annotate("lip", (0.0, rd[0]*IN), (6, 4.2), arrowprops=dict(arrowstyle="->", color=MUT), fontsize=8, color=MUT)
ax.text(8, -4.6, "constant-area throat to x=%.1f in, then %.1f deg half-angle diffuser (Rev E)" % (0.2*IN, np.degrees(np.arctan((d.r_eng_casing-rd[0])/(xf-0.15-0.2)))), fontsize=8, color=MUT)
ax = axs[1]; me = (x >= xf) & (x <= xt)
ax.fill_between([xf*IN, xt*IN], -d.r_eng_casing*IN, d.r_eng_casing*IN, facecolor="none", edgecolor="#F0674E", hatch="///", lw=0.6, label="P1000 casing if cylindrical (r=%.2f in)" % (d.r_eng_casing*IN))
ax.fill_between(x[me]*IN, -rd[me]*IN, rd[me]*IN, color="#FFE9C2", alpha=0.9, label="allowed engine envelope = Rev E duct radius")
ax.text((xf+0.06)*IN, -3.2, "red hatch outside tan = INTERFERENCE\nunless the casing tapers (vendor drawing needed)", fontsize=7.5, color="#D8492F")
dim(ax, xf*IN, xt*IN, 5.0, "engine %s" % inch(d.engine.length), 0.1); dim(ax, xt*IN, d.L*IN, -5.2, "tail gap %s" % inch(d.L-xt), -1.0)
ax.annotate("jet exit dia %.2f in [%.0f mm]" % (2*d.r_jet*IN, 2000*d.r_jet), (d.L*IN, 0), (d.L*IN-22, 2.0), arrowprops=dict(arrowstyle="->", color=MUT), fontsize=8, color=MUT)
ax.legend(loc="upper left", fontsize=7, frameon=False)
frame(fig, "SSRC-1 Rev E: inlet duct, engine bay and nozzle, general arrangement", "DWG IN-01 / FIG 1.1", "Sheet 1 of 3. Radial and axial scales equal; two segments of one profile. Source: params/ssrc1_revE.json via ssrc.design.Design")
fig.savefig(os.path.join(OUTD, "IN-01_general_arrangement.pdf")); fig.savefig(os.path.join(OUTD, "IN-01_general_arrangement.png"), dpi=130); plt.close(fig)
# sheet 2 -- lip detail
fig, ax = plt.subplots(figsize=(11, 6.2)); fig.subplots_adjust(top=0.82, bottom=0.1, left=0.08, right=0.97)
m = x <= 0.12; mm = 1000.0
sym(ax, x[m]*mm, rout[m]*mm, color=TXT, lw=1.6); sym(ax, x[m]*mm, rd[m]*mm, color=BLUE, lw=1.2); ax.fill_between(x[m]*mm, rd[m]*mm, rout[m]*mm, color="#F6F7F9")
ax.set_aspect("equal"); ax.set_ylim(-70, 70); ax.grid(color=BOR, lw=0.4); ax.set_xlabel("x [mm]"); ax.set_ylabel("r [mm]")
rl = P["inlet"]; ax.annotate("lip edge thickness %.1f mm\nbevel length %.0f mm" % (rl["lip_edge_m"]*1000, rl["lip_bevel_m"]*1000), (0, rd[0]*mm), (20, 35), arrowprops=dict(arrowstyle="->", color=MUT), fontsize=8, color=MUT)
dim(ax, 0, rl["lip_bevel_m"]*mm, rout[0]*mm+16, "bevel %.0f mm = %.1f in" % (rl["lip_bevel_m"]*mm, rl["lip_bevel_m"]*IN), 0.5)
ax.annotate("", (-3, -rd[0]*mm), (-3, rd[0]*mm), arrowprops=dict(arrowstyle="<->", color=AMB)); ax.text(-4, 0, "capture dia\n%.2f in [%.1f mm]" % (2*rd[0]*IN, 2000*rd[0]), color=AMB, fontsize=8, ha="right", va="center", family="DejaVu Sans Mono")
ax.set_xlim(-45, 125)
frame(fig, "Pitot inlet lip detail, sharp cowl lip", "DWG IN-02 / FIG 1.2", "Sheet 2 of 3. Lip: knife edge blended to full wall over the bevel (Design.r_min). Capture area sized to engine demand x %.2f margin (M1.0-1.3, 3 km)." % P["inlet"]["capture_margin"])
fig.savefig(os.path.join(OUTD, "IN-02_lip_detail.pdf")); fig.savefig(os.path.join(OUTD, "IN-02_lip_detail.png"), dpi=130); plt.close(fig)
# sheet 3 -- aft hot-section layers
SK, INS, GAPV = 0.0008, 0.004, 0.002
fig, ax = plt.subplots(figsize=(11, 6.2)); fig.subplots_adjust(top=0.82, bottom=0.1, left=0.08, right=0.97)
m = x >= xf-0.05; xs = x[m]*IN; ro = rout[m]*IN
ax.fill_between(xs, ro-SK*IN, ro, color="#8A9099", label="Ti-6Al-4V shell %.2f mm" % (SK*1000))
ax.fill_between(xs, ro-(SK+INS)*IN, ro-SK*IN, color="#F5A524", alpha=0.8, label="aerogel blanket %.0f mm" % (INS*1000))
me = (x >= xf)
ax.fill_between(x[me]*IN, 0, rd[me]*IN, color="#FFE9C2", alpha=0.9, label="allowed engine + tailpipe envelope")
ax.plot([xf*IN, xt*IN], [d.r_eng_casing*IN]*2, color="#D8492F", ls="--", lw=1.0, label="P1000 casing radius if cylindrical")
ax.plot(xs, ro, color=TXT, lw=1.3); ax.set_xlim(xf*IN-3, d.L*IN+2); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.grid(color=BOR, lw=0.4); ax.set_xlabel("x [in]"); ax.set_ylabel("r [in]"); ax.legend(loc="upper right", fontsize=7.5, frameon=False)
ax.text(xf*IN+1, 0.3, "casing zone 700 K assumed", fontsize=8, color=TXT); ax.text(xt*IN+1, 0.3, "tailpipe 1050 K assumed", fontsize=8, color=TXT)
ax.annotate("jet exit dia %.2f in" % (2*d.r_jet*IN), (d.L*IN, 0.1), (d.L*IN-15, 1.8), arrowprops=dict(arrowstyle="->", color=MUT), fontsize=8, color=MUT)
frame(fig, "Aft hot section: shell, insulation and engine envelope", "DWG IN-03 / FIG 1.3", "Sheet 3 of 3. Radial gap casing-to-shell is set by the Rev E 8 mm wall; thermal study sizes the layers (results/thermal.json). Upper half shown.")
fig.savefig(os.path.join(OUTD, "IN-03_hot_section.pdf")); fig.savefig(os.path.join(OUTD, "IN-03_hot_section.png"), dpi=130); plt.close(fig)
print("ok")
