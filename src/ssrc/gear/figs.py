"""Brand-light figures for the gear chapter (US customary labels; SI in captions where useful)."""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from . import common as C, runway
from .common import GP

BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#E3E5E9", "axes.labelcolor": "#0B0C0E", "xtick.color": "#5B6068", "ytick.color": "#5B6068",
                     "axes.grid": True, "grid.color": "#E3E5E9", "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "figure.dpi": 140})
FD = os.path.join(C.ROOT, "figures", "gear"); os.makedirs(FD, exist_ok=True)
S = json.load(open(os.path.join(C.OUT, "summary.json"))); GM = json.load(open(os.path.join(C.OUT, "geometry.json")))
def note(ax, t): ax.annotate(t, (0, -0.22), xycoords="axes fraction", fontsize=7, color="#5B6068")

def f1():
    a = C.aircraft(1.0); d = a["design"]; G = GP["geometry"]; H = G["H_cl"]
    fig, ax = plt.subplots(figsize=(8.5, 3.0))
    x = d.x/0.3048; r = d.r/0.3048
    ax.fill_between(x, -r, r, color="#F6F7F9", ec="#0B0C0E", lw=0.8)
    ax.axhline(-H/0.3048, color="#0B0C0E", lw=1.2); ax.fill_between([0, 9.4], -H/0.3048-0.08, -H/0.3048, color="#E3E5E9")
    for nm, xx, rw in (("main", G["x_main"], G["main_wheel_d"]/2), ("nose", G["x_nose"], G["nose_wheel_d"]/2)):
        zc = -H+rw; ax.add_patch(plt.Circle((xx/0.3048, zc/0.3048), rw/0.3048, color="#0B0C0E"))
        ax.plot([xx/0.3048, xx/0.3048], [-np.interp(xx, d.x, d.r)/0.3048, zc/0.3048], color=BL, lw=2)
    for f, c in (("1.00", TE), ("0.15", CO)):
        ax.plot(S["geometry"]["cases"][f]["x_cg"]/0.3048, 0.0, "v", color=c, ms=7)
    ax.annotate("CG range 6.18-6.59 ft\n(full to 15 % fuel)", (S["geometry"]["cases"]["1.00"]["x_cg"]/0.3048, 0.15), fontsize=7, color=TE)
    th = np.radians(S["geometry"]["theta_tailstrike_deg"]); xm = G["x_main"]/0.3048; L = d.L/0.3048
    ax.plot([xm, L], [-H/0.3048, -H/0.3048+(L-xm)*np.tan(th)], color=AM, ls="--", lw=1)
    ax.annotate(f"tail scrape {S['geometry']['theta_tailstrike_deg']:.1f} deg", (L-2.6, -0.25), fontsize=8, color=AM)
    ax.set_aspect("equal"); ax.set_xlim(-0.2, 9.5); ax.set_ylim(-1.35, 0.6); ax.set_xlabel("x aft of nose, ft"); ax.set_ylabel("z, ft"); ax.set_title("FIG 1.1  Rev E on the ground: tricycle gear, main stations at 6.96 ft, nose 2.62 ft", loc="left", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig1_side_view.png")); plt.close(fig)

def f2():
    sc = GM["scan_xm"]; xm = np.array([r["xm"] for r in sc])/0.3048
    fig, ax = plt.subplots(1, 2, figsize=(8.5, 3.0))
    ax[0].plot(xm, [r["tipback"] for r in sc], color=BL, label="tip-back (15 % fuel CG)"); ax[0].plot(xm, [r["ts"] for r in sc], color=AM, label="tail scrape")
    ax[0].axhline(15, color=CO, lw=0.8, ls=":"); ax[0].set_xlabel("main gear station, ft"); ax[0].set_ylabel("angle, deg"); ax[0].legend(fontsize=7); ax[0].axvline(2.12/0.3048, color="#0B0C0E", lw=0.8)
    ax[1].plot(xm, np.array([r["nose_min"] for r in sc])*100, color=TE, label="nose load, landing CG"); ax[1].plot(xm, np.array([r["nose_max"] for r in sc])*100, color=VI, label="nose load, full fuel")
    ax[1].axhspan(6, 20, color="#F6F7F9"); ax[1].set_xlabel("main gear station, ft"); ax[1].set_ylabel("static nose load, % of weight"); ax[1].legend(fontsize=7); ax[1].axvline(2.12/0.3048, color="#0B0C0E", lw=0.8)
    fig.suptitle("FIG 2.1  Main gear station scan (nose at 2.62 ft, centerline 11.8 in above ground)", x=0.01, ha="left", fontsize=9); fig.tight_layout(); fig.savefig(os.path.join(FD, "fig2_station_scan.png")); plt.close(fig)

def f3():
    r = runway.takeoff(0.65, Vr=30, dmax_deg=30.0); h = np.array(r["hist"])
    fig, ax = plt.subplots(figsize=(7.5, 3.0)); ax.plot(h[:, 0], h[:, 1]/0.514444, color=BL, label="speed, kt")
    ax2 = ax.twinx(); ax2.plot(h[:, 0], h[:, 2], color=AM, label="pitch, deg"); ax2.grid(False); ax2.spines["right"].set_visible(True)
    ax.axvline(h[np.argmax(h[:, 2] > 0.01), 0], color="#5B6068", lw=0.7); ax.set_xlabel("time, s"); ax.set_ylabel("speed, kt", color=BL); ax2.set_ylabel("pitch attitude, deg", color=AM)
    ax.set_title(f"FIG 3.1  Takeoff roll: nose lifts at {r['V_nose_lift']/0.514444:.0f} kt, liftoff {r['V_lof']/0.514444:.0f} kt after {r['x_lof']/0.3048:.0f} ft (canard +/-30 deg)", loc="left", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig3_takeoff.png")); plt.close(fig)

def f4():
    A = S["landing"]["alpha"]; fig, ax = plt.subplots(figsize=(7.5, 3.1))
    for c, col, lab in ((False, CO, "brakes only"), (True, BL, "brakes + drag chute")):
        rr = [a for a in A if a["chute"] == c]; ax.plot([a["alpha"] for a in rr], [a["roll"]/0.3048 for a in rr], "o-", color=col, label=lab)
    ax2 = ax.twinx(); rr = [a for a in A if not a["chute"]]; ax2.plot([a["alpha"] for a in rr], [a["V_td"]/0.514444 for a in rr], "s--", color=AM, label="touchdown speed, kt"); ax2.grid(False); ax2.spines["right"].set_visible(True); ax2.set_ylabel("touchdown speed, kt", color=AM)
    ax.axvline(S["geometry"]["theta_tailstrike_deg"], color="#5B6068", lw=0.8, ls=":"); ax.set_xlabel("touchdown angle of attack, deg"); ax.set_ylabel("ground roll, ft"); ax.legend(fontsize=7, loc="upper right")
    ax.set_title("FIG 4.1  Landing roll and speed vs touchdown attitude (dotted: tail scrape limit)", loc="left", fontsize=9); fig.tight_layout(); fig.savefig(os.path.join(FD, "fig4_landing.png")); plt.close(fig)

def f5():
    T = S["trade"]["options"]; hs = ["3000", "4000", "5000"]; fig, ax = plt.subplots(figsize=(7.5, 3.2)); cols = [BL, CO, VI, TE, AM]
    for o, c in zip(T, cols):
        ax.plot([int(h)/0.3048/1000 for h in hs], [o["TD"][h] for h in hs], "o-", color=c, label=o["name"][:34])
    ax.axhline(1.0, color="#0B0C0E", lw=0.8); ax.set_ylim(0.3, 1.25); ax.set_xlabel("test altitude, kft"); ax.set_ylabel("T/D at M1.1"); ax.legend(fontsize=6.5, loc="lower right")
    ax.set_title("FIG 5.1  Effect of each gear concept on T/D at M1.1 (Rev E 3-D CFD baseline)", loc="left", fontsize=9); fig.tight_layout(); fig.savefig(os.path.join(FD, "fig5_trade_TD.png")); plt.close(fig)

def f6():
    rows = S["mass"]["rows"]; fig, ax = plt.subplots(figsize=(7.5, 3.2)); names = [r["item"][:34] for r in rows]; y = np.arange(len(rows))[::-1]
    ax.barh(y, [r["nom"]/0.45359237 for r in rows], color=BL); ax.errorbar([r["nom"]/0.45359237 for r in rows], y, xerr=[[ (r["nom"]-r["lo"])/0.45359237 for r in rows], [(r["hi"]-r["nom"])/0.45359237 for r in rows]], fmt="none", ecolor=AM, lw=1.2)
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=7); ax.set_xlabel("mass, lb (bar nominal, whisker low-high)")
    tot = S["mass"]["totals"]; ax.set_title(f"FIG 6.1  Bottom-up gear mass {tot['nom']/0.45359237:.2f} lb ({tot['nom']:.2f} kg) vs {(0.35+0.30)/0.45359237:.2f} lb allowance", loc="left", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig6_mass.png")); plt.close(fig)

def f7():
    A = S["takeoff"]["authority"]; fig, ax = plt.subplots(figsize=(6.5, 3.0))
    for xm, c in ((2.05, TE), (2.12, BL), (2.20, VI)):
        rr = [a for a in A if abs(a["xm"]-xm) < 0.04]; ax.plot([a["dmax"] for a in rr], [a["V_nose"]/0.514444 for a in rr], "o-", color=c, label=f"main at {xm/0.3048:.2f} ft")
    ax.set_xlabel("canard travel, deg (nose up)"); ax.set_ylabel("nose-lift speed, kt"); ax.legend(fontsize=7); ax.set_title("FIG 3.2  Rotation authority: nose-lift speed vs canard travel and main station (full fuel)", loc="left", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "fig3b_rotation_authority.png")); plt.close(fig)

if __name__ == "__main__":
    for f in (f1, f2, f3, f4, f5, f6, f7): f()
    print(os.listdir(FD))
