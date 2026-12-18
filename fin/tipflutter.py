"""FE-coupled doublet-lattice flutter of the wing + up/down tip-fin pairs.
Structure: CalculiX S8R shell model of one wing panel + two fins (fin/tipwing_fea.py), mass-normalised modes -> modal basis (K = w^2, M = I).
Aerodynamics: planar DLM of the wing (x aft, wing plane) and a separate planar DLM of the fin plane (y = 0.221 m), both from the PR #46 branch
(aeroelastics/dlm/dlm_core.py, flutter.py); NO wing-fin interference; elevon panels locked (not in the FE); fuselage side rigid (ASSUMED).
Needs the DLM worktree on sys.path: DLM_DIR env var (default /tmp/dlm/aeroelastics/dlm).   Margin = sqrt(density multiplier), p-k, 1 % damping."""
import os, sys, json, numpy as np
DLM = os.environ.get("DLM_DIR", "/tmp/dlm/aeroelastics/dlm"); sys.path.insert(0, DLM); sys.path.insert(0, os.path.dirname(DLM))
from scipy.interpolate import RBFInterpolator, CloughTocher2DInterpolator, NearestNDInterpolator
from dlm_core import Lattice
import flutter as FL
from ae_core import isa
from ssrc.reve import load_E
from . import tipfins as T, tipbase as B, tipflutter_modes as TM
HERE = os.path.dirname(os.path.abspath(__file__))

class _LocalFit:
    """value and x-slope from a local plane fit (k nearest FE nodes, scaled), safe outside the node hull"""
    def __init__(self, xz, v, k=14):
        from scipy.spatial import cKDTree
        self.xz = xz; self.v = v; self.k = k; self.tree = cKDTree(xz)
    def _fit(self, q):
        d, idx = self.tree.query(q, k=self.k); out = np.zeros((len(q), 3))
        for n in range(len(q)):
            X = self.xz[idx[n]]-q[n]; A = np.c_[np.ones(self.k), X]; w = 1/(d[n]+1e-3); sol = np.linalg.lstsq(A*w[:, None], self.v[idx[n]]*w, rcond=None)[0]; out[n] = sol
        return out
    def __call__(self, q): return self._fit(q)[:, 0]
    def dx(self, q): return self._fit(q)[:, 1]

class FESystem(FL.System):
    def __init__(self, nodes, freq, modes, P, up, dn, nm=6, sym=+1, nc=10, ns=10, ncf=8, nsf=12, fin_aero=True, zeta=FL.ZETA, mass_scale_fin=1.0):
        W = T.wing(P); semi = W["semi"]; x_te = W["x_le"]+W["cr"]; y0 = 0.09; ys = B.ETA*semi
        cw = lambda y: W["cr"]*(1-(1-W["taper"])*y/semi)
        self.sym = sym; self.zeta = zeta; self.panels = []; self.name = "fe"
        self.lat = lat = Lattice([dict(xle=lambda y: x_te-cw(y), chord=cw, y0=y0, y1=semi, nc=nc, ns=ns)])
        nm = min(nm, len(modes)); self.f = np.array(freq[:nm]); self.w = 2*np.pi*self.f; self.m = nm; self.labels = [f"m{i+1}" for i in range(nm)]; self.tab = {}
        wing = np.isclose(nodes[:, 2], 0.0) & ~np.isclose(nodes[:, 1], ys) | (np.isclose(nodes[:, 2], 0.0))
        wn_ = np.where(np.isclose(nodes[:, 2], 0.0))[0]; self.fin_aero = fin_aero
        h = 1e-3; self.Wc = np.zeros((nm, lat.n)); self.WXc = np.zeros_like(self.Wc); self.Wl = np.zeros_like(self.Wc)
        for i in range(nm):
            uz = RBFInterpolator(nodes[wn_][:, :2], modes[i][wn_, 2], kernel="thin_plate_spline", smoothing=1e-9)
            pc = np.c_[lat.xc, lat.yc]; self.Wc[i] = uz(pc); self.WXc[i] = (uz(pc+[h, 0])-uz(pc-[h, 0]))/(2*h); self.Wl[i] = uz(np.c_[lat.xs, lat.ys])
        # fin plane
        fp = np.where(np.isclose(nodes[:, 1], ys))[0]; hu = up["g"]["semi"]; hd = dn["g"]["semi"]; cr = up["g"]["cr"]; ct = up["g"]["ct"]
        chord = lambda s: cr+(ct-cr)*abs(s)/(hu if s >= 0 else hd); xle = lambda s: x_te-chord(s)
        self.flat = fl = Lattice([dict(xle=xle, chord=chord, y0=-hd, y1=hu, nc=ncf, ns=nsf)])
        self.Uc = np.zeros((nm, fl.n)); self.dUc = np.zeros_like(self.Uc); self.Ul = np.zeros_like(self.Uc)
        for i in range(nm):
            xz = np.c_[nodes[fp][:, 0], nodes[fp][:, 2]]; uy = _LocalFit(xz, modes[i][fp, 1])
            pc = np.c_[fl.xc, fl.yc]; self.Uc[i] = uy(pc); self.dUc[i] = uy.dx(pc); self.Ul[i] = uy(np.c_[fl.xs, fl.ys])
    def Q(self, M, kr):
        D = self.lat.aic(M, kr, sym=self.sym); wn = -(self.WXc+1j*kr*self.Wc); Q = (self.Wl*self.lat.S[None, :])@np.linalg.solve(D, wn.T)
        if self.fin_aero:
            fl = self.flat; Dd = fl.aic(M, kr, sym=0); wf = -(self.dUc+1j*kr*self.Uc); Q = Q+2*(self.Ul*fl.S[None, :])@np.linalg.solve(Dd, wf.T)
        return Q

ALTS = (0.0, 3000.0); MACHS = (0.7, 0.9, 0.95)
def margins(s):
    out = {}
    for h in ALTS:
        T_, p, rho, a = isa(h)
        for M in MACHS:
            sc, idx, ff = s.rho_scale_crit(M, a, rho); out[f"{int(h)}m_M{M}"] = None if sc is None else dict(margin=float(np.sqrt(sc)), f_Hz=ff, mode=s.labels[idx])
    return out
def worst(o):
    return min((99.0 if v is None else v["margin"]) for v in o.values())
if __name__ == "__main__":
    P = load_E(); st = json.load(open(os.path.join(HERE, "results", "tipbase_struct.json"))); up, dn = st["up"], st["down"]
    cases = {"as_modelled (clamped y=0.09, skin 1.0 mm)": dict(ts_w=1.0e-3), "wing f1 matched to PR43 (skin x0.65)": dict(ts_w=0.65e-3)}
    only = sys.argv[1:] ; res = {}
    for k, kw in cases.items():
        nodes, freq, modes, info = TM.run(name="tipwing_modes", **kw); r = dict(freq_Hz=freq[:6])
        for sym in (+1, -1):
            s = FESystem(nodes, freq, modes, P, up, dn, sym=sym); o = margins(s); r[f"sym{sym:+d}"] = o; r[f"worst_sym{sym:+d}"] = worst(o); print(k, sym, r[f"worst_sym{sym:+d}"], flush=True)
        res[k] = r; json.dump(res, open(os.path.join(HERE, "results", "tipflutter.json"), "w"), indent=1)
