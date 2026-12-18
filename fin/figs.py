"""Figures for the fin chapter (benny-brand, light mode).  PYTHONPATH=src python3 -m fin.figs -> fin/figs/*.png"""
import os, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "results"); OUT = os.path.join(HERE, "figs"); os.makedirs(OUT, exist_ok=True)
C = dict(blue="#2F6FEB", amber="#E0900A", teal="#139C84", coral="#D8492F", violet="#7A63DB", text="#0B0C0E", mut="#5B6068", grid="#E3E5E9")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": C["grid"], "axes.labelcolor": C["mut"], "xtick.color": C["mut"], "ytick.color": C["mut"], "axes.grid": True, "grid.color": C["grid"], "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})
def foot(fig, fig_no, src):
    fig.text(0.01, 0.01, f"FIG {fig_no}  |  {src}", fontsize=7, color=C["mut"], family="DejaVu Sans Mono"); fig.text(0.99, 0.01, "Benny  2026-12-18", fontsize=7, color=C["mut"], ha="right")
SQFT = 10.7639
sz = json.load(open(os.path.join(R, "sizing.json"))); st = json.load(open(os.path.join(R, "structure.json")))
cfdp = os.path.join(R, "cfd_beta.json"); kcfd = None
if os.path.exists(os.path.join(R, "calibration.json")): kcfd = json.load(open(os.path.join(R, "calibration.json")))

def fig1():
    fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.4)); cols = {"model": C["blue"], "CFD": C["amber"], "CFD, body x1.5": C["coral"]}
    for k, rows in sz["sweep"].items():
        r = [x for x in rows if x["ar"] == 2.4]; a = [x["area"]*SQFT for x in r]
        ax[0].plot(a, [x["Cn_b_dash"] for x in r], color=cols[k], lw=2, label=k)
        if k == "model": ax[1].plot(a, [x["Cn_b_land"] for x in r], color=C["teal"], lw=2)
    for a_ in ax: a_.axhline(0.10, color=C["mut"], lw=1, ls="--"); a_.axvline(0.11*SQFT, color=C["violet"], lw=1)
    ax[0].set_title("Dash, M1.1 at 9,840 ft (3 km)", fontsize=9, loc="left"); ax[1].set_title("Landing, M0.25, 15 % fuel", fontsize=9, loc="left")
    for a_ in ax: a_.set_xlabel("fin area, ft$^2$"); a_.set_ylabel(r"$C_{n\beta}$ per rad")
    ax[0].legend(frameon=False, fontsize=8); fig.tight_layout(rect=(0, 0.04, 1, 1)); foot(fig, "FIN 1", "fin/sizing.py, fin/results/cfd_beta.json; dashed = 0.10 floor, violet = Rev E 1.18 ft2"); fig.savefig(os.path.join(OUT, "cnb_vs_area.png"), dpi=170); plt.close(fig)

def fig2():
    fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.4)); L = st["loads"][:4]
    ax[0].barh([n for n in ("A dive gust","B rudder 3 deg, 0.7 qD","C dash M1.1","D transonic M0.95")][::-1], [l["hinge_Nm_limit"]*0.737562 for l in L][::-1], color=C["blue"])
    cap = st["servo"]["T_available_Nm"]/2*0.737562; ax[0].axvline(cap, color=C["coral"], lw=1.5); ax[0].text(cap, -0.45, " servo limit / FS 2", color=C["coral"], fontsize=7)
    ax[0].set_xlabel("limit hinge moment, lbf ft"); ax[0].set_title("Rudder hinge moment by load case", fontsize=9, loc="left")
    rows = st["stations"]; y = [r["y_m"]/0.0254 for r in rows]; ax[1].plot(y, [r["cap_mm"]/25.4*1000 for r in rows], color=C["amber"], lw=2, label="UD cap, mil"); ax[1].plot(y, [r["web_mm_each"]/25.4*1000 for r in rows], color=C["teal"], lw=2, label="web each, mil")
    ax[1].set_xlabel("span station, in"); ax[1].set_title("Layup thickness vs span, mil", fontsize=9, loc="left"); ax[1].legend(frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); foot(fig, "FIN 2", "fin/structure.py; loads ultimate = 1.5 x limit"); fig.savefig(os.path.join(OUT, "hinge_layup.png"), dpi=170); plt.close(fig)

def fig3():
    g = st["geometry"]; fig, ax = plt.subplots(figsize=(4.8, 4.2)); cr, ct, s, sw = g["cr"], g["ct"], g["semi"], g["sweep_le"]
    X = lambda eta, xi: np.tan(sw)*s*eta+(cr+(ct-cr)*eta)*xi
    P = [(X(0, 0), 0), (X(1, 0), s), (X(1, 1), s), (X(0, 1), 0)]; ax.fill([p[0]/0.0254 for p in P], [p[1]/0.0254 for p in P], color="#F6F7F9", ec=C["text"], lw=1.2)
    for xi, c_, n in ((st["X_F"], C["blue"], "front web"), (st["X_R"], C["coral"], "hinge / rear web")):
        ax.plot([X(0, xi)/0.0254, X(1, xi)/0.0254], [0, s/0.0254], color=c_, lw=1.5); ax.text(X(0.5, xi)/0.0254, s*0.5/0.0254, " "+n, color=c_, fontsize=7, rotation=-60)
    for eta in (0.18, 0.5, 0.82): ax.plot(X(eta, st["X_R"])/0.0254, eta*s/0.0254, "o", color=C["amber"], ms=5)
    ax.set_aspect("equal"); ax.set_xlabel("x aft from nose, in"); ax.set_ylabel("span z, in"); ax.set_title("Fin planform: box, rudder, 3 hinges", fontsize=9, loc="left"); ax.text(X(0.5, 0.85)/0.0254, 0.3*s/0.0254, "rudder", color=C["blue"], fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); foot(fig, "FIN 3", "fin/cad.py geometry.json"); fig.savefig(os.path.join(OUT, "planform.png"), dpi=170); plt.close(fig)
if __name__ == "__main__": fig1(); fig2(); fig3(); print("ok")
