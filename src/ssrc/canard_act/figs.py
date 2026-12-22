"""Brand-styled (light mode) figures for the canard chapter.  python3 -m ssrc.canard_act.figs -> canard/figs/*.png"""
import os, json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ..design import ROOT
from .common import *
FIG = os.path.join(ROOT, "canard", "figs"); os.makedirs(FIG, exist_ok=True)
INK, MUT, BLUE, AMB, TEAL, COR, VIO, GRID = "#0B0C0E", "#5B6068", "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#E3E5E9"
plt.rcParams.update({"font.family": ["IBM Plex Sans", "DejaVu Sans"], "axes.edgecolor": GRID, "axes.labelcolor": INK, "xtick.color": MUT, "ytick.color": MUT, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9, "figure.dpi": 150})
def foot(fig, txt): fig.text(0.01, 0.005, txt, fontsize=6.5, color=MUT, family="DejaVu Sans Mono", va="bottom"); 
def title(ax, t): ax.set_title(t, loc="left", fontsize=9, color=INK, family="DejaVu Sans Mono")
IN = 39.3701; LBFIN = 8.85075; FT = 3.28084

def all_figs():
    sz = json.load(open(os.path.join(OUT, "sizing.json"))); g = sz["geometry"]; tab = sz["cfd_table"]; xp = sz["xp_rel"]
    # FIG 1: planform, exposed panel, CP locus, pivot options
    fig, ax = plt.subplots(figsize=(6.4, 3.4)); y0, semi, tn = g["y0"], g["semi"], g["tan_le"]; ch = lambda y: g["cr_cl"]+(g["ct"]-g["cr_cl"])*y/semi
    for sgn in (1,):
        ys = np.array([0, y0, semi, semi, y0, 0]); xl = lambda y: tn*y
        ax.fill([xl(0)*IN, xl(y0)*IN, xl(semi)*IN, (xl(semi)+g["ct"])*IN, (xl(y0)+ch(y0))*IN, g["cr_cl"]*IN], [0, y0*IN, semi*IN, semi*IN, y0*IN, 0], color="#F6F7F9", ec=GRID, label="covered by fuselage")
        ax.fill([xl(y0)*IN, xl(semi)*IN, (xl(semi)+g["ct"])*IN, (xl(y0)+ch(y0))*IN], [y0*IN, semi*IN, semi*IN, y0*IN], color="#DCE8FD", ec=BLUE, label="exposed panel")
    ax.axhline(y0*IN, color=MUT, lw=0.8, ls=":"); ax.text(0.2, y0*IN+0.05, "fuselage radius 2.95 in (0.075 m)", fontsize=7, color=MUT)
    Ms = [t["M"] for t in tab]; ax.plot([t["xcp"]*IN for t in tab], [t["ycp"]*IN for t in tab], "o-", color=AMB, label="CFD centre of pressure (M %s)" % "/".join(f"{m:g}" for m in Ms))
    for lab, col, x in (("pivot (selected)", COR, xp), ("0.35 MAC", VIO, g["x_mac_le"]-g["x_le"]+0.35*g["mac_e"]), ("0.45 MAC", TEAL, g["x_mac_le"]-g["x_le"]+0.45*g["mac_e"])):
        ax.plot([x*IN]*2, [0, semi*IN], color=col, lw=1.4 if "sel" in lab else 0.9, ls="-" if "sel" in lab else "--", label=lab)
    ax.set_xlabel("x from canard root LE [in]"); ax.set_ylabel("y [in]"); ax.set_aspect("equal"); ax.legend(frameon=False, fontsize=6.5, loc="lower right", ncol=1); title(ax, "FIG 1.1  CANARD PLANFORM, CP LOCUS, PIVOT CANDIDATES")
    foot(fig, "Source: ssrc.canard_act.cfd (3-D Euler, body + canard, L1 mesh). SI: 1 in = 0.0254 m."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig1_planform.png")); plt.close(fig)
    # FIG 2: worst-case torque vs pivot
    sc = sz["pivot_scan"]; fig, ax = plt.subplots(figsize=(6.4, 3.2)); x = np.array([s["xp_abs"] for s in sc]); T = np.array([s["T_worst"] for s in sc])
    ax.fill_between(x, T*LBFIN, color=BLUE, alpha=0.25); ax.plot(x, T*LBFIN, color=BLUE, lw=1.6); ax.axvline(sz["xp_abs"], color=COR, lw=1.4, label="selected"); 
    ax.axvline(g["x_le"]+g["x_mac_le"]-g["x_le"]+0.35*g["mac_e"], color=VIO, ls="--", lw=0.9, label="0.35 MAC (avionics)"); ax.axvline(g["x_le"]+0.55*g["cr_cl"], color=AMB, ls="--", lw=0.9, label="x = 0.73 m (flutter R2)")
    ax.set_xlabel("pivot x [m] (absolute)"); ax.set_ylabel("worst-case hinge torque, both panels [lbf·in]"); ax.legend(frameon=False, fontsize=7); title(ax, "FIG 1.2  WORST-CASE HINGE TORQUE vs PIVOT POSITION")
    foot(fig, "Worst case over CASES (common.py) at CP +/-0.07 MAC and CFD uncertainty 1.3. 1 lbf·in = 0.113 N·m."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig2_pivot_torque.png")); plt.close(fig)
    # FIG 3: CP vs Mach
    fig, ax = plt.subplots(figsize=(6.4, 3.0)); ax.plot([t["M"] for t in tab], [(t["xcp"]+g["x_le"]-g["x_mac_le"])/g["mac_e"] for t in tab], "o-", color=AMB, label="CFD (exposed panel)")
    ax.plot([0.0, 0.85, 1.2, 1.4], [0.25, 0.25, 0.5, 0.5], "--", color=MUT, label="CP law used by avionics / aeroelastics"); ax.set_xlabel("Mach"); ax.set_ylabel("CP, fraction of exposed MAC"); ax.legend(frameon=False, fontsize=7); ax.set_ylim(0, 0.8)
    title(ax, "FIG 1.3  CENTRE OF PRESSURE vs MACH"); foot(fig, "MAC_e = %.3f m, LE at x = %.3f m (exposed panel)." % (g["mac_e"], g["x_mac_le"])); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig3_cp_mach.png")); plt.close(fig)
    # FIG 4: servo amplitude limit
    a = sz["servo_amp_limit"]; fig, ax = plt.subplots(figsize=(6.4, 3.0)); ax.fill_between(a["f_Hz"], a["A_deg"], color=TEAL, alpha=0.25, label="achievable (rate-limited, 290 deg/s no-load)"); ax.plot(a["f_Hz"], a["A_deg"], color=TEAL, lw=1.6)
    ax.axvline(24, color=COR, lw=1.2, ls="--", label="24 Hz requirement"); ax.axhline(1.0, color=AMB, lw=1.0, ls=":", label="SAS demand: gust peak < 1 deg"); ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("frequency [Hz]"); ax.set_ylabel("max amplitude [deg]"); ax.legend(frameon=False, fontsize=7)
    title(ax, "FIG 2.1  ACTUATOR AMPLITUDE LIMIT vs FREQUENCY"); foot(fig, "DA 26 datasheet rate; load torque is negligible next to the rate limit. SAS demand from analysis/revE_sas_sim.json."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig4_servo_amp.png")); plt.close(fig)
    # FIG 5: backlash phase lag
    fig, ax = plt.subplots(figsize=(6.4, 3.0)); bl = sz["backlash"]
    for w, col in ((0.05, TEAL), (0.1, BLUE), (0.25, AMB), (0.5, COR)):
        r = [b for b in bl if b["backlash_deg"] == w]; ax.plot([b["amp_deg"] for b in r], [-b["phase_deg"] for b in r], "o-", color=col, label=f"{w} deg backlash")
    ax.set_xscale("log"); ax.set_xlabel("command amplitude [deg]"); ax.set_ylabel("describing-function phase lag [deg]"); ax.legend(frameon=False, fontsize=7); title(ax, "FIG 2.2  BACKLASH PHASE LAG IN THE SAS LOOP")
    foot(fig, "Numerical describing function of a backlash (fundamental of the output). DA 26 specifies <= 0.5 deg."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig5_backlash.png")); plt.close(fig)

if __name__ == "__main__": all_figs()
