"""Subsonic diffuser trade: total-pressure loss (wall friction, marched on the Mach implied by engine mass flow) + diffusion loss for
a constant-area throat section L0 followed by a straight conical diffuser to r_end. Diffusion effectiveness vs half-angle is an
ASSUMED fit to published conical-diffuser maps (Reneau, Johnston & Kline 1967 trend: eff ~0.9 for 2*theta<=6 deg, falling beyond)."""
from gd import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
P = load_params(); d = Design(P); Ac0 = d.inlet_capture_area(3000.0); rc = np.sqrt(Ac0/np.pi); XF = d.x_eng_face; RCAS = d.r_eng_casing
def eff(th): return 0.92 if th <= 3.0 else 0.92-0.04*(th-3.0)
def mach_from_mfp(md, Tt, A, pt): return brentq(lambda M: np.sqrt(G/R)*M*(1+0.2*M*M)**-3 - md*np.sqrt(Tt)/(A*pt), 1e-5, 1.0)
def evaluate(L0, th_deg, r_end, M, h, x_end=None):
    x_end = x_end or XF-0.05
    eng = engine(); T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]; F, mf, md = eng.perf(M, h); Tt = T0*(1+0.2*M*M); pt0 = p0*(1+0.2*M*M)**3.5*float(pt_ratio_ns(np.array([M]))[0]) if M > 1 else p0*(1+0.2*M*M)**3.5
    # profile
    xs = np.linspace(0, x_end, 500); L_d = (r_end-rc)/np.tan(np.radians(th_deg))
    r = np.where(xs < L0, rc, np.where(xs < L0+L_d, rc+(xs-L0)*np.tan(np.radians(th_deg)), r_end))
    if L0+L_d > x_end: return None
    pt = pt0; Mp = None
    for i in range(1, len(xs)):
        A = np.pi*r[i]**2; Mx = mach_from_mfp(md, Tt, A, pt); D = 2*r[i]; dx = xs[i]-xs[i-1]
        rho = pt/(R*Tt)*(1+0.2*Mx**2)**-2.5; V = Mx*np.sqrt(G*R*Tt/(1+0.2*Mx**2)); Re = rho*V*D/(1.7e-5*(Tt/288)**0.7); cf = 0.074*Re**-0.2*1.15
        pt *= 1-0.5*G*Mx**2*4*cf*dx/D
        if r[i] > r[i-1]:       # diffusion loss on the static-pressure-rise deficit
            Mprev = mach_from_mfp(md, Tt, np.pi*r[i-1]**2, pt); q1 = 0.5*G*Mprev**2*pt*(1+0.2*Mprev**2)**-3.5; q2 = 0.5*G*Mx**2*pt*(1+0.2*Mx**2)**-3.5
            pt -= (1-eff(th_deg))*(q1-q2)
    return dict(pt_ratio=pt/pt0, loss_pct=100*(1-pt/pt0), M_throat=mach_from_mfp(md, Tt, np.pi*rc**2, pt0), M_end=mach_from_mfp(md, Tt, np.pi*r_end**2, pt), L_diffuser_m=float(L_d))
rows = []
for (M, h) in [(1.1, 3000.0), (1.1, 5000.0), (0.3, 0.0)]:
    for L0 in (0.03, 0.20):
        for th in (1.5, 2.4, 3.0, 4.0):
            for r_end in (0.085, 0.117):
                e = evaluate(L0, th, r_end, M, h)
                if e: rows.append(dict(M=M, h=h, L0=L0, half_angle=th, r_end=r_end, **e))
json.dump(rows, open(os.path.join(OUT, "duct_design.json"), "w"), indent=1, default=float)
for M, h in [(1.1, 3000.0), (0.3, 0.0)]:
    print("M", M, "h", h); sub = sorted([r for r in rows if r["M"] == M and r["h"] == h], key=lambda r: r["loss_pct"])
    for r in sub[:5]: print("  best", {k: round(v, 3) for k, v in r.items()})
    rev = [r for r in rows if r["M"] == M and r["h"] == h and r["L0"] == 0.20 and abs(r["half_angle"]-2.4) < 1e-9 and r["r_end"] == 0.117]
    print("  RevE-like", rev[0] if rev else None)
