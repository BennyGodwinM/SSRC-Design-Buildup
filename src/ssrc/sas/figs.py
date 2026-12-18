"""Figures for the SAS chapter (Benny brand, light).  python3 -m ssrc.sas.figs -> docs/sas/figures/*.png"""
import json, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ..design import ROOT
D = os.path.join(ROOT, "analysis", "sas"); O = os.path.join(ROOT, "docs", "sas", "figures"); os.makedirs(O, exist_ok=True)
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; INK, MUT, GRID = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": GRID, "axes.labelcolor": INK, "xtick.color": MUT, "ytick.color": MUT, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "font.family": "DejaVu Sans"})
def cap(fig, s): fig.text(0.01, -0.03, s, fontsize=6.8, family="monospace", color=MUT, ha="left", va="top", wrap=True)
LC = json.load(open(os.path.join(D, "linear_checks.json"))); RP = json.load(open(os.path.join(D, "robust_pitch.json"))); SC = json.load(open(os.path.join(D, "scenarios.json"))); TR = json.load(open(os.path.join(D, "scenario_traces.json")))
GS = json.load(open(os.path.join(D, "gain_schedule.json"))); EA = json.load(open(os.path.join(D, "elevon_authority.json")))

def fig_margins():
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.1))
    for key, col, lab in (("dense_A", BL, "Rev E.4, 24 Hz servo"),):
        R = LC[key]; M = [r["M"] for r in R]; nom = lambda k: [r["nom"][k] for r in R]
        ax[0].plot(M, [min(x, 30) for x in nom("GM_up_dB")], color=col, label=lab); ax[1].plot(M, nom("PM_deg"), color=col)
        ax[2].plot(M, [100*r["SM"] for r in R], color=col, ls=":" if key == "dense_B" else "-")
    R = LC["dense_A_250"]; M = [r["M"] for r in R]; ax[0].plot(M, [min(r["nom"]["GM_up_dB"], 30) for r in R], color=BL, ls="--", lw=0.9, label="Table A, 40 Hz servo"); ax[1].plot(M, [r["nom"]["PM_deg"] for r in R], color=BL, ls="--", lw=0.9)
    ax[0].axhline(6, color=CO, lw=0.8, ls="--"); ax[1].axhline(45, color=CO, lw=0.8, ls="--")
    ax[0].set_ylabel("gain margin up [dB]"); ax[1].set_ylabel("phase margin [deg]"); ax[2].set_ylabel("static margin, model [% MAC]")
    for a in ax: a.set_xlabel("Mach")
    ax[0].legend(frameon=False, fontsize=7); ax[0].set_ylim(0, 16); ax[1].set_ylim(0, 90)
    cap(fig, "FIG 5.1  Pitch SAS margins vs Mach with scheduled gains (24 Hz servo, 7.7 ms latency, 59 Hz notch). Dashed: spec 6 dB / 45 deg. Source: analysis/sas/linear_checks.json (dense_A, dense_B)")
    fig.savefig(os.path.join(O, "fig5_1_margins_vs_mach.png"), dpi=170, bbox_inches="tight"); plt.close(fig)

def fig_servo():
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.1))
    for n, col in (("n0.25", BL), ("n1.1", AM)):
        S = RP["servo"][n]; S["150.0"] = None
        pts = []
        for wa, o in S.items():
            if o is None: continue
            mg = [m["mg"] for m in o["members"] if m["mg"]]; pts.append((float(wa), min(min(m["GM_up_dB"], 30) for m in mg), min(m["PM_deg"] for m in mg)))
        nd = RP["nodes"][n]; mg = [m["mg"] for m in nd["members"] if m["mg"]]; pts.append((150.0, min(min(m["GM_up_dB"], 30) for m in mg), min(m["PM_deg"] for m in mg)))
        pts.sort(); w = [p[0]/(2*np.pi) for p in pts]
        ax[0].plot(w, [p[1] for p in pts], "o-", color=col, label=n.replace("n", "M")); ax[1].plot(w, [p[2] for p in pts], "o-", color=col)
    ax[0].axhline(6, color=CO, lw=0.8, ls="--"); ax[1].axhline(45, color=CO, lw=0.8, ls="--"); ax[0].set_xlabel("servo bandwidth [Hz]"); ax[1].set_xlabel("servo bandwidth [Hz]")
    ax[0].set_ylabel("worst gain margin up [dB]"); ax[1].set_ylabel("worst phase margin [deg]"); ax[0].legend(frameon=False)
    cap(fig, "FIG 5.2  Servo bandwidth requirement: worst margin across the static-margin family (-10..+15 points) at M0.25 (landing, 15% fuel) and M1.1 (3 km, 30% fuel). Spec dashed. Source: analysis/sas/robust_pitch.json (servo)")
    fig.savefig(os.path.join(O, "fig5_2_servo_bandwidth.png"), dpi=170, bbox_inches="tight"); plt.close(fig)

def fig_floor():
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.1)); F = json.load(open(os.path.join(D, "pre_E4", "robust_pitch.json")))["floor"]   # SM-floor sweep from the Rev E.3 run (still the floor evidence)
    for wa, col in (("150.0", BL), ("250.0", AM)):
        sm = sorted(F, key=float); x = [100*float(s) for s in sm]
        g = lambda s, f: f([m["mg"] for m in F[s][wa]["members"] if m["mg"]])
        ax[0].plot(x, [g(s, lambda mg: min(min(m["GM_up_dB"], 30) for m in mg)) for s in sm], "o-", color=col, label="%d Hz servo" % round(float(wa)/(2*np.pi)))
        ax[1].plot(x, [g(s, lambda mg: min(m["PM_deg"] for m in mg)) for s in sm], "o-", color=col)
    ax[0].axhline(6, color=CO, lw=0.8, ls="--"); ax[1].axhline(45, color=CO, lw=0.8, ls="--")
    for a in ax: a.set_xlabel("lowest static margin in family [% MAC] (family 25 points wide)")
    ax[0].set_ylabel("worst GM up [dB]"); ax[1].set_ylabel("worst PM [deg]"); ax[0].legend(frameon=False)
    cap(fig, "FIG 5.3  Static-margin floor: how far aft the CG may go for one gain set to hold 6 dB / 45 deg across a 25-point SM family (M1.1, 3 km; Rev E.3 run, not repeated for E.4). Source: analysis/sas/pre_E4/robust_pitch.json (floor)")
    fig.savefig(os.path.join(O, "fig5_3_sm_floor.png"), dpi=170, bbox_inches="tight"); plt.close(fig)

def fig_gains():
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.0)); M = GS["M"]; P = np.array(GS["pitch"]); La = np.array(GS["lat"]); qp = np.array(GS["qp"])
    for j, (lab, col) in enumerate((("Kq [rad/(rad/s)]", BL), ("Kn [rad/g]", AM), ("Ki [rad/(g s)]", TE))): ax[0].semilogy(M, P[:, j]*qp/qp[0]*0+P[:, j], "o-", color=col, label=lab)
    for j, (lab, col) in enumerate((("Kp", BL), ("Kip", AM), ("Kr", TE))): ax[1].semilogy(M, La[:, j], "o-", color=col, label=lab)
    ax[2].plot(M, np.array(GS["qp"])/1000, "o-", color=VI); ax[2].set_ylabel("q at node [kPa]")
    ax[0].set_ylabel("pitch gains at node q"); ax[1].set_ylabel("roll/yaw gains at node q"); ax[0].legend(frameon=False, fontsize=7); ax[1].legend(frameon=False, fontsize=7)
    for a in ax: a.set_xlabel("Mach")
    cap(fig, "FIG 5.4  Gain schedule (table A) at design dynamic pressure; in flight gains scale with q_node/q and interpolate in Mach. Source: sim/sas/gain_schedule.csv")
    fig.savefig(os.path.join(O, "fig5_4_gain_schedule.png"), dpi=170, bbox_inches="tight"); plt.close(fig)

def fig_scen():
    fig, ax = plt.subplots(2, 3, figsize=(10.5, 5.2)); 
    def pl(a, i, keys, cols, lab, xl=None):
        T = TR[str(i)]
        for k, c, l in zip(keys, cols, lab): a.plot(T["t"], T[k], color=c, label=l)
        a.legend(frameon=False, fontsize=7); a.set_xlabel("t [s]")
    pl(ax[0, 0], 0, ["nz", "alpha"], [BL, AM], ["nz [g]", "alpha [deg]"]); ax[0, 0].set_title("1 to 2 g step, M1.1 3 km", fontsize=8.5, loc="left")
    pl(ax[0, 1], 3, ["nz", "alpha", "d_canard"], [BL, AM, TE], ["nz [g]", "alpha [deg]", "canard [deg]"]); ax[0, 1].set_title("3 deg alpha gust, M1.1", fontsize=8.5, loc="left")
    pl(ax[0, 2], 5, ["phi", "p"], [BL, AM], ["bank [deg]", "p [deg/s]"]); ax[0, 2].set_title("60 deg bank, rate limit 150 deg/s", fontsize=8.5, loc="left")
    pl(ax[1, 0], 1, ["nz", "alpha"], [BL, AM], ["nz [g]", "alpha [deg]"]); ax[1, 0].set_title("1 to 2 g step, SM -10 pts (aft CG)", fontsize=8.5, loc="left")
    pl(ax[1, 1], 6, ["alpha", "beta", "d_elevon"], [BL, AM, TE], ["alpha [deg]", "beta [deg]", "elevon [deg]"]); ax[1, 1].set_title("landing approach, 3 deg gusts", fontsize=8.5, loc="left")
    pl(ax[1, 2], 4, ["p", "d_elevon", "beta"], [CO, TE, AM], ["p [deg/s]", "elevon [deg]", "beta [deg]"]); ax[1, 2].set_title("beta gust 2 deg + free-play: elevon saturates", fontsize=8.5, loc="left")
    cap(fig, "FIG 5.5  Nonlinear 6-DOF closed-loop responses with servo rate/authority limits, 7.7 ms latency, 59 Hz notch. Source: ssrc.sas.scenarios, analysis/sas/scenario_traces.json")
    fig.tight_layout(); fig.savefig(os.path.join(O, "fig5_5_scenarios.png"), dpi=170, bbox_inches="tight"); plt.close(fig)

def fig_auth():
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.1))
    q = [r["q"]/1000 for r in EA]; o = np.argsort(q)
    ax[0].semilogy(np.array(q)[o], np.array([r["beta_max_deg"] for r in EA])[o], "o-", color=CO, label="baseline hinge (DA 26, 38 % panel)"); ax[0].semilogy(np.array(q)[o], np.array([r["beta_max_deg_option"] for r in EA])[o], "s--", color=AM, lw=0.9, label="balanced hinge option, +-5 deg to 74 kPa (PR #39, not adopted)"); ax[0].axhline(2.0, color=INK, lw=0.8, ls="--", label="2 deg design sideslip/gust")
    ax[0].set_xlabel("dynamic pressure [kPa]"); ax[0].set_ylabel("max steady sideslip [deg]"); ax[0].legend(frameon=False, fontsize=7)
    ax[1].plot(np.array(q)[o], np.array([r["Cl_b"] for r in EA])[o], "o-", color=BL); ax[1].set_xlabel("dynamic pressure [kPa]"); ax[1].set_ylabel("Cl_beta [1/rad]"); ax[1].axhline(-0.08, color=TE, lw=0.8, ls="--")
    cap(fig, "FIG 5.6  Roll authority vs dihedral effect, Rev E.4 tip fins: Cl_beta -0.16..-0.21 /rad against split elevons limited by hinge moment (1.9 deg at 86 kPa, scaling 1/q; 20 deg stop at low q). Source: analysis/sas/elevon_authority.json")
    fig.savefig(os.path.join(O, "fig5_6_roll_authority.png"), dpi=170, bbox_inches="tight"); plt.close(fig)

if __name__ == "__main__":
    for f in (fig_margins, fig_servo, fig_floor, fig_gains, fig_scen, fig_auth): f()
    print(os.listdir(O))
