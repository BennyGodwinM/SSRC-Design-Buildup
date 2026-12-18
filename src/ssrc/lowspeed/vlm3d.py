"""Low-speed 3-D vortex-lattice model for Rev E (canard-delta) with ground effect, finite alpha and canard deflection.
Method: Katz & Plotkin, Low-Speed Aerodynamics, 2nd ed., Ch. 12 (horseshoe VLM, 3/4-chord control points), ground effect by method of images
(Katz & Plotkin Sec. 12.? / Ch. 6: mirror lattice with reversed circulation about a plane z_w = -h). Solved in WIND axes: the body is rotated by alpha about the CG,
trailing legs run along +x_wind (flat wake), ground plane at z_w = -h_cg. Incompressible (M=0.2-0.3, use Prandtl-Glauert factor beta applied to y,z as in ssrc.vlm).
The lattice is planar per surface (thickness ignored); fuselage lift is NOT modelled (wing-through-body lattice)."""
import numpy as np

CORE = 0.008
def _seg(P, A, B):
    r1 = P-A; r2 = P-B; c = np.cross(r1, r2); cn = np.sum(c*c, -1); n1 = np.linalg.norm(r1, axis=-1); n2 = np.linalg.norm(r2, axis=-1)
    r0 = B-A; dot = np.sum(r0*(r1/np.maximum(n1, 1e-12)[..., None]-r2/np.maximum(n2, 1e-12)[..., None]), -1)
    return c*(dot/(4*np.pi*(cn+CORE**2*np.sum(r0*r0, -1)+1e-14)))[..., None]

def _hs(P, A, B, e, xw=60.0):
    s = xw*e
    return _seg(P, A+s, A)+_seg(P, A, B)+_seg(P, B, B+s)

def lattice(s, nc, ny, beta, z0=0.0, incid=0.0, x_hinge=None, hinge_frac=None):
    """Panels of one surface in body axes. s: dict(x_le, cr, ct, semi, sweep_le [rad]). Returns A,B (bound vortex ends), CP, normal, area, span element."""
    semi = s["semi"]; tn = np.tan(s["sweep_le"]); ys = semi*0.5*(1-np.cos(np.linspace(0, np.pi, ny+1)))
    A = []; B = []; C = []; Nn = []; Ar = []
    for sign in (1, -1):
        for j in range(ny):
            y0, y1 = ys[j], ys[j+1]; ch = lambda y: s["cr"]+(s["ct"]-s["cr"])*y/semi
            for i in range(nc):
                f0, f1 = i/nc, (i+1)/nc
                xa = lambda y: s["x_le"]+tn*y+ch(y)*(f0+.25*(f1-f0)); xc = lambda y: s["x_le"]+tn*y+ch(y)*(f0+.75*(f1-f0))
                a = np.array([xa(y0), sign*y0*beta, z0]); b = np.array([xa(y1), sign*y1*beta, z0])
                if sign < 0: a, b = b, a
                ym = .5*(y0+y1); A.append(a); B.append(b); C.append([xc(ym), sign*ym*beta, z0]); Nn.append([0, 0, 1.0]); Ar.append(.5*(ch(y0)+ch(y1))*(y1-y0)/nc)
    return np.array(A), np.array(B), np.array(C), np.array(Nn), np.array(Ar)

def rot(alpha):  # body -> wind (alpha about +y, nose-up positive): wind x along V
    c, s = np.cos(alpha), np.sin(alpha); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def solve(surfs, alpha, h=None, M=0.2, x_cg=0.0, nc=6, ny=14, S_ref=0.25, c_ref=0.4835):
    """surfs: list of dict with x_le,cr,ct,semi,sweep_le and optional 'incid' (rad, TE-down = positive lift), 'z0'. alpha [rad]. h: CG height above ground [m] (None = free air).
    Returns CL, CDi (Trefftz-free: from near-field sum with trailing legs, i.e. induced drag by Kutta-Joukowski), Cm about x_cg (nose-up +), per-surface CL on S_ref."""
    beta = np.sqrt(1-M*M); R = rot(alpha)
    L = []; idx = []
    for k, s in enumerate(surfs):
        A, B, C, N, Ar = lattice(s, nc, ny, beta, s.get("z0", 0.0))
        # surface incidence about its own root LE (pitch up positive: TE moves down) -> rotate panel normal and keep CP (small-angle)
        inc = s.get("incid", 0.0)
        Nn = np.array([[np.sin(inc), 0, np.cos(inc)]])*np.ones((len(N), 1))  # x is AFT in body axes: positive incidence = TE down
        for arr in (A, B, C): arr[:, 0] -= x_cg
        Aw = A@R.T; Bw = B@R.T; Cw = C@R.T; Nw = Nn@R.T
        L.append((Aw, Bw, Cw, Nw, Ar, A, B)); idx += [k]*len(A)
    Aw = np.vstack([l[0] for l in L]); Bw = np.vstack([l[1] for l in L]); Cw = np.vstack([l[2] for l in L]); Nw = np.vstack([l[3] for l in L]); Ar = np.concatenate([l[4] for l in L])
    ex = np.array([1.0, 0, 0]); P = Cw[:, None, :]
    V = _hs(P, Aw[None], Bw[None], ex)
    if h is not None:   # image lattice below ground plane z_w = -h (cg at origin): mirror z -> -2h - z, reverse circulation
        def mir(X): X = X.copy(); X[:, 2] = -2*h-X[:, 2]; return X
        Am, Bm = mir(Aw), mir(Bw)
        V = V-_hs(P, Am[None], Bm[None], ex)   # mirrored vortex with swapped ends already reverses orientation; explicit minus gives opposite circulation
    Amat = np.einsum("ijk,ik->ij", V, Nw)
    rhs = -Nw@np.array([1.0, 0, 0])
    G = np.linalg.solve(Amat, rhs)
    # forces: Kutta-Joukowski on bound segments with local velocity (freestream + induced by all, incl. trailing legs): use segment midpoints
    Mid = 0.5*(Aw+Bw); Pm = Mid[:, None, :]
    Vind = _hs(Pm, Aw[None], Bw[None], ex); 
    if h is not None: Vind = Vind-_hs(Pm, Am[None], Bm[None], ex)
    Vloc = np.array([1.0, 0, 0])+np.einsum("ijk,j->ik", Vind, G)
    dl = (Bw-Aw); F = G[:, None]*np.cross(Vloc, dl)       # per unit q: force = rho*G*(V x dl); with rho=1,V=1 -> divide by 0.5 S
    F[:, 1] /= 1.0
    # true spanwise length restore (y scaled by beta): lift scales by 1/beta in y -> divide the y component of dl by beta before cross
    dl2 = dl.copy(); dl2[:, 1] /= beta; F = G[:, None]*np.cross(Vloc, dl2)
    qS = 0.5*S_ref
    Lw = -F[:, 2]*0+F[:, 2]       # wind-axis z force = lift
    Dw = F[:, 0]
    CL = Lw.sum()/qS; CDi = Dw.sum()/qS
    # moment about CG in body axes: convert force to body axes
    Fb = F@R   # wind->body (R orthonormal: v_body = v_wind @ R)
    Mid_b = np.vstack([0.5*(l[5]+l[6]) for l in L])
    my = Mid_b[:, 2]*Fb[:, 0]-Mid_b[:, 0]*Fb[:, 2]       # M_y = z*Fx - x*Fz (nose-up positive)
    Cm = my.sum()/(qS*c_ref)
    CLs = [Lw[np.array(idx) == k].sum()/qS for k in range(len(surfs))]
    return dict(CL=float(CL), CDi=float(CDi), Cm=float(Cm), CL_surf=[float(x) for x in CLs])
