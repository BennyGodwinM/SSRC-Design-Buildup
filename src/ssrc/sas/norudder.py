"""No-rudder lateral SAS study (tip fin variant b: root too thin for a rudder servo).  All yaw/roll damping through split-elevon differential only.
da_cmd = -(Kp p_f + Kip int p + Kr r_wo + Kay ay_f + Kb ...); Cn_da (adverse/proverse yaw) swept.  python3 -m ssrc.sas.norudder -> analysis/sas/norudder.json"""
import json, os, numpy as np
from scipy.optimize import differential_evolution
from .plant import envelope
from . import lat as LT, loops as L, actuators as AC
from ..design import ROOT
CN = (-0.009, 0.009)   # CFD: Cn_da +0.001, Cl_da -0.114 -> |ratio| 0.009 (supersedes the +-0.3 assumption)
CFD = dict(Cn_b=0.42, Cy_b=-1.66, Cl_b=-0.19)     # M1.1 CFD of tip-fin variant b (coordinator relay 2026-12-18); landing uses the model (zeta -0.18 vs -0.16 quoted)
def setup(name, cnda_per_clda=0.0, cfd=True):
    import dataclasses; p = dataclasses.replace(envelope()[name])
    if p.M >= 0.9 and cfd:
        p.Cn_b = CFD["Cn_b"]*p.Cn_b/0.65 ; p.Cy_b = CFD["Cy_b"]*p.Cy_b/-1.34; p.Cl_b = CFD["Cl_b"]*p.Cl_b/-0.21
    if p.M >= 0.9 and cfd: p.Cl_da = p.Cl_da*0.114/(abs(p.Lda())*p.Ixx/(p.q*p.S*p.b))     # CFD Cl_da -0.114 /rad at M1.1 (model 0.053)
    clda = abs(p.Lda())*p.Ixx/(p.q*p.S*p.b); p.Cn_da = cnda_per_clda*clda; return p
def sys_(p, wa=150.0):
    A, B, idx = LT.build_ss(p, wa); B = B.copy(); B[:, 1] = 0.0
    cn = p.q*p.S*p.b*p.Cn_da/p.Izz                                  # build_ss takes |column|; restore the sign of the yaw-due-to-elevon term
    ch = L.series(L.series(L.notch(LT.W_NOTCH), L.pade(LT.TAU_DELAY)), L.act2(wa, LT.ZA)); nc = ch[0].shape[0]
    A[2, 4:4+nc] += (cn-abs(cn))*ch[2][0]; return A, B, idx
def Krow(idx, N, g):
    K = np.zeros((2, N)); K[0, idx["p_f"]] = g[0]; K[0, idx["xi"]] = g[1]; K[0, idx["r_f"]] = g[2]; K[0, idx["xw"]] = -g[2]; K[0, idx["ay_f"]] = g[3]; return K
def zmin(Acl):
    ev = np.linalg.eigvals(Acl); o = [e for e in ev if e.imag > 1e-6 and abs(e) < 80]; return min([-e.real/abs(e) for e in o] or [1.0])
def evalg(p, g, wa=150.0):
    A, B, idx = sys_(p, wa); K = Krow(idx, A.shape[0], g); Acl = A-B@K
    if not L.stable(Acl): return None
    m = L.margins(A, B, K, 0, np.logspace(0, 2.7, 90)); return dict(zeta=zmin(Acl), GM_dn=m["GM_dn_dB"], GM_up=m["GM_up_dB"], PM=m["PM_deg"], stable=m["stable"], eig=[complex(e).real for e in np.linalg.eigvals(Acl) if abs(e) < 80])
def design(p, wa=150.0, target=0.2, seed=1):
    ala = abs(p.Lda())
    def f(lg):
        g = [10**lg[0], 10**lg[1], 10**lg[2], 10**lg[3]]; g = [g[0], g[1], g[2]*np.sign(lg[4]) if False else g[2], g[3]]
        r = evalg(p, [g[0], g[1], lg[4]*g[2], lg[5]*g[3]] if False else [g[0], g[1], (1 if lg[4] > 0 else -1)*g[2], (1 if lg[5] > 0 else -1)*g[3]], wa)
        if r is None: return 1e3
        return 10*max(0, 1.25-min(min(r["GM_dn"], r["GM_up"])/6, r["PM"]/45))+20*max(0, target+0.05-r["zeta"])-1.0*min(r["zeta"], 0.5)+0.1*np.log10(g[0]*ala)
    lo = np.log10(1/ala)-1; hi = np.log10(1/ala)+2.5
    b = [(lo, hi), (lo, hi+1), (lo-1, hi), (lo-2, hi), (-1, 1), (-1, 1)]
    r = differential_evolution(f, b, seed=seed, maxiter=25, popsize=10, tol=1e-6, polish=False, init="sobol"); x = r.x
    g = [10**x[0], 10**x[1], (1 if x[4] > 0 else -1)*10**x[2], (1 if x[5] > 0 else -1)*10**x[3]]
    return g, evalg(p, g, wa)
if __name__ == "__main__":
    import sys; out = {}
    for n in (sys.argv[1:] or ("landing_app", "landing_app_30", "takeoff", "dash_1.1_60", "dash_1.1_5km", "placard_SL_1.09_30")):
        for c in CN:
            p = setup(n, c); A, B, idx = sys_(p); ol = zmin(A)
            g, r = design(p); out.setdefault(n, {})[str(c)] = dict(open_zeta=ol, g=g, res=r)
            from scipy.signal import StateSpace, lsim
            A, B, idx = sys_(p); N = A.shape[0]; K = Krow(idx, N, g); x0 = np.zeros(N); x0[0] = np.radians(1.0); t = np.linspace(0, 5, 1500)
            _, y, _ = lsim(StateSpace(A-B@K, np.zeros((N, 1)), -K[:1], np.zeros((1, 1))), np.zeros_like(t), t, X0=x0); out[n][str(c)]["elevon_per_deg_beta"] = float(np.degrees(abs(y).max())); out[n][str(c)]["elevon_limit"] = AC.dmax_deg("elevon", p.q)
            print(n, "Cn_da/Cl_da", c, "open %.2f" % ol, "->", None if r is None else {k: round(v, 2) for k, v in r.items() if k != "eig"}, [round(x, 3) for x in g], flush=True)
    json.dump(out, open(os.path.join(ROOT, "analysis", "sas", "norudderCFD%s.json" % ("_" + sys.argv[1] if len(sys.argv) > 1 else "")), "w"), indent=1, default=float)
