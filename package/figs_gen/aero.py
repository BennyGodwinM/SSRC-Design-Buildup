"""Aerodynamics, CFD and S&C figures: JSON-driven or analytic theory. Units in captions are US customary with SI where plotted."""
import numpy as np
from ._style import *
from lib import facts
FT = 3.280839895
def _P(): return facts.js("base:params/ssrc1_revF2.json")
def _R(): return facts.js("base:analysis/revF2_results.json")
def _E(): return facts.js("base:analysis/revF2_eval.json")
def _wing():
    P = _P(); w = P["wing"]; S, AR, lam = w["area"], w["aspect_ratio"], w["taper"]
    b = (AR*S)**.5; cr = 2*S/(b*(1+lam)); ct = lam*cr; x0 = _E()["wing_x_le"]
    mac = 2/3*cr*(1+lam+lam**2)/(1+lam)
    return dict(S=S, b=b, cr=cr, ct=ct, x0=x0, mac=mac, sweep=np.degrees(np.arctan((cr-ct)/(b/2))))
def make(which):
    style(); return globals()["_" + which]()

def _planform():
    P = _P(); E = _E(); W = _wing(); c = P["layout"]["canard"]; L = P["fuselage"]["length"]
    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    xn, rn = np.array(P["fuselage"]["nose_x"])*L, np.array(P["fuselage"]["nose_r"])
    m = xn <= 0.72*L + 1e-9
    ax.fill_between(xn[m], -rn[m], rn[m], color="#EEF1F6", ec=MU, lw=.8)
    ax.plot([xn[m][-1], xn[m][-1]], [-rn[m][-1], rn[m][-1]], color=MU, ls=":", lw=.8)
    ax.text(xn[m][-1]-.55, -.2, "aft body: engine envelope (CAD OML), not drawn", fontsize=7, color=MU)
    x0, b, cr, ct = W["x0"], W["b"], W["cr"], W["ct"]
    ax.fill([x0, x0+cr, x0+cr, x0+(cr-ct)], [0, 0, b/2, b/2], color=BL, alpha=.30, ec=BL)
    ax.fill([x0, x0+cr, x0+cr, x0+(cr-ct)], [0, 0, -b/2, -b/2], color=BL, alpha=.30, ec=BL)
    cb = (c["area"]*c["ar"])**.5; ccr = 2*c["area"]/(cb*(1+c["taper"])); cct = ccr*c["taper"]; cx = c["x_le"]; sw = (ccr-cct)/(cb/2)
    for s in (1, -1): ax.fill([cx, cx+ccr, cx+ccr, cx+(ccr-cct)], [0, 0, s*cb/2, s*cb/2], color=AM, alpha=.5, ec=AM)
    for f in P["tipfins"]["fins"]:
        y = f["y_station_m"]; xr = f["x_le_root_m"]; col = TE if f["role"] == "up" else VI
        ax.fill([xr, xr+f["root_chord_m"], xr+f["root_chord_m"]-0.0, xr+f["root_chord_m"]-f["tip_chord_m"]+.0], [y-.004, y-.004, y+.004, y+.004], color=col, alpha=.9)
    xcg = E["x_cg"]; mac = W["mac"]
    ax.plot(xcg, 0, "o", color=CO, ms=8, zorder=5); ax.annotate("CG, full fuel", (xcg, 0), (xcg-.25, .17), fontsize=8, color=CO, arrowprops=dict(arrowstyle="-", color=CO))
    sm = {x["mode"]+str(x["fuel_frac"])+str(x["aft"]): x["SM"] for x in _R()["sm_table"]}["nominal1.00.0"]
    for M, mk in (("0.3", "v"), ("1.1", "^")):
        xnp = xcg + sm[M]/100*mac; ax.plot(xnp, 0, mk, color=TX, ms=7, zorder=5); ax.text(xnp, -.09 if M == "0.3" else .075, f"NP M{M}", fontsize=7.5, ha="center")
    ax.set_aspect("equal"); ax.set_xlim(0, 2.75); ax.set_ylim(-.42, .42); ax.set_xlabel("x from nose, m (ft = m × 3.281)"); ax.set_ylabel("y, m"); ax.grid(False)
    ax.text(.02, .36, f"wing S {W['S']:.2f} m², AR {W['b']**2/W['S']:.2f}, LE sweep {W['sweep']:.1f}°, MAC {W['mac']:.3f} m;  canard {c['area']:.3f} m², LE sweep {np.degrees(np.arctan(sw)):.1f}°;  tip fins (green up, violet down)", fontsize=7.2, color=MU)
    return save(fig, "aero_planform")

def _pg():
    e = facts.js("sixdof:sixdof/vehicle_db_F.json"); W = _wing(); AR = W["b"]**2/W["S"]
    M = np.linspace(0.05, 2.0, 400); beta = np.sqrt(np.abs(1-M**2)); fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
    cl2 = np.where(M < 1, 2*np.pi/np.sqrt(np.maximum(1-M**2, 1e-4)), 4/np.sqrt(np.maximum(M**2-1, 1e-4)))
    cl2[(M > .9) & (M < 1.12)] = np.nan
    ax[0].plot(M, cl2, color=BL, label="2-D: 2π/β (P-G), 4/β (Ackeret)"); ax[0].axhline(2*np.pi, color=MU, lw=.8, ls=":"); ax[0].set_ylim(0, 20)
    ax[0].set_xlabel("Mach"); ax[0].set_ylabel("section lift slope, per rad"); ax[0].legend(frameon=False, fontsize=7.5); ax[0].set_title("Linear theory is singular at M = 1", fontsize=9)
    Mg = np.array(e["M"]); ax[1].plot(Mg, e["tab"]["CLa"], "-o", ms=3, color=AM, label="Rev F six-DOF table (CFD-calibrated)")
    hb = 2*np.pi*AR/(2+np.sqrt(4+AR**2*(1-np.minimum(M, .999)**2))); ax[1].plot(M[M < .95], hb[M < .95], color=BL, label="Helmbold, wing alone")
    ax[1].axhline(np.pi/2*AR, color=CO, ls="--", lw=1, label="Jones slender wing π/2·AR"); ax[1].set_ylim(0, 4.5); ax[1].set_xlabel("Mach"); ax[1].set_ylabel("CLα, per rad (aircraft, S_ref = wing)"); ax[1].legend(frameon=False, fontsize=7)
    ax[1].set_title("Low-AR delta: finite wing damps the singularity", fontsize=9); fig.tight_layout(); return save(fig, "aero_pg")

def _machcone():
    fig, ax = plt.subplots(1, 3, figsize=(8, 2.7), sharey=True); W = _wing()
    for a, M in zip(ax, (0.8, 1.1, 2.0)):
        a.plot([0, 0], [0, 0], "k"); a.plot(0, 0, "o", color=CO)
        if M > 1:
            mu = np.arcsin(1/M); L = 1.6
            a.fill([0, -L, -L], [0, L*np.tan(mu), -L*np.tan(mu)], color=BL, alpha=.2); a.plot([0, -L], [0, L*np.tan(mu)], color=BL); a.plot([0, -L], [0, -L*np.tan(mu)], color=BL)
            a.set_title(f"M = {M}: μ = {np.degrees(mu):.1f}°, β = {np.sqrt(M*M-1):.2f}", fontsize=8.5)
        else:
            for r in (.3, .6, .9, 1.2): a.add_patch(plt.Circle((-r*M*.8, 0), r, fill=False, ec=BL, lw=.8))
            a.set_title(f"M = {M}: disturbances run ahead", fontsize=8.5)
        a.set_xlim(-1.7, .5); a.set_ylim(-1, 1); a.set_aspect("equal"); a.grid(False); a.set_xticks([]); a.set_yticks([])
    fig.tight_layout(); return save(fig, "aero_machcone")

def _arearule():
    P = _P(); L = P["fuselage"]["length"]; W = _wing(); x = np.linspace(0, L, 600)
    V = facts.js("base:analysis/aft_study.json")["w4_tg30_M1.1_f0.35"]["Vfus"]; Smax = V/(3*np.pi/16*L); SH = Smax*(4*x/L*(1-x/L))**1.5
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
    ax[0].plot(x*FT, SH*10.764, color=BL, label=f"Sears-Haack, V {V:.3f} m³")
    # wing Mach-cut area, roll angle 0, parabolic section
    x0, b, cr, ct = W["x0"], W["b"], W["cr"], W["ct"]; tc = P["wing"]["tc"]; ys = np.linspace(0, b/2, 120); xle = x0 + (cr-ct)*ys/(b/2); ch = cr - (cr-ct)*ys/(b/2)
    for M, col in ((1.1, AM), (1.2, CO), (1.4, VI)):
        be = np.sqrt(M*M-1); S = np.zeros_like(x)
        for sgn in (1, -1):
            xr = x[:, None] + be*ys[None, :]; xi = (xr-xle[None, :])/ch[None, :]
            S += np.trapezoid(np.where((xi > 0) & (xi < 1), 4*tc*ch[None, :]*xi*(1-xi), 0), ys, axis=1)
        ax[1].plot(x*FT, S*10.764, color=col, label=f"wing Mach cut, M {M} (β {be:.2f})")
    ax[1].set_xlabel("x, ft"); ax[1].set_ylabel("equivalent area increment, ft²"); ax[1].legend(frameon=False, fontsize=7); ax[1].set_title("Wing volume seen on the Mach plane (φ = 0)", fontsize=9)
    ax[0].set_xlabel("x, ft"); ax[0].set_ylabel("cross-section area, ft²"); ax[0].legend(frameon=False, fontsize=7, loc="lower center"); ax[0].set_title("Minimum-drag body for the same volume", fontsize=9)
    fig.tight_layout(); return save(fig, "aero_arearule")

def _shdrag():
    P = _P(); L = P["fuselage"]["length"]; a = facts.js("base:analysis/aft_study.json"); q = facts.js("base:analysis/aerofast/converged_m110.json")["q"]
    k = "w4_tg30_M1.1_f0.35"; d = a[k]; V = d["Vfus"]; Smax = V/(3*np.pi/16*L); wave = 4.5*np.pi*(Smax/L)**2*q
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.3)); x = np.array(d["x"]); ax[0].plot(x*FT, np.array(d["cum"])*.2248, color=BL, label="axisymmetric Euler CFD, cumulative pressure drag")
    ax[0].annotate(f"{d['cum'][-1]*.2248:.0f} lbf ({d['cum'][-1]:.0f} N) total", (x[-1]*FT, d["cum"][-1]*.2248), (3, 45), fontsize=7.5, color=MU); ax[0].set_xlabel("x, ft (body + tail gap)"); ax[0].set_ylabel("force, lbf"); ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title("Rev D aft body, M 1.1, 3 km", fontsize=9)
    cal = facts.js("base:analysis/aerofast/calibration.json")["axi"]; r = [c["cfd"]/c["ward"] for c in cal]; ax[1].bar(range(len(r)), r, color=TE); ax[1].axhline(1, color=MU); ax[1].set_xticks(range(len(r))); ax[1].set_xticklabels([c["tag"][:9] for c in cal], rotation=70, fontsize=6.5)
    ax[1].set_ylabel("CFD D/q ÷ Ward area-rule D/q"); ax[1].set_title("Axisymmetric body variants: closed-form vs CFD", fontsize=9); ax[1].grid(axis="x", visible=False); fig.tight_layout(); return save(fig, "aero_shdrag")

def _sm():
    R = _R(); fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.5), sharey=True); cols = {"none": MU, "nominal": BL, "full": CO}
    for a, (fr, ttl) in zip(ax, ((1.0, "full fuel, aft transfer 0"), (0.15, "15 % fuel (landing)"))):
        for mode in ("none", "nominal", "full"):
            row = [x for x in R["sm_table"] if x["mode"] == mode and x["fuel_frac"] == fr and x["aft"] == 0.0][0]; ms = sorted(row["SM"], key=float)
            a.plot([float(m) for m in ms], [row["SM"][m] for m in ms], "-o", ms=3, color=cols[mode], label={"none": "no canard-wake interference", "nominal": "interference nominal", "full": "interference ×1.5"}[mode])
        a.axhline(0, color=MU, lw=1); a.axhspan(5, 15, color=TE, alpha=.12); a.set_title(ttl, fontsize=9); a.set_xlabel("Mach")
    ax[0].set_ylabel("static margin, % MAC (shaded: 5-15 %)"); ax[0].legend(frameon=False, fontsize=7); fig.tight_layout(); return save(fig, "aero_sm")

def _canard():
    R = _R(); cs = R["canard_sweep"]; A = [c["canard_area"]*10.764 for c in cs]; fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
    for M, col in (("0.95", AM), ("1.1", BL), ("1.2", CO)): ax[0].plot(A, [c["SM"][M] for c in cs], "-o", ms=3, color=col, label=f"M {M}")
    ax[0].plot(A, [c["SM"]["0.3"] for c in cs], "-o", ms=3, color=TE, label="M 0.3"); ax[0].set_xlabel("canard area, ft² (wing re-positioned to hold CG)"); ax[0].set_ylabel("static margin, % MAC"); ax[0].legend(frameon=False, fontsize=7)
    ax[0].axvline(_P()["layout"]["canard"]["area"]*10.764, color=MU, ls=":"); ax[0].text(_P()["layout"]["canard"]["area"]*10.764, 5, " Rev F.2", fontsize=7, color=MU)
    ax[1].plot(A, [c["de_M03_CL08"] for c in cs], "-o", ms=3, color=VI); ax[1].set_xlabel("canard area, ft²"); ax[1].set_ylabel("canard deflection to trim at M 0.3, CL 0.8, deg"); ax[1].axhline(20, color=CO, ls="--", lw=1); ax[1].text(A[0], 20.5, "20° deflection limit", fontsize=7, color=CO)
    fig.tight_layout(); return save(fig, "aero_canard")

def _trim():
    t = _R()["trim"]; M = [x["M"] for x in t]; fig, ax = plt.subplots(1, 3, figsize=(8.4, 3.1))
    ax[0].plot(M, [x["alpha_deg"] for x in t], "-o", ms=3, color=AM, label="α, deg"); ax[0].plot(M, [x["canard_deg"] for x in t], "-o", ms=3, color=BL, label="canard δ, deg"); ax[0].set_yscale("log"); ax[0].legend(frameon=False, fontsize=7); ax[0].set_xlabel("Mach"); ax[0].set_title("1 g trim", fontsize=9)
    ax[1].plot(M, [x["canard_3g_deg"] for x in t], "-o", ms=3, color=VI); ax[1].set_title("canard δ for 3 g, deg", fontsize=9); ax[1].set_xlabel("Mach")
    ax[2].plot(M, [x["Cm_d"] for x in t], "-o", ms=3, color=TE, label="Cm_δ"); ax[2].plot(M, [x["CLa_c"] for x in t], "-o", ms=3, color=CO, label="CLα canard"); ax[2].legend(frameon=False, fontsize=7); ax[2].set_title("control derivatives, per rad", fontsize=9); ax[2].set_xlabel("Mach")
    fig.tight_layout(); return save(fig, "aero_trim")

def _vlm():
    R = _R(); fig, ax = plt.subplots(1, 2, figsize=(8, 3.3)); v = R["vlm_validation"]; ar = [x["AR"] for x in v]
    ax[0].bar(np.arange(3)-.2, [x["vlm"] for x in v], .4, color=BL, label="VLM"); ax[0].bar(np.arange(3)+.2, [x["helmbold"] for x in v], .4, color=AM, label="Helmbold"); ax[0].set_xticks(range(3)); ax[0].set_xticklabels([f"AR {a:.0f}" for a in ar]); ax[0].set_ylabel("CLα, per rad"); ax[0].legend(frameon=False, fontsize=8); ax[0].set_title("Validation (error < 2 %)", fontsize=9); ax[0].grid(axis="x", visible=False)
    cv = R["vlm_convergence"]
    for core, col in ((0.006, BL), (0.01, AM), (0.015, TE)):
        r = [x for x in cv if abs(x["core"]-core) < 1e-9]
        if r: ax[1].plot([x["ny"] for x in r], [x["eta_w"] for x in r], "-o", ms=3, color=col, label=f"vortex core {core*1000:.0f} mm")
    ax[1].set_xlabel("spanwise panels"); ax[1].set_ylabel("wing efficiency in canard wake η_w"); ax[1].legend(frameon=False, fontsize=7.5); ax[1].set_title("Canard-wake factor: mesh dependence", fontsize=9)
    fig.tight_layout(); return save(fig, "aero_vlm")

def _dust():
    d = facts.js("base:analysis/lowspeed/dust_vs_vlm.json"); L = facts.js("base:analysis/lowspeed/lowspeed_results.json")["polhamus"]; fig, ax = plt.subplots(figsize=(6.6, 3.5))
    rows = [x for x in d if x["dc"] == 0.0]; ax.plot([x["alpha"] for x in rows], [x["vlm_CL"] for x in rows], "-o", ms=3, color=BL, label="VLM (attached flow)"); ax.plot([x["alpha"] for x in rows], [x["dust_CL"] for x in rows], "-s", ms=3, color=AM, label="DUST (potential, no vortex lift)")
    ax.plot([c["alpha"] for c in L["curve"]], [c["CL"] for c in L["curve"]], "--", color=CO, label=f"Polhamus: Kp {L['Kp']:.2f}, Kv {L['Kv']:.2f} (assumed)"); ax.set_xlabel("α, deg"); ax.set_ylabel("CL (wing + canard, low speed)"); ax.legend(frameon=False, fontsize=8); return save(fig, "aero_dust")

def _cfdruns():
    r = facts.js("base:analysis/cfd3d_runs.json"); fig, ax = plt.subplots(figsize=(7, 3.4)); n = [x["name"] for x in r]; bt = np.zeros(len(r))
    for k, c, l in (("body_N", BL, "body (incl. junction)"), ("fin_N", TE, "fins"), ("horiz_N", AM, "horizontal surfaces")):
        v = np.array([x[k] for x in r])*.2248; ax.bar(n, v, bottom=bt, color=c, label=l); bt += v
    for i, x in enumerate(r): ax.text(i, bt[i]+4, f"{x['total_N']*.2248:.0f} lbf", ha="center", fontsize=7.5)
    ax.set_ylabel("Euler pressure drag, lbf (M 1.1, 3 km, α 0)"); ax.legend(frameon=False, fontsize=8); ax.grid(axis="x", visible=False); return save(fig, "aero_cfdruns")

def _mesh():
    r = facts.js("base:analysis/aerofast/mesh_ladder.json"); c = facts.js("base:analysis/aerofast/converged_m110.json"); fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
    for k, col, lab in (("full", BL, "full aircraft"), ("body", AM, "body alone")):
        s = sorted([x for x in r if x["kind"] == k], key=lambda x: -x["h_mm"]); ax[0].plot([x["h_mm"]/25.4 for x in s], [x["CLa"] for x in s], "-o", color=col, label=lab); ax[1].plot([x["h_mm"]/25.4 for x in s], [x["x_np"]*FT for x in s], "-o", color=col, label=lab)
    ax[0].axhline(c["CLa"], color=CO, ls="--", lw=1); ax[0].text(.5, c["CLa"]+.03, "56 ms converged (12.5 mm mesh)", fontsize=7, color=CO); ax[1].axhline(c["NP"]*FT, color=CO, ls="--", lw=1)
    for a, yl in zip(ax, ("CLα, per rad (20 ms impulsive start)", "neutral point x, ft")): a.set_xlabel("surface cell size, in"); a.set_ylabel(yl); a.legend(frameon=False, fontsize=7.5)
    fig.tight_layout(); return save(fig, "aero_mesh")

def _valid():
    v = facts.js("base:analysis/aerofast/validation.json")["rows"]; fig, ax = plt.subplots(figsize=(6.4, 3.2)); cols = [BL if r["in_domain"] else MU for r in v]
    ax.bar([r["name"] for r in v], [r["err_pct"] for r in v], color=cols); ax.axhline(0, color=MU); ax.set_ylabel("fast-model drag error vs CFD, %"); ax.set_title("Blue: inside calibration domain; grey: outside (older geometry)", fontsize=8.5); ax.grid(axis="x", visible=False); return save(fig, "aero_valid")

def _dr():
    s = _R()["sas_lat"]; fig, ax = plt.subplots(1, 2, figsize=(8, 3.2)); lab = [f'M{x["M"]}' + ("*" if x["h"] == 0 and i == 1 else "") for i, x in enumerate(s)]
    ax[0].bar(np.arange(len(s))-.2, [x["open"]["dr_zeta"] for x in s], .4, color=CO, label="open loop"); ax[0].bar(np.arange(len(s))+.2, [x["closed"]["dr_zeta"] for x in s], .4, color=BL, label="with yaw damper"); ax[0].set_xticks(range(len(s))); ax[0].set_xticklabels(lab, fontsize=7, rotation=45); ax[0].legend(frameon=False, fontsize=7.5); ax[0].set_ylabel("Dutch-roll ζ"); ax[0].grid(axis="x", visible=False)
    ax[1].plot([x["M"] for x in s], [x["open"]["Cn_b"] for x in s], "-o", ms=3, color=TE); ax[1].set_xlabel("Mach"); ax[1].set_ylabel("Cn_β, per rad (tip fins)"); fig.tight_layout(); return save(fig, "aero_dr")

def _sp():
    s = _R()["sas_long"]; fig, ax = plt.subplots(1, 2, figsize=(8, 3.2)); x = np.arange(len(s)); lab = [f'M{r["M"]}' for r in s]
    ax[0].bar(x-.2, [r["open"]["zeta"] for r in s], .4, color=CO, label="open loop"); ax[0].bar(x+.2, [r["closed"]["zeta"] for r in s], .4, color=BL, label="pitch-rate feedback"); ax[0].set_xticks(x); ax[0].set_xticklabels(lab, fontsize=7, rotation=45); ax[0].legend(frameon=False, fontsize=7.5); ax[0].set_ylabel("short-period ζ"); ax[0].grid(axis="x", visible=False)
    ax[1].plot([r["open"]["wn"] for r in s], [r["open"]["zeta"] for r in s], "o", color=CO); [ax[1].annotate(l, (r["open"]["wn"], r["open"]["zeta"]), fontsize=6.5) for l, r in zip(lab, s)]; ax[1].set_xlabel("ω_sp, rad/s (open loop)"); ax[1].set_ylabel("ζ (open loop)"); fig.tight_layout(); return save(fig, "aero_sp")
