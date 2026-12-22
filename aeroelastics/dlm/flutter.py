"""Modal DLM flutter: generalised aerodynamic force tables Q(M, kr) and the Hassig p-k solver."""
import numpy as np, os, pickle, hashlib
from dlm_core import Lattice
from modes import basis_at, panel_modes
ZETA = 0.01
KR_GRID = np.array([0.0, 0.3, 0.8, 1.6, 2.8, 4.5, 7.0, 10.0])      # omega/U [1/m]; kr > 10 is held at the kr = 10 value (conservative low-speed region only)
M_GRID = np.array([0.3, 0.5, 0.7, 0.8, 0.9, 0.95])

class System:
    """Planar system: panels (each a calibrated Ritz Panel with its modes) + optional free-free body mode(s); symmetric (+1), antisymmetric (-1) or isolated (0) about y = 0."""
    def __init__(self, name, panels, sym=+1, body=None, nm=4, nc=None, ns=None, zeta=ZETA, extra=None):
        self.name = name; self.sym = sym; self.panels = panels; self.zeta = zeta
        surfs = []
        for k, pa in enumerate(panels):
            nc_k = (nc or {}).get(k, 10); ns_k = (ns or {}).get(k, 10)
            surfs.append(dict(xle=pa.xle, chord=pa.chord, y0=pa.y0, y1=pa.semi, nc=nc_k, ns=ns_k))
        self.lat = Lattice(surfs); lat = self.lat
        self.f = []; self.labels = []; cols = []
        blocks = []
        for k, pa in enumerate(panels):
            ex = None if extra is None else extra.get(k)
            f, Phi = panel_modes(pa, nmodes=nm[k] if isinstance(nm, (list, tuple)) else nm, extra_inertia=ex)
            sel = lat.sid == k
            Wc, WXc = basis_at(pa, lat.xc[sel], lat.yc[sel]); Wl, _ = basis_at(pa, lat.xs[sel], lat.ys[sel])
            blocks.append((sel, Phi, Wc, WXc, Wl, f))
        nmodes = sum(b[1].shape[1] for b in blocks) + (0 if body is None else len(body["modes"]))
        self.Wc = np.zeros((nmodes, lat.n)); self.WXc = np.zeros_like(self.Wc); self.Wl = np.zeros_like(self.Wc); i = 0
        for k, (sel, Phi, Wc, WXc, Wl, f) in enumerate(blocks):
            for m in range(Phi.shape[1]):
                self.Wc[i, sel] = Phi[:, m]@Wc; self.WXc[i, sel] = Phi[:, m]@WXc; self.Wl[i, sel] = Phi[:, m]@Wl
                self.f.append(float(f[m])); self.labels.append(f"{getattr(pa,'tag',k)}-{m+1}"); i += 1
        if body is not None:
            for (fb, ph, dph) in body["modes"]:
                self.Wc[i] = [ph(x) for x in lat.xc]; self.WXc[i] = [dph(x) for x in lat.xc]; self.Wl[i] = [ph(x) for x in lat.xs]
                self.f.append(float(fb)); self.labels.append("body"); i += 1
        self.f = np.array(self.f); self.w = 2*np.pi*self.f; self.m = nmodes; self.tab = {}

    def Q(self, M, kr):
        D = self.lat.aic(M, kr, sym=self.sym)
        wn = -(self.WXc + 1j*kr*self.Wc)                       # downwash/U (down +) per mode
        dcp = np.linalg.solve(D, wn.T)
        return (self.Wl*self.lat.S[None, :])@dcp               # Q_ik = sum_j phi_i(load_j) S_j dCp_jk   (force = q Q q)

    def table(self, M):
        key = round(float(M), 4)
        if key not in self.tab: self.tab[key] = np.array([self.Q(M, kr) for kr in KR_GRID])
        return self.tab[key]

    def Qint(self, M, kr):
        """Q at (M, kr): linear in M between table Mach numbers, cubic-spline-free linear in kr (kr > kr_max held)"""
        Ms = M_GRID if M >= M_GRID[0] else [M]
        if M <= M_GRID[0]: lo = hi = M_GRID[0]; t = 0.0
        elif M >= M_GRID[-1]: lo = hi = M_GRID[-1]; t = 0.0
        else:
            i = np.searchsorted(M_GRID, M)-1; lo, hi = M_GRID[i], M_GRID[i+1]; t = (M-lo)/(hi-lo)
        def at(Mt):
            T = self.table(Mt); k = min(kr, KR_GRID[-1]); j = min(np.searchsorted(KR_GRID, k, side="right")-1, len(KR_GRID)-2)
            s = (k-KR_GRID[j])/(KR_GRID[j+1]-KR_GRID[j]); return (1-s)*T[j] + s*T[j+1]
        return at(lo) if t == 0 else (1-t)*at(lo) + t*at(hi)

    def pk(self, V, rho, a, prev=None, iters=25):
        """Hassig p-k eigenvalues at speed V: one root tracked per dry mode.  returns p (m,) complex"""
        M = V/a; q = 0.5*rho*V*V; m = self.m; O2 = np.diag(self.w**2); C = np.diag(2*self.zeta*self.w)
        p = np.array([1j*w for w in self.w]) if prev is None else prev.copy()
        used = []
        for i in range(m):
            pi = p[i]
            for it in range(iters):
                kr = abs(pi.imag)/V
                Qm = self.Qint(M, kr)
                A = np.block([[np.zeros((m, m)), np.eye(m)], [q*Qm - O2, -C]])
                ev = np.linalg.eigvals(A); ev = ev[ev.imag >= -1e-6]
                cand = [e for e in ev if all(abs(e - u) > 2e-3*max(abs(e), 1.0) for u in used)] or list(ev)      # a root already claimed by another branch is excluded
                cand = np.array(cand); new = cand[np.argmin(np.abs(cand - pi))]
                if abs(new - pi) < 1e-4*max(abs(new), 1): pi = new; break
                pi = 0.5*pi + 0.5*new
            p[i] = pi; used.append(pi)
        return p

    def scan_V(self, a, rho, Vs):
        """V-g-f data: roots along the speed sweep (ordered by branch continuation)"""
        P = []; prev = None
        for V in Vs: prev = self.pk(V, rho, a, prev); P.append(prev.copy())
        return np.array(P)

    def rho_scale_crit(self, M, a, rho, smax=80.0, ns=40):
        """smallest density multiplier s at fixed V = M a for which a root has Re p > 0 (None if stable to smax).  speed margin at constant Mach = sqrt(s)"""
        V = M*a; prev = None; s_prev = None; mx_prev = None
        for s in np.geomspace(0.3, smax, ns):
            prev = self.pk(V, s*rho, a, prev); mx = float(prev.real.max()); idx = int(np.argmax(prev.real))
            if mx > 1e-3*max(self.w.min(), 2*np.pi*5.0):
                if s_prev is None: return float(s), idx, self.f[idx]
                t = -mx_prev/(mx-mx_prev); sc = s_prev + t*(s-s_prev); return float(sc), idx, float(abs(prev[idx].imag)/(2*np.pi))
            s_prev, mx_prev = s, mx
        return None, None, None
