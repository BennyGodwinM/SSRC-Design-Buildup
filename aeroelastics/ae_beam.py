"""Free-free fuselage beam (Euler-Bernoulli FE, lumped component masses from ssrc.mass.components) and the SAS-servo-structure loop.

EI(x) = E_q pi r(x)^3 t_eff  (thin tube, quasi-isotropic CFRP E_q = 45 GPa, t_eff ASSUMED 1.0 mm = outer skin + integrated duct/tank shell, MR1).
Gyro at the avionics bay, canard force at the canard quarter chord.  Mode shapes mass-normalised, rigid-body modes removed.
"""
import numpy as np, scipy.linalg as sla
from ae_cases import *
from ssrc.mass import components

def beam(t_eff=1.0e-3, E_q=45e9, fuel_frac=0.6, nel=56, shell_mass_scale=1.0, zeta=0.01):
    L = d.L; xs = np.linspace(0, L, nel+1); h = L/nel
    rows = components(d, fuel_frac=fuel_frac)
    mtot = sum(r[1] for r in rows)
    r_ = np.interp(xs, d.x, d.r); r_e = 0.5*(r_[:-1]+r_[1:])
    EI = E_q*np.pi*r_e**3*t_eff
    n = 2*(nel+1); K = np.zeros((n, n)); M = np.zeros((n, n))
    # distribute: shell+duct+fasteners as line mass ~ r(x); wing/fin/canard/engine/servos/avionics etc as lumps at their x
    dist_names = ("Fuselage shell", "Inlet duct", "Fasteners", "Fuel system", "Contingency")
    line = np.zeros(nel)
    lumps = []
    for nm, m, x, z in rows:
        if nm.startswith(dist_names): line += m*r_e/np.sum(r_e)
        elif nm.startswith("Fuel"): 
            xf = np.linspace(0.30, 0.55, 6)*L; lumps += [(m/6, x_) for x_ in xf]
        elif nm.startswith("Engine (dry"):
            xe = np.linspace(d.x_eng_face, d.x_eng_face+d.engine.length, 8); lumps += [(m/8, x_) for x_ in xe]
        else: lumps.append((m, x))
    for e in range(nel):
        l = h; ke = EI[e]/l**3*np.array([[12, 6*l, -12, 6*l], [6*l, 4*l*l, -6*l, 2*l*l], [-12, -6*l, 12, -6*l], [6*l, 2*l*l, -6*l, 4*l*l]])
        me = line[e]/420*np.array([[156, 22*l, 54, -13*l], [22*l, 4*l*l, 13*l, -3*l*l], [54, 13*l, 156, -22*l], [-13*l, -3*l*l, -22*l, 4*l*l]])
        idx = [2*e, 2*e+1, 2*e+2, 2*e+3]
        K[np.ix_(idx, idx)] += ke; M[np.ix_(idx, idx)] += me
    def shape(x):
        e = min(int(x/h), nel-1); s = (x-e*h)/h
        N = np.array([1-3*s*s+2*s**3, h*(s-2*s*s+s**3), 3*s*s-2*s**3, h*(-s*s+s**3)])
        dN = np.array([(-6*s+6*s*s)/h, (1-4*s+3*s*s), (6*s-6*s*s)/h, (-2*s+3*s*s)])
        idx = [2*e, 2*e+1, 2*e+2, 2*e+3]; return idx, N, dN
    for m, x in lumps:
        idx, N, dN = shape(x); M[np.ix_(idx, idx)] += m*np.outer(N, N)
    w, V = sla.eigh(K, M)
    keep = w > 1e2                                  # drop rigid-body modes (w ~ 0)
    f = np.sqrt(w[keep])/(2*np.pi); Vm = V[:, keep]
    def phi(i, x): idx, N, _ = shape(x); return float(N@Vm[idx, i])
    def dphi(i, x): idx, _, dN = shape(x); return float(dN@Vm[idx, i])
    return dict(f=f, phi=phi, dphi=dphi, mass=mtot, L=L, EI=EI, xs=xs, Vm=Vm, shape=shape, zeta=zeta)

def sas_loop(B, Kq, wa=150.0, delay=0.015, notch=None, x_gyro=None, x_can=None, Fd_per_rad=None, Md=766.8, n_flex=3, zeta=None, extra_lag=None):
    """Open-loop L(jw) = Kq * Servo * [notch] * (rigid + flex) * j w-weighted plant, from canard deflection (rad) to gyro rate (rad/s).
    Rigid part: Md/(s) ~ pitch acceleration per rad / s  (above the short period); flex: phi(x_c) phi'(x_g) F_d s /(s^2+2 z w s + w^2) per mass-normalised mode.
    F_d: normal force per rad of canard deflection [N/rad]."""
    x_gyro = 0.17*B["L"] if x_gyro is None else x_gyro; x_can = 0.62+0.25*S["canard"][0]["cr"] if x_can is None else x_can
    zeta = B["zeta"] if zeta is None else zeta
    w = 2*np.pi*np.logspace(0, 2.7, 4000); s = 1j*w
    servo = wa**2/(s**2+2*0.7*wa*s+wa**2)*np.exp(-s*delay)
    G = Md/s
    for i in range(min(n_flex, len(B["f"]))):
        wi = 2*np.pi*B["f"][i]
        G = G + B["phi"](i, x_can)*B["dphi"](i, x_gyro)*Fd_per_rad*s/(s**2+2*zeta*wi*s+wi**2)
    N = 1.0
    if notch is not None:
        wn, zn, zd = 2*np.pi*notch[0], notch[1], notch[2]; N = (s**2+2*zn*wn*s+wn**2)/(s**2+2*zd*wn*s+wn**2)
    if extra_lag is not None: N = N*extra_lag/(s+extra_lag)       # first-order roll-off at extra_lag rad/s
    L = Kq*servo*N*G
    return w, L

def margins(w, L, f_mode_hz, band=0.25):
    """gain at the flexible-mode peak and distance to the -1 point: min |1+L| near the mode band and peak |L|"""
    sel = (w/(2*np.pi) > f_mode_hz*(1-band)) & (w/(2*np.pi) < f_mode_hz*(1+band))
    return dict(peak_gain=float(np.max(np.abs(L[sel]))), min_1pL=float(np.min(np.abs(1+L))), peak_gain_dB=float(20*np.log10(np.max(np.abs(L[sel])))))
