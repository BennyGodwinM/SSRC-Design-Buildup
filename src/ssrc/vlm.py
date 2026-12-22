"""Minimal planar vortex-lattice method (horseshoe vortices, Prandtl-Glauert scaling) used for canard-wing interference (Rev E).
Method: Katz & Plotkin, Low-Speed Aerodynamics, Ch. 12 (horseshoe VLM, control points at 3/4 chord, bound vortex at 1/4 chord).
Compressibility by Prandtl-Glauert affine transform (y,z scaled by beta): valid for subsonic M only (M<0.85); NOT used supersonically.
Surfaces: dict(x_le_root, cr, ct, semi, sweep_le [rad], incidence [rad]); symmetric about y=0, all in the z=0 plane."""
import numpy as np

def _hs(P, A, B):
    """Velocity at P induced by a finite vortex segment A->B of unit circulation (Biot-Savart)."""
    r1 = P-A; r2 = P-B; c = np.cross(r1, r2); cn = np.dot(c, c)
    n1 = np.linalg.norm(r1); n2 = np.linalg.norm(r2)
    if cn < 1e-12 or n1 < 1e-9 or n2 < 1e-9: return np.zeros(3)
    r0 = B-A
    return c/(4*np.pi*cn)*np.dot(r0, r1/n1-r2/n2)

def horseshoe(P, A, B, xw=1e3):
    Ai = A+np.array([xw, 0, 0]); Bi = B+np.array([xw, 0, 0])
    return _hs(P, Ai, A)+_hs(P, A, B)+_hs(P, B, Bi)

CORE = 0.006  # core radius [m] ~ 1/3 of panel width

def _seg(P, A, B):
    r1 = P-A; r2 = P-B; c = np.cross(r1, r2); cn = np.sum(c*c, axis=-1); n1 = np.linalg.norm(r1, axis=-1); n2 = np.linalg.norm(r2, axis=-1)
    r0 = B-A; dot = np.sum(r0*(r1/np.maximum(n1, 1e-12)[..., None]-r2/np.maximum(n2, 1e-12)[..., None]), axis=-1)
    r0n2 = np.sum(r0*r0, axis=-1)
    f = dot/(4*np.pi*(cn+CORE*CORE*r0n2+1e-14))      # regularised (Vatistas-type) core removes the near-singular coplanar-wake behaviour
    return c*f[..., None]

def _hs_matrix(CP, AA, BB, xw=1e3):
    """z-velocity at control points CP (n,3) from horseshoes (A_j,B_j) -> (n,n)"""
    P = CP[:, None, :]; A = AA[None, :, :]; B = BB[None, :, :]; sh = np.array([xw, 0, 0])
    v = _seg(P, A+sh, A)+_seg(P, A, B)+_seg(P, B, B+sh)
    return v[..., 2]

def panels(s, nc=4, ny=10, beta=1.0):
    """Both half-wings; returns list of (A,B,cp,area,surface_index) in Prandtl-Glauert space (y scaled by beta)."""
    out = []; semi = s["semi"]; cr, ct = s["cr"], s["ct"]; tn = np.tan(s["sweep_le"])
    ys = semi*0.5*(1-np.cos(np.linspace(0, np.pi, ny+1)))        # cosine spacing toward tip
    for sign in (1, -1):
        for j in range(ny):
            y0, y1 = ys[j], ys[j+1]
            def le(y): return s["x_le"]+tn*y
            def ch(y): return cr+(ct-cr)*y/semi
            for i in range(nc):
                f0, f1 = i/nc, (i+1)/nc
                xa = lambda y: le(y)+ch(y)*(f0+0.25*(f1-f0)); xc = lambda y: le(y)+ch(y)*(f0+0.75*(f1-f0))
                zz = s.get("z_le", 0.0)*beta
                A = np.array([xa(y0), sign*y0*beta, zz]); B = np.array([xa(y1), sign*y1*beta, zz])
                if sign < 0: A, B = B, A      # keep circulation sense consistent (left-to-right)
                ym = 0.5*(y0+y1); cp = np.array([xc(ym), sign*ym*beta, zz])
                area = 0.5*(ch(y0)+ch(y1))*(y1-y0)/nc
                out.append((A, B, cp, area))
    return out

_CACHE = {}
def solve(surfs, M, alpha_c=0.0, nc=4, ny=10, c_ref=None, x_ref=0.0):
    key = (tuple(tuple(sorted((k, round(float(v), 6)) for k, v in s.items() if isinstance(v, (int, float, np.floating)))) for s in surfs), round(M, 3), alpha_c, nc, ny, round(x_ref, 4))
    if key not in _CACHE: _CACHE[key] = _solve(surfs, M, alpha_c, nc, ny, c_ref, x_ref)
    return _CACHE[key]

def _solve(surfs, M, alpha_c=0.0, nc=4, ny=10, c_ref=None, x_ref=0.0):
    """Unit angle of attack alpha plus per-surface incidence offsets. Returns per-surface CL (on its own area), total CL and Cm about x_ref (nose-up +)."""
    beta = np.sqrt(1-M*M) if M < 1 else 1.0
    allp = []; idx = []
    for k, s in enumerate(surfs):
        for p in panels(s, nc, ny, beta): allp.append(p); idx.append(k)
    n = len(allp); rhs = np.zeros(n)
    CP = np.array([p[2] for p in allp]); AA = np.array([p[0] for p in allp]); BB = np.array([p[1] for p in allp])
    Amat = _hs_matrix(CP, AA, BB)
    for i in range(n):
        rhs[i] = -(alpha_c+surfs[idx[i]].get("incidence", 0.0))         # normal-wash needed to cancel V*(alpha+inc), V=1
    G = np.linalg.solve(Amat, rhs)
    # forces (V=1, rho=1): lift per panel = G*dy_true ; true span element = (B_y-A_y)/beta
    Ls = np.zeros(len(surfs)); Ms = np.zeros(len(surfs)); Mom = 0.0; Lt = 0.0
    for g, (A, B, cp, ar), k in zip(G, allp, idx):
        dL = g*(B[1]-A[1])/beta**2     # Rev F fix: was /beta; Prandtl-Glauert needs a further 1/beta (CL_a rose with M for Helmbold, fell here: AR4 rect. 0.58 of Helmbold at M0.8, now 0.97)
        Ls[k] += dL; Lt += dL; Mom += dL*(0.5*(A[0]+B[0])-x_ref); Ms[k] += dL*0.5*(A[0]+B[0])    # moment of lift about x_ref, nose-up positive for lift ahead of ref
    out = dict(L_surf=Ls, L=Lt, M_nose_up=Mom, x_cp=Ms/Ls)
    return out

def _interf_one(wing, canard, M, nc, ny):
    w0 = solve([wing], M, 1.0, nc, ny); c0 = solve([canard], M, 1.0, nc, ny); both = solve([wing, canard], M, 1.0, nc, ny)
    return dict(eta_w=both["L_surf"][0]/w0["L_surf"][0], eta_c=both["L_surf"][1]/c0["L_surf"][0], dx_w=both["x_cp"][0]-w0["x_cp"][0],
                CLa_w_alone=w0["L_surf"][0], CLa_c_alone=c0["L_surf"][0])

def interference(wing, canard, M, x_ref, S_ref, c_ref, nc=8, nys=(16, 20, 24, 28), cores=(0.010, 0.015)):
    """Wing/canard interference factors as the MEDIAN over an ensemble of meshes and core radii (a planar coplanar wake is ill-conditioned when panel edges
    line up with the canard's trailing vortices, so a single mesh is noisy). eta_w = wing lift in the canard's wake / wing alone; eta_c same for the canard (upwash);
    dx_w = shift [m] of the wing centre of pressure. Spread (min,max) is returned for the uncertainty statement."""
    global CORE
    rs = []; old = CORE
    try:
        for c in cores:
            CORE = c; _CACHE.clear()
            for ny in nys: rs.append(_interf_one(wing, canard, M, nc, ny))
    finally: CORE = old; _CACHE.clear()
    g = lambda k: np.array([float(r[k]) for r in rs])
    out = {k: float(np.median(g(k))) for k in ("eta_w", "eta_c", "dx_w")}
    out.update(eta_w_min=float(g("eta_w").min()), eta_w_max=float(g("eta_w").max()), n_meshes=len(rs), CLa_w_alone=float(2*np.median(g("CLa_w_alone"))/S_ref), CLa_c_alone=float(2*np.median(g("CLa_c_alone"))/S_ref))
    return out
