"""Head (1958) entrainment integral boundary-layer method along the axisymmetric subsonic diffuser: separation screen.
Edge velocity from 1-D isentropic flow at the engine mass flow. Separation screen H >= 2.4 (turbulent, Head/Cebeci-Smith correlations).
Compares half-angles and constant-area throat length. Axisymmetric curvature terms included. NOT a substitute for 3-D RANS with distortion/alpha."""
from gd import *
from scipy.integrate import solve_ivp
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
P = load_params(); d = Design(P); Ac = d.inlet_capture_area(3000.0); rc = np.sqrt(Ac/np.pi); XF = d.x_eng_face; RCAS = d.r_eng_casing
def H1f(H): H = max(H, 1.1002); return 3.3+0.8234*(H-1.1)**-1.287 if H <= 1.6 else 3.3+1.5501*(H-0.6778)**-3.064
def Hf(H1):   # invert H1(H)
    f = lambda H: H1f(H)-H1
    return (brentq(f, 1.1002, 3.5) if H1 > H1f(3.5)+1e-9 else 3.5)
def run(L0, th_deg, M, h, r_end=RCAS, x_end=None, x_start=0.03):
    x_end = x_end or XF-0.05; eng = engine(); T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]; F, mf, md = eng.perf(M, h)
    Tt = T0*(1+0.2*M*M); pt = p0*(1+0.2*M*M)**3.5*float(mil5008(M)); tn = np.tan(np.radians(th_deg))
    def r_of(x): 
        Ld = (r_end-rc)/tn; return rc if x < L0 else (rc+(x-L0)*tn if x < L0+Ld else r_end)
    def drdx(x):
        Ld = (r_end-rc)/tn; return tn if L0 <= x < L0+Ld else 0.0
    def Ue(x):
        Mx = brentq(lambda m: np.sqrt(G/R)*m*(1+0.2*m*m)**-3 - md*np.sqrt(Tt)/(np.pi*r_of(x)**2*pt), 1e-5, 1.0)
        Ts = Tt/(1+0.2*Mx*Mx); return Mx*np.sqrt(G*R*Ts), Ts, Mx
    def rhs(x, y):
        th, th_H1 = y; U, Ts, Mx = Ue(x); xe = 1e-4; U2 = Ue(x+xe)[0]; dU = (U2-U)/xe
        rho = pt/(R*Tt)*(1+0.2*Mx**2)**-2.5; mu = 1.458e-6*Ts**1.5/(Ts+110.4); Re = rho*U*th/mu
        H1 = th_H1/th; H = Hf(H1) if H1 > H1f(3.5)+1e-9 else 3.5
        Cf = 0.246*10**(-0.678*H)*max(Re, 100)**-0.268
        r = r_of(x); dr = drdx(x)
        dth = Cf/2 - (H+2)*th/U*dU - th/r*dr
        dthH1 = 0.0306*max(H1-3, 0.05)**-0.6169 - th_H1/r*dr
        return [dth, dthH1]
    U, Ts, Mx = Ue(x_start); rho = pt/(R*Tt)*(1+0.2*Mx**2)**-2.5; mu = 1.458e-6*Ts**1.5/(Ts+110.4)
    th0 = 0.036*x_start*(rho*U*x_start/mu)**-0.2*0.5 if False else 0.036*x_start*(rho*U*x_start/mu)**-0.2; H0 = 1.4
    sol = solve_ivp(rhs, [x_start, x_end], [th0, th0*H1f(H0)], max_step=0.01, rtol=1e-6, atol=1e-10)
    xs = sol.t; H = np.array([Hf(sol.y[1][i]/sol.y[0][i]) if sol.y[1][i]/sol.y[0][i] > 3.35 else 1.0 for i in range(len(xs))])
    run.last = (xs, H, sol.y[0]); return dict(Hmax=float(H.max()), x_Hmax=float(xs[H.argmax()]), H_end=float(H[-1]), theta_end_mm=float(sol.y[0][-1]*1000), delta_star_over_r_end=float(H[-1]*sol.y[0][-1]/r_end), sep=bool(H.max() >= 2.4))

if __name__ != '__main__': raise SystemExit
rows = []
for (M, h) in [(1.1, 3000.0), (0.3, 0.0)]:
    for L0 in (0.03, 0.20):
        for th in (1.4, 2.4, 2.8, 3.5, 5.0):
            r = run(L0, th, M, h); r.update(M=M, h=h, L0=L0, half_angle=th); rows.append(r)
json.dump(rows, open(os.path.join(OUT, "diffuser_bl.json"), "w"), indent=1, default=float)
for r in rows: print(r["M"], r["L0"], r["half_angle"], "Hmax %.2f at x=%.2f  H_end %.2f  theta_end %.1f mm  d*/r %.3f  sep=%s" % (r["Hmax"], r["x_Hmax"], r["H_end"], r["theta_end_mm"], r["delta_star_over_r_end"], r["sep"]))
