"""Doublet-lattice method (Albano and Rodden 1969), planar surfaces, subsonic.  Pure numpy, SI units.

Kernel (coplanar surfaces, so T1 = 1 and T2 = 0):
    K = exp(-i kr x0) K1 / r^2,   K1 = -I1(u1,k1) - (M r / R) exp(-i k1 u1) / sqrt(1 + u1^2)
    r = |y0|, R = sqrt(x0^2 + beta^2 r^2), u1 = (M R - x0)/(beta^2 r), k1 = kr r, kr = omega/U
    I1(u1,k1) = int_{u1}^{inf} exp(-i k1 u) (1+u^2)^(-3/2) du  (evaluated with u = sinh t, Gauss-Legendre)
Downwash/U at control point i (positive down) = sum_j D_ij dCp_j,  D_ij = (dx_j / 8 pi) * Int K dy over the swept 1/4-box line of j,
the integral by the parabolic-numerator, analytic 1/y0^2 scheme of Albano and Rodden (finite part for the self term).
Sources: Albano and Rodden, AIAA J. 7(2), 1969; Rodden, Taylor and McIntosh, J. Aircraft 35(5), 1998 (kernel forms).
"""
import numpy as np
from numpy.polynomial.legendre import leggauss

_T1 = 3.0; _T2 = 9.0
_g1 = leggauss(40); _g2 = leggauss(120)

def _I1_from(ta, k1):
    """I1 for lower limit t = ta >= 0 (u1 = sinh ta); arrays broadcast"""
    ta = np.asarray(ta, float); k1 = np.asarray(k1, float); out = np.zeros(np.broadcast(ta, k1).shape, complex)
    ta = np.broadcast_to(ta, out.shape); k1 = np.broadcast_to(k1, out.shape)
    for (lo_fix, hi, g) in ((None, _T1, _g1), (_T1, _T2, _g2)):
        lo = ta if lo_fix is None else np.maximum(ta, lo_fix)
        hi_ = np.full(out.shape, hi); ok = lo < hi_
        if not ok.any(): continue
        a = lo[ok]; b = hi_[ok]; xg, wg = g
        t = 0.5*(b-a)[:, None]*(xg[None, :]+1) + a[:, None]
        f = np.exp(-1j*k1[ok][:, None]*np.sinh(t))/np.cosh(t)**2
        out[ok] += 0.5*(b-a)*(f*wg[None, :]).sum(axis=1)
    return out

def I1(u1, k1):
    """I1(u1,k1) for arbitrary-sign u1 using I(-a) = 2 Re I(0) - conj I(a)"""
    u1 = np.asarray(u1, float); k1 = np.asarray(k1, float); a = np.abs(u1)
    Ia = _I1_from(np.arcsinh(a), k1); I0 = _I1_from(np.zeros_like(a), k1)
    return np.where(u1 >= 0, Ia, 2*I0.real - np.conj(Ia))

def N_kernel(x0, y0, M, kr):
    """N = r^2 K for coplanar surfaces (receiving minus sending coordinates)"""
    x0 = np.asarray(x0, float); y0 = np.asarray(y0, float); r = np.abs(y0); b2 = 1 - M*M
    out = np.zeros(np.broadcast(x0, y0).shape, complex); x0 = np.broadcast_to(x0, out.shape); r = np.broadcast_to(r, out.shape)
    near = r < 1e-12
    # r -> 0 limit: K1 -> -2 downstream (x0>0), 0 upstream
    out[near] = np.where(x0[near] > 0, -2.0, 0.0)*np.exp(-1j*kr*x0[near])
    far = ~near
    if far.any():
        rr = r[far]; xx = x0[far]; R = np.sqrt(xx**2 + b2*rr**2); u1 = (M*R - xx)/(b2*rr); k1 = kr*rr
        K1 = -I1(u1, k1) - (M*rr/R)*np.exp(-1j*k1*u1)/np.sqrt(1+u1**2)
        out[far] = K1*np.exp(-1j*kr*xx)
    return out

class Lattice:
    """Boxes of one or more planar semi-surfaces (all in the same plane).  Each surface dict: xle(y), chord(y), y0, y1 (semi-span stations), nc, ns, name.
    Boxes: equal chord fractions, equal-width strips (cosine-clustered when cluster=True).  Load point 1/4 box chord, control point 3/4, both at strip centre."""
    def __init__(self, surfaces, mirror=True):
        xs, ys, xc, ycc, dx, dy, sl, sid = [], [], [], [], [], [], [], []
        for k, s in enumerate(surfaces):
            ns, nc = s["ns"], s["nc"]
            ed = np.linspace(s["y0"], s["y1"], ns+1)
            for j in range(ns):
                yj = 0.5*(ed[j]+ed[j+1]); dyj = ed[j+1]-ed[j]; h = 1e-5
                for i in range(nc):
                    f_l = (i+0.25)/nc; f_c = (i+0.75)/nc
                    xl = lambda y, f=f_l: s["xle"](y) + f*s["chord"](y)
                    xs.append(xl(yj)); ys.append(yj); xc.append(s["xle"](yj) + f_c*s["chord"](yj)); ycc.append(yj)
                    dx.append(s["chord"](yj)/nc); dy.append(dyj); sl.append((xl(yj+h)-xl(yj-h))/(2*h)); sid.append(k)
        self.xs, self.ys, self.xc, self.yc, self.dx, self.dy, self.slope, self.sid = [np.array(v) for v in (xs, ys, xc, ycc, dx, dy, sl, sid)]
        self.S = self.dx*self.dy; self.n = len(self.xs); self.surfaces = surfaces

    def aic_parts(self, M, kr):
        """(Dd, Di): direct and mirror-image influence matrices.  Symmetric motion D = Dd + Di, antisymmetric D = Dd - Di, isolated surface D = Dd."""
        n = self.n; e = 0.5*self.dy; parts = []
        for side in (+1, -1):
            eta = np.stack([-e, 0*e, e], axis=0)
            xsn = self.xs[None, :] + self.slope[None, :]*eta
            ysn = side*(self.ys[None, :] + eta)
            x0 = self.xc[:, None, None] - xsn.T[None, :, :]
            y0n = self.yc[:, None, None] - ysn.T[None, :, :]
            Nn = N_kernel(x0, y0n, M, kr)
            y0 = (self.yc[:, None] - side*self.ys[None, :]); ee = e[None, :]
            Ac = (Nn[:, :, 0] + Nn[:, :, 2] - 2*Nn[:, :, 1])/(2*ee**2); Bc = (Nn[:, :, 2] - Nn[:, :, 0])/(2*ee); Cc = Nn[:, :, 1]
            if side == -1: Bc = -Bc          # image: y0(eta) = y0c + eta, mirror the parabola
            Ey = Ac*y0**2 + Bc*y0 + Cc
            ln = np.log(np.abs((y0+ee)/(y0-ee)))
            I = 2*ee*Ac - (2*Ac*y0 + Bc)*ln + Ey*2*ee/(y0**2 - ee**2)
            parts.append((self.dx[None, :]/(8*np.pi))*I)
        return parts[0], parts[1]

    def aic(self, M, kr, sym=+1):
        Dd, Di = self.aic_parts(M, kr)
        return Dd if sym == 0 else Dd + sym*Di
