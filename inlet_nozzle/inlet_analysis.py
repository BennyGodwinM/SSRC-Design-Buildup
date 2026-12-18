"""Inlet analysis (pitot vs external compression, capture/MFR map, additive drag, duct loss, thrust effect). Run: python3 inlet_analysis.py"""
import sys; sys.path.insert(0, os.path.dirname(__file__)) if False else None
from gd import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
P = load_params(); d = Design(P); Ac0 = d.inlet_capture_area(P["mission"]["altitude_test_m"]); R_FACE = 0.070   # compressor-face radius ASSUMED (vendor drawing needed)
res = {"Ac_m2": Ac0, "r_cap_m": float(np.sqrt(Ac0/np.pi)), "r_face_assumed_m": R_FACE}

# 1 recovery options -------------------------------------------------------------------------------
Ms = [1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3]
rec = []
for M in Ms:
    row = dict(M=M, normal=float(pt_ratio_ns(np.array([M]))[0]), mil5008=float(mil5008(M)))
    for dd in (6, 10, 14):
        r = cone_pt(M, dd)
        if r is None: row[f"cone{dd}"] = None; continue
        b, prs, Mc = r
        # subsonic after cone? else terminal normal shock at Mc (isentropic compression neglected)
        row[f"cone{dd}"] = dict(shock_deg=b, Mc=Mc, pt=float(prs*(pt_ratio_ns(np.array([Mc]))[0] if Mc > 1 else 1.0)))
    for th in (2, 4):
        r = oblique_pt(M, th); row[f"wedge{th}"] = None if r is None else dict(beta=r[0], pt=float(r[1]*(pt_ratio_ns(np.array([r[2]]))[0] if r[2] > 1 else 1.0)))
    rec.append(row)
res["recovery"] = rec

# 2 diffuser / duct total-pressure loss along the Rev E duct (friction + diffusion), local Mach from mass flow ---------------------------
def duct_loss(M, h, rface=R_FACE, throttle=1.0, eng=None):
    eng = eng or engine(); T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]
    F, mf, md = eng.perf(M, h, throttle); Tt = T0*(1+0.2*M*M)
    pt = p0*(1+0.2*M*M)**3.5*float(mil5008(M))
    x = d.x; rd = d.duct_radius(); mask = (x < d.x_eng_face)
    rd = np.minimum(rd, 1e9)
    # Rev-E duct goes to casing radius; the compressor face is smaller: proposed diffuser ends at rface (same length)
    rc = np.sqrt(Ac0/np.pi); x0, x1 = 0.20, d.x_eng_face-0.15
    rp = np.where(x < x0, rc, np.where(x < x1, rc+(rface-rc)*(x-x0)/(x1-x0), rface))
    out = {}
    for nm, r in (("revE_to_casing", rd), ("proposed_to_face", rp)):
        lost = 0.0; ptl = pt
        for i in range(1, len(x)):
            if not mask[i]: break
            A = np.pi*r[i]**2; dx = x[i]-x[i-1]; D = 2*r[i]
            # M from mass flow function MFP = m sqrt(Tt)/(A pt) 
            try: Mx = brentq(lambda Mx: np.sqrt(G/R)*Mx*(1+0.2*Mx*Mx)**-3 - md*np.sqrt(Tt)/(A*ptl)*1, 1e-4, 1.0)
            except Exception: Mx = 1.0
            rho_loc = ptl/(R*Tt)*(1+0.2*Mx**2)**-2.5; V = Mx*np.sqrt(G*R*Tt/(1+0.2*Mx**2)); Re = rho_loc*V*D/(1.7e-5*(Tt/288)**0.7)
            cf = 0.074*Re**-0.2*1.15      # turbulent flat-plate with 15 % roughness/pressure-gradient factor
            dpt = -0.5*G*Mx**2*(4*cf*dx/D)*ptl  # dpt/pt = -(G/2) M^2 (4 cf/D) dx
            ptl += dpt
        Mf = Mx
        # diffusion (Borda-Carnot-like) loss from throat to face, Idelchik conical diffuser
        r1, r2 = rc, (rd[np.argmin(abs(x-(d.x_eng_face-0.01)))] if nm.startswith("revE") else rface)
        AR = (r2/r1)**2; L = x1-x0; th = np.degrees(np.arctan((r2-r1)/L))
        Mt = Mx
        out[nm] = dict(pt_ratio_friction=ptl/pt, face_M=Mf, AR=AR, half_angle_deg=th)
    return out
res["duct"] = {}
for M, h in [(0.0, 0), (0.2, 0), (0.6, 3000), (0.9, 3000), (1.1, 3000), (1.1, 5000), (1.2, 5000)]:
    res["duct"][f"M{M}_h{h}"] = duct_loss(M, h)

# 3 capture / mass-flow map -------------------------------------------------------------------------------
eng = engine(); rows = []
for h in (0, 3000, 5000, 6000):
    T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]
    for M in (0.0, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 1.0, 1.1, 1.2, 1.3):
        F, mf, md = eng.perf(M, h); V0 = M*a0; pt0 = p0*(1+0.2*M*M)**3.5; Tt0 = T0*(1+0.2*M*M)
        # throat Mach at capture plane (isentropic, pt = pt0 recovery) :
        target = md*np.sqrt(Tt0)/(Ac0*pt0*float(mil5008(M)))
        fn = lambda Mx: np.sqrt(G/R)*Mx*(1+0.2*Mx*Mx)**-3 - target
        Mmax = 1.0; chok = fn(1.0) < 0
        Mt = 1.0 if chok else brentq(fn, 1e-6, 1.0)
        A0 = md/(rho0*V0) if V0 > 1 else np.inf
        rows.append(dict(h=h, M=M, thrust_N=F, mdot=md, A0_over_Ac=(A0/Ac0 if np.isfinite(A0) else None), throat_M=Mt, choked=bool(chok), demand_over_choke=float(target/(np.sqrt(G/R)*0.5787*1.0))))
res["capture_map"] = rows

# 4 additive drag for subcritical operation (A0 < Ac), shock detached ahead of lip ------------------------------------
def additive(M, h, Ac):
    T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]
    F, mf, md = eng.perf(M, h); V0 = M*a0; A0 = md/(rho0*V0)
    if A0 >= Ac: return dict(mfr=A0/Ac, Dadd=0.0, supercritical=True)
    M2 = float(M2_ns(M)); Astar2 = A0/A_Astar(M2); Mc = M_from_A(Ac/Astar2, True)
    Tt0 = T0*(1+0.2*M*M); pt2 = p0*(1+0.2*M*M)**3.5*float(pt_ratio_ns(np.array([M]))[0])
    pc = pt2*p_pt(Mc); Tc = Tt0/(1+0.2*Mc*Mc); Vc = Mc*np.sqrt(G*R*Tc)
    D = pc*Ac + md*Vc - p0*Ac - md*V0
    return dict(mfr=A0/Ac, Dadd=float(D), Mc=float(Mc), supercritical=False)
add = []
for h in (3000, 5000):
    for M in (1.02, 1.1, 1.2):
        for k in (1.0, 1.1, 1.25, 1.5):
            r = additive(M, h, Ac0*k); r.update(h=h, M=M, Ac_factor=k); add.append(r)
res["additive"] = add

# 5 thrust effect of recovery option + duct loss ------------------------------------------------------------------
thr = []
for h in (3000, 5000):
    for M in (1.02, 1.1, 1.2, 1.3):
        row = dict(h=h, M=M)
        base = engine().perf(M, h)[0]
        e_ns = engine(eta_r=lambda M: float(pt_ratio_ns(np.array([M]))[0])); row["F_mil"] = base; row["F_normal_shock"] = e_ns.perf(M, h)[0]
        e_cone = engine(eta_r=lambda M: 1.0); row["F_ideal_isentropic"] = e_cone.perf(M, h)[0]
        e_d = engine(eta_d=lambda M: 0.97); row["F_duct_0.97"] = e_d.perf(M, h)[0]; e_d2 = engine(eta_d=lambda M: 1.0); row["F_duct_1.0"] = e_d2.perf(M, h)[0]
        thr.append(row)
res["thrust"] = thr
json.dump(res, open(os.path.join(OUT, "inlet_analysis.json"), "w"), indent=1, default=float)
print(json.dumps({k: res[k] for k in ("Ac_m2", "r_cap_m")}))
for r in res["recovery"]: print(r["M"], round(r["normal"], 4), round(r["mil5008"], 4), r.get("cone10"))
for r in rows: print(r["h"], r["M"], round(r["thrust_N"]), round(r["mdot"], 2), None if r["A0_over_Ac"] is None else round(r["A0_over_Ac"], 2), round(r["throat_M"], 2), r["choked"])
for a in add: print(a)
for t in thr: print({k: round(v, 3) if isinstance(v, float) else v for k, v in t.items()})
for k, v in res["duct"].items(): print(k, v)
