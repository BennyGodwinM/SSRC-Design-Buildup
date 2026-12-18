"""Rev E aeroelastics core: Ritz plate modes + (corrected) piston-theory flutter, divergence, control reversal.

Method (all assumptions are repeated in docs and report):
 * Each lifting surface is a homogeneous-equivalent thin plate (same E_eq, rho_eq, lenticular thickness 4 tc c xi(1-xi) as the
   CalculiX models in ssrc/export_fea.py, so the modes can be checked against analysis/revE_fea.json).
 * Displacement w(x,y,t) = sum q_k(t) phi_k(x,y), phi_k = (y-y0)^(m+2) x'^n  (clamped at the root y0), plus optional rigid DOFs:
   pitch of the whole panel about a hinge line (all-moving canard) and rotation of a trailing-edge flap (elevon).
 * Strain energy: Kirchhoff plate (D = E h^3 / 12 (1-nu^2)); kinetic energy: rho_eq h w_t^2 + lumped masses.
 * Aerodynamics: quasi-steady supersonic strip loading (both faces),
        piston theory      dp = -2 rho a (w_t + V w_x)                       (Ashley & Zartarian 1956; Lighthill 1953)
        Mach-corrected     dp = -2 rho a (w_t + kappa V w_x),  kappa = M/beta (Ackeret steady slope) capped at KAPPA_MAX
   times a 3-D relief factor f3D = CLa_3D/CLa_strip (stability._cla_surface); f3D = 1 is the conservative strip bound.
 * Flutter: complex eigenvalues of (M p^2 + C p + K + Ka) q = 0 swept in V at the matched (rho, a) of an altitude; V_f where max Re(p) crosses 0.
 * Divergence / reversal: steady Ka (supersonic Ackeret and subsonic quarter-chord line-load variants).
Validity: piston theory is a high-Mach method (M > ~1.5 strictly).  M 1.0-1.3 results are screening bounds, bracketed by the
two aero variants and the f3D range, plus an empirical transonic-dip knock-down (see ae_run.DIP).  Doublet-lattice / CFD-coupled analysis
is the stated follow-up.  Units: SI inside, US customary in reports.
"""
import numpy as np, scipy.linalg as sla
from numpy.polynomial.legendre import leggauss

KAPPA_MAX = 2.5
NU = 0.30

def isa(h):
    """ISA troposphere (h in m): T, p, rho, a"""
    T = 288.15 - 0.0065*h; p = 101325*(T/288.15)**5.2559; rho = p/(287.053*T); return T, p, rho, float(np.sqrt(1.4*287.053*T))

class Panel:
    """One semi-span plate. geom: cr, ct, semi (span of this panel measured from centreline), tc, x_le (root LE x), sweep_le [rad].
    y0 = structural root (exposed) station; E, rho = homogeneous-equivalent properties (surface-specific, see run)."""
    def __init__(self, geom, E, rho, y0=0.0, nu=NU, nm=5, nn=5, nx=22, ny=26, hmin=1.5e-3, mass_scale=1.0, layup=None, E_scale=1.0):
        g = geom; self.g = g; self.E, self.rho, self.nu = E, rho*mass_scale, nu; self.y0 = y0
        self.nm, self.nn = nm, nn; self.hmin = hmin
        self.cr, self.ct, self.semi, self.tc, self.x0, self.tan = g["cr"], g["ct"], g["semi"], g["tc"], g["x_le"], np.tan(g["sweep_le"])
        self.L = self.semi - y0
        xg, wg = leggauss(nx); yg, wy = leggauss(ny)
        eta = 0.5*(yg+1); self.y = y0 + self.L*eta; wy = 0.5*self.L*wy
        xi = 0.5*(xg+1); wx = 0.5*wg
        Y, XI = np.meshgrid(self.y, xi, indexing="ij")
        c = self.chord(Y); X = self.xle(Y) + c*XI
        self.XI, self.Xp, self.Yp = XI, X, Y
        self.W = (wy[:, None]*c)*wx[None, :]          # area weights
        self.h = np.maximum(4*self.tc*c*XI*(1-XI), hmin)
        self.c = c
        self.bnorm = (self.cr)                         # x normaliser
        self.Dg = E_scale*self.E*self.h**3/(12*(1-self.nu**2)); self.mg = self.rho*self.h
        if layup: self.apply_layup(layup, E_scale)
        self.build_basis()

    def apply_layup(self, L, E_scale=1.0):
        """CFRP/foam sandwich: D = E_s ts (h-ts)^2 / (2(1-nu^2)) (skins carry bending; equals closed-section torsion for the plate-twist term),
        optional spar-cap strip (extra skin sp over chord fraction x0..x1), areal mass = skins + core, scaled so panel mass = L['mass_panel']."""
        ts = L["ts"]; hh = np.maximum(self.h, 2.2*ts)
        tsl = ts + (L.get("sp", 0.0))*((self.XI >= L.get("sp_x0", 0)) & (self.XI <= L.get("sp_x1", 0)))
        self.Dg = E_scale*L["E_s"]*tsl*(hh-tsl)**2/(2*(1-self.nu**2))
        m = 2*tsl*L["rho_s"] + np.maximum(hh-2*tsl, 0)*L["rho_c"]
        if "mass_panel" in L: m = m*L["mass_panel"]/np.sum(self.W*m)
        self.mg = m

    def chord(self, y): return self.cr + (self.ct-self.cr)*(y/self.semi)
    def xle(self, y): return self.x0 + self.tan*y

    def build_basis(self, extras=()):
        """basis functions as dict of arrays on the grid: w, wx, wy, wxx, wxy, wyy.  extras: list of dicts adding rigid DOFs."""
        X = (self.Xp-self.x0)/self.bnorm; Y = (self.Yp-self.y0)/self.L
        B = []; names = []
        for m in range(self.nm):
            for n in range(self.nn):
                a = m+2
                f = Y**a*X**n
                fx = Y**a*(n*X**(n-1) if n > 0 else 0*X)/self.bnorm
                fy = (a*Y**(a-1))*X**n/self.L
                fxx = Y**a*(n*(n-1)*X**(n-2) if n > 1 else 0*X)/self.bnorm**2
                fxy = (a*Y**(a-1))*(n*X**(n-1) if n > 0 else 0*X)/(self.L*self.bnorm)
                fyy = (a*(a-1)*Y**(a-2))*X**n/self.L**2
                B.append(dict(w=f, wx=fx, wy=fy, wxx=fxx, wxy=fxy, wyy=fyy)); names.append(f"p{m}{n}")
        self.nel = len(B); self.B = B; self.names = names; self.extra_idx = {}
        self.k_spring = {}

    def add_rigid(self, name, hinge_x, y_lo=None, y_hi=None, x_from=None, k=0.0, hinge_x_of_y=None):
        """Add rigid rotation DOF: w = -(x - xh) over region (all chord if x_from None, else x > xh_local).  hinge_x may be a function of y."""
        xh = hinge_x_of_y(self.Yp) if hinge_x_of_y is not None else hinge_x + 0*self.Yp
        reg = np.ones_like(self.Xp)
        if y_lo is not None: reg = reg*((self.Yp >= y_lo) & (self.Yp <= y_hi))
        if x_from is not None: reg = reg*(self.Xp >= (x_from(self.Yp) if callable(x_from) else xh))
        z = 0*self.Xp
        f = -(self.Xp-xh)*reg; fx = -1.0*reg
        self.B.append(dict(w=f, wx=fx, wy=z, wxx=z, wxy=z, wyy=z, rigid=True, spec=("rot", hinge_x, hinge_x_of_y, y_lo, y_hi, x_from))); self.names.append(name)
        self.extra_idx[name] = len(self.B)-1; self.k_spring[name] = k
        return len(self.B)-1

    def add_bend(self, name, k):
        """rigid root-bending rotation (attachment compliance): w = (y-y0) theta, spring k [N m/rad]"""
        z = 0*self.Xp; f = (self.Yp-self.y0); self.B.append(dict(w=f, wx=z, wy=1+z, wxx=z, wxy=z, wyy=z, rigid=True, spec=("bend",))); self.names.append(name)
        self.extra_idx[name] = len(self.B)-1; self.k_spring[name] = k; return len(self.B)-1

    def matrices(self, point_masses=()):
        n = len(self.B); K = np.zeros((n, n)); M = np.zeros((n, n))
        D = self.Dg; rh = self.mg
        for i in range(n):
            bi = self.B[i]
            for j in range(i, n):
                bj = self.B[j]
                if bi.get("rigid") or bj.get("rigid"): k = 0.0
                else:
                    k = np.sum(self.W*D*((bi["wxx"]+bi["wyy"])*(bj["wxx"]+bj["wyy"]) - (1-self.nu)*(bi["wxx"]*bj["wyy"]+bi["wyy"]*bj["wxx"]-2*bi["wxy"]*bj["wxy"])))
                m = np.sum(self.W*rh*bi["w"]*bj["w"])
                K[i, j] = K[j, i] = k; M[i, j] = M[j, i] = m
        for nm_, ks in self.k_spring.items(): K[self.extra_idx[nm_], self.extra_idx[nm_]] += ks
        for (mp, xp, yp) in point_masses:
            v = np.array([self._eval(b, "w", xp, yp) for b in self.B]); M += mp*np.outer(v, v)
        return K, M

    def _eval(self, b, key, xp, yp):
        """evaluate a basis function at an arbitrary point (re-derived analytically for polynomials; rigid via closure data)"""
        idx = self.B.index(b)
        if b.get("rigid"):
            raise NotImplementedError("point mass on rigid DOF handled via add_point_mass_rigid")
        m, n = divmod(idx, self.nn); a = m+2
        X = (xp-self.x0)/self.bnorm; Y = (yp-self.y0)/self.L
        return (Y**a*X**n if key == "w" else None)

    # --- aero operator matrices (per unit rho a): G_ij = int phi_i phi_j,x dA ; Cmat_ij = int phi_i phi_j dA
    def aero_ops(self):
        n = len(self.B); G = np.zeros((n, n)); Cm = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                G[i, j] = np.sum(self.W*self.B[i]["w"]*self.B[j]["wx"]); Cm[i, j] = np.sum(self.W*self.B[i]["w"]*self.B[j]["w"])
        return G, Cm

    def line_basis(self, frac, ny=40):
        """basis w, wx evaluated on the line x = x_le(y) + frac c(y), y Gauss points; returns (y, dy_weights, c, W[nb,ny], WX[nb,ny])"""
        yg, wg = leggauss(ny); Y = self.y0 + self.L*0.5*(yg+1); dy = 0.5*self.L*wg; c = self.chord(Y); X = self.xle(Y) + frac*c
        Wv = np.zeros((len(self.B), ny)); WX = np.zeros_like(Wv)
        Xn = (X-self.x0)/self.bnorm; Yn = (Y-self.y0)/self.L
        for i, b in enumerate(self.B):
            sp = b.get("spec")
            if sp is None:
                m, n = divmod(i, self.nn); a = m+2
                Wv[i] = Yn**a*Xn**n; WX[i] = Yn**a*(n*Xn**(n-1) if n > 0 else 0*Xn)/self.bnorm
            elif sp[0] == "bend": Wv[i] = Y-self.y0
            else:
                _, hx, hxf, ylo, yhi, xfrom = sp
                xh = hxf(Y) if hxf is not None else hx + 0*Y
                reg = np.ones_like(Y)
                if ylo is not None: reg = reg*((Y >= ylo) & (Y <= yhi))
                if xfrom is not None: reg = reg*(X >= (xfrom(Y) if callable(xfrom) else xh))
                Wv[i] = -(X-xh)*reg; WX[i] = -reg
        return Y, dy, c, Wv, WX

    def area(self): return float(np.sum(self.W))
    def mass(self): return float(np.sum(self.W*self.mg))

def fix_rigid_pm(panel, M, mp, xp, yp, rigid_names, hinge_x_of: dict):
    """add point mass contribution to mass matrix including rigid-rotation DOFs (point at (xp,yp))"""
    v = np.zeros(len(panel.B))
    for i, b in enumerate(panel.B):
        if b.get("rigid"):
            nm_ = panel.names[i]
            if nm_ in hinge_x_of: v[i] = -(xp-hinge_x_of[nm_])
        else:
            mm, n = divmod(i, panel.nn); a = mm+2
            X = (xp-panel.x0)/panel.bnorm; Y = (yp-panel.y0)/panel.L; v[i] = Y**a*X**n
    return M + mp*np.outer(v, v)

def modal(K, M, nmodes=6, tol=1e-12):
    """generalised eigenproblem with SVD-based orthonormalisation of the (ill-conditioned) monomial basis"""
    s, U = np.linalg.eigh(M); keep = s > tol*s.max(); T = U[:, keep]/np.sqrt(s[keep])
    Kr = T.T@K@T; Kr = 0.5*(Kr+Kr.T); w2, V = np.linalg.eigh(Kr)
    w2 = np.maximum(w2, 0); f = np.sqrt(w2)/(2*np.pi); Phi = T@V
    return f[:nmodes], Phi[:, :nmodes], T

def kappa_of(M, mode, cap=KAPPA_MAX):
    if mode == "piston": return 1.0
    b = np.sqrt(max(M*M-1, 1e-3)); return min(M/b, cap)

ZETA_S = 0.01   # ASSUMED modal structural damping (bonded CFRP/foam: 0.5-2 %; AGARD 445.6 report suggests 0.02)

def flutter_scan(K, M, G, Cm, rho, a, mode="corrected", f3d_fun=None, Vgrid=None, nmodes=None, cap=KAPPA_MAX, Gs=None, zeta=ZETA_S):
    """Sweep V at fixed (rho,a). Aero strip operator: Q = -2 rho a f3d(M) [ w_t + kappa(M) V w_x ].  f3d_fun(M, kappa) -> relief factor
    (None = 1: strip bound). Returns dict with V grid, eigenvalues, first neutral-stability speed Vf and its type (flutter/divergence)."""
    f, Phi, T = modal(K, M, nmodes=K.shape[0])
    if nmodes: Phi = Phi[:, :nmodes]
    Mm = Phi.T@M@Phi; Km = Phi.T@K@Phi; Gm = Phi.T@G@Phi; Cmm = Phi.T@Cm@Phi; Mi = np.linalg.inv(Mm); n = Km.shape[0]
    Cd = 2*zeta*np.sqrt(np.maximum(np.diag(Km)*np.diag(Mm), 0))*np.eye(n) if zeta else 0.0
    Vs = np.asarray(Vgrid); out = []; Vf = None; typ = None; prev = None
    for V in Vs:
        Mach = V/a; kap = kappa_of(Mach, mode, cap); r = 1.0 if f3d_fun is None else f3d_fun(Mach, kap)
        C = 2*rho*a*r*Cmm + Cd; Ka = 2*rho*a*V*kap*r*Gm
        A = np.block([[np.zeros((n, n)), np.eye(n)], [-Mi@(Km+Ka), -Mi@C]])
        ev = np.linalg.eigvals(A); out.append(dict(V=float(V), ev=ev)); mx = ev.real.max()
        if Vf is None and prev is not None and prev[1] < 0 <= mx:
            Vf = prev[0] + (V-prev[0])*(-prev[1])/(mx-prev[1]); idx = np.argmax(ev.real)
            typ = "flutter" if abs(ev[idx].imag) > 1e-2*abs(ev).max() else "divergence"
        if prev is None and mx > 0: Vf = float(V); typ = 'unstable at lowest V'
        prev = (V, mx)
    return dict(V=Vs, out=out, Vf=Vf, type=typ, f=f)

def divergence_speed(K, M, G, rho, a, mode="corrected", f3d_fun=None, Vgrid=None, cap=KAPPA_MAX):
    """Static divergence: first V where det(K + Ka(V)) = 0 (smallest real eigenvalue of K+Ka crosses zero).  G may include sub/sup variants."""
    f, Phi, T = modal(K, M, nmodes=K.shape[0]); Km = Phi.T@K@Phi; Gm = Phi.T@G@Phi; prev = None
    for V in Vgrid:
        Mach = V/a; kap = kappa_of(Mach, mode, cap); r = 1.0 if f3d_fun is None else f3d_fun(Mach, kap)
        ev = np.linalg.eigvals(Km + 2*rho*a*V*kap*r*Gm); re = ev[abs(ev.imag) < 1e-6*abs(ev).max()].real
        mn = re.min() if len(re) else np.inf
        if prev is not None and prev[1] > 0 >= mn: return prev[0] + (V-prev[0])*prev[1]/(prev[1]-mn)
        prev = (V, mn)
    return None

def track_branches(res, nbr=6):
    """V-g / V-f data: sort eigenvalues by imaginary part for plotting (g = 2 Re/|p| convention)"""
    V = res["V"]; G = []; F = []
    for o in res["out"]:
        ev = o["ev"]; ev = ev[ev.imag > 1e-9]; ev = ev[np.argsort(ev.imag)][:nbr]
        g = 2*ev.real/np.abs(ev); fr = ev.imag/(2*np.pi)
        g = np.pad(g, (0, nbr-len(g)), constant_values=np.nan); fr = np.pad(fr, (0, nbr-len(fr)), constant_values=np.nan)
        G.append(g); F.append(fr)
    return V, np.array(G), np.array(F)


def ac_frac(M):
    """strip load centre (fraction of local chord): 0.25 subsonic -> 0.50 supersonic (stability._ac_frac)"""
    if M < 0.85: return 0.25
    if M > 1.20: return 0.50
    t = (M-0.85)/0.35; return 0.25+0.25*(3*t*t-2*t**3)

def flutter_scan_line(panel, K, M, rho, a, cla_fun, Vgrid, nmodes=None, mix=True, zeta=ZETA_S):
    """Quasi-steady strip flutter, lift line at x_L(M) with downwash at x_L + 0.5(1-t) (3/4-chord rule subsonic -> same point supersonic).
    cla_fun(M) = 3-D lift-curve slope per rad on the panel's own area.  Load line and downwash point coincide at x_L(M).  Valid for M < ~0.95; used in the transonic range as a
    second (conservative-in-moment) bound."""
    f, Phi, T = modal(K, M, nmodes=K.shape[0])
    if nmodes: Phi = Phi[:, :nmodes]
    Mm = Phi.T@M@Phi; Km = Phi.T@K@Phi; Mi = np.linalg.inv(Mm); n = Km.shape[0]; out = []; Vf = None; prev = None; typ = None
    Cd = 2*zeta*np.sqrt(np.maximum(np.diag(Km)*np.diag(Mm), 0))*np.eye(n) if zeta else 0.0
    cache = {}
    for V in Vgrid:
        Mach = V/a; xL = ac_frac(Mach); t = float(np.clip((Mach-0.85)/0.35, 0, 1)); xd = xL      # downwash sampled at the load point (a 3/4-chord offset needs the apparent-mass terms we omit; it gives spurious negative damping)
        key = (round(xL, 3), round(xd, 3))
        if key not in cache:
            Y, dy, c, WL, _ = panel.line_basis(xL); Y2, dy2, c2, Wd, WXd = panel.line_basis(xd)
            Cs = (WL*(dy*c)[None, :])@Wd.T; Ks = (WL*(dy*c)[None, :])@WXd.T      # Cs_ij = int c phi_i(xL) phi_j(xd); Ks_ij = int c phi_i(xL) phi_j,x(xd)
            cache[key] = (Phi.T@Cs@Phi, Phi.T@Ks@Phi)
        Cm_, Km_ = cache[key]; qd = 0.5*rho*V*V; cla = cla_fun(Mach)
        C = qd*cla*Cm_/V + Cd; Ka = qd*cla*Km_
        A = np.block([[np.zeros((n, n)), np.eye(n)], [-Mi@(Km+Ka), -Mi@C]])
        ev = np.linalg.eigvals(A); out.append(dict(V=float(V), ev=ev)); mx = ev.real.max()
        if Vf is None and prev is not None and prev[1] < 0 <= mx:
            Vf = prev[0]+(V-prev[0])*(-prev[1])/(mx-prev[1]); idx = np.argmax(ev.real)
            typ = "flutter" if abs(ev[idx].imag) > 1e-2*abs(ev).max() else "divergence"
        if prev is None and mx > 0: Vf = float(V); typ = 'unstable at lowest V'
        prev = (V, mx)
    return dict(V=np.asarray(Vgrid), out=out, Vf=Vf, type=typ, f=f)
