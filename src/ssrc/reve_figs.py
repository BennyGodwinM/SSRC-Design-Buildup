"""Rev E figures (Benny brand, light mode, US units). python3 -m ssrc.reve_figs -> figures/revE/*.png"""
import json, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .reve import *
from .reve_analysis import MACHS, hh
from .design import ROOT
BLUE, AMB, TEAL, COR, VIO = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; INK, MUT, HAIR = "#0B0C0E", "#5B6068", "#E3E5E9"
FT = 3.28084
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": HAIR, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "axes.grid": True, "grid.color": HAIR, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})
OUT = os.path.join(ROOT, "figures", "revE")
def foot(fig, t): fig.text(0.01, -0.035, t, fontsize=6.5, color=MUT, family="monospace")
def save(fig, n): fig.savefig(os.path.join(OUT, n), dpi=170, bbox_inches="tight"); plt.close(fig)

def threeview():
    P = load_E(); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d; can = canard_surface(P); fig, ax = plt.subplots(2, 1, figsize=(9, 5.6), gridspec_kw=dict(height_ratios=[1.5, 1]))
    x, r = d.x, d.r; a = ax[0]; a.fill_between(x*FT, r*FT, -r*FT, color="#EEF1F6", ec=INK, lw=0.7)
    e = d.x_eng_face; a.add_patch(plt.Rectangle((e*FT, -d.r_eng_casing*FT), d.engine.length*FT, 2*d.r_eng_casing*FT, color=AMB, alpha=0.45, ec=INK, lw=0.6))
    for s, col in ((d.wing, BLUE), (can, TEAL)):
        for sg in (1, -1):
            xl = s["x_le"]; sw = np.tan(s["sweep_le"]); a.fill(np.array([xl, xl+sw*s["semi"], xl+sw*s["semi"]+s["ct"], xl+s["cr"]])*FT, np.array([0, sg*s["semi"], sg*s["semi"], 0])*FT, color=col, alpha=0.8, ec=INK, lw=0.7)
    a.plot(R.ms["x_cg"]*FT, 0, "o", color=COR); a.annotate("CG (dash)", (R.ms["x_cg"]*FT, 0.12), color=COR, fontsize=8)
    a.set_aspect("equal"); a.set_xlabel("x [ft]"); a.set_ylabel("y [ft]"); a.set_title("FIG E.1  Rev E planform: delta wing (blue), canard (teal), engine envelope (amber)", loc="left", fontsize=9, color=INK)
    b = ax[1]; b.fill_between(x*FT, r*FT, -r*FT, color="#EEF1F6", ec=INK, lw=0.7); v = d.vtail
    xl = v["x_le"]; b.fill(np.array([xl, xl+np.tan(v["sweep_le"])*v["semi"], xl+np.tan(v["sweep_le"])*v["semi"]+v["ct"], xl+v["cr"]])*FT, np.array([0, v["semi"], v["semi"], 0])*FT, color=VIO, alpha=0.8, ec=INK, lw=0.7)
    b.set_aspect("equal"); b.set_xlabel("x [ft]"); b.set_ylabel("z [ft]"); b.set_title("Side view: fin (violet)", loc="left", fontsize=9, color=INK)
    foot(fig, "Source: params/ssrc1_revE.json; length %.2f ft (%.2f m), wing %.2f ft2 (%.3f m2), canard %.3f ft2, fin %.2f ft2." % (d.L*FT, d.L, d.wing["area"]*FT**2, d.wing["area"], can["area"]*FT**2, v["area"]*FT**2)); save(fig, "fig_E1_planform.png")

def sm_fig(o):
    fig, ax = plt.subplots(figsize=(8, 4.2)); Ms = np.array(MACHS)
    get = lambda mode, frac, aft: [r for r in o["sm_table"] if r["mode"] == mode and r["fuel_frac"] == frac and r["aft"] == aft][0]["SM"]
    for (frac, aft, col, lab) in ((1.0, 0.0, BLUE, "takeoff, fuel forward"), (1.0, 1.0, AMB, "full fuel aft"), (0.15, 0.0, COR, "landing, 15 % fuel fwd")):
        y = np.array([get("nominal", frac, aft)[str(M)] for M in MACHS]); lo = np.array([get("full", frac, aft)[str(M)] for M in MACHS]); hi = np.array([get("none", frac, aft)[str(M)] for M in MACHS])
        ax.plot(Ms, y, "-o", color=col, ms=3, label=lab); ax.fill_between(Ms, lo, hi, color=col, alpha=0.12)
    ax.axhline(0, color=INK, lw=0.8); ax.set_xlabel("Mach"); ax.set_ylabel("static margin [% MAC]"); ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("FIG E.2  Static margin vs Mach; bands = no / 1.5x VLM canard-wake interference", loc="left", fontsize=9, color=INK)
    foot(fig, "Source: reve.py (component build-up + vortex-lattice interference; interference fades M 0.85 to 1.2, ASSUMED). Policy: fuel forward below M0.9, aft above."); save(fig, "fig_E2_static_margin.png")

def sweep_fig(o):
    s = o["canard_sweep"]; fig, ax = plt.subplots(1, 2, figsize=(9, 3.6)); A = [r["canard_area"]*FT**2 for r in s]
    ax[0].plot(A, [r["SM"]["1.1"] for r in s], "-o", color=AMB, label="M1.1"); ax[0].plot(A, [r["SM"]["0.3"] for r in s], "-o", color=BLUE, label="M0.3")
    ax[0].set_xlabel("canard area [ft2]"); ax[0].set_ylabel("static margin [% MAC]"); ax[0].legend(frameon=False); ax[0].set_title("FIG E.3  Canard size vs margin (wing re-placed, TE at fuselage end)", loc="left", fontsize=8, color=INK)
    ax[1].plot(A, [r["dSM"] for r in s], "-o", color=VIO, label="M0.3 to M1.1 shift"); ax[1].plot(A, [r["CLm_trim_M03"]*40 for r in s], "-o", color=TEAL, label="trimmed CLmax x 40 (M0.3)")
    ax[1].set_xlabel("canard area [ft2]"); ax[1].legend(frameon=False, fontsize=8); foot(fig, "Source: reve_analysis.canard_sweep; wing slides aft for each size until its trailing edge hits x = L - 0.04 m."); save(fig, "fig_E3_canard_sweep.png")

def trim_fig(o):
    t = o["trim"]; fig, ax = plt.subplots(figsize=(7, 3.6)); M = [r["M"] for r in t]
    ax.plot(M, [r["canard_deg"] for r in t], "-o", color=BLUE, label="1 g trim"); ax.plot(M, [r["canard_3g_deg"] for r in t], "-o", color=AMB, label="3 g trim")
    ax.set_xlabel("Mach"); ax.set_ylabel("canard deflection [deg]"); ax.legend(frameon=False); ax.set_title("FIG E.4  Trim deflection (limit +/-20 deg)", loc="left", fontsize=9, color=INK)
    foot(fig, "Source: reve_analysis.trim_table, 60 % fuel, aft transfer above M0.9."); save(fig, "fig_E4_trim.png")

def sas_fig(o):
    L = o["sas_long"]; T = o["sas_lat"]; fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.8)); lab = [f'M{r["M"]}\n{r["case"].split(",")[0]}' for r in L]; xi = np.arange(len(L))
    ax[0].bar(xi-0.2, [r["open"]["zeta"] if r["open"]["zeta"] else 0 for r in L], 0.4, color=MUT, label="open loop (0 = unstable)"); ax[0].bar(xi+0.2, [r["closed"]["zeta"] for r in L], 0.4, color=BLUE, label="with SAS")
    ax[0].set_xticks(xi); ax[0].set_xticklabels(lab, fontsize=6, rotation=0); ax[0].set_ylabel("short-period damping ratio"); ax[0].legend(frameon=False, fontsize=7); ax[0].set_title("FIG E.5a  Pitch SAS", loc="left", fontsize=9, color=INK)
    xj = np.arange(len(T)); ax[1].bar(xj-0.2, [r["open"]["dr_zeta"] for r in T], 0.4, color=MUT, label="open loop"); ax[1].bar(xj+0.2, [(r["closed"]["zeta_min"] if r["closed"] else 0) for r in T], 0.4, color=TEAL, label="yaw damper (min of all modes)")
    ax[1].set_xticks(xj); ax[1].set_xticklabels([f'M{r["M"]}' for r in T], fontsize=7); ax[1].set_ylabel("Dutch-roll damping ratio"); ax[1].legend(frameon=False, fontsize=7); ax[1].set_title("FIG E.5b  Yaw damper", loc="left", fontsize=9, color=INK)
    foot(fig, "Source: reve_analysis.long_sas / lat_sas. 2nd-order servo 60 rad/s (150 rad/s supersonic), 15 ms latency; first-order stability derivatives (+/-25 %)."); save(fig, "fig_E5_sas.png")

def act_fig(o):
    r = [x for x in o["sas_long"] if x["M"] == 1.2][0]["closed"].get("max_zeta_gm6", []); r2 = [x for x in o["sas_long"] if x["M"] == 1.1 and x["h"] == 3000.0][0]["closed"].get("max_zeta_gm6", [])
    fig, ax = plt.subplots(figsize=(6.5, 3.6)); (ax.plot([a["wa"]/(2*np.pi) for a in r2], [a["zeta"] for a in r2], "-o", color=BLUE, label="M1.1, 9,840 ft") if r2 else None); (ax.plot([a["wa"]/(2*np.pi) for a in r], [a["zeta"] for a in r], "-o", color=AMB, label="M1.2") if r else None); ax.text(0.5,0.5,"no supersonic point has a stiff stable short period after CFD calibration (see SAS table)",transform=ax.transAxes,ha="center",fontsize=7) if not (r or r2) else None
    ax.set_xlabel("servo bandwidth [Hz]"); ax.set_ylabel("best short-period damping with 2x gain margin"); ax.legend(frameon=False); ax.set_title("FIG E.6  Supersonic pitch damping is servo-limited", loc="left", fontsize=9, color=INK)
    foot(fig, "Source: reve_analysis.max_damping; 15 ms latency. M1.1 is statically unstable open loop after the CFD calibration, so only M1.2 is shown; see the SAS table."); save(fig, "fig_E6_servo.png")

def run():
    o = json.load(open(os.path.join(ROOT, "analysis", "revE_results.json"))); os.makedirs(OUT, exist_ok=True)
    threeview(); sm_fig(o); sweep_fig(o); trim_fig(o); sas_fig(o); act_fig(o)
if __name__ == "__main__": run()
