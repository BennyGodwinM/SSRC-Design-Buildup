"""Structures, aeroelastics, SAS and manufacturing figures. Data from JSON (facts.js refs); theory curves are computed here from facts."""
import numpy as np
from ._style import *
from lib import facts
from matplotlib.patches import Patch
G0 = 9.80665
LBF = 0.2248089
S_ = "struct:structlight/out/"

def _vn():
    b = facts.js("base:analysis/revF2_budget.json"); e = facts.js("base:analysis/revF2_eval.json")
    W = b["total_kg"] * G0; S = e["geom"]["wing_area"]; clmax = e["landing"]["CLmax_trim"]
    return W, S, clmax

def _qcl(lbl, ms):
    return ms[lbl]

def make(which):
    style()
    f = globals().get("_f_" + which)
    if f is None: raise KeyError(which)
    return f()

# ---------------------------------------------------------------- V-n
def _f_vn():
    W, S, clmax = _vn(); rho = 1.225; KT = 1.943844
    npos, nneg = 6.0, -3.0
    clmax_m = clmax          # trimmed CLmax from the landing case (canard limited)
    V = np.linspace(0, 330, 600)
    npos_stall = 0.5 * rho * V**2 * S * clmax_m / W
    nneg_stall = -0.5 * rho * V**2 * S * clmax_m / W * 0.7
    Vc = np.sqrt(2 * npos * W / (rho * S * clmax_m)); Vcn = np.sqrt(2 * -nneg * W / (rho * S * clmax_m * 0.7))
    VD = 1.3 * 340.3
    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.fill_between(V[V <= Vc] * KT, 0, npos_stall[V <= Vc], color=BL, alpha=.10)
    ax.plot(V[V <= Vc] * KT, npos_stall[V <= Vc], color=BL, lw=2)
    ax.plot([Vc * KT, VD * KT], [npos, npos], color=BL, lw=2)
    ax.plot(V[V <= Vcn] * KT, nneg_stall[V <= Vcn], color=BL, lw=2)
    ax.plot([Vcn * KT, VD * KT], [nneg, nneg], color=BL, lw=2)
    ax.plot([VD * KT] * 2, [nneg, npos], color=BL, lw=2)
    # gust lines (Pratt): dn = Kg*rho*Ue*V*a*S/(2W/g); a = 2*pi*AR/(2+sqrt(4+AR^2)) subsonic, low AR
    ar = facts.js("base:analysis/revF2_eval.json")["geom"]["ar"]; a = 2 * np.pi * ar / (2 + np.sqrt(4 + ar**2))
    mu = 2 * (W / S) / (rho * 3.2 * a) * 1.0
    Kg = 0.88 * mu / (5.3 + mu)
    Vg = np.linspace(0, 0.9 * 340.3, 200)
    for ue, c in ((15.2, AM), (7.6, TE)):
        dn = Kg * rho * ue * Vg * a * S / (2 * W)
        ax.plot(Vg * KT, 1 + dn, color=c, lw=1.2, ls="--"); ax.plot(Vg * KT, 1 - dn, color=c, lw=1.2, ls="--")
    ax.text(250, 6.6, "gust 50 ft/s (15.2 m/s), subsonic slope to M0.9", color=AM, fontsize=8)
    ax.text(380, 3.2, "gust 25 ft/s (7.6 m/s)", color=TE, fontsize=8)
    ax.axhline(0, color=MU, lw=.8); ax.axhline(1, color=MU, lw=.6, ls=":")
    ax.annotate(f"corner {Vc*KT:.0f} kt", (Vc * KT, npos), xytext=(Vc * KT - 10, npos - 1.1), fontsize=8, color=MU, arrowprops=dict(arrowstyle="-", color=MU))
    ax.text(VD * KT, nneg - .55, f"VD = M1.3 SL {VD*KT:.0f} kt", ha="right", fontsize=8, color=MU)
    ax.set_xlabel("equivalent airspeed, kt (sea level)"); ax.set_ylabel("load factor n, g"); ax.set_ylim(-4.6, 7.4)
    ax.set_title("Computed from the Rev F.2 bill mass, wing area and trimmed CLmax; +6 g / -3 g limits (Rev E FE set)", fontsize=8, color=MU)
    return save(fig, "struct_vn")

# ---------------------------------------------------------------- wing bending
def _f_wingload():
    e = facts.js("base:analysis/revF2_eval.json"); b = facts.js("base:analysis/revF2_budget.json")
    g = e["geom"]; half = g["span"] / 2; cr = g["cr"]; ct = 0.1 * cr; yb = 0.12      # taper 0.10 per the wing chapter; body buries 0.12 m
    W = b["total_kg"] * G0; n = 6.0; frac = 0.8
    y = np.linspace(0, half, 400); c = cr + (ct - cr) * y / half
    wc = c / np.trapezoid(c, y); we = (4 / np.pi) * np.sqrt(np.clip(1 - (y / half) ** 2, 0, None)) / half
    w = frac * n * W / 2 * (0.75 * wc + 0.25 * we)
    sel = y >= yb; ys = y[sel]; ws = w[sel]
    Vq = np.array([np.trapezoid(ws[i:], ys[i:]) for i in range(len(ys))])
    Mq = np.array([np.trapezoid(Vq[i:] , ys[i:]) for i in range(len(ys))])
    fig, axs = plt.subplots(1, 3, figsize=(8.6, 3.2))
    axs[0].fill_between(y, w * LBF, color=BL, alpha=.2); axs[0].plot(y, w * LBF, color=BL); axs[0].axvspan(0, yb, color=MU, alpha=.12); 
    axs[1].plot(ys, Vq * LBF, color=AM); axs[1].set_title("shear V(y), lbf", fontsize=9)
    axs[2].plot(ys, Mq * 8.850746, color=CO); axs[2].set_title("bending moment M(y), lbf-in", fontsize=9)
    for a_ in axs: a_.set_xlabel("y, m")
    axs[0].set_title("limit load w(y), lbf/m (grey = inside body)", fontsize=8)
    axs[0].text(0.01, .05, "75 % chord-proportional\n+ 25 % elliptic\n0.8 of lift on wing", transform=axs[0].transAxes, fontsize=7, color=MU)
    fig.suptitle(f"+6 g limit, mass {b['total_kg']:.1f} kg; exposed-panel root at y = 0.12 m. Root shear {Vq[0]:.0f} N, root moment {Mq[0]:.1f} N·m", fontsize=8, color=MU, y=1.02)
    return save(fig, "struct_wingload")

# ---------------------------------------------------------------- margins of safety
def _f_margins():
    wt = facts.js(S_ + "wing_trials_F1.json"); f1 = [x for x in wt if x["tag"] == "f1"][0]; ms = f1["ms"]
    items = sorted(ms.items(), key=lambda kv: kv[1])
    items = [(k, v) for k, v in items if v < 50]
    fig, ax = plt.subplots(figsize=(7.4, 4))
    cols = [CO if v < 0.2 else (AM if v < 0.5 else BL) for _, v in items]
    ax.barh(range(len(items)), [v for _, v in items], color=cols)
    ax.set_yticks(range(len(items))); ax.set_yticklabels([k[:46] for k, _ in items], fontsize=7)
    for i, (_, v) in enumerate(items): ax.text(v + .05, i, f"+{v:.2f}", va="center", fontsize=7, color=MU)
    ax.axvline(0, color=TX, lw=1); ax.set_xlabel("margin of safety on ultimate (knocked-down allowable), F.1 wing FE")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[Patch(color=CO, label="< +0.2 (thin)"), Patch(color=AM, label="+0.2 to +0.5"), Patch(color=BL, label="> +0.5")], frameon=False, fontsize=8, loc="lower right")
    return save(fig, "struct_margins")

# ---------------------------------------------------------------- Monte-Carlo of the governing margin
def _f_mc():
    m = facts.js(S_ + "mc_sens.json")["S1_xi034"]; mc = m["mc"]; co = mc["coeffs"]; FI0 = m["base"]["FI_fin"]
    rng = np.random.default_rng(7); N = 20000
    sig = {"wing": .08, "fin": .20, "ply_t": .03, "allowable": .08}
    ln = sum(co[k] * rng.normal(0, sig[k], N) for k in sig)
    FI = FI0 * np.exp(ln); MS = 1 / FI - 1
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.3), gridspec_kw={"width_ratios": [1.5, 1]})
    axs[0].hist(MS, bins=np.linspace(-.8, 1.6, 90), color=BL, alpha=.8); axs[0].axvline(0, color=CO, lw=2)
    axs[0].axvline(m["base"]["MS_fin"], color=AM, lw=2)
    axs[0].set_xlabel("MS, tip-fin root patch, FIN+LC2 (+6 g M1.1)"); axs[0].set_ylabel("samples")
    axs[0].text(.02, .9, f"P(MS<0) = {(MS<0).mean()*100:.0f} %\nbase {m['base']['MS_fin']:+.2f}\nP5 {np.percentile(MS,5):+.2f}  P95 {np.percentile(MS,95):+.2f}", transform=axs[0].transAxes, ha="left", va="top", fontsize=8)
    tor = mc["tornado_MS_per_sigma"]; k = sorted(tor, key=lambda x: abs(tor[x]))
    axs[1].barh(k, [tor[x] for x in k], color=[CO if tor[x] < 0 else TE for x in k]); axs[1].set_xlabel("ΔMS per 1 sigma"); axs[1].grid(axis="y", visible=False); axs[1].yaxis.tick_right()
    for l in axs[1].get_yticklabels(): l.set_fontsize(7)
    return save(fig, "struct_mc")

def _f_patch():
    p = facts.js(S_ + "patch_reliability_F1.json"); names = list(p)
    fig, ax = plt.subplots(figsize=(6.6, 3.2)); x = np.arange(len(names))
    ax.bar(x, [p[n]["P_design"] * 100 for n in names], color=BL)
    for i, n in enumerate(names): ax.text(i, p[n]["P_design"] * 100 + 1, f'MS {p[n]["MS"]:+.2f}\n+{p[n]["dmass_half"]*2*2.2046:.2f} lb/acft', ha="center", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels(names, fontsize=8); ax.set_ylabel("P(MS < 0), design basis, %"); ax.axhline(1, color=TE, lw=1.5, ls="--"); ax.text(len(names) - .5, 1.6, "1 % target", color=TE, ha="right", fontsize=8)
    ax.set_ylim(0, 42); return save(fig, "struct_patch")

# ---------------------------------------------------------------- CLT validation
def _clt(layup, props, t=0.125e-3):
    E1, E2, G12, nu12 = props; nu21 = nu12 * E2 / E1; d = 1 - nu12 * nu21
    Q = np.array([[E1 / d, nu12 * E2 / d, 0], [nu12 * E2 / d, E2 / d, 0], [0, 0, G12]]); R = np.diag([1, 1, 2.]); A = np.zeros((3, 3))
    for th in layup:
        c, s = np.cos(np.radians(th)), np.sin(np.radians(th)); T = np.array([[c*c, s*s, 2*c*s], [s*s, c*c, -2*c*s], [-c*s, c*s, c*c - s*s]])
        A += np.linalg.inv(T) @ Q @ R @ T @ np.linalg.inv(R) * t
    h = len(layup) * t; a = np.linalg.inv(A); return np.array([1 / (a[0, 0] * h), 1 / (a[1, 1] * h), 1 / (a[2, 2] * h)]) / 1e9

def _f_clt():
    P = (134e9, 8e9, 4.5e9, 0.3)   # E1 from T700S data sheet (wingstruct chapter); E2, G12, nu12 typical, ASSUMED
    L = {"skin 6-ply": [45, -45, 0, 0, -45, 45], "cap 10-ply": [45, -45, 0, 0, -45, 45, 0, 0, 0, 0], "patch 14-ply": [45, -45, 0, 0, -45, 45] + [0] * 8}
    ref = {"skin 6-ply": (56, 24, 25), "cap 10-ply": (88, 20, 17), "patch 14-ply": (101, 17, 13)}   # Rev E wingstruct TBL 3.1 (GPa)
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.3), gridspec_kw={"width_ratios": [1.4, 1]})
    x = np.arange(3); w = .13
    for i, (n, l) in enumerate(L.items()):
        c = _clt(l, P)
        axs[0].bar(x + (i * 2) * w - w * 2, c, w, color=[BL, TE, AM][i], label=f"CLT {n}")
        axs[0].bar(x + (i * 2 + 1) * w - w * 2, ref[n], w, color=[BL, TE, AM][i], alpha=.35, hatch="//", edgecolor="white")
    axs[0].set_xticks(x); axs[0].set_xticklabels(["Ex (span)", "Ey (chord)", "Gxy"]); axs[0].set_ylabel("GPa"); axs[0].legend(frameon=False, fontsize=7); axs[0].set_title("solid: CLT here; hatched: Rev E FE table", fontsize=8, color=MU)
    th = np.radians(np.arange(0, 360, 2));
    for n, l in L.items():
        Ex = []
        for a in np.arange(0, 360, 2):
            c = _clt([p + a for p in l], P); Ex.append(c[0])
        axs[1].plot(th, Ex, label=n, color={"skin 6-ply": BL, "cap 10-ply": TE, "patch 14-ply": AM}[n])
    axs[1].set_title("Ex vs rotation angle", fontsize=8, color=MU); axs[1].grid(True)
    fig.delaxes(axs[1]); axs[1] = fig.add_subplot(1, 2, 2, projection="polar")
    for n, l in L.items():
        Ex = [_clt([p + a for p in l], P)[0] for a in np.arange(0, 360, 2)]
        axs[1].plot(th, Ex, color={"skin 6-ply": BL, "cap 10-ply": TE, "patch 14-ply": AM}[n], lw=1.5)
    axs[1].set_title("laminate modulus vs load angle, GPa", fontsize=8, color=MU, pad=12); axs[1].tick_params(labelsize=7)
    return save(fig, "struct_clt")

# ---------------------------------------------------------------- hot tubes
def _f_tubes():
    h = facts.js(S_ + "handchecks_F1.json")["aft_tube"]
    fig, ax = plt.subplots(figsize=(6.6, 3.3))
    for pre, c, n in (("Z5", BL, "Z5 Ti aft tube"), ("Z6", CO, "Z6 Inconel hot tube")):
        ks = sorted([k for k in h if k.startswith(pre)], key=lambda k: h[k]["t_mm"])
        ax.semilogy([h[k]["t_mm"] for k in ks], [h[k]["MS_buckling"] for k in ks], "-o", color=c, label=n + " (buckling MS)")
    ax.axhline(3, color=TE, ls="--"); ax.text(.405, 3.3, "MS 3: dent / weld-distortion margin", fontsize=7, color=TE, ha="right")
    ax.set_xlabel("wall thickness, mm (0.2 mm = 0.008 in)"); ax.set_ylabel("buckling margin of safety"); ax.legend(frameon=False, fontsize=8)
    return save(fig, "struct_tubes")

# ---------------------------------------------------------------- canard F2 scaling
def _f_canard():
    d = facts.js(S_ + "canard_F2_scaling.json")
    fig, ax = plt.subplots(figsize=(6.8, 3.4)); S = [x["S"] for x in d]; X = np.arange(len(S)); w = .26
    ax.bar(X - w, [x["T_mission"] for x in d], w, color=BL, label="mission")
    ax.bar(X, [x["T_6deg"] for x in d], w, color=AM, label="6 deg, M1.1 corner")
    ax.bar(X + w, [x["T_10deg"] for x in d], w, color=CO, label="10 deg flutter check")
    ax.axhline(5.0, color=TX, lw=1.5); ax.text(2.45, 5.1, "DA 26 peak 5.0 N·m (44 lbf-in)", ha="right", fontsize=7)
    ax.axhline(2.7, color=MU, lw=1, ls="--"); ax.text(2.45, 2.8, "rated 2.7 N·m", ha="right", fontsize=7, color=MU)
    ax.set_xticks(X); ax.set_xticklabels([f"{s:.3f} m² ({s*10.764:.2f} ft²)" for s in S], fontsize=8); ax.set_ylabel("hinge torque, N·m (1 N·m = 8.85 lbf-in)"); ax.legend(frameon=False, fontsize=8, loc="upper left")
    return save(fig, "struct_canard")

# ---------------------------------------------------------------- typical-section flutter (k-method, Theodorsen)
def _ts(mu=40., a=-0.2, xa=0.2, ra2=0.25, wr=0.4, g=0.0):
    from scipy.special import hankel2
    m = mu * np.pi; I = m * ra2; S = m * xa; Kh = m * wr**2; Ka = I
    Mm = np.array([[m, S], [S, I]]); K = np.diag([Kh, Ka])
    out = []
    for k in np.logspace(-2.2, 0.35, 160):
        C = hankel2(1, k) / (hankel2(1, k) + 1j * hankel2(0, k)); V = 1 / k  # b = rho = 1, omega = 1 scale
        w = 1.0
        # aero matrix per omega^2 (V = omega/k): P = Ah, M terms
        # P = -[pi*(-w^2) h + pi*V*i*w*alpha + pi*a*w^2*alpha] - 2*pi*V*C*Q ; Q = i*w*h + (V + i*w*(1/2-a))*alpha
        iw = 1j; Vh = 1 / k                                           # w = 1 (units of omega)
        P_h = np.pi - 2 * np.pi * Vh * C * iw
        P_a = -(np.pi * Vh * iw + np.pi * a) - 2 * np.pi * Vh * C * (Vh + iw * (0.5 - a))
        M_h = -np.pi * a + 2 * np.pi * Vh * (a + .5) * C * iw
        M_a = -np.pi * Vh * (0.5 - a) * iw + np.pi * (1 / 8 + a * a) + 2 * np.pi * Vh * (a + .5) * C * (Vh + iw * (0.5 - a))
        Ahat = np.array([[P_h, P_a], [M_h, M_a]])
        # sign: unknown vector (h,alpha); equation  -w^2 M x + K(1+ig)x = A x  where P is positive down (h down). Aero forces on RHS.
        # divide by w^2: K(1+ig)/w^2 x = (M + Ahat) -> eig of (M + Ahat)^-1 K  with Ahat evaluated at w = 1
        lam = np.linalg.eigvals(np.linalg.inv(Mm + Ahat) @ K)   # = w^2/(1+ig)
        for l in lam:
            gg = -l.imag / l.real; w2 = l.real * (1 + gg * gg)
            if w2 > 0: out.append((k, np.sqrt(w2), gg))
    return out

def _f_flutter_ts():
    import warnings; warnings.filterwarnings("ignore")
    mu, a, xa, ra2, wr = 40., -0.2, 0.2, 0.25, 0.4
    data = _ts(mu, a, xa, ra2, wr)
    # group by k, sort modes by frequency
    ks = sorted(set(d[0] for d in data)); modes = {0: [], 1: []}
    for k in ks:
        r = sorted([d for d in data if d[0] == k], key=lambda d: d[1])
        for i in (0, 1):
            if i < len(r): modes[i].append((k, r[i][1], r[i][2]))
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.4))
    for i, c in ((0, BL), (1, CO)):
        arr = np.array(modes[i]); Vr = (1 / arr[:, 0]) * arr[:, 1] / 1.0   # V/(b w_alpha) = (1/k)*(w/w_alpha) with w_alpha = 1 here
        Vr = arr[:, 1] / arr[:, 0]
        axs[0].plot(Vr, arr[:, 2], color=c, label=f"mode {i+1}"); axs[1].plot(Vr, arr[:, 1], color=c)
    axs[0].axhline(0, color=TX, lw=1); axs[0].set_ylim(-.5, .5); axs[0].set_xlim(0, 4); axs[1].set_xlim(0, 4); axs[1].set_ylim(0, 1.2)
    cr = []
    for i in (0, 1):
        arr = np.array(modes[i]); Vr = arr[:, 1] / arr[:, 0]
        for j in range(1, len(arr)):
            if arr[j, 2] < 0 <= arr[j - 1, 2] and Vr[j] < 4: cr.append((Vr[j], arr[j, 1]))
    if cr:
        vf, wf = min(cr); axs[0].plot([vf], [0], "o", color=TX, ms=7); axs[0].annotate(f"flutter V/(bωα) = {vf:.2f}", (vf, 0), xytext=(vf - 2.7, .3), fontsize=8, arrowprops=dict(arrowstyle="->", color=MU)); axs[1].axvline(vf, color=MU, ls=":")
    axs[0].set_xlabel("V / (b·ω_α)"); axs[0].set_ylabel("required damping g"); axs[0].legend(frameon=False, fontsize=8); axs[1].set_xlabel("V / (b·ω_α)"); axs[1].set_ylabel("ω / ω_α")
    fig.suptitle(f"Typical section, k-method with Theodorsen C(k): μ={mu:.0f}, a={a}, xα={xa}, rα²={ra2}, ωh/ωα={wr} (generic illustration, not SSRC data)", fontsize=8, color=MU, y=1.02)
    return save(fig, "struct_flutter_ts")

# ---------------------------------------------------------------- DLM flutter margin vs Mach (Rev E data)
def _f_flutter_dlm():
    d = facts.js("base:analysis/aeroelastics/dlm_results9.json")
    fig, ax = plt.subplots(figsize=(6.8, 3.4)); cols = {0: BL, 1: TE, 2: AM, 3: CO}
    for i, (lab, v) in enumerate(d.items()):
        for alt, ls in (("0", "-"), ("3000", "--")):
            pts = [(float(M), r["speed_margin"]) for M, r in v["by_alt"].get(alt, {}).items() if r]
            if pts: pts.sort(); ax.plot([p[0] for p in pts], [p[1] for p in pts], ls, marker="o", color=cols[i], label=f"{lab}, {int(alt)*3.28084/1000:.1f} kft" if alt == "0" else None, alpha=.9 if alt == "0" else .5)
    ax.axhline(1.15, color=MU, ls=":"); ax.text(.71, 1.3, "assumed 1.15 criterion", fontsize=7, color=MU)
    ax.set_yscale("log"); ax.set_xlabel("Mach"); ax.set_ylabel("flutter speed margin (DLM, no tip fins)"); ax.legend(frameon=False, fontsize=7)
    ax.set_title("[Rev E skins] solid sea level, dashed 9.8 kft (3 km)", fontsize=8, color=MU)
    return save(fig, "struct_flutter_dlm")

# ---------------------------------------------------------------- SAS
def _f_sas_margins():
    d = facts.js("base:analysis/sas/linear_checks.json")["points_150"]
    M = [x["M"] for x in d]; GM = [x["A"]["plants"]["nom"]["GM_up_dB"] for x in d]; PM = [x["A"]["plants"]["nom"]["PM_deg"] for x in d]
    o = np.argsort(M); M = np.array(M)[o]; GM = np.array(GM)[o]; PM = np.array(PM)[o]
    fig, ax = plt.subplots(figsize=(6.8, 3.4)); ax2 = ax.twinx()
    ax.plot(M, GM, "-o", color=BL, label="gain margin (up), dB"); ax2.plot(M, PM, "-s", color=AM, label="phase margin, deg"); ax2.spines["right"].set_visible(True)
    ax.axhline(6, color=BL, ls=":", lw=1); ax2.axhline(45, color=AM, ls=":", lw=1)
    ax.set_xlabel("Mach (17 flight points)"); ax.set_ylabel("gain margin, dB", color=BL); ax2.set_ylabel("phase margin, deg", color=AM); ax.set_ylim(0, 16); ax2.set_ylim(30, 90)
    ax.set_title("[Rev E.4 pitch SAS, 24 Hz servo] dotted: 6 dB and 45 deg conventional minima", fontsize=8, color=MU)
    return save(fig, "struct_sas_margins")

def _f_sas_locus():
    e = facts.js("base:analysis/revF2_eval.json"); st = e["stab"]["1.1"]; wn, ze = st["sp_wn"], st["sp_zeta"]
    sim = facts.js("base:analysis/revF2_sas_sim.json"); wa = [x["servo_wa"] for x in sim if x["case"].startswith("M1.1")][0]
    # L = K s / (s^2 + 2 z wn s + wn^2) * wa/(s+wa)  (Z_alpha neglected, K lumps M_delta and rate gain)
    den_p = np.array([1, 2 * ze * wn, wn**2]); den_s = np.array([1, wa]); den = np.polymul(den_p, den_s); num = np.array([wa, 0])
    Ks = np.concatenate([[0], np.logspace(-2, 3.2, 600)]); R = []
    for K in Ks:
        c = np.polyadd(den, K * num); R.append(np.roots(c))
    R = np.array(R)
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    for j in range(R.shape[1]): ax.plot(R[:, j].real, R[:, j].imag, color=BL, lw=1.2);
    pol = np.roots(den); ax.plot(pol.real, pol.imag, "x", color=CO, ms=8, mew=2)
    # damping 0.5 line and gain where the short-period pair reaches 0.5
    th = np.linspace(0, np.pi, 50); ax.plot(-np.cos(np.radians(60)) * 220 * np.linspace(0, 1, 2), np.sin(np.radians(60)) * 220 * np.linspace(0, 1, 2), color=MU, ls=":", lw=1)
    ax.plot(-np.cos(np.radians(60)) * 220 * np.linspace(0, 1, 2), -np.sin(np.radians(60)) * 220 * np.linspace(0, 1, 2), color=MU, ls=":", lw=1); ax.text(-95, 150, "ζ = 0.5", fontsize=8, color=MU)
    ax.axvline(0, color=TX, lw=.8); ax.set_xlabel("real, 1/s"); ax.set_ylabel("imaginary, rad/s"); ax.set_xlim(-260, 20); ax.set_ylim(-220, 220)
    ax.set_title(f"Rate-feedback root locus at M1.1: ωsp={wn:.0f} rad/s, ζol={ze:.2f}, servo pole {wa:.0f} rad/s", fontsize=8, color=MU)
    return save(fig, "struct_sas_locus")

def _f_sas_bode():
    e = facts.js("base:analysis/revF2_eval.json"); st = e["stab"]["1.1"]; wn, ze = st["sp_wn"], st["sp_zeta"]
    sim = facts.js("base:analysis/revF2_sas_sim.json"); wa = [x["servo_wa"] for x in sim if x["case"].startswith("M1.1")][0]
    w = np.logspace(0, 3, 600); s = 1j * w; K = 1.0 * wn   # illustrative rate gain normalised so crossover is near ωsp
    L = K * s / (s**2 + 2 * ze * wn * s + wn**2) * wa / (s + wa)
    mag = 20 * np.log10(abs(L)); ph = np.unwrap(np.angle(L)) * 180 / np.pi
    fig, axs = plt.subplots(2, 1, figsize=(6.4, 4.2), sharex=True)
    axs[0].semilogx(w, mag, color=BL); axs[0].axhline(0, color=TX, lw=.8); axs[0].set_ylabel("|L|, dB")
    axs[1].semilogx(w, ph, color=AM); axs[1].axhline(-180, color=CO, lw=1); axs[1].set_ylabel("phase, deg"); axs[1].set_xlabel("rad/s")
    i = np.where(np.diff(np.sign(mag)))[0];
    if len(i): wc = w[i[0]]; axs[0].axvline(wc, color=MU, ls=":"); axs[1].axvline(wc, color=MU, ls=":"); axs[1].text(wc * 1.1, -170, f"ωc {wc:.0f} rad/s, PM {180+ph[i[0]]:.0f}°", fontsize=8, color=MU)
    axs[0].set_title("Normalised pitch-rate loop L = K s/(s²+2ζωs+ω²) · wa/(s+wa), M1.1 plant constants from the F.2 eval", fontsize=8, color=MU)
    return save(fig, "struct_sas_bode")

# ---------------------------------------------------------------- manufacturing
def _f_cure():
    # Generic out-of-autoclave cycle for a 250 F class epoxy prepreg: values are typical practice, the supplier data sheet governs.
    t = [0, 15, 38, 98, 135, 255, 293]; T = [21, 21, 60, 60, 121, 121, 60]
    p = [0, 100, 100, 100, 100, 100, 0]
    fig, ax = plt.subplots(figsize=(7, 3.3)); ax.plot(t, [x * 9 / 5 + 32 for x in T], "-o", color=CO, label="oven air / witness coupon, °F"); ax.set_ylabel("temperature, °F (70 °F = 21 °C, 140 = 60, 250 = 121)", color=CO); ax.set_xlabel("minutes")
    ax2 = ax.twinx(); ax2.fill_between(t, p, step="post", color=BL, alpha=.15); ax2.set_ylabel("vacuum, % of full (target 25 inHg or better)", color=BL); ax2.set_ylim(0, 130); ax2.spines["right"].set_visible(True)
    ax.text(45, 150, "debulk dwell 1 h\n140 °F (60 °C)", fontsize=7, color=MU); ax.text(140, 262, "cure dwell 250 °F (121 °C), 2 h", fontsize=7, color=MU); ax.text(20, 90, "full vacuum from bagging until cooled to 140 °F", fontsize=7, color=BL)
    ax.set_ylim(40, 300); ax.set_title("Generic 250 °F-class prepreg cycle: ramp about 3 °F/min (1.7 °C/min); confirm against supplier data sheet", fontsize=8, color=MU)
    return save(fig, "struct_cure")

def _f_amateur():
    rows = [("A fuselage plies 150-200 g/m² cloth", 0, .30), ("B wet layup instead of prepreg", 0, .25), ("C aft tube built in-house (0.4 mm lap)", 0, .11), ("D mount rings machined", 0, .03), ("E foam tip deleted (solid laminate)", 0, .02), ("F bought fuel bladders", 0, .10)]
    fig, ax = plt.subplots(figsize=(7, 3.2)); y = np.arange(len(rows))[::-1]
    ax.barh(y, [r[2] * 2.2046 for r in rows], color=AM, alpha=.35, label="worst case"); ax.barh(y, [r[1] * 2.2046 for r in rows], color=BL)
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    for yy, r in zip(y, rows): ax.text(r[2] * 2.2046 + .01, yy, f"+{r[2]*2.2046:.2f} lb (+{r[2]:.2f} kg)", va="center", fontsize=7, color=MU)
    ax.set_xlabel("mass added by amateur-workshop route, lb"); ax.set_xlim(0, .9); ax.grid(axis="y", visible=False)
    ax.set_title("Hand-typed from structlight/DFM.md (worst case total about +0.8 kg; recommended path about +0.3 kg)", fontsize=8, color=MU)
    return save(fig, "struct_amateur")

def _f_levers():
    rows = [("W1 patch from 34 % chord", .124, "FE"), ("5 aft tubes 0.3/0.25 mm", .11, "FE"), ("3 mount ring G10 2.5 mm", .083, "FE interp."), ("1 fin doubler double count", .12, "code"), ("2 canard 6 kg/m² rule", .11, "book"), ("4 tip-fin hardware", .13, "assumed"), ("6 mount ring 0.6 mm, longerons", .10, "hand"), ("7 paint allowance", .10, "assumed"), ("8 up-fin skin 1.2 mm", .06, "fin thread")]
    cmap = {"FE": BL, "FE interp.": BL, "code": TE, "book": TE, "hand": AM, "assumed": CO, "fin thread": VI}
    fig, ax = plt.subplots(figsize=(7, 3.5)); y = np.arange(len(rows))[::-1]
    ax.barh(y, [r[1] * 2.2046 for r in rows], color=[cmap[r[2]] for r in rows]); ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    ax.legend(handles=[Patch(color=BL, label="proven by FE"), Patch(color=TE, label="bookkeeping / code reading"), Patch(color=AM, label="hand check"), Patch(color=CO, label="assumed"), Patch(color=VI, label="other thread")], frameon=False, fontsize=7, loc="lower right")
    ax.set_xlabel("mass saved, lb (0.1 lb = 0.045 kg)"); ax.grid(axis="y", visible=False); ax.set_title("Hand-typed from structlight/LEVERS.md; about 0.93 kg total, 0.85 kg without lever 3", fontsize=8, color=MU)
    return save(fig, "struct_levers")

def _f_modes():
    d = facts.js("base:analysis/aeroelastics/dlm_results9.json")
    order = ["4-ply (2 x45 + 2 x0)", "6-ply (4 x45 + 2 x0)", "8-ply (4 x45 + 4 x0)", "10-ply (6 x45 + 4 x0)"]
    fig, ax = plt.subplots(figsize=(6.8, 3.4))
    for i, k in enumerate(order):
        f = d[k]["f_Hz"][:4]
        ax.plot([i] * len(f), f, "o", color=[CO, AM, TE, BL][i], ms=7)
        for j, v in enumerate(f): ax.text(i + .06, v, f"{v:.0f}", fontsize=7, color=MU, va="center")
    ax.set_xticks(range(4)); ax.set_xticklabels([k.split(" ")[0] + "\n" + k.split("(")[1].rstrip(")") for k in order], fontsize=8)
    ax.set_ylabel("wing modes 1 to 4, Hz"); ax.set_yscale("log"); ax.set_ylim(120, 1000)
    ax.set_title("[Rev E skins] lowest four wing modes by layup; the 160 to 167 Hz cluster is wing 1B beside the panel modes", fontsize=8, color=MU)
    return save(fig, "struct_modes")

def _f_ply():
    # cured ply thickness from fabric areal weight and fibre volume fraction: t = FAW / (rho_f * Vf); rho_f 1.80 g/cm3 (T700-class carbon, typical)
    faw = np.linspace(80, 380, 200); rho_f = 1.80e6   # g/m3
    fig, ax = plt.subplots(figsize=(6.8, 3.4))
    for Vf, c, n in ((0.55, BL, "prepreg, vacuum bag, Vf 0.55"), (0.45, AM, "wet layup, vacuum bag, Vf 0.45")):
        ax.plot(faw, faw / (rho_f * Vf) * 1000, color=c, label=n)
    for x_, lab in ((120, "120 g/m² (assumed in the lean shell)"), (150, "150"), (200, "200"), (193, "")):
        if lab: ax.axvline(x_, color=MU, ls=":", lw=.8); ax.text(x_ + 3, .06, lab, rotation=90, fontsize=7, color=MU, va="bottom")
    ax.axhline(0.14, color=CO, lw=1); ax.text(375, .15, "0.14 mm face (single ply, lean fuselage)", ha="right", fontsize=7, color=CO)
    ax.set_xlabel("fabric areal weight, g/m² (3.54 oz/yd² per 120 g/m²)"); ax.set_ylabel("cured ply thickness, mm (0.14 mm = 0.0055 in)"); ax.legend(frameon=False, fontsize=8, loc="upper left")
    return save(fig, "struct_ply")

# ================= Rev G additions (28 kPa dynamic-pressure cap; data: struct branch structlight/out, structbuild/out) =================
def _isa(h):
    """ISA troposphere (to 11 km), SI: static pressure Pa and temperature K. Theory curve, not a workstream result."""
    T = 288.15 - 0.0065 * h; return 101325.0 * (T / 288.15) ** 5.25588, T

def _f_qcap():
    """Dynamic pressure q = 0.5 gamma p M^2 against altitude at fixed Mach, with the Rev G 28 kPa envelope cap and the F-series fin-load reference q (59 kPa, M1.1 at 3 km)."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.8)); h = np.linspace(0, 11000, 120)
    for M, c in ((1.05, BL), (1.1, AM), (1.3, VI)):
        a.plot([0.7 * _isa(x)[0] * M**2 / 1000 for x in h], h / 1000, color=c, lw=2, label=f"Mach {M}")
    a.axvline(28, color=CO, ls="--"); a.text(28.6, 10.2, "Rev G cap 28 kPa\n(585 psf)", fontsize=7, color=CO)
    a.axvline(59, color=MU, ls=":"); a.text(59.6, 10.2, "F-series fin-load\nreference 59 kPa", fontsize=7, color=MU)
    a.axhspan(8, 9, color=TE, alpha=.15); a.text(1, 8.3, "dash band 8 to 9 km", fontsize=7, color=TE)
    a.set_xlabel("dynamic pressure q, kPa  (1 kPa = 20.9 psf)"); a.set_ylabel("altitude, km  (1 km = 3,281 ft)"); a.legend(frameon=False, fontsize=8, loc="upper right", bbox_to_anchor=(0.62, 0.78)); a.set_xlim(0, 110); a.set_title("q = ½ γ p M² on the ISA troposphere", fontsize=9, color=MU)
    q = np.linspace(0, 65, 60); b.plot(q, q / 59.0, color=BL, lw=2, label="fin load scale q/59 (assumed linear)")
    b.axvline(28, color=CO, ls="--"); b.plot([28], [28 / 59.0], "o", color=CO); b.annotate("0.475 at 28 kPa", (28, 28 / 59.0), (31, 0.30), fontsize=8, color=CO)
    b.set_xlabel("dynamic pressure q, kPa"); b.set_ylabel("fin side-load factor on the F-geometry load"); b.legend(frameon=False, fontsize=8, loc="upper left"); b.set_title("Fin load scaling used by the structure thread", fontsize=9, color=MU)
    fig.tight_layout(); return save(fig, "struct_qcap")

def _f_q28fin():
    """Tip-fin margin at 28 kPa by case (g_fin_q28.json) and fin-attachment reliability by patch size (mc_q28b.json)."""
    r = facts.js(S_ + "g_fin_q28.json"); c = facts.js(S_ + "mc_q28b.json"); fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.9))
    lab = [("%d ply\n%s" % (x["plies"], "both fins" if x["down"] else "up fin")) for x in r]; col = [CO if x["MS_fin"] < 0 else (AM if x["MS_fin"] < 0.1 else TE) for x in r]
    a.bar(range(len(r)), [x["MS_fin"] for x in r], color=col)
    for i, x in enumerate(r): a.text(i, x["MS_fin"] + (0.02 if x["MS_fin"] >= 0 else (-0.07 if x["MS_fin"] > -0.3 else 0.03)), f"{x['MS_fin']:+.2f}", ha="center", fontsize=8)
    a.axhline(0, color=TX, lw=.8); a.set_xticks(range(len(r))); a.set_xticklabels(lab, fontsize=7); a.grid(axis="x", visible=False); a.set_ylabel("fin-case margin of safety (ultimate)"); a.set_title("Fin case at q = 28 kPa (load ×0.475)", fontsize=9, color=MU)
    s = [x for x in c if abs(x["xi0"] - 0.34) < 1e-6]; b.plot([x["patch_kg_half"] * 1000 for x in s], [100 * x["P_neg"] for x in s], "-o", color=BL, label="patch from xi0 0.34")
    for x in s: b.annotate("%d ply" % x["plies"], (x["patch_kg_half"] * 1000, 100 * x["P_neg"]), (x["patch_kg_half"] * 1000 + 2, 100 * x["P_neg"] + 1.5), fontsize=7)
    w = [x for x in c if abs(x["xi0"] - 0.1) < 1e-6]; b.plot([x["patch_kg_half"] * 1000 for x in w], [100 * x["P_neg"] for x in w], "-s", color=AM, label="wide patch (xi0 0.10)")
    b.axhline(1, color=CO, ls="--"); b.text(100, 2.0, "1 % target needs the load limiter (σ 8 %)", fontsize=7, color=CO)
    b.set_xlabel("patch mass per half, g"); b.set_ylabel("P(MS < 0), %  (fin-load σ 25 %)"); b.legend(frameon=False, fontsize=8); b.set_title("Attachment sizing, Monte-Carlo N = 20,000", fontsize=9, color=MU)
    fig.tight_layout(); return save(fig, "struct_q28fin")

def _f_aftthermal():
    """Outer-shell temperature of the Rev G aft module against blanket thickness (aft_thermal_G.json)."""
    d = facts.js("struct:structbuild/out/aft_thermal_G.json"); fig, ax = plt.subplots(figsize=(7.4, 3.8)); th = [0, 2, 4, 6]
    for (k, c, ls) in (("ground still air", CO, "-"), ("ground fan 25 m/s", AM, "-"), ("flight dry M1.1 4 km", BL, "--"), ("flight M1.05 9 km", TE, "--")):
        ax.plot(th, [d[k][f"{t} mm blanket"]["Ts_C"] for t in th], marker="o", color=c, ls=ls, label=k)
    ax.axhline(126, color=MU, ls=":"); ax.text(0.1, 130, "CFRP skin limit 126 °C (wet Tg − 28 °C)", fontsize=7, color=MU); ax.axhline(232, color=MU, ls=":"); ax.text(0.1, 236, "BMI limit 232 °C", fontsize=7, color=MU)
    ax.set_xlabel("aerogel blanket thickness, mm"); ax.set_ylabel("outer shell temperature, °C  (×1.8 + 32 = °F)"); ax.legend(frameon=False, fontsize=8); ax.set_xticks(th)
    ax.set_title("Aft module shell, liner 1100 K wet, blanket k 0.05 W/m·K ASSUMED", fontsize=9, color=MU); return save(fig, "struct_aftthermal")

def _f_q28margin():
    """Margins by load case on the G.0 wing with the fin on (g_fin_q28.json, up fin only, 8 plies): the cap helps only the fin cases."""
    r = facts.js(S_ + "g_fin_q28.json")[1]["ms"]; ks = [k for k in r if k.startswith("LC") and k not in ("LC6",)]
    fig, ax = plt.subplots(figsize=(7.6, 3.6)); v = [r[k] for k in ks]; ax.bar(range(len(ks)), v, color=BL)
    fk = [k for k in r if k.startswith("FIN")]; ax.bar(range(len(ks), len(ks) + len(fk)), [r[k] for k in fk], color=AM)
    n = ks + fk; ax.set_xticks(range(len(n))); ax.set_xticklabels([k.split(" ")[0] for k in n], fontsize=8)
    for i, k in enumerate(n): ax.text(i, r[k] + 0.08, f"{r[k]:.2f}", ha="center", fontsize=7)
    ax.set_ylabel("margin of safety"); ax.grid(axis="x", visible=False); ax.set_title("Wing load cases (blue) and fin cases (amber) at 28 kPa, up fin only, 8 plies", fontsize=9, color=MU); return save(fig, "struct_q28margin")
