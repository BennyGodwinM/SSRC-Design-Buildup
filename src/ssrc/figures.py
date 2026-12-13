"""All report/deck/HTML figures, generated from the models (never hand-edited). Output: figures/*.png, figures/dash.gif"""
import os, json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from .design import Design, ROOT
from .aero import Aero
from .stability import Stab, modes
from .mass import summary
from .performance import Perf
from .atmos import isa
from .sim import Sim, boom_check

FIG = os.path.join(ROOT, "figures")
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
M2FT, N2LBF, KG2LB, M2IN2, CM2IN2, MPS2KT = 3.2808399, 0.2248089, 2.2046226, 1550.0031/1e4, 0.15500031, 1.9438445
def sec(ax, axis, f, finv, label):
    """secondary axis showing the SI value (US customary is primary)"""
    s = ax.secondary_xaxis("top", functions=(f, finv)) if axis == "x" else ax.secondary_yaxis("right", functions=(f, finv))
    (s.set_xlabel if axis == "x" else s.set_ylabel)(label, fontsize=8); s.tick_params(labelsize=7); return s
C = {"blue": "#1f5fbf", "red": "#c43b3b", "grn": "#2e8b57", "gry": "#666666", "org": "#d98a1c"}

def three_view(d):
    fig, ax = plt.subplots(2, 1, figsize=(10, 6.2), gridspec_kw={"height_ratios": [1.1, 1]})
    x, r = d.x, d.r
    # side view
    a = ax[0]; a.fill_between(x, r, -r, color="#cfd8e8", ec="k", lw=0.8)
    vt = d.vtail; xs = [vt["x_le"], vt["x_le"]+np.tan(vt["sweep_le"])*vt["semi"], vt["x_le"]+np.tan(vt["sweep_le"])*vt["semi"]+vt["ct"], vt["x_le"]+vt["cr"]]
    a.fill([xs[0], xs[1], xs[2], xs[3]], [0.05, 0.05+vt["semi"], 0.05+vt["semi"], 0.05], color="#9db4d8", ec="k")
    a.add_patch(plt.Circle((Stab(d).x_cg, 0), 0.03, color=C["red"])); a.annotate("CG", (Stab(d).x_cg, 0.04), color=C["red"])
    xe = d.x_eng_face; a.add_patch(plt.Rectangle((xe, -d.r_eng_casing), d.engine.length, 2*d.r_eng_casing, fc="#e0a35a", ec="k", alpha=0.8)); a.text(xe+0.05, 0, d.engine.name.split()[1] if len(d.engine.name.split()) > 1 else "engine", fontsize=8)
    a.set_aspect("equal"); a.set_title("SSRC-1 side view (to scale)"); a.set_xlabel("x [ft]"); a.set_ylabel("z [ft]")
    a.xaxis.set_major_formatter(lambda v, p: f"{v*M2FT:.1f}"); a.yaxis.set_major_formatter(lambda v, p: f"{v*M2FT:.1f}"); sec(a, "x", lambda v: v, lambda v: v, "x [m]")
    # top view
    b = ax[1]; b.fill_between(x, r, -r, color="#cfd8e8", ec="k", lw=0.8)
    for s, col in ((d.wing, "#9db4d8"), (d.htail, "#b8c9e6")):
        t = np.tan(s["sweep_le"]); X = [s["x_le"], s["x_le"]+t*s["semi"], s["x_le"]+t*s["semi"]+s["ct"], s["x_le"]+s["cr"]]
        Y = [0, s["semi"], s["semi"], 0]
        b.fill(X, Y, color=col, ec="k"); b.fill(X, [-y for y in Y], color=col, ec="k")
    b.set_aspect("equal"); b.set_title("Top view"); b.set_xlabel("x [ft]"); b.set_ylabel("y [ft]")
    b.xaxis.set_major_formatter(lambda v, p: f"{v*M2FT:.1f}"); b.yaxis.set_major_formatter(lambda v, p: f"{v*M2FT:.1f}"); sec(b, "x", lambda v: v, lambda v: v, "x [m]")
    fig.tight_layout(); fig.savefig(f"{FIG}/three_view.png"); plt.close(fig)

def area_distribution(d, A):
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(d.x*M2FT, 1e4*CM2IN2*d.fus_area(), label="Fuselage cross-section", color=C["blue"])
    ax.plot(d.x*M2FT, 1e4*CM2IN2*A.S_net, label="Net (minus inlet capture area) used for wave drag", color=C["red"])
    # wing+tail Mach-cut area at M=1.2 mean
    from .areaRule import mach_cut_drag
    Ss, xg = mach_cut_drag(1.2, d.L, d.x, A.S_net_closed, d.planforms(), nphi=7)
    ax.plot(xg*M2FT, 1e4*CM2IN2*np.mean(Ss, axis=0), label="Total equivalent area, Mach-cut mean (M1.2)", color=C["grn"], ls="--")
    ax.set_xlabel("x [ft]"); ax.set_ylabel("Area [in$^2$]"); sec(ax, "x", lambda v: v/M2FT, lambda v: v*M2FT, "x [m]"); sec(ax, "y", lambda v: v/CM2IN2, lambda v: v*CM2IN2, "Area [cm$^2$]"); ax.legend(fontsize=8); ax.set_title("Area distribution (area-rule check)")
    fig.tight_layout(); fig.savefig(f"{FIG}/area_distribution.png"); plt.close(fig)

def thrust_drag(d, A, P):
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    Ms = np.linspace(0.6, 1.4, 41); m = P.m0-0.5*P.fuel0
    for h, col in ((0, C["gry"]), (1000, C["org"]), (3000, C["blue"]), (5000, C["grn"])):
        T = [P.thrust(M, h)[0] for M in Ms]; D = [P.drag(M, h, m) for M in Ms]; ft = int(round(h*M2FT, -2))
        ax[0].plot(Ms, np.array(T)*N2LBF, color=col, label=f"Thrust {ft:,} ft ({h} m)"); ax[0].plot(Ms, np.array(D)*N2LBF, color=col, ls="--")
        ax[1].plot(Ms, np.array(T)/np.array(D), color=col, label=f"{ft:,} ft ({h} m)")
    ax[0].set_xlabel("Mach"); ax[0].set_ylabel("Force [lbf]"); sec(ax[0], "y", lambda v: v/N2LBF, lambda v: v*N2LBF, "Force [N]"); ax[0].set_title("Installed thrust (solid) vs drag (dashed)"); ax[0].legend(fontsize=8)
    ax[1].axhline(1.0, color="k", lw=0.8); ax[1].axhline(1.15, color=C["red"], lw=0.8, ls=":"); ax[1].set_xlabel("Mach"); ax[1].set_ylabel("T/D"); ax[1].set_title("Thrust / drag (red dotted = 15 % margin)"); ax[1].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f"{FIG}/thrust_drag.png"); plt.close(fig)

def drag_buildup(d, A):
    Ms = np.linspace(0.3, 1.4, 45); W = 24.0*9.81
    parts = {"Friction": [], "Wave": [], "Base": [], "Induced": []}
    for M in Ms:
        c = A.cd_parts(M, 0.02); parts["Friction"].append(c["fric"]); parts["Wave"].append(c["wave"]); parts["Base"].append(c["base"]); parts["Induced"].append(c["ind"])
    fig, ax = plt.subplots(figsize=(7.5, 3.8)); ax.stackplot(Ms, *[np.array(v)*1e4 for v in parts.values()], labels=list(parts), colors=[C["blue"], C["red"], C["org"], C["grn"]], alpha=0.85)
    ax.set_xlabel("Mach"); ax.set_ylabel("CD x 10^4 (S = %.2f ft² = %.3f m²)" % (d.Sref*10.76391, d.Sref)); ax.legend(loc="upper left", fontsize=8); ax.set_title("Drag buildup vs Mach (CL = 0.02, 3,000 m)")
    fig.tight_layout(); fig.savefig(f"{FIG}/drag_buildup.png"); plt.close(fig)

def stability_plots(d, A):
    S = Stab(d, A); Ms = np.linspace(0.2, 1.35, 40)
    sm = [100*S.derivs(M)["SM"] for M in Ms]; cn = [S.derivs(M)["Cn_b"] for M in Ms]
    al = [S.trim(M, 0.0 if M < 0.35 else None)[0] for M in Ms]; de = [S.trim(M, 0.0 if M < 0.35 else None)[1] for M in Ms]
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
    ax[0].plot(Ms, sm, color=C["blue"]); ax[0].set_title("Static margin [% MAC]"); ax[0].set_xlabel("Mach")
    ax[1].plot(Ms, cn, color=C["red"]); ax[1].axhline(0.07, color="k", ls=":"); ax[1].set_title("Cn_beta [/rad] (dotted = criterion)"); ax[1].set_xlabel("Mach")
    ax[2].plot(Ms, al, label="alpha"); ax[2].plot(Ms, de, label="tail delta"); ax[2].legend(fontsize=8); ax[2].set_title("1 g level trim [deg]"); ax[2].set_xlabel("Mach")
    fig.tight_layout(); fig.savefig(f"{FIG}/stability.png"); plt.close(fig)

def dash_animation(d):
    s = Sim(d); lg = s.run(h_ref=3000.0, M0=0.8, tend=70, dash_target=d.p['mission']['mach_target'])
    t, M, h, al, de, gam, Th, Dr = lg[:, 0], lg[:, 1], lg[:, 2], lg[:, 3], lg[:, 4], lg[:, 5], lg[:, 6], lg[:, 7]
    fig, ax = plt.subplots(2, 2, figsize=(10, 6))
    ax[0, 0].plot(t, M, color=C["blue"]); ax[0, 0].axhline(1.02, color=C["red"], ls=":", lw=0.8); ax[0, 0].set_title("Mach (red = 1.02 Boom threshold)")
    ax[0, 1].plot(t, (h-3000)*M2FT, color=C["grn"]); ax[0, 1].set_title("Altitude deviation [ft] (limit -33 ft = -10 m)"); ax[0, 1].axhline(-10*M2FT, color=C["red"], ls=":")
    ax[1, 0].plot(t, np.array(Th)*N2LBF, label="Thrust"); ax[1, 0].plot(t, np.array(Dr)*N2LBF, label="Drag"); ax[1, 0].legend(fontsize=8); ax[1, 0].set_title("Force [lbf]"); ax[1, 0].set_xlabel("t [s]")
    ax[1, 1].plot(t, al, label="alpha"); ax[1, 1].plot(t, de, label="tail"); ax[1, 1].legend(fontsize=8); ax[1, 1].set_title("deg"); ax[1, 1].set_xlabel("t [s]")
    fig.tight_layout(); fig.savefig(f"{FIG}/dash_timehistory.png"); plt.close(fig)
    # animation
    fig, a = plt.subplots(figsize=(7, 3.4)); idx = np.linspace(0, len(t)-1, 70).astype(int)
    xpos = np.cumsum(np.r_[0, np.diff(t)*M[:-1]*328.6])/1e3
    xpos = xpos*0.6213712; a.set_xlim(0, xpos.max()*1.02); a.set_ylim(-15*M2FT, 15*M2FT); a.set_xlabel("ground track [mi]"); a.set_ylabel("altitude dev [ft]")
    line, = a.plot([], [], color=C["blue"]); dot, = a.plot([], [], "o", color=C["red"]); txt = a.text(0.02, 0.85, "", transform=a.transAxes)
    a.axhline(-10*M2FT, color="k", ls=":", lw=0.8)
    def up(i):
        k = idx[i]; line.set_data(xpos[:k+1], (h-3000)[:k+1]*M2FT); dot.set_data([xpos[k]], [(h-3000)[k]*M2FT])
        sup = "SUPERSONIC" if M[k] >= 1.0 else ""
        txt.set_text(f"t={t[k]:.1f}s  M={M[k]:.2f}  {sup}"); return line, dot, txt
    FuncAnimation(fig, up, frames=len(idx), blit=False).save(f"{FIG}/dash.gif", writer=PillowWriter(fps=10)); plt.close(fig)
    return boom_check(lg)

def mass_chart(d):
    s = summary(d); rows = sorted(s["rows"], key=lambda r: -r[1])
    fig, ax = plt.subplots(figsize=(8, 4.8)); names = [r[0][:42] for r in rows]; vals = [r[1]*KG2LB for r in rows]
    ax.barh(names[::-1], vals[::-1], color=C["blue"]); ax.set_xlabel("lb  (1 lb = 0.4536 kg)"); ax.set_title("Mass budget: %.1f lb (%.2f kg), cap %.1f lb (%.1f kg)" % (s["mass"]*KG2LB, s["mass"], d.p["mission"]["mtow_kg"]*KG2LB, d.p["mission"]["mtow_kg"]))
    fig.tight_layout(); fig.savefig(f"{FIG}/mass_budget.png"); plt.close(fig)

def render_3d(d):
    try:
        import pyvista as pv
        pv.OFF_SCREEN = True
        m = pv.read(os.path.join(ROOT, "cad", "ssrc1_cfd_equivalent.stl"))
        pl = pv.Plotter(off_screen=True, window_size=(1400, 700)); pl.add_mesh(m, color="#b9c7e0", smooth_shading=True); pl.set_background("white")
        pl.camera_position = [(-3.2, -4.0, 1.8), (1.4, 0, 0), (0, 0, 1)]; pl.screenshot(f"{FIG}/render_3d.png"); pl.close(); return True
    except Exception as e:
        print("pyvista render failed:", repr(e)[:120]); return False

def run_all():
    os.makedirs(FIG, exist_ok=True); d = Design(); A = Aero(d); P = Perf(d, A)
    three_view(d); area_distribution(d, A); thrust_drag(d, A, P); drag_buildup(d, A); stability_plots(d, A); mass_chart(d)
    bc = dash_animation(d); render_3d(d); print("dash", bc)

if __name__ == "__main__":
    run_all()
