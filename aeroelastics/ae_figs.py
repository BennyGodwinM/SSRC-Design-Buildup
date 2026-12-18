"""Brand-styled figures (benny-brand light mode, filled/bold, hairline grid, mono axis labels)."""
import json, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ae_cases import *
import ae_run as RR
from ae_beam import beam, sas_loop

BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
INK, MUT, GRID = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "text.color": INK,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110, "savefig.dpi": 160,
                     "legend.frameon": False, "axes.titlesize": 10, "axes.labelsize": 9, "font.size": 9})
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs"); os.makedirs(FIG, exist_ok=True)
R = json.load(open(os.path.join(ROOT, "analysis", "aeroelastics", "results.json")))
FT = 3.28084; KT = 1.94384

def foot(ax, txt): ax.figure.text(0.01, 0.005, txt, fontsize=6.5, color=MUT, family="monospace")

def track(res, nb):
    """continuity-tracked branches (nearest eigenvalue in the upper half plane)"""
    seq = []
    for o in res["out"]:
        ev = o["ev"]; ev = ev[ev.imag > 1e-6]; ev = ev[np.argsort(ev.imag)][:nb]; seq.append(ev)
    n = min(len(e) for e in seq); seq = [e[:n] for e in seq]
    out = [seq[0]]
    for e in seq[1:]:
        prev = out[-1]; new = np.zeros(n, complex); used = set()
        for i in range(n):
            d = [abs(e[j]-prev[i]) if j not in used else 1e18 for j in range(n)]; j = int(np.argmin(d)); new[i] = e[j]; used.add(j)
        out.append(new)
    A = np.array(out); return A

def fig_vg():
    g = S["fin"][0]; fig, axs = plt.subplots(2, 2, figsize=(8.6, 5.6), sharex=True)
    T, p, rho, a = isa(0.0); Vg = np.linspace(0.5*a, 3.0*a, 420)
    for col, (lab, r) in enumerate((("nominal (clamped root)", 1.0), ("root stiffness 0.85 f1", 0.85))):
        if r == 1.0: pa = fin_panel()
        else: kb, _ = RR.attach_k_for_ratio(fin_panel, r, "bend"); pa = fin_panel(k_root=kb, k_twist=kb*0.5)
        K, M = pa.matrices(); res = flutter_scan_line(pa, K, M, rho, a, cla_fun(g), Vg); A = track(res, 5); Mach = Vg/a
        for k in range(A.shape[1]):
            axs[0, col].plot(Mach, A[:, k].imag/(2*np.pi), color=[BL, AM, TE, CO, VI][k], lw=1.6)
            axs[1, col].plot(Mach, 2*A[:, k].real/np.abs(A[:, k]), color=[BL, AM, TE, CO, VI][k], lw=1.6, label=f"mode {k+1}")
        axs[1, col].axhline(0, color=INK, lw=0.8); axs[0, col].set_title(f"FIN, SEA LEVEL, {lab}", fontsize=8.5, loc="left", color=MUT, family="monospace")
        axs[1, col].set_ylim(-0.4, 0.15); axs[0, col].set_ylabel("FREQUENCY (Hz)", family="monospace", fontsize=7.5); axs[1, col].set_ylabel("DAMPING g = 2 Re/|p|", family="monospace", fontsize=7.5)
        axs[1, col].axvline(V_D0/a, color=MUT, lw=0.8, ls=":"); axs[1, col].set_xlabel("MACH (matched sea-level a, rho)", family="monospace", fontsize=7.5)
        axs[1, col].text(V_D0/a+0.03, 0.1, "placard", fontsize=7, color=MUT)
    axs[1, 0].legend(ncol=5, fontsize=7, loc="lower left")
    fig.suptitle("FIG 9.1  Fin V-g / V-f, quasi-steady line-load model, 1 % structural damping", x=0.01, ha="left", fontsize=10)
    foot(fig.axes[0], "Source: aeroelastics/ae_core.py flutter_scan_line; Ritz fin modes; requires >=1.15 x placard after 0.75 transonic knock-down.")
    fig.tight_layout(rect=(0, 0.03, 1, 0.96)); fig.savefig(f"{FIG}/fig9_1_vg_fin.png"); plt.close(fig)
V_D0 = RR.V_D(0.0)

def fig_attach():
    sw = R["fin"]["attachment_sweep"]; r = [s["ratio"] for s in sw]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for h, c, lab in (("h0", BL, "sea level"), ("h3000", TE, "10,000 ft")):
        ml = [(s[h]["quasi_steady_line"]["margin"] if s[h]["quasi_steady_line"] else np.nan) for s in sw]; mm = [s[h]["martin"]["margin"] for s in sw]
        ax.plot(r, np.minimum(np.nan_to_num(ml, nan=3.0), 3.0), "o-", color=c, lw=2, label=f"line-load model, {lab} (3.0 = no flutter < M3)")
        ax.plot(r, mm, "s--", color=c, lw=1.4, label=f"Martin TN 4197 screen, {lab}")
    ax.axhline(1.15, color=CO, lw=1.2); ax.text(0.5, 1.18, "required 1.15", color=CO, fontsize=8)
    ax.set_xlabel("FIN FIRST-MODE RATIO f1(installed) / f1(clamped 74 Hz)", family="monospace", fontsize=7.5); ax.set_ylabel("FLUTTER MARGIN V_f / V_placard", family="monospace", fontsize=7.5)
    ax.set_ylim(0.3, 3.2); ax.invert_xaxis(); ax.legend(fontsize=6.5, loc="upper right")
    ax.set_title("FIG 9.2  Fin flutter margin vs attachment stiffness", loc="left", fontsize=10)
    foot(ax, "Margin includes the 0.75 transonic knock-down on modelled V_f; placard M1.3 above 10,000 ft, q <= 85 kPa below.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{FIG}/fig9_2_fin_attach.png"); plt.close(fig)

def fig_envelope():
    hs = np.linspace(0, 6000, 25); fig, ax = plt.subplots(figsize=(6.4, 3.8))
    VD = np.array([RR.V_D(h) for h in hs]); a_ = np.array([isa(h)[3] for h in hs])
    ax.fill_between(VD*KT, hs*FT, 0, color=BL, alpha=0.15); ax.plot(VD*KT, hs*FT, color=BL, lw=2, label="placard V_D")
    ax.plot(1.15*VD*KT, hs*FT, color=CO, lw=1.6, ls="--", label="required V_f (1.15 x V_D)")
    g = S["fin"][0]; fs = P["fin_structure"]; GE = RR.KNOCK*RR.sandwich_GE(fs["ts_mm"]*1e-3, g["tc"]*0.5*(g["cr"]+g["ct"]))
    Mf = np.array([RR.martin_Mf(g["ar"], g["taper"], g["tc"], GE, isa(h)[1]) for h in hs])*a_; ax.plot(Mf*KT, hs*FT, color=AM, lw=2, label="fin V_f, Martin screen (0.8 knock-down)")
    ax.plot(0.9*Mf*KT, hs*FT, color=AM, lw=1, ls=":", label="Martin, installed fin 0.9 f1")
    for M, c in ((1.0, MUT), (1.1, TE)):
        ax.plot(M*a_*KT, hs*FT, color=c, lw=0.9, ls="-.", label=f"M {M}")
    ax.set_xlabel("TRUE AIRSPEED (kt)", family="monospace", fontsize=7.5); ax.set_ylabel("ALTITUDE (ft)", family="monospace", fontsize=7.5); ax.legend(fontsize=6.5, loc="upper right")
    ax.set_title("FIG 9.3  Flight envelope, placard and fin flutter speed", loc="left", fontsize=10)
    foot(ax, "ISA. Martin: ssrc/flutter.py (NACA TN 4197). Placard is a recommendation, not yet adopted by the Rev E thread.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{FIG}/fig9_3_envelope.png"); plt.close(fig)

def fig_canard():
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.5))
    Ms = np.linspace(0.3, 1.3, 21)
    for hf, c in ((0.30, TE), (0.50, BL), (0.60, AM), (0.65, VI), (0.70, CO)):
        ks = [canard_static(hf, 100.0, M, 3000.0 if M > 0.5 else 0.0)["k_aero"]*0.73756 for M in Ms]   # N m/rad -> lbf ft/rad
        axs[0].plot(Ms, ks, color=c, lw=2, label=f"hinge at {int(hf*100)} % root chord")
    axs[0].set_xlabel("MACH", family="monospace", fontsize=7.5); axs[0].set_ylabel("AERO HINGE STIFFNESS (lbf-ft/rad, per panel)", family="monospace", fontsize=7); axs[0].legend(fontsize=7)
    axs[0].set_title("FIG 9.4a  Restoring aero stiffness (positive = no divergence)", loc="left", fontsize=8.5)
    sw = [s for s in R["canard"]["hinge_sweep"] if s["hinge_frac"] == 0.30]; ks = [s["k"] for s in sw]; f1 = [s["f_Hz"][0] for s in sw]
    axs[1].bar(range(len(ks)), f1, color=BL); axs[1].set_xticks(range(len(ks))); axs[1].set_xticklabels([f"{k*0.73756:.0f}" if k else "0 (free)" for k in ks], fontsize=7)
    axs[1].set_xlabel("HINGE SPRING (lbf-ft/rad per panel)", family="monospace", fontsize=7.5); axs[1].set_ylabel("PITCH-MODE FREQUENCY (Hz, no airflow)", family="monospace", fontsize=7.5)
    axs[1].set_title("FIG 9.4b  Canard pitch mode vs hinge stiffness: no flutter at any value", loc="left", fontsize=8.5)
    foot(axs[0], "Canard exposed panel from fuselage wall; rigid pitch + elastic Ritz modes (first elastic 2.6 kHz). Servo bandwidth ~24 Hz << pitch mode.")
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{FIG}/fig9_4_canard.png"); plt.close(fig)

def fig_sas():
    gc = S["canard"][0]; cf = cla_fun(gc); A = json.load(open(os.path.join(ROOT, "analysis", "revE_results.json")))
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.6))
    B = beam(t_eff=0.7e-3); xg, xc = 0.17*B["L"], 0.62+0.25*gc["cr"]
    xs = np.linspace(0, B["L"], 200)
    for i, c in zip(range(3), (BL, AM, TE)):
        ph = np.array([B["phi"](i, x) for x in xs]); ph = ph/np.max(np.abs(ph)); axs[0].plot(xs*FT, ph, color=c, lw=1.8, label=f"mode {i+1}: {B['f'][i]:.0f} Hz")
    axs[0].axvline(xg*FT, color=MUT, ls=":"); axs[0].axvline(xc*FT, color=CO, ls=":"); axs[0].text(xg*FT+0.05, 0.9, "gyro", fontsize=7); axs[0].text(xc*FT+0.05, -0.9, "canard", fontsize=7, color=CO)
    axs[0].set_xlabel("STATION (ft from nose)", family="monospace", fontsize=7.5); axs[0].set_ylabel("MODE SHAPE (normalised)", family="monospace", fontsize=7.5); axs[0].legend(fontsize=7)
    axs[0].set_title("FIG 9.5a  Fuselage free-free bending, 60 % fuel", loc="left", fontsize=8.5)
    for t_eff, c in ((0.4e-3, CO), (0.7e-3, BL), (1.2e-3, TE)):
        Bt = beam(t_eff=t_eff); pk = []
        for r in A["sas_long"]:
            Fd = r["q"]*gc["area"]*cf(r["M"]); Kq = abs(r["closed"]["Kq"]); w, L = sas_loop(Bt, Kq, wa=150.0, Fd_per_rad=Fd, Md=r["Md"])
            sel = (w/(2*np.pi) > Bt["f"][0]*0.7) & (w/(2*np.pi) < Bt["f"][0]*1.3); pk.append(20*np.log10(max(np.max(np.abs(L[sel])), 1e-6)))
        axs[1].plot(range(len(pk)), pk, "o-", color=c, lw=1.6, label=f"t_eff {t_eff*1e3:.1f} mm, f1 {Bt['f'][0]:.0f} Hz")
    axs[1].axhline(-6, color=CO, lw=1.2); axs[1].text(0.1, -5, "6 dB gain-margin limit", fontsize=7, color=CO)
    axs[1].set_xticks(range(len(A["sas_long"]))); axs[1].set_xticklabels([f"M{r['M']}" for r in A["sas_long"]], fontsize=6.5, rotation=45)
    axs[1].set_ylabel("LOOP GAIN AT FUSELAGE MODE 1 (dB)", family="monospace", fontsize=7.5); axs[1].legend(fontsize=6.5); axs[1].set_ylim(-60, 5)
    axs[1].set_title("FIG 9.5b  SAS-structure loop gain, servo 150 rad/s", loc="left", fontsize=8.5)
    foot(axs[0], "Beam: EI = 45 GPa pi r^3 t_eff (t_eff ASSUMED); lumped masses from ssrc.mass; SAS gains from analysis/revE_results.json.")
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{FIG}/fig9_5_sas.png"); plt.close(fig)

def fig_modes():
    fig, axs = plt.subplots(1, 3, figsize=(9, 2.9))
    for ax, nm, g in zip(axs, ("wing", "canard", "fin"), (S["wing"][0], S["canard"][0], S["fin"][0])):
        pa = {"wing": wing_panel, "canard": lambda: canard_panel(k_hinge=1e5), "fin": fin_panel}[nm](); K, M = pa.matrices(); f, Phi, _ = modal(K, M)
        for k, c in zip(range(2), (BL, AM)):
            w = np.sum([Phi[i, k]*pa.B[i]["w"] for i in range(len(pa.B))], axis=0)
            if k == 0: ax.tricontourf(pa.Xp.ravel(), pa.Yp.ravel(), (w/np.max(np.abs(w))).ravel(), levels=14, cmap="Blues")
        ax.set_aspect("equal"); ax.set_title(f"{nm.upper()} mode 1: {f[0]:.0f} Hz", fontsize=8.5, loc="left"); ax.set_xlabel("x (m)", fontsize=7); ax.set_ylabel("y (m)", fontsize=7)
    fig.suptitle("FIG 9.6  First Ritz mode on each exposed panel (normalised displacement)", x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(f"{FIG}/fig9_6_modes.png"); plt.close(fig)

if __name__ == "__main__":
    for f in (fig_vg, fig_attach, fig_envelope, fig_canard, fig_sas, fig_modes): f(); print(f.__name__, flush=True)
