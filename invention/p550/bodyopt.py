"""Minimum-wave-drag equivalent body for Rev G.2 under real constraints (von Karman area-rule code of areaRule.py, smoothing SM=10 grid points = 0.02 m, which reproduces the CFD split: body 219 N vs 215 N).
Net area S(x) = pi r(x)^2 - A_flow(x) [inlet streamtube A0 up to the engine face, ramping to the jet exit area A_e at the nozzle exit] + wing + canard + tip fins (+ ventral pod), closed to zero over 0.10 m behind the exit (the CFD's closed equivalent body).
Constraints: duct radius from lip 0.0353 m (A 39.0 cm2) to engine face 0.0893 m, power law r_d = r0 + (r1-r0)(x/xf)^p, slope <= 0.05; outer radius r >= r_d + 0.0045 wall (+ fuel/avionics annulus for the volume 6.44 L at 2 mm skin plus avionics 0.6 L), r >= engine casing 0.0973 over the engine, r >= required skin radius of the burner and nozzle (envelope_required.csv, variant E 'D100 constant' or A 'D127'), |dr/dx| <= 0.06, optional length +0.2 m forward of the engine (engine, aft body, wing stay together).
Run: SM=10 SSRC_REV=G2 python3 invention/p550/bodyopt.py (needs /tmp/gwt worktree of PR #74 branch)."""
import os, sys, json, csv
sys.path[:0] = ["/home/user/ssrc/invention/p550", "/tmp/gwt/src"]
import numpy as np
from scipy.optimize import minimize
import areaRule as A
from ssrc.reve import load_E, RevE
A.SM = int(os.environ.get("SM", 10)); q = 23700.0
P = load_E(); R = RevE(P, 0.0); R.set_fuel(0.0, 0.4); d = R.d; L0 = d.L; XF0 = float(d.x_eng_face)
env_rows = [r for r in csv.DictReader(open("/mnt/project-files/customengine/abm/envelope_required.csv"))]
def env_req(variant):
    rr = [r for r in env_rows if r["variant"].startswith(variant)]; return np.array([float(r["x_m"]) for r in rr]), np.array([float(r["req_blanketed_nozzle_mm"]) for r in rr])*1e-3
CAD = os.environ.get('CADFRAME', '0') == '1'; SH = -0.07 if CAD else 0.0; FINSH = -0.0516 if CAD else 0.0
if CAD: L0 = 2.57; XF0 = 1.364
A_E_DRY = 57.7e-4; A0 = 38.7e-4; VG = float(os.environ.get('VG', 8.9)); RLIP = 0.0353; REF = 0.0893
def components(xg, dL):
    """wing/canard/fins area on grid xg; wing, fins shifted with the engine/aft body by dL."""
    wg = P["wing"]; S = wg["area"]; b = np.sqrt(wg["aspect_ratio"]*S); semi = b/2; lam = wg["taper"]; cr = 2*S/(b*(1+lam)); ct = lam*cr
    Sw = A.wing_area(xg, 1.6745+dL, cr, ct, semi, wg["tc"])
    cn = P["layout"]["canard"]; bc = np.sqrt(cn["ar"]*cn["area"]); crc = 2*cn["area"]/(bc*(1+cn["taper"])); ctc = cn["taper"]*crc
    Sc = A.wing_area(xg, cn["x_le"], crc, ctc, bc/2, cn["tc"]); Sf = np.zeros_like(xg)
    for f in P["tipfins"]["fins"]:
        if f["role"] == "down": continue
        h = f["height_m"]; c0 = f["root_chord_m"]; c1 = f["tip_chord_m"]; xl = f["x_le_root_m"]+dL+FINSH; tc = f["tc"]
        for hi in np.linspace(0, h, 20):
            ci = c0+(c1-c0)*hi/h; xli = xl+np.tan(np.radians(f["sweep_le_deg"]))*hi; xi = (xg-xli)/ci; Sf += np.where((xi > 0)&(xi < 1), 4*tc*ci*xi*(1-xi), 0.0)*(h/19)*0.5
    return Sw, Sc, Sf
def pod_area(xg, dL, on):
    if not on: return np.zeros_like(xg)
    pts = [(0.215, 0), (0.425, 17.6e-4), (1.02, 17.9e-4), (1.18, 0)]     # ventral pod A' (G0_package_dims.json): gear section 70x35, avionics section 92x26, 6:1 ramps
    return np.interp(xg, [p[0] for p in pts], [p[1] for p in pts], left=0, right=0)
def drag(r_fn, xg, L, Ae, dL, pod, parts=False):
    r = r_fn(xg); xf = XF0+dL
    Aflow = np.where(xg < xf, A0, A0+(Ae-A0)*np.clip((xg-xf)/(L-xf), 0, 1)); Sb = np.maximum(np.pi*r**2-Aflow, 0.0)
    send = Sb[np.argmin(abs(xg-L))]; clo = np.where(xg > L, send*0.5*(1+np.cos(np.pi*np.clip((xg-L)/0.10, 0, 1))), 0.0); Sb = np.where(xg <= L, Sb, clo)
    Sw, Sc, Sf = components(xg, dL); Sp = pod_area(xg, dL, pod)
    D = A.vk(xg, Sb+Sw+Sc+Sf+Sp)*q
    return (D, A.vk(xg, Sb)*q, A.vk(xg, Sb+Sw)*q) if parts else D
def baseline():
    xg = np.linspace(0, L0+0.10, 1401); r_fn = lambda x: np.interp(x, d.x, d.r); return drag(r_fn, xg, L0, A_E_DRY, 0.0, False, parts=True)
def setup(dL, variant, pod):
    L = L0+dL; xg = np.linspace(0, L+0.10, 1401); xf = XF0+dL
    xe, re = env_req(variant); r_min_g2 = np.interp(xg-dL-SH, d.x, d.r_min(baseline=True))
    env_aft = np.where(xg >= xf, np.maximum(r_min_g2, np.interp(xg-dL-SH, xe, re, left=0, right=re[-1])+0.002), 0.0)
    kn = np.linspace(0, L, 24); return L, xg, xf, env_aft, kn
def build_r(v, xg, xf, env_aft, kn, p, dL, avionics_internal):
    rd = RLIP + (REF-RLIP)*np.clip(xg/xf, 0, 1)**p
    rfree = np.interp(xg, kn, v)
    rfree = np.where(xg < 0.4, np.minimum(rfree, 0.040+0.07*xg), rfree)                 # cowl: knife-edge-class lip r(0)=0.040 and cowl half-angle <= 4 deg over the first 0.4 m
    r = np.maximum(np.maximum(rfree, np.where(xg < xf, rd+0.0045, 0.0)), env_aft)
    return r, rd
def fuel_vol(r, rd, xg, xf):
    m = (xg > 0.30) & (xg < xf-0.15); return float(np.trapezoid(np.where(m, np.maximum(np.pi*(r-0.002)**2-np.pi*(rd+0.0006)**2, 0), 0), xg))   # CAD tank window x 0.30..engine face-0.15, 2 mm tank wall, 0.6 mm duct wall; geometric litres (CAD usable = 0.93 x geo - 0.8 L deductions)
def optimise(dL, variant, pod, Ae, Vreq, tag):
    L, xg, xf, env_aft, kn = setup(dL, variant, pod)
    x0 = np.interp(kn, d.x+dL*(d.x > 1.2), d.r)
    def obj(z):
        v = z[:-1]; p = z[-1]; r, rd = build_r(v, xg, xf, env_aft, kn, p, dL, not pod)
        D = drag(lambda x: r, xg, L, Ae, dL, pod)
        vol = fuel_vol(r, rd, xg, xf); pen_v = 600.0*max(Vreq-vol*1e3, 0.0)**2                 # litres short
        slope = np.gradient(r, xg); pen_s = 2e3*np.sum(np.clip(abs(slope)-0.06, 0, None)**2)*1e3
        curv = np.diff(v, 2); pen_c = 0.05*np.sum(curv**2)*1e6/1e3
        pen_d = 1e3*max(np.max(np.gradient(rd, xg))-0.05, 0)**2*1e3
        return D + pen_v + pen_s + pen_c + pen_d
    z0 = np.append(np.maximum(x0, 0.04), 1.0); lo = np.append(np.full(len(kn), 0.036), 0.6); hi = np.append(np.full(len(kn), 0.14), 2.0); lo[0] = 0.040; hi[0] = 0.0401
    out = minimize(obj, z0, bounds=list(zip(lo, hi)), method="L-BFGS-B", options=dict(maxiter=60, maxfun=4000))
    v = out.x[:-1]; p = out.x[-1]; r, rd = build_r(v, xg, xf, env_aft, kn, p, dL, not pod); D, Db, Dbw = drag(lambda x: r, xg, L, Ae, dL, pod, parts=True)
    vol = fuel_vol(r, rd, xg, xf)*1e3
    xdn = np.linspace(0, L, 101); dense = [(round(float(a), 4), round(float(np.interp(a, xg, r)), 5)) for a in xdn]; rr = np.interp(xg, xdn, np.interp(xdn, xg, r)); Dchk = drag(lambda x: rr, xg, L, Ae, dL, pod)
    xs = np.linspace(0, L, 26); tab = [(round(float(a), 3), round(float(np.interp(a, xg, r)), 4), round(float(np.interp(a, xg, rd)), 4)) for a in xs]
    print(f"{tag:46s} D {D:6.1f} N (body {Db:5.1f}, +wing {Dbw:5.1f}) p {p:.2f} fuel {vol:.2f} L  L {L:.2f} m  r_end {r[np.argmin(abs(xg-L))]*1e3:.1f} mm  max r {r.max()*1e3:.1f} mm", flush=True)
    return dict(dense=dense, D_dense_check=float(Dchk), D=float(D), D_body=float(Db), D_body_wing=float(Dbw), p=float(p), fuel_L=float(vol), L=L, table=tab, Ae=Ae, variant=variant, pod=pod, dL=dL, converged=bool(out.success))
if __name__ == "__main__":
    D0, Db0, Dbw0 = baseline(); print("G.2 current body (dry jet, closed): total %.1f N, body %.1f, +wing %.1f   (CFD split: body 215, wing 42, fins 22, canard 9 = 288)" % (D0, Db0, Dbw0))
    xg0 = np.linspace(0, L0+0.10, 1401); L_, xg_, xf_, env_, kn_ = setup(0.0, "E", False)
    r2 = np.maximum(np.interp(xg0, d.x, d.r), np.interp(xg0, xg_, env_)); D2 = drag(lambda x: r2, xg0, L0, A_E_DRY, 0.0, False, parts=True)
    xe_, re_ = env_req("A"); envA = np.where(xg0 >= XF0, np.maximum(np.interp(xg0, d.x, d.r_min(baseline=True)), np.interp(xg0, xe_, re_, left=0, right=re_[-1])+0.002), 0); rA = np.maximum(np.interp(xg0, d.x, d.r), envA); DA = drag(lambda x: rA, xg0, L0, A_E_DRY, 0.0, False, parts=True)
    print("G.2 body with the tail grown to the reheat envelope (variant E): total %.1f N (body %.1f); variant A (D127): %.1f N" % (D2[0], D2[1], DA[0]))
    res = dict(baseline=dict(D=float(D0), D_body=float(Db0), D_body_wing=float(Dbw0), D_env_E=float(D2[0]), D_env_A=float(DA[0])), cases={})
    cases = [("L2.5 variant E, internal avionics", 0.0, "E", False, A_E_DRY, VG), ("L2.5 variant E, ventral pod", 0.0, "E", True, A_E_DRY, VG-0.8),
             ("L2.7 variant E, internal avionics", 0.2, "E", False, A_E_DRY, VG), ("L2.5 variant A (D127), internal avionics", 0.0, "A", False, A_E_DRY, VG)]
    for tag, dL, var, pod, Ae, V in [c for i, c in enumerate(cases) if str(i) in os.environ.get('CASES', '0123')]: res["cases"][tag] = optimise(dL, var, pod, Ae, V, tag)
    json.dump(res, open("/home/user/ssrc/invention/p550/out/bodyopt_sm%d.json" % A.SM, "w"), indent=1)
