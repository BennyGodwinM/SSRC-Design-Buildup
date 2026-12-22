import os, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .build2 import cfgs, OUT, FIG
from .oml import abm_req
from . import area as A
BL, GR, RD, OR = "#2f6fed", "#555555", "#c0392b", "#e08a1e"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": "#222", "axes.grid": True, "grid.alpha": 0.25})
G, R = cfgs(); g = G["long"]; f = G["fwd"]; x = g.x; mm = 1e3

def fig_profile():
    X = x*mm; Xf = f.x*mm
    fig, ax = plt.subplots(2, 1, figsize=(12, 6.4))
    for a, (x0, x1, t) in zip(ax, ((0, 1450, "Forward body x 0-1450 mm (0-57 in): duct, tank, avionics"), (1300, 2600, "Aft body x 1300-2600 mm (51-102 in): engine, ABM-1, tail"))):
        for s in (1, -1):
            a.plot(X, s*g.oml*mm, color="k", lw=1.6, label="G.2 skin, engine at master station, L 2570 mm" if s == 1 else None)
            a.plot(X, s*g.r_master0*mm, color=GR, lw=0.9, ls="--", label="frozen G.2 master skin" if s == 1 else None)
            a.plot(Xf, s*f.oml*mm, color=OR, lw=0.9, label="secondary: engine 70 mm forward, L 2500 mm" if s == 1 else None)
            a.plot(X, s*g.duct_outer()*mm, color=BL, lw=1.0, label="duct outer wall" if s == 1 else None)
        tm = (x >= 0.08) & (x <= g.tank_end())
        for s in (1, -1): a.fill_between(X[tm], s*(g.duct_outer()+g.pk["t_tank_in"])[tm]*mm, s*(g.oml-g.pk["t_tank_out"])[tm]*mm, color=BL, alpha=0.18, label="fuel annulus (6.87 L usable after deductions)" if s == 1 else None)
        xr, rr = abm_req(); sh = g.xe-g.pk["abm_flange"]
        a.fill_between((xr+sh)*mm, -rr*mm, rr*mm, color=RD, alpha=0.25, label="ABM-1 blanketed outer")
        xc = np.array([g.xf, g.xt, g.xe]); rc = np.array([g.r_cas, g.r_cas, 0.0695]); a.fill_between(xc*mm, -rc*mm, rc*mm, color=RD, alpha=0.2, label="P550 casing (flange 139 mm)")
        a.set_xlim(x0, x1); a.set_ylim(-125, 125); a.set_ylabel("radius, mm"); a.set_title(t, loc="left", fontsize=9)
    ax[0].axvspan(200, 500, color="#2a9d8f", alpha=0.12); ax[0].text(350, 112, "boards 200-500", ha="center", fontsize=7)
    ax[0].axvspan(620, 720, color="#8e44ad", alpha=0.12); ax[0].text(670, 112, "canard servos", ha="center", fontsize=7)
    ax[0].text(590, -118, "nose-gear pocket 450-725", ha="center", fontsize=7)
    ax[1].text(2050, 105, "tail 75.6 mm over x 2000-2300 (ABM-1 + 0.4 mm skin)", fontsize=7)
    ax[0].legend(loc="upper left", fontsize=6.5, ncol=3); ax[1].legend(loc="lower left", fontsize=6.5, ncol=2)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig1_profile.png"), dpi=130); plt.close(fig)

def fig_sections():
    xs = [0.12, 0.30, 0.50, 0.80, 1.10, 1.40, 1.80, 2.10]
    fig, axs = plt.subplots(2, 4, figsize=(11, 5.6)); th = np.linspace(0, 2*np.pi, 200)
    for a, xx in zip(axs.ravel(), xs):
        i = np.argmin(abs(x-xx)); r = g.oml[i]*mm; rd = g.duct_outer()[i]*mm; rdi = rd-g.pk["t_duct"]*mm
        a.fill(r*np.cos(th), r*np.sin(th), color="#dfe8fb"); a.fill(rd*np.cos(th), rd*np.sin(th), color="white"); a.plot(r*np.cos(th), r*np.sin(th), "k", lw=1.2)
        a.plot(rd*np.cos(th), rd*np.sin(th), color=BL, lw=0.9)
        if xx >= g.xf: a.fill(g.r_cas*mm*np.cos(th), g.r_cas*mm*np.sin(th), color="#f3c6c0")
        if 0.2 <= xx <= 0.5:
            ph = np.radians(np.linspace(-37.5, 37.5, 30)); 
            for c0 in (0, 180):
                p = ph+np.radians(c0); a.fill_between([0], [0], [0]); a.plot((rd+7)*np.cos(p), (rd+7)*np.sin(p), color="#2a9d8f", lw=3)
        if 0.2 <= xx <= 1.02: a.add_patch(plt.Rectangle((-14, r-23.5), 28, 23.5, fc="none", ec=OR, lw=1.4))   # cell stack
        a.set_aspect("equal"); a.set_xlim(-125, 125); a.set_ylim(-125, 125); a.set_title(f"x {xx:.2f} m ({xx*39.37:.1f} in): skin R {r:.1f} mm ({r/25.4:.2f} in), duct R {rdi:.1f}", fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig2_sections.png"), dpi=130); plt.close(fig)

def fig_area():
    import csv
    rows = list(csv.DictReader(open(os.path.join(OUT, "area_curve_G2_long.csv")))); X = np.array([float(r["x_m"]) for r in rows])
    cols = ["S_body_net_m2", "S_wing_exposed_m2", "S_canard_exposed_m2", "S_upfins_m2", "S_dorsal_spine_m2", "S_main_gear_blisters_m2", "S_nose_gear_pocket_m2"]
    fig, ax = plt.subplots(figsize=(10, 4)); ys = [np.array([float(r[c]) for r in rows])*1e4 for c in cols]
    ax.stackplot(X, ys, labels=[c.replace("S_", "").replace("_m2", "") for c in cols], colors=["#9db8f2", BL, "#2a9d8f", "#8e44ad", OR, RD, "#999"])
    ax.plot(X, np.array([float(r["S_total_net_m2"]) for r in rows])*1e4, "k", lw=1); ax.set_xlabel("x, m"); ax.set_ylabel("cross-section area, cm2 (1 in2 = 6.45 cm2)"); ax.legend(fontsize=7, ncol=4, loc="upper left"); ax.set_title("Rev G.2 net cross-section area curve (inlet capture removed), engine at master station")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig3_area.png"), dpi=130); plt.close(fig)

def fig_trade():
    S = json.load(open(os.path.join(OUT, "study.json"))); fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    b = [s["bump_mm"] for s in S["bump_sweep"]]; ax[0].plot(b, [s["usable_L"] for s in S["bump_sweep"]], "o-", color=BL); ax[0].axhline(6.87, color=RD, ls="--"); ax[0].set_xlabel("uniform bump on the tight skin, mm"); ax[0].set_ylabel("usable fuel, L"); ax[0].set_title("Strict recut: fuel vs bump (x 0.30-1.214)")
    ax[1].bar(["frozen\nmaster", "strict\nrecut", "G.2 long\nshaped", "G.2 long\nuniform", "G.2 fwd\nshaped"], [S["master_frozen"]["D_N"], S["bump_sweep"][0]["D_N"], R["long"]["D_N"], R["long"]["D_uniform_N"], R["fwd"]["D_N"]], color=["#999", "#999", BL, "#9db8f2", OR]); ax[1].set_ylabel("slender-body wave drag, N (M1.05, 8 km)"); ax[1].set_title("Area-rule screening, fuel closed except strict")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig4_trade.png"), dpi=130); plt.close(fig)

def fig_growth():
    fig, ax = plt.subplots(figsize=(8, 3.2))
    for k, c in (("long", BL), ("fwd", OR)):
        ax.plot(R[k]["knots_x"], R[k]["growth_mm"], "o-", color=c, label=f"{k}: uniform-equivalent {R[k]['uniform_equiv_mm']:.1f} mm")
    ax.set_xlabel("x, m"); ax.set_ylabel("skin growth over frozen master, mm"); ax.legend(); ax.set_title("Optimised growth shape (min screening drag s.t. 6.87 L usable)")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig5_growth.png"), dpi=130); plt.close(fig)

if __name__ == "__main__":
    fig_profile(); fig_sections(); fig_area(); fig_trade(); fig_growth(); print(os.listdir(FIG))
