"""Run all Rev E aeroelastic cases -> analysis json + figures.  python3 ae_run.py [--mc N]"""
import json, sys, time, os
import numpy as np
from ae_cases import *
from ae_beam import beam, sas_loop, margins
from ssrc.flutter import martin_Mf, sandwich_GE, KNOCK, screen

OUT = os.path.join(ROOT, "analysis", "aeroelastics"); os.makedirs(OUT, exist_ok=True)
REQ = 1.15            # MIL-A-8870C / MIL-A-87221 style 15 % speed margin on flutter speed
DIP = 0.75            # ASSUMED transonic dip knock-down on modelled V_f (AGARD 445.6 flutter-speed index falls to ~0.65-0.75 of its M=0.5 value near M=0.95, Yates 1988)
Q_PLACARD = 85e3      # recommended q limit below 3 km [Pa] (= M1.3 at 3 km); M_D = 1.3 above
ALTS = (0.0, 1500.0, 3000.0, 5000.0)

def V_D(h):
    T, p, rho, a = isa(h); return min(1.3*a, np.sqrt(2*Q_PLACARD/rho))

def vf_methods(pa, g, h, nmodes=None, vmax=3.2):
    T, p, rho, a = isa(h); K, M = pa.matrices(); G, C = pa.aero_ops(); res = {}
    Vg = np.linspace(0.55*a, vmax*a, 260)
    r = flutter_scan(K, M, G, C, rho, a, mode="corrected", f3d_fun=f3d_for(g), Vgrid=Vg, nmodes=nmodes)
    res["piston_corrected_3D"] = (r["Vf"], r["type"])
    r = flutter_scan(K, M, G, C, rho, a, mode="corrected", f3d_fun=None, Vgrid=Vg, nmodes=nmodes)
    res["piston_corrected_strip"] = (r["Vf"], r["type"])
    r = flutter_scan_line(pa, K, M, rho, a, cla_fun(g), Vg, nmodes=nmodes)
    res["quasi_steady_line"] = (r["Vf"], r["type"])
    return res

def attach_k_for_ratio(builder, ratio, kind):
    """find root spring that reduces first-mode frequency to ratio*clamped (kind='bend') or the first twist-like mode (kind='twist')"""
    p0 = builder(); K, M = p0.matrices(); f0 = modal(K, M)[0]
    target = ratio*f0[0]
    lo, hi = 1e-1, 1e6
    for _ in range(60):
        mid = np.sqrt(lo*hi); pa = builder(k_root=mid, k_twist=mid*0.5)
        K, M = pa.matrices(); f = modal(K, M)[0][0]
        if f < target: lo = mid
        else: hi = mid
    return float(np.sqrt(lo*hi)), float(f0[0])

def run_validation():
    out = {}
    for nm, g, fea in (("wing", S["wing"][0], FEA["wing_panel"]), ("canard", S["canard"][0], FEA["canard_panel"]), ("fin", S["fin"][0], FEA["fin"])):
        pa = Panel(g, fea["E_eq"], fea["rho"]); K, M = pa.matrices(); f = modal(K, M)[0][:4]
        out[nm] = dict(ritz_Hz=[float(x) for x in f], calculix_Hz=fea["freq_Hz"][:4], err_pct=[float(100*(a-b)/b) for a, b in zip(f, fea["freq_Hz"][:4])])
    return out

def fin_cases():
    g = S["fin"][0]; fs = P["fin_structure"]; res = {}
    sc = screen(P); res["martin"] = {k: dict(Mf=v["Mf"], ratio_to_MD=v["ratio"]) for k, v in sc["cases"].items()}
    pa = fin_panel(); K, M = pa.matrices(); res["modes_Hz"] = [float(x) for x in modal(K, M)[0][:6]]; res["mass_panel_kg"] = pa.mass()
    # Martin at all altitudes, matched to V_D(h)
    T = {}
    GE = KNOCK*sandwich_GE(fs["ts_mm"]*1e-3, g["tc"]*0.5*(g["cr"]+g["ct"]))
    for h in ALTS:
        Tt, p, rho, a = isa(h); Mf = martin_Mf(g["ar"], g["taper"], g["tc"], GE, p); T[h] = dict(Vf=Mf*a, Mf=Mf, VD=V_D(h), margin=Mf*a/V_D(h))
    res["martin_vs_alt"] = {str(int(h)): v for h, v in T.items()}
    mod = {}
    for h in ALTS:
        m = vf_methods(pa, g, h); VD = V_D(h)
        mod[str(int(h))] = {k: dict(Vf=v[0], type=v[1], margin=(None if v[0] is None else v[0]*DIP/VD), margin_nodip=(None if v[0] is None else v[0]/VD), Mf=(None if v[0] is None else v[0]/isa(h)[3])) for k, v in m.items()}
    res["modal_vs_alt"] = mod
    # attachment compliance sweep
    sw = []
    for r in (1.0, 0.95, 0.9, 0.875, 0.85, 0.825, 0.8, 0.7, 0.6, 0.5):
        if r == 1.0: pa = fin_panel(); kb = None
        else: kb, f0 = attach_k_for_ratio(fin_panel, r, "bend"); pa = fin_panel(k_root=kb, k_twist=kb*0.5)
        K, M = pa.matrices(); f = modal(K, M)[0][:3]
        row = dict(ratio=r, k_root=kb, f_Hz=[float(x) for x in f])
        for h in (0.0, 3000.0):
            m = vf_methods(pa, g, h); row[f"h{int(h)}"] = {k: (None if v[0] is None else dict(Vf=v[0], Mf=v[0]/isa(h)[3], type=v[1], margin=v[0]*DIP/V_D(h))) for k, v in m.items()}
            Tt, p, rho, a = isa(h); GEs = GE*r**2     # Martin: G_E scales with the square of the frequency knock-down (stiffness)
            row[f"h{int(h)}"]["martin"] = dict(Mf=martin_Mf(g["ar"], g["taper"], g["tc"], GEs, p), margin=martin_Mf(g["ar"], g["taper"], g["tc"], GEs, p)*a/V_D(h))
        sw.append(row)
    res["attachment_sweep"] = sw
    return res

def fin_mc(N=120, seed=7):
    rng = np.random.default_rng(seed); g = S["fin"][0]; rows = []
    fs = P["fin_structure"]; Gref = KNOCK*sandwich_GE(fs["ts_mm"]*1e-3, g["tc"]*0.5*(g["cr"]+g["ct"]))
    kb_cache = {}
    for i in range(N):
        Es = float(np.exp(rng.normal(0, 0.10))); ms = float(np.exp(rng.normal(0, 0.05))); r = float(rng.uniform(0.7, 1.0))   # attachment first-mode ratio; conditional pass rates are reported by r bin
        mm = []
        for h in (0.0, 3000.0, 5000.0):
            T, p, rho, a = isa(h)
            GE = Gref*Es*r**2; Mfm = martin_Mf(g["ar"], g["taper"], g["tc"], GE/1.0, p)*np.sqrt(1/ms)    # mass-ratio proxy: V_f ~ 1/sqrt(mass) not exactly; mild
            mm.append(Mfm*a/V_D(h))
        # modal (line) at sea level and 3 km only for the sampled panel
        if r == 1.0: pa = fin_panel(E_scale=Es)
        else:
            key = round(r, 2)
            if key not in kb_cache: kb_cache[key] = attach_k_for_ratio(fin_panel, key, "bend")[0]
            pa = fin_panel(E_scale=Es, k_root=kb_cache[key], k_twist=kb_cache[key]*0.5)
        pa.mg = pa.mg*ms
        K, M = pa.matrices(); marg = []
        for h in (0.0, 3000.0, 5000.0):
            T, p, rho, a = isa(h); Vg = np.linspace(0.8*a, 3.0*a, 90)
            rr = flutter_scan_line(pa, K, M, rho, a, cla_fun(g), Vg); G, C = pa.aero_ops()
            r2 = flutter_scan(K, M, G, C, rho, a, mode="corrected", f3d_fun=f3d_for(g), Vgrid=Vg)
            vals = [v for v in (rr["Vf"], r2["Vf"]) if v is not None]
            marg.append(min(vals)*DIP/V_D(h) if vals else 9.9)
        rows.append(dict(E=Es, m=ms, r=r, martin=mm, modal=marg, worst=float(min(min(mm), min(marg)))))
    w = np.array([x["worst"] for x in rows]); mm_ = np.array([min(x["martin"]) for x in rows]); mo = np.array([min(x["modal"]) for x in rows])
    return dict(N=N, P_ge_req=float(np.mean(w >= REQ)), P_ge_1p0=float(np.mean(w >= 1.0)), P_martin=float(np.mean(mm_ >= REQ)), P_modal=float(np.mean(mo >= REQ)),
                worst_p05=float(np.percentile(w, 5)), worst_p50=float(np.percentile(w, 50)), worst_min=float(w.min()), rows=rows)

def wing_cases():
    g = S["wing"][0]; res = {}
    pa = wing_panel(); K, M = pa.matrices(); res["modes_Hz"] = [float(x) for x in modal(K, M)[0][:6]]; res["mass_panel_kg"] = pa.mass(); res["y0_m"] = pa.y0
    mod = {}
    for h in ALTS:
        m = vf_methods(pa, g, h, vmax=4.0); VD = V_D(h)
        mod[str(int(h))] = {k: dict(Vf=v[0], type=v[1], margin=None if v[0] is None else v[0]*DIP/VD, Mf=None if v[0] is None else v[0]/isa(h)[3]) for k, v in m.items()}
    res["modal_vs_alt"] = mod
    sw = []
    for r in (1.0, 0.8, 0.6, 0.5, 0.4, 0.3):
        if r == 1.0: pb = wing_panel(); kb = None
        else: kb, _ = attach_k_for_ratio(wing_panel, r, "bend"); pb = wing_panel(k_root=kb, k_twist=kb*0.5)
        K, M = pb.matrices(); f = modal(K, M)[0][:3]; row = dict(ratio=r, k_root=kb, f_Hz=[float(x) for x in f])
        for h in (0.0, 3000.0):
            m = vf_methods(pb, g, h, vmax=4.0); row[f"h{int(h)}"] = {k: (None if v[0] is None else dict(Vf=v[0], Mf=v[0]/isa(h)[3], type=v[1], margin=v[0]*DIP/V_D(h))) for k, v in m.items()}
        sw.append(row)
    res["attachment_sweep"] = sw
    # skin-thickness sensitivity (E_scale ~ skin thickness)
    res["skin_sweep"] = []
    for f_ in (0.5, 0.75, 1.0):
        pb = wing_panel(E_scale=f_); m = vf_methods(pb, g, 0.0, vmax=4.0); K, M = pb.matrices()
        res["skin_sweep"].append(dict(E_scale=f_, f1_Hz=float(modal(K, M)[0][0]), line_Mf=None if m["quasi_steady_line"][0] is None else m["quasi_steady_line"][0]/isa(0.0)[3]))
    # divergence (static, modal) subsonic line-load and supersonic corrected, at SL
    div = {}
    for h in (0.0, 3000.0):
        T, p, rho, a = isa(h); K, M = pa.matrices(); G, C = pa.aero_ops()
        div[str(int(h))] = dict(supersonic_Mdiv=None)
        v = divergence_speed(K, M, G, rho, a, mode="corrected", f3d_fun=f3d_for(g), Vgrid=np.linspace(0.6*a, 6*a, 400)); div[str(int(h))]["supersonic_Mdiv"] = None if v is None else v/a
        # subsonic line (M=0.8) static
        Mach = 0.8; xl = ac_frac(Mach); Y, dy, c, WL, WX = pa.line_basis(xl); Ks = (WL*(dy*c)[None, :])@WX.T
        Vs = np.linspace(0.3*a, 6*a, 800); fl, Phi, T_ = modal(K, M, nmodes=K.shape[0]); Km = Phi.T@K@Phi; Ksm = Phi.T@Ks@Phi; prev = None; vd = None
        for V in Vs:
            qd = 0.5*rho*V*V; ev = np.linalg.eigvals(Km+qd*cla_fun(g)(0.8)*Ksm); re = ev[abs(ev.imag) < 1e-6*abs(ev).max()].real; mn = re.min() if len(re) else np.inf
            if prev is not None and prev[1] > 0 >= mn: vd = prev[0]+(V-prev[0])*prev[1]/(prev[1]-mn); break
            prev = (V, mn)
        div[str(int(h))]["subsonic_line_q_div_kPa"] = None if vd is None else 0.5*rho*vd**2/1e3
    res["divergence"] = div
    return res

def elevon_cases():
    g = S["wing"][0]; res = {}
    sweep = []
    for ks in (200.0, 60.0, 20.0, 5.0, 1.0, 0.0):
        pa = elevon_panel(k_servo=ks); K, M = pa.matrices(); f = modal(K, M)[0][:4]
        row = dict(k_servo=ks, f_Hz=[float(x) for x in f])
        for h in (0.0, 3000.0):
            T, p, rho, a = isa(h); G, C = pa.aero_ops(); Vg = np.linspace(0.55*a, 4.0*a, 260)
            r1 = flutter_scan(K, M, G, C, rho, a, mode="corrected", f3d_fun=None, Vgrid=Vg); r2 = flutter_scan_line(pa, K, M, rho, a, cla_fun(g), Vg)
            row[f"h{int(h)}"] = dict(corrected_strip=None if r1["Vf"] is None else r1["Vf"]/a, line=None if r2["Vf"] is None else r2["Vf"]/a)
        sweep.append(row)
    res["servo_sweep"] = sweep
    # reversal: static aeroelastic roll effectiveness at M and altitude, elevon rigidly commanded
    pa = elevon_panel(k_servo=1e6); n = len(pa.B); K, M = pa.matrices(); cf = pa.cf; tau = 1 - (np.arccos(2*cf-1) - np.sin(np.arccos(2*cf-1)))/np.pi
    ylo, yhi = pa.elevon_span; out = []
    for Mach, h in ((0.3, 0.0), (0.6, 0.0), (0.9, 0.0), (0.9, 3000.0), (1.1, 3000.0), (1.3, 3000.0), (1.3, 5000.0)):
        T, p, rho, a = isa(h); V = Mach*a; best = None
        xl = ac_frac(Mach); xf = min(xl+0.35, 0.8) if Mach < 1.2 else 0.65
        Y, dy, c, WL, WX = pa.line_basis(xl); Ks = (WL*(dy*c)[None, :])@WX.T
        Yf, dyf, cf_, WLf, _ = pa.line_basis(xf)
        inel = ((Yf >= ylo) & (Yf <= yhi)).astype(float)
        cla = cla_fun(g)(Mach); qd0 = 0.5*rho*V*V
        def solve(qd):
            A = qd*cla*Ks; ie = n-1; idx = list(range(ie))
            Fd = qd*cla*tau*(WLf*(dyf*cf_*inel)[None, :]).sum(axis=1)       # generalised force per rad of elevon deflection
            rhs = Fd[idx] - (K[np.ix_(idx, [ie])][:, 0] + A[np.ix_(idx, [ie])][:, 0]) * 0.0
            q = np.linalg.solve(K[np.ix_(idx, idx)] + A[np.ix_(idx, idx)], rhs)
            lw = -qd*cla*(WX[idx].T@q)*c                                   # wing-incidence lift per unit span
            lf = qd*cla*tau*cf_*inel
            R = float(np.sum(Y*lw*dy) + np.sum(Yf*lf*dyf)); R0 = float(np.sum(Yf*lf*dyf)); return R, R0
        R, R0 = solve(qd0)
        out.append(dict(M=Mach, h=h, q_kPa=qd0/1e3, ratio_elastic_to_rigid=R/R0))
        # reversal q: scale dynamic pressure at fixed M-model coefficients until ratio -> 0
        qs = qd0*np.linspace(1, 40, 120); rr = [solve(qq)[0]/solve(qq)[1] for qq in qs]
        qrev = None
        for i in range(1, len(qs)):
            if rr[i-1] > 0 >= rr[i]: qrev = float(qs[i-1]+(qs[i]-qs[i-1])*rr[i-1]/(rr[i-1]-rr[i])); break
        out[-1]["q_reversal_kPa"] = None if qrev is None else qrev/1e3; out[-1]["q_ratio_to_flight"] = None if qrev is None else qrev/qd0
    res["reversal"] = out; res["tau"] = float(tau); res["span_m"] = [float(ylo), float(yhi)]
    # mass balance requirement: static unbalance of the elevon (plate-equivalent) about its hinge
    pa = elevon_panel(k_servo=60.0); Y, dy, c, _, _ = pa.line_basis(0.5)
    ym = 0.5*(ylo+yhi); m_el = float(np.sum(pa.W*pa.mg*((pa.Yp >= ylo) & (pa.Yp <= yhi))*(pa.Xp >= (pa.xle(pa.Yp)+(1-cf)*pa.chord(pa.Yp)))))
    res["elevon_mass_kg"] = m_el
    return res

def canard_cases():
    g = S["canard"][0]; res = {}
    tab = []
    for hf in (0.25, 0.30, 0.40, 0.50, 0.60, 0.65, 0.70):
        row = dict(hinge_frac=hf)
        for Mach, h in ((0.3, 0.0), (0.9, 3000.0), (1.1, 3000.0), (1.3, 3000.0), (1.2, 0.0)):
            r = canard_static(hf, 100.0, Mach, h); row[f"M{Mach}_h{int(h)}"] = dict(k_aero=r["k_aero"], q_kPa=r["q"]/1e3)
        tab.append(row)
    res["aero_hinge_stiffness"] = tab
    # hinge-moment at 10 deg deflection per panel and servo torque (both panels), worst case M1.3 3 km
    r = canard_static(0.30, 100.0, 1.3, 3000.0); res["hinge_moment_10deg_Nm_per_panel"] = r["k_aero"]*np.radians(10); res["hinge_moment_10deg_total_Nm"] = 2*r["k_aero"]*np.radians(10)
    # flutter vs hinge stiffness (rigid pitch + elastic), both aero models and free-play (k=0)
    res["hinge_moment_table"] = {}
    for hf in (0.30, 0.65):
        rr = {}
        for Mach, h in ((0.3, 0.0), (0.9, 3000.0), (1.1, 3000.0), (1.3, 3000.0)):
            c_ = canard_static(hf, 100.0, Mach, h); rr[f"M{Mach}"] = dict(k_aero=c_["k_aero"], per_q=c_["k_aero"]/c_["q"], q_kPa=c_["q"]/1e3, H_2deg_total=2*c_["k_aero"]*np.radians(2), H_10deg_total=2*c_["k_aero"]*np.radians(10))
        res["hinge_moment_table"][str(hf)] = rr
    # divergence q for a given hinge stiffness (negative aero stiffness at subsonic): q_div = k_hinge / |k_aero/q|
    res["q_div_kPa"] = {}
    for hf in (0.65, 0.70):
        for k in (25.0, 50.0, 100.0):
            c_ = canard_static(hf, k, 0.9, 3000.0); st = c_["k_aero"]/c_["q"]; res["q_div_kPa"][f"hf{hf}_k{k}"] = None if st >= 0 else k/abs(st)/1e3
    sw = []
    for hf_, k in [(0.30, k_) for k_ in (0.0, 5.0, 15.0, 50.0, 150.0, 500.0)] + [(0.65, k_) for k_ in (0.0, 15.0, 50.0, 150.0)]:
        pa = canard_panel(k_hinge=k, hinge_frac=hf_); K, M = pa.matrices(); G, C = pa.aero_ops(); f = modal(K, M)[0][:3]; row = dict(k=k, hinge_frac=hf_, f_Hz=[float(x) for x in f])
        for h in (0.0, 3000.0):
            T, p, rho, a = isa(h); Vg = np.linspace(0.55*a, 4.0*a, 200)
            r1 = flutter_scan(K, M, G, C, rho, a, mode="corrected", f3d_fun=None, Vgrid=Vg); r2 = flutter_scan_line(pa, K, M, rho, a, cla_fun(g), Vg)
            row[f"h{int(h)}"] = dict(piston=None if r1["Vf"] is None else r1["Vf"]/a, line=None if r2["Vf"] is None else r2["Vf"]/a)
        sw.append(row)
    res["hinge_sweep"] = sw
    pa = canard_panel(k_hinge=100.0); K, M = pa.matrices(); res["panel_mass_kg"] = pa.mass(); res["y0_m"] = pa.y0
    res["I_theta_kgm2"] = float(M[-1, -1]); res["exposed_area_m2"] = pa.area()
    return res

def sas_cases():
    gc = S["canard"][0]; cf = cla_fun(gc); A = json.load(open(os.path.join(ROOT, "analysis", "revE_results.json")))
    res = []
    for t_eff in (0.4e-3, 0.7e-3, 1.2e-3):
        B = beam(t_eff=t_eff)
        for r in A["sas_long"]:
            Fd = r["q"]*gc["area"]*cf(r["M"]); Kq = abs(r["closed"]["Kq"])
            for wa in (60.0, 150.0):
                w, L = sas_loop(B, Kq, wa=wa, Fd_per_rad=Fd, Md=r["Md"]); m = margins(w, L, B["f"][0], band=0.3)
                res.append(dict(t_eff_mm=t_eff*1e3, f_Hz=[float(x) for x in B["f"][:3]], case=r["case"], M=r["M"], Kq=Kq, wa=wa, peak_dB=m["peak_gain_dB"] if np.isfinite(m["peak_gain_dB"]) else -200.0))
    return res

if __name__ == "__main__":
    N = int(sys.argv[sys.argv.index("--mc")+1]) if "--mc" in sys.argv else 100
    T0 = time.time(); R = {}
    for nm, fn in (("validation", run_validation), ("fin", fin_cases), ("wing", wing_cases), ("elevon", elevon_cases), ("canard", canard_cases), ("sas", sas_cases)):
        R[nm] = fn(); print(nm, round(time.time()-T0), "s", flush=True)
    R["placard"] = {str(int(h)): dict(VD_mps=float(V_D(h)), MD=float(V_D(h)/isa(h)[3]), q_kPa=float(0.5*isa(h)[2]*V_D(h)**2/1e3)) for h in ALTS}
    R["settings"] = dict(REQ=REQ, DIP=DIP, Q_PLACARD=Q_PLACARD, KAPPA_MAX=KAPPA_MAX)
    json.dump(R, open(os.path.join(OUT, "results.json"), "w"), indent=1, default=float)
    R["fin_mc"] = fin_mc(N); print("mc", round(time.time()-T0), "s", flush=True)
    json.dump(R, open(os.path.join(OUT, "results.json"), "w"), indent=1, default=float)
