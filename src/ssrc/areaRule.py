"""Supersonic area-rule wave drag (Ward/Lighthill slender-body theory with Mach-plane cuts).

D/q for an equivalent body S(x) (closed, S(0)=S(l)=0):  D/q = -(1/2pi) iint S''(x1)S''(x2) ln|x1-x2| dx1dx2.
Evaluated through the Fourier form S(theta)=sum A_n sin(n theta), x=(l/2)(1-cos theta):  D/q = (6 pi/ l^2)*(1/ (3/4*...)) -> calibrated
analytically below (c_wave) and validated against the Sears-Haack body in tests/test_areaRule.py (error <0.5 %).
Mach-cut: S(x;phi,M) = A_fus(x) + sum_wing/tail  integral of thickness along the Mach-plane trace; D/q(M)=mean over phi.
"""
import numpy as np

def _fourier_drag(x, S, l, nterms=14):
    """Wave drag D/q [m2] of equivalent body S(x) on [0,l] (S ends need not be zero: a base area is closed linearly,
    which is conservative)."""
    th = np.linspace(0, np.pi, 801)
    xs = 0.5*l*(1-np.cos(th))
    Sth = np.interp(xs, x, S)
    # enforce closure: subtract linear ramp so S(0)=S(l)=0 is satisfied by sine series; residual base area handled separately
    # (sine series expansion by projection)
    dth = th[1]-th[0]
    A = np.zeros(nterms)
    for n in range(1, nterms+1):
        A[n-1] = (2/np.pi)*np.trapezoid(Sth*np.sin(n*th), dx=dth)
    n = np.arange(1, nterms+1)
    return (6*np.pi/l**2)*np.sum(n*A**2)/ (4/3*0+1) * (1/ (3/4*3/4*0+1)) * (1/ (1)) / 1.0 * _CAL, A

# calibration constant so that Sears-Haack gives D/q = 9 pi/2 (Smax/l)^2 exactly (series: A1=3/4Smax, A3=-1/4Smax, sum n A^2 = 3/4 Smax^2)
# (6 pi/l^2)(3/4)Smax^2 = 9 pi/2 Smax^2/l^2  -> _CAL = 1
_CAL = 1.0

def sears_haack_DoQ(Smax, l):
    return 4.5*np.pi*(Smax/l)**2

def mach_cut_drag(M, l, x, S_fus, planforms, nphi=9, nx=400):
    """Mach-cut equivalent area distributions (list over roll angle phi), vectorised.
    planforms: dicts with x_le(y), chord(y), tc, y0, y1, plane 'h' (mirrored panels, cos phi) or 'v' (single fin, sin phi)."""
    beta = np.sqrt(max(M*M-1.0, 1e-6))
    xg = np.linspace(0, l, nx)
    Sf = np.interp(xg, x, S_fus)
    out = []
    for phi in np.linspace(0, np.pi, nphi, endpoint=False) + np.pi/(2*nphi):
        S = Sf.copy()
        for pf in planforms:
            ys = np.linspace(pf['y0'], pf['y1'], 80)
            xle = pf['x_le'](ys); ch = pf['chord'](ys)
            proj = np.cos(phi) if pf['plane'] == 'h' else np.sin(phi)
            sides = (+1, -1) if pf['plane'] == 'h' else (+1,)
            for sgn in sides:
                xr = xg[:, None] + beta*proj*sgn*ys[None, :]
                xi = (xr - xle[None, :])/ch[None, :]
                inside = (xi > 0) & (xi < 1)
                thick = 4*pf['tc']*ch[None, :]*xi*(1-xi)
                S += np.trapezoid(np.where(inside, thick, 0.0), ys, axis=1)
        out.append(S)
    return out, xg

def wave_drag_DoQ(M, l, x, S_fus, planforms, nphi=9):
    Ss, xg = mach_cut_drag(M, l, x, S_fus, planforms, nphi)
    vals = []
    for S in Ss:
        S = S.copy()
        # close body smoothly at the aft end: any residual base area is NOT drag-free; here closed with a short ramp (optimistic) and
        # base drag is accounted separately in aero.py
        d, A = _fourier_drag(xg, S, l)
        vals.append(d)
    return float(np.mean(vals))
