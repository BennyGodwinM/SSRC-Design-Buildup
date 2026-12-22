"""Wing + up/down tip-fin pairs (70 % semispan) + split balanced pivoting elevon panels: DLM flutter with tip-fin mass (inertial coupling in the modal mass matrix)
and tip-fin side forces (separate planar DLM of the fin plane, coupled kinematically through the wing bending slope, which rolls the fin).
LIMITS: no aerodynamic interference between wing and fins (planar kernel), fin = one bending mode (up fin) + rigid down fin."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *
from flutter import *
from dlm_core import Lattice
from wing_rework import *
ETA = 0.70; H_UP, H_DN = 0.2575, 0.1408; KAPPA, LAM = 0.9, 0.4; FIN_MASS_SIDE = 0.39; FIN_F1 = 289.9     # fin/results/tipfin_struct.json (eta 0.7 up/down), coordinator mass 0.39 kg per side
def fin_geom(wing_panel_geom):
    g = wing_panel_geom; semi = g["semi"]; y_f = ETA*semi; c_w = g["cr"]*(1-(1-g["taper"])*ETA); c = KAPPA*c_w; ct = LAM*c; te = g["x_le"]+g["cr"]-0.01
    return dict(y_f=y_f, c=c, ct=ct, te=te, x_le=te-c)

class TipSystem(System):
    def __init__(self, name, wing_pa, fins=True, sym=+1, nm=8, nc=16, ns=10, zeta=ZETA, ncf=8, nsf=12, fin_dx=0.0, fin_mass=FIN_MASS_SIDE, fin_aero=True, fin_mass_on=True, rigid_root=True):
        super().__init__(name, [wing_pa], sym=sym, nm=nm, nc={0: nc}, ns={0: ns}, zeta=zeta)
        self.fins = fins; self.nw = self.m; self.fin_aero = fin_aero; FM = fin_mass if fin_mass_on else 1e-9
        if not fins: return
        G = fin_geom(S["wing"][0]); G["te"] += fin_dx; G["x_le"] += fin_dx; self.G = G; c, ct, te, x_le = G["c"], G["ct"], G["te"], G["x_le"]; yf = G["y_f"]
        def chord_s(s): s = np.abs(s); h = np.where(s >= 0, H_UP, H_UP); return c + (ct-c)*s/np.where(np.asarray(s) >= 0, 1, 1)
        up = lambda s: c + (ct-c)*s/H_UP; dn = lambda s: c + (ct-c)*(-s)/H_DN
        chord = lambda s: (up(s) if s >= 0 else dn(s)); xle = lambda s: te - chord(s)
        self.flat = Lattice([dict(xle=xle, chord=chord, y0=-H_DN, y1=H_UP, nc=ncf, ns=nsf)]); fl = self.flat
        d = 1e-4; pa = wing_pa
        # wing modes (coefficients Phi) at fin boxes: uy = -s hy, d uy/dx = -s hxy
        Phi = self._wing_phi(); self.Phi_w = Phi
        mask = np.array([0.0 if (b.get("rigid") and b.get("spec") and b["spec"][0] == "rot") else 1.0 for b in pa.B])[:, None]     # fins ride on the fixed wing structure, not on the flap rotation
        self.mask = mask
        self.rigid_root = rigid_root
        xr = np.linspace(te-c, te, 9)
        def rigid_fit(X0):
            # rigid fin: heave + pitch fitted (least squares) to the wing at the fin root chord line, constant roll = mean slope; returns per-basis arrays
            Xr = np.linspace(X0.min(), X0.max(), 9) if X0.size > 1 else xr
            Wr, WXr = basis_at(pa, Xr, np.full_like(Xr, yf)); Wr = mask*Wr
            Wp, _ = basis_at(pa, Xr, np.full_like(Xr, yf+d)); Wm, _ = basis_at(pa, Xr, np.full_like(Xr, yf-d)); hyr = mask*(Wp-Wm)/(2*d)
            xm = Xr.mean(); A = np.c_[np.ones_like(Xr), Xr-xm]; coef = np.linalg.lstsq(A, Wr.T, rcond=None)[0]     # (2, nb)
            return coef, xm, hyr.mean(axis=1)
        def derivs(X, Y):
            if self.rigid_root:
                coef, xm, hb = rigid_fit(xr); nX = np.size(X); return np.repeat(hb[:, None], nX, 1), np.zeros((len(hb), nX))
            Wp, WXp = basis_at(pa, X, Y+d); Wm, WXm = basis_at(pa, X, Y-d); return mask*(Wp-Wm)/(2*d), mask*(WXp-WXm)/(2*d)
        def wfield(X, Y):
            if self.rigid_root:
                coef, xm, hb = rigid_fit(xr); return coef[0][:, None]+coef[1][:, None]*(X-xm)[None, :], np.repeat(coef[1][:, None], np.size(X), 1)
            Wv_, WXv_ = basis_at(pa, X, Y); return mask*Wv_, mask*WXv_
        yfv = np.full(fl.n, yf); s_c = fl.yc; s_l = fl.ys
        hy_c, hxy_c = derivs(fl.xc, yfv); hy_l, _ = derivs(fl.xs, yfv)
        nb = len(pa.B); self.uy_c = np.zeros((nb+1, fl.n)); self.duy_c = np.zeros((nb+1, fl.n)); self.uy_l = np.zeros((nb+1, fl.n))
        self.fc_uy = (-s_c[None, :]*hy_c); self.fc_duy = (-s_c[None, :]*hxy_c); self.fl_uy = (-s_l[None, :]*hy_l)
        # fin bending mode (up fin only): psi = (s/H_UP)^2
        psi = lambda s: np.where(s > 0, (s/H_UP)**2, 0.0); self.psi_c = psi(s_c); self.psi_l = psi(s_l)
        # mass integrals on the fin planform (Gauss)
        from numpy.polynomial.legendre import leggauss
        xg, wg = leggauss(6); sg, wsg = leggauss(10); area_up = 0.5*(c+ct)*H_UP; area_dn = 0.5*(c+ct)*H_DN; rho_a = FM/(area_up+area_dn)
        M_ww = np.zeros((nb, nb)); M_wf = np.zeros(nb); M_ff = 0.0
        for (s0, s1, hh) in ((0.0, H_UP, H_UP), (-H_DN, 0.0, H_DN)):
            for si, wi in zip(sg, wsg):
                s = 0.5*(s1-s0)*si + 0.5*(s1+s0); ws = 0.5*(s1-s0)*wi; cs = c + (ct-c)*abs(s)/hh
                X = te - cs + 0.5*cs*(xg+1); wx = 0.5*cs*wg; Yv = np.full_like(X, yf)
                Wv, WXv = wfield(X, Yv); hyv, _ = derivs(X, Yv); dm = rho_a*ws*wx
                M_ww += (Wv*dm)@Wv.T + s*s*((WXv*dm)@WXv.T + (hyv*dm)@hyv.T)
                if s > 0: M_wf += (-s*hyv*dm*(s/H_UP)**2).sum(axis=1); M_ff += float(((s/H_UP)**4*dm).sum())
        # half-wing basis: modal mass is per half-wing, so ONE side's fin mass (0.39 kg) is added (an earlier version doubled it)
        Pw = Phi; Mw = Pw.T@M_ww@Pw + np.eye(Pw.shape[1]); Mwf = Pw.T@M_wf; Mff = M_ff
        n = Pw.shape[1]; Mfull = np.zeros((n+1, n+1)); Mfull[:n, :n] = Mw; Mfull[:n, n] = Mwf; Mfull[n, :n] = Mwf; Mfull[n, n] = Mff
        Kfull = np.zeros((n+1, n+1)); Kfull[:n, :n] = np.diag(self.w[:n]**2); Kfull[n, n] = Mff*(2*np.pi*FIN_F1)**2
        import scipy.linalg as sla
        w2, V = sla.eigh(Kfull, Mfull); self.V = V; self.f0 = self.f.copy(); self.w = np.sqrt(w2); self.f = self.w/(2*np.pi); self.m = n+1
        self.labels = [f"m{i+1}" for i in range(n+1)]; self.mass_add = FM; self.Mfull = Mfull
    def _wing_phi(self):
        K, M = self.panels[0].custom_KM() if hasattr(self.panels[0], "custom_KM") else self.panels[0].matrices(); f, Phi, T = modal(K, M, nmodes=self.nw); return Phi
    def Q(self, M, kr):
        Qw = super().Q(M, kr)            # wing lattice, wing modes (n x n)
        if not self.fins: return Qw
        n = self.nw; fl = self.flat; nb = self.Phi_w.shape[0]
        Dd = fl.aic(M, kr, sym=0)
        U_c = np.vstack([self.Phi_w.T@self.fc_uy, self.psi_c[None, :]]); dU_c = np.vstack([self.Phi_w.T@self.fc_duy, np.zeros((1, fl.n))]); U_l = np.vstack([self.Phi_w.T@self.fl_uy, self.psi_l[None, :]])
        wn = -(dU_c + 1j*kr*U_c); dcp = np.linalg.solve(Dd, wn.T); Qf = (U_l*fl.S[None, :])@dcp     # one fin pair (up+down) per half-wing; the half-wing model is mirrored
        Qfull = np.zeros((n+1, n+1), complex); Qfull[:n, :n] = Qw; Qfull += (Qf if self.fin_aero else 0*Qf)
        return self.V.T@Qfull@self.V
