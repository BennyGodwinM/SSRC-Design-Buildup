"""Gas-dynamics helpers + patched engine cycle (inlet recovery / diffuser loss / nozzle type as inputs). SI units.
Sources: normal shock/isentropic relations (NACA Rep. 1135); MIL-E-5008B recovery fit as used in src/ssrc/engine.py."""
import os, sys, re, inspect, textwrap, json, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from scipy.optimize import brentq
from ssrc import engine as E
from ssrc.atmos import isa, R
from ssrc.design import Design
G = 1.4
def pt_ratio_ns(M):
    M = np.asarray(M, float); out = np.ones_like(M)
    m = M > 1
    Mm = M[m]
    out[m] = ((G+1)*Mm**2/((G-1)*Mm**2+2))**(G/(G-1)) * ((G+1)/(2*G*Mm**2-(G-1)))**(1/(G-1))
    return out
def M2_ns(M): return np.sqrt(((G-1)*M**2+2)/(2*G*M**2-(G-1)))
def mil5008(M): return np.where(np.asarray(M) > 1, 1-0.075*np.abs(np.asarray(M)-1)**1.35, 1.0)
def p_pt(M): return (1+0.2*M*M)**-3.5
def A_Astar(M): return (1/M)*((2/(G+1))*(1+0.2*M*M))**3
def M_from_A(AR, sub=True):
    f = lambda M: A_Astar(M)-AR
    return brentq(f, 1e-4, 1.0) if sub else brentq(f, 1.0, 10)
def oblique_pt(M, th):
    """wedge flow: (beta, pt2/pt1, M2) weak shock"""
    th = np.radians(th)
    def f(b): return 2/np.tan(b)*(M**2*np.sin(b)**2-1)/(M**2*(G+np.cos(2*b))+2)-np.tan(th)
    mu = np.arcsin(1/M); bs = np.linspace(mu+1e-4, np.pi/2-1e-4, 4000); fv = np.array([f(b) for b in bs])
    w = np.where(np.sign(fv[:-1]) != np.sign(fv[1:]))[0]
    if len(w)==0: return None
    i = w[0]
    b = brentq(f, bs[i], bs[i+1]); Mn = M*np.sin(b)
    pr = pt_ratio_ns(np.array([Mn]))[0]; M2 = M2_ns(Mn)/np.sin(b-th)
    return np.degrees(b), pr, M2
def cone_pt(M, delta_deg):
    """Taylor-Maccoll cone: returns (shock angle deg, pt2/pt1, Mc on cone surface)"""
    from scipy.integrate import solve_ivp
    if M < 1.04: return None
    d = np.radians(delta_deg)
    def tm(th, y):
        vr, vt = y; a2 = (G-1)/2*(1-vr**2-vt**2)   # nondimensional by Vmax
        dvr = vt
        dvt = (vt**2*vr - a2*(2*vr+vt/np.tan(th)))/(a2-vt**2)
        return [dvr, dvt]
    def run(beta):
        Mn = M*np.sin(beta); 
        # post oblique shock velocities (Vmax-normalised)
        pr = (2*G*Mn**2-(G-1))/(G+1); rr = (G+1)*Mn**2/((G-1)*Mn**2+2)
        M2n = M2_ns(Mn); th_w = np.arctan(2/np.tan(beta)*(M**2*np.sin(beta)**2-1)/(M**2*(G+np.cos(2*beta))+2))
        V0 = 1/np.sqrt(2/((G-1)*M**2)+1)            # V/Vmax upstream
        Vn1 = V0*np.sin(beta); Vt = V0*np.cos(beta); Vn2 = Vn1/rr
        V2 = np.hypot(Vn2, Vt); vr = V2*np.cos(beta-th_w); vt = -V2*np.sin(beta-th_w)
        sol = solve_ivp(tm, [beta, 1e-3], [vr, vt], events=lambda th, y: y[1], rtol=1e-9, atol=1e-11)
        thc = sol.t_events[0][0] if len(sol.t_events[0]) else np.nan
        return thc, sol
    f = lambda b: run(b)[0]-d
    mu = np.arcsin(1/M)
    bs = np.linspace(mu+1e-3, np.radians(85), 60); fv = []
    for b in bs:
        try: fv.append(f(b))
        except Exception: fv.append(np.nan)
    fv = np.array(fv); idx = [i for i in range(len(fv)-1) if np.isfinite(fv[i]) and np.isfinite(fv[i+1]) and fv[i]*fv[i+1] < 0]
    if not idx: return None
    b = brentq(f, bs[idx[0]], bs[idx[0]+1], xtol=1e-8)
    thc, sol = run(b); vr = sol.y_events[0][0][0]
    Mc = np.sqrt(2/((G-1)*(1/vr**2-1)))  # vr = Vc/Vmax -> M
    Mn = M*np.sin(b)
    # total pressure across shock only (isentropic after)
    return np.degrees(b), float(pt_ratio_ns(np.array([Mn]))[0]), float(Mc)

# ---- patched engine cycle ----
src = textwrap.dedent(inspect.getsource(E.Engine._cycle))
src = re.sub(r"if M > 1: eta_r = .*\n\s*else: eta_r = 1\.0", "eta_r = self.eta_r_fn(M)", src)
src = src.replace("eta_r*0.985", "eta_r*self.eta_d_fn(M)")
src = src.replace("npr = pt7/p0", "self._st = dict(Tt7=Tt7, pt7=pt7, f=f, mdot=mdot, p0=p0, V0=V0, pt2=pt2); npr = pt7/p0")
ns = dict(E.__dict__); exec(src, ns)
class Eng(E.Engine):
    eta_r_fn = staticmethod(lambda M: float(mil5008(M)))
    eta_d_fn = staticmethod(lambda M: 0.985)
    _cycle = ns["_cycle"]
def engine(model="P1000", eta_r=None, eta_d=None):
    e0 = E.ENGINES[model]
    e = Eng(**{k: getattr(e0, k) for k in ("name","thrust_sl","mdot_sl","mass","diameter","length","sfc_sl","pr0","eta_c","eta_t","source","ab_T","ab_eta","ab_dp")})
    if eta_r: e.eta_r_fn = eta_r
    if eta_d: e.eta_d_fn = eta_d
    return e
def load_params():
    return json.load(open(os.path.join(ROOT, "params", "ssrc1_revE.json")))
