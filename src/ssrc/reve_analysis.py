"""Rev E analyses: VLM interference, static margin vs Mach/fuel CG/interference bound, canard-size sweep, trim, SAS design (pitch + yaw dampers).
python3 -m ssrc.reve_analysis  -> analysis/revE_results.json, figures/revE_*.png"""
import json, os, copy, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .reve import *
from .reve import RevE
from .layout_trade import evaluate, Layout
from .stability import modes
from .atmos import isa, G0
from .vlm import solve, interference

PTS = [(0.3, 0.0), (0.6, 0.0), (0.8, 3000.0), (0.95, 3000.0), (1.1, 3000.0), (1.2, 3000.0), (1.1, 5000.0)]
MACHS = (0.2, 0.3, 0.6, 0.8, 0.9, 0.95, 1.05, 1.1, 1.2)
def hh(M): return 0.0 if M < 0.5 else 3000.0

def vlm_validation():
    from .design import _surface
    out = []
    for ar in (2.0, 4.0, 6.0):
        w = _surface(0.25, ar, 1.0, 0.04, 0.0); cla = 2*solve([w], 0.0, 1.0, nc=6, ny=14)["L"]/0.25
        ref = 2*np.pi*ar/(2+np.sqrt(4+ar*ar))      # Helmbold (straight wing)
        out.append(dict(AR=ar, vlm=float(cla), helmbold=float(ref), err_pct=float(100*(cla/ref-1))))
    w = _surface(0.25, 1.6, 0.1, 0.04, 0.0); w["sweep_le"] = np.arctan((w["cr"]-w["ct"])/w["semi"])
    return out

def vlm_convergence(P):
    """eta_w for individual meshes/cores (shows the scatter that motivates the ensemble median)"""
    from . import vlm as V
    L = RevE(P, 1.0); d = L.d; can = canard_surface(P); out = []; old = V.CORE
    for core in (0.006, 0.010, 0.015):
        for ny in (16, 20, 24, 28):
            V.CORE = core; V._CACHE.clear(); r = V._interf_one(d.wing, can, 0.3, 8, ny); out.append(dict(core=core, ny=ny, eta_w=float(r["eta_w"])))
    V.CORE = old; V._CACHE.clear(); return out

def sm_table(P):
    rows = []
    for mode in ("none", "nominal", "full"):
        for frac, aft in ((1.0, 0.0), (1.0, 1.0), (0.6, 1.0), (0.15, 0.0), (0.15, 1.0)):
            R = RevE(P, aft, mode=mode); R.set_fuel(aft, frac)
            rows.append(dict(mode=mode, fuel_frac=frac, aft=aft, mass=R.ms["mass"], x_cg=R.ms["x_cg"], SM={str(M): float(100*R.pitch(M, hh(M))["SM"]) for M in MACHS}))
    return rows

def canard_sweep(P):
    out = []
    for ca in (0.02, 0.035, 0.05, 0.07, 0.09):
        Q = copy.deepcopy(P); Q["layout"]["canard"]["area"] = ca; Q = place_wing(Q, REVE["sm_target_landing"])
        R = RevE(Q, 1.0); R.set_fuel(1.0, 0.6); d = R.d
        sm0 = RevE(Q, 0.0); sm0.set_fuel(0.0, 0.15)
        sm = {str(M): float(100*R.pitch(M, hh(M))["SM"]) for M in (0.3, 0.95, 1.1, 1.2)}
        al, de, CLm, D = R.trim_limits(1.1, 3000.0, 0.15); al3, de3, CLm3, _ = R.trim_limits(0.3, 0.0, 0.8)
        out.append(dict(canard_area=ca, wing_x_le=d.wing["x_le"], SM=sm, dSM=sm["1.1"]-sm["0.3"], CLm_trim_M03=float(R.trim_limits(0.3, 0.0, 0.5)[2]), CLm_trim_M11=float(CLm),
                        de_M03_CL08=float(de3), alpha_M03_CL08=float(al3), mass=R.ms["mass"]))
    return out

def trim_table(P):
    R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); rows = []; m = R.ms["mass"]; S = R.d.wing["area"]
    for M in MACHS:
        h = hh(M); T_, p, rho, a, mu = isa(h); q = 0.5*float(rho)*(M*float(a))**2; CL = m*G0/(q*S)
        al, de, CLm, D = R.trim_limits(M, h, CL); al3, de3, CLm3, _ = R.trim_limits(M, h, 3*CL)
        rows.append(dict(M=M, h=h, CL1g=float(CL), alpha_deg=float(al), canard_deg=float(de), canard_3g_deg=float(de3), n_max=float(CLm/CL), SM=float(100*D["SM"]), Cm_d=float(D["Cm_d"]), CLa=float(D["CLa"]), CLa_c=float(D["CLa_c"])))
    return rows

# ---------------------------------------------------------------- SAS
def act_delay(w, wa=60.0, za=0.7, tau=0.015):
    s = 1j*w; return wa*wa/(s*s+2*za*wa*s+wa*wa)*np.exp(-s*tau)

def margins(Lf, ws):
    L = np.array([Lf(w) for w in ws]); mag = np.abs(L); ph = np.unwrap(np.angle(L))
    S = 1/np.abs(1+L); out = dict(Ms=float(S.max()))
    gc = np.where((mag[:-1]-1)*(mag[1:]-1) < 0)[0]; pc = np.where(np.diff(np.sign(np.sin(ph))) != 0)[0]
    pm = []; 
    for i in gc: pm.append(float(180+np.degrees(ph[i]) % 360 if False else (180+np.degrees(np.angle(L[i]))) ))
    out["PM_deg"] = float(min(abs(x) for x in pm)) if pm else None
    gm = []
    for i in range(len(L)-1):
        if L[i].imag*L[i+1].imag < 0 and L[i].real < 0:
            r = abs(L[i].real); gm.append(1/r if r > 0 else np.inf)
    out["GM_dB"] = float(min(20*np.log10(g) for g in gm)) if gm else None
    return out

def poly_series(*ps):
    out = np.array([1.0])
    for p in ps: out = np.polymul(out, p)
    return out

def gain_range(A, B, K, wa=60.0, tau=0.015, extra=None):
    """Stable range of a loop-gain multiplier (closed-loop poles incl. 2nd-order actuator and Pade(1,1) delay). Returns (kmin, kmax) around 1."""
    from scipy.signal import ss2tf
    n = A.shape[0]; num, den = ss2tf(A, B, K.reshape(1, -1), np.zeros((1, 1)))
    num = np.trim_zeros(num[0], 'f'); den = den.copy()
    actn = np.array([wa*wa]); actd = np.array([1.0, 2*0.7*wa, wa*wa]); pdn = np.array([-tau/2, 1.0]); pdd = np.array([tau/2, 1.0])
    N = poly_series(num, actn, pdn); Dn = poly_series(den, actd, pdd)
    def stable(k):
        n_, d_ = np.zeros(max(len(N), len(Dn))), np.zeros(max(len(N), len(Dn))); n_[-len(N):] = N; d_[-len(Dn):] = Dn
        return bool(np.all(np.roots(d_+k*n_).real < 0))
    ks = np.logspace(-2, 2, 801)
    if not stable(1.0): return (None, None)
    i0 = int(np.argmin(abs(ks-1.0))); lo = hi = i0
    while lo > 0 and stable(ks[lo-1]): lo -= 1
    while hi < len(ks)-1 and stable(ks[hi+1]): hi += 1
    return (float(ks[lo]) if lo > 0 else 0.0, float(ks[hi]) if hi < len(ks)-1 else float('inf'))

def max_damping(A, B, wa, margin=2.0, tau=0.015):
    """Largest rate-gain Kq (alpha gain 0) whose margin-times multiple is still stable with actuator wa; returns Kq, closed-loop zeta."""
    best = (0.0, None)
    for Kq in np.concatenate([[0.0], np.logspace(-3.5, 0.3, 160)]):
        g = gain_range(A, B, np.array([0.0, Kq]), wa, tau)
        if g[0] is None or g[1] is None: break
        if g[1] < margin: break
        Acl = A-B@np.array([[0.0, Kq]]); e = np.linalg.eigvals(Acl); w_ = np.sqrt(abs(np.linalg.det(Acl))); z = -(e.real.sum()/2)/w_ if np.iscomplex(e).any() else 1.0
        best = (float(Kq), float(z))
    return best

def long_sas(R, M, h, zeta_t=0.5, wa=60.0):
    d = R.d; ms = R.ms; D = R.pitch(M, h); q = 0.5*float(isa(h)[2])*(M*float(isa(h)[3]))**2; V = M*float(isa(h)[3])
    S, c, m, Iyy = d.wing["area"], d.wing["mac"], ms["mass"], ms["Iyy"]
    Za = -q*S*D["CLa"]/(m*V); Ma = q*S*c*D["Cm_a"]/Iyy; Mq = q*S*c*c/(2*V)*D["Cm_q"]/Iyy
    Zd = -q*S*D["CLd"]/(m*V); Md = q*S*c*D["Cm_d"]/Iyy
    A = np.array([[Za, 1.0], [Ma, Mq]]); B = np.array([[Zd], [Md]])
    ev = np.linalg.eigvals(A); wn = np.sqrt(abs(np.linalg.det(A)))
    unstable = bool(max(ev.real) > 1e-9)
    open_ = dict(SM=float(100*D["SM"]), stable=not unstable, wn=float(wn), zeta=(float(-(ev.real.sum()/2)/wn) if (wn and not unstable and np.iscomplex(ev).any()) else None), ev=[complex(e) for e in ev])
    ttd = float(np.log(2)/max(ev.real)) if unstable else None
    if wn > 20 and not unstable: wa = 150.0       # stiff supersonic short period: design for a 150 rad/s (24 Hz) servo, see max_zeta_gm6
    ws = np.logspace(-1, 3, 3000)
    def close(Kv):
        Acl = A-B@Kv.reshape(1, 2); e = np.linalg.eigvals(Acl); w_ = np.sqrt(abs(np.linalg.det(Acl)))
        return Acl, e, w_
    Ka = 0.0; Kq = 0.0
    if unstable:                       # relaxed stability: alpha feedback to restore a stiff, damped short period
        from scipy.optimize import fsolve
        wn_t = 6.0
        f = lambda k: [np.linalg.det(A-B@np.array([[k[0], k[1]]]))-wn_t**2, -np.trace(A-B@np.array([[k[0], k[1]]]))-2*0.7*wn_t]
        k, info, ier, msg = fsolve(f, [1.0/max(abs(Md), 1e-3)*abs(Ma), 0.1/max(abs(Md), 1e-3)], full_output=True); Ka, Kq = float(k[0]), float(k[1])
    else:
        zt = 0.35 if wn > 20 else zeta_t
        for Kq_ in np.concatenate([[0.0], np.logspace(-3, 1, 400)]):
            Acl, e, w_ = close(np.array([0.0, Kq_])); z = -(e.real.sum()/2)/w_ if (w_ > 0 and np.iscomplex(e).any()) else 1.0
            if z >= zt and (wn <= 20 or (gain_range(A, B, np.array([0.0, Kq_]), wa)[1] or 0) >= 2.0): Kq = float(Kq_); break
        else:
            Kq = max_damping(A, B, wa)[0]      # target not reachable with a 2x gain margin: take the most damping that keeps the 2x margin
    Kv = np.array([Ka, Kq]); Acl, e, wcl = close(Kv)
    Lf = lambda w: (Kv@np.linalg.solve(1j*w*np.eye(2)-A, B))[0]*act_delay(w, wa)
    mg = margins(Lf, ws); gr = gain_range(A, B, Kv, wa)
    mg.pop('GM_dB', None); mg['gain_min'], mg['gain_max'] = gr
    closed = dict(Ka=Ka, Kq=Kq, wn=float(wcl), zeta=float(-(e.real.sum()/2)/wcl) if wcl else None, stable=bool(np.all(e.real < 0)), **mg)
    # actuator bandwidth sweep for margins (GM >= 6 dB, PM >= 45 deg requirement) at fixed gains designed for wa=60
    sweep = []
    for w_a in (30.0, 60.0, 100.0, 150.0, 250.0):
        Lf2 = lambda w, w_a=w_a: (Kv@np.linalg.solve(1j*w*np.eye(2)-A, B))[0]*act_delay(w, w_a); mm = margins(Lf2, ws); mm.pop('GM_dB', None); gr2 = gain_range(A, B, Kv, w_a); sweep.append(dict(wa=w_a, gain_min=gr2[0], gain_max=gr2[1], **mm))
    # open-loop (no SAS) actuator need: SP natural frequency; gust: 1 deg alpha -> canard deflection by SAS
    closed["defl_deg_per_deg_alpha"] = float(Ka); closed["act_sweep"] = sweep
    if not unstable and wn > 20: closed["max_zeta_gm6"] = [dict(wa=w_a, Kq=max_damping(A, B, w_a)[0], zeta=max_damping(A, B, w_a)[1]) for w_a in (60.0, 100.0, 150.0, 250.0, 400.0)]
    return dict(M=M, h=h, q=q, open=open_, closed=closed, ttd_s=ttd, Md=float(Md), Ma=float(Ma))

def lat_sas(R, M, h, zeta_t=0.3, Ms_max=3.0, _retry=True):
    """Yaw damper (washed-out yaw rate -> rudder). Smallest gain for which EVERY oscillatory closed-loop pole has zeta >= zeta_t and Ms <= Ms_max (else best Ms-feasible)."""
    d = R.d; ms = R.ms; st = R.st; D = st.derivs(M, h); q = 0.5*float(isa(h)[2])*(M*float(isa(h)[3]))**2; V = M*float(isa(h)[3])
    S, b, m = d.wing["area"], d.wing["span"], ms["mass"]; Ixx, Izz = ms["Ixx"], ms["Izz"]
    A = modes(st, M, h)["A_lat"]; lv = st.x_v-ms["x_cg"]; Cn_dr = D["Cn_dr"]; Cy_dr = Cn_dr*b/lv
    B = np.array([[q*S*Cy_dr/(m*V)], [0.0], [q*S*b*Cn_dr/Izz], [0.0]])
    ev = np.linalg.eigvals(A); dr = [e for e in ev if e.imag > 1e-6]
    dr = sorted(dr, key=lambda x: -abs(x))[0] if dr else None   # dutch roll = the faster oscillatory pair
    real = sorted([e.real for e in ev if abs(e.imag) < 1e-6])
    open_ = dict(dr_wn=float(abs(dr)), dr_zeta=float(-dr.real/abs(dr)), Cn_b=float(D["Cn_b"]), stable=bool(np.all(ev.real < 1e-9)), real_poles=[float(x) for x in real], eig=[[float(e.real), float(e.imag)] for e in ev])
    tw = 1.0; Aa = np.zeros((5, 5)); Aa[:4, :4] = A; Aa[4, 2] = 1/tw; Aa[4, 4] = -1/tw; Ba = np.vstack([B, [[0.0]]])
    scale = 1/abs(B[2, 0]); ws = np.logspace(-1, 3, 1200); cands = []
    for Kr_ in np.concatenate([[0.0], np.logspace(-2, 2.0, 160)])*scale:
        Kv = np.zeros((1, 5)); Kv[0, 2] = Kr_; Kv[0, 4] = -Kr_; e = np.linalg.eigvals(Aa-Ba@Kv)
        if not np.all(e.real < 0): continue
        zs = [-x.real/abs(x) for x in e if x.imag > 1e-6]; zmin = min(zs) if zs else 1.0
        Lf = lambda w: (Kv@np.linalg.solve(1j*w*np.eye(5)-Aa, Ba))[0, 0]*act_delay(w)
        mg = margins(Lf, ws); cands.append((Kr_, zmin, mg["Ms"]))
    good = [c for c in cands if c[1] >= zeta_t and c[2] <= Ms_max]
    pick = good[0] if good else (max([c for c in cands if c[2] <= Ms_max], key=lambda c: c[1]) if [c for c in cands if c[2] <= Ms_max] else None)
    out = dict(M=M, h=h, q=q, open=open_, Cn_dr=float(Cn_dr), met_target=bool(good))
    if pick is None:
        if _retry: return lat_sas(R, M, h, zeta_t=0.2, Ms_max=6.0, _retry=False)
        out["closed"] = None; return out
    Kr = pick[0]; Kv = np.zeros((1, 5)); Kv[0, 2] = Kr; Kv[0, 4] = -Kr; e = np.linalg.eigvals(Aa-Ba@Kv)
    Lf = lambda w: (Kv@np.linalg.solve(1j*w*np.eye(5)-Aa, Ba))[0, 0]*act_delay(w)
    mg = margins(Lf, np.logspace(-1, 3, 4000)); mg.pop("GM_dB", None); mg["gain_min"], mg["gain_max"] = gain_range(Aa, Ba, Kv.reshape(-1))
    zs = [-x.real/abs(x) for x in e if x.imag > 1e-6]; drc = sorted([x for x in e if x.imag > 1e-6], key=lambda x: -abs(x))[0]
    out["closed"] = dict(Kr=float(Kr), dr_wn=float(abs(drc)), dr_zeta=float(-drc.real/abs(drc)), zeta_min=float(min(zs)), stable=True, **mg, rudder_deg_per_dps=float(Kr), rudder_deg_at_10dps=float(Kr*10))
    return out

POLICY = [  # (M, h, label, aft split, fuel fraction): fuel forward below M0.8, aft above (transfer pump); landing = 15 % fuel forward
    (0.3, 0.0, "takeoff, fuel fwd", 0.0, 1.0), (0.3, 0.0, "landing, 15 % fuel fwd", 0.0, 0.15), (0.6, 3000.0, "climb, fuel fwd", 0.0, 0.9),
    (0.8, 3000.0, "accel, fuel fwd", 0.0, 0.8), (0.9, 3000.0, "fuel transfer aft", 1.0, 0.75), (0.95, 3000.0, "transonic, fuel aft", 1.0, 0.7), (1.1, 3000.0, "dash 3 km, fuel aft", 1.0, 0.6),
    (1.2, 3000.0, "dash 3 km, fuel aft", 1.0, 0.6), (1.1, 5000.0, "dash 5 km, fuel aft", 1.0, 0.6)]

def sas_all(P):
    L = []; T = []
    for (M, h, tag, aft, frac) in POLICY:
        R = RevE(P, aft); R.set_fuel(aft, frac); r = long_sas(R, M, h); r["case"] = tag; r["SM_state"] = dict(aft=aft, frac=frac, x_cg=R.ms["x_cg"], mass=R.ms["mass"]); L.append(r)
        t = lat_sas(R, M, h); t["case"] = tag; T.append(t)
    return L, T

def roll_control(P):
    """Roll authority of the wing elevons (25 % chord, 0.5 effectiveness, outboard 60 % span) for the canard-delta: steady roll rate at full deflection (+-20 deg)."""
    R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d; w = d.wing; out = []
    for (M, h) in ((0.3, 0.0), (0.8, 3000.0), (1.1, 3000.0)):
        D = R.st.derivs(M, h); cla = __import__("ssrc.stability", fromlist=["_cla_surface"])._cla_surface(M, w["ar"], w["sweep_le"], w["taper"])
        ev = P.get("elevon", dict(chord_frac=0.25, span_frac=0.6)); cf, sf = ev["chord_frac"], ev["span_frac"]
        frac = cf*sf; tau = 0.5*(1.0 if M < 0.9 else 0.85); y_cp = (0.5*w["semi"]*1.6/1.0*0.5+0.35*w["semi"])*(1-0.5*(sf-0.6)*0.6)   # outboard span fraction sf: centroid moves inboard as the elevon extends inboard (Rev E.3 baseline 0.25 x 0.6)
        Cl_da = -cla*frac*tau*(y_cp/(w["span"]))           # per rad of differential deflection (each side delta)
        Clp = D["Cl_p"]; V = M*float(isa(h)[3]); k = 2*V/w["span"]
        out.append(dict(M=M, h=h, Cl_da=float(Cl_da), Cl_p=float(Clp), elevon_deg_for_180dps=float(np.degrees(abs(np.radians(180)*Clp/(k*Cl_da)))), roll_rate_dps_at_5deg=float(np.degrees(abs(Cl_da*np.radians(5)/Clp*k)))))
    return out

def run(figs=True):
    P = load_E(); out = dict(vlm_validation=vlm_validation(), vlm_convergence=vlm_convergence(P))
    R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); can = canard_surface(P); d = R.d
    out["vlm_interference"] = {str(M): {k: float(v) for k, v in interference(d.wing, can, M, R.ms["x_cg"], d.wing["area"], d.wing["mac"]).items()} for M in (0.2, 0.6, 0.8)}
    out["sm_table"] = sm_table(P); out["canard_sweep"] = canard_sweep(P); out["trim"] = trim_table(P); out["roll"] = roll_control(P)
    L, T = sas_all(P)
    ser = lambda o: json.loads(json.dumps(o, default=lambda x: [x.real, x.imag] if isinstance(x, complex) else float(x)))
    out["sas_long"] = ser(L); out["sas_lat"] = ser(T)
    json.dump(out, open(os.path.join(ROOT, "analysis", "revE_results.json"), "w"), indent=1)
    return out

if __name__ == "__main__":
    o = run(); print("wrote analysis/revE_results.json")
