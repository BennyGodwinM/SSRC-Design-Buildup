"""Generic loop-analysis tools for the SAS design (state-space, single loop broken at an actuator command with all other loops closed).
GM lower/upper = stable range of a loop-gain multiplier k around 1 (eigenvalue scan + bisection; valid for open-loop-unstable plants where
classical Bode GM is ambiguous); PM = angular distance of the Nyquist curve from -1 at gain crossovers; Ms/Mt = peak sensitivities.
Sources: Skogestad & Postlethwaite, Multivariable Feedback Control, 2nd ed. (2005) Ch. 2, 9; Stevens, Lewis & Johnson, Aircraft Control and Simulation, 3rd ed. (2016) Ch. 5."""
import numpy as np

KGRID = np.logspace(-2, 2, 81)

def pade(tau):
    """2nd-order Pade approximation of a pure delay tau: (1 - s t/2 + s^2 t^2/12)/(1 + s t/2 + s^2 t^2/12) = 1 + (-2 a1 s)/(s^2 + a1 s + a0)."""
    t = tau; a1 = 6/t; a0 = 12/(t*t)
    return np.array([[0, 1.0], [-a0, -a1]]), np.array([[0.0], [1.0]]), np.array([[0.0, -2*a1]]), np.array([[1.0]])

def notch(w0, zn=0.08, zd=0.7):
    """structural notch (s^2 + 2 zn w0 s + w0^2)/(s^2 + 2 zd w0 s + w0^2); depth 20 log10(zn/zd) dB at w0"""
    A = np.array([[0, 1.0], [-w0*w0, -2*zd*w0]]); B = np.array([[0.0], [1.0]]); C = np.array([[0.0, 2*(zn-zd)*w0]]); return A, B, C, np.array([[1.0]])

def series(s1, s2):
    """series(s1 -> s2) of (A,B,C,D) tuples"""
    A1, B1, C1, D1 = s1; A2, B2, C2, D2 = s2; n1, n2 = A1.shape[0], A2.shape[0]
    A = np.block([[A1, np.zeros((n1, n2))], [B2@C1, A2]]); B = np.vstack([B1, B2@D1]); C = np.hstack([D2@C1, C2]); D = D2@D1
    return A, B, C, D

def act2(wa, zeta=0.7):
    A = np.array([[0, 1.0], [-wa*wa, -2*zeta*wa]]); return A, np.array([[0.0], [wa*wa]]), np.array([[1.0, 0.0]]), np.zeros((1, 1))

def lag1(w):
    return np.array([[-w]]), np.array([[w]]), np.array([[1.0]]), np.zeros((1, 1))

def lag2(w, z=0.7):
    return act2(w, z)

def stable(A, tol=1e-9): return bool(np.all(np.linalg.eigvals(A).real < -tol))

def _scan(A, B, K, j, ks, others=None):
    """closed-loop eigenvalues with loop j gain scaled by each k (others unity); B (n,m), K (m,n)"""
    n = A.shape[0]; Bj = B[:, j:j+1]; Kj = K[j:j+1, :]
    Ao = A.copy()
    for i in range(B.shape[1]):
        if i != j: Ao = Ao-B[:, i:i+1]@K[i:i+1, :]
    stack = Ao[None, :, :]-ks[:, None, None]*(Bj@Kj)[None, :, :]
    return np.linalg.eigvals(stack).real.max(axis=1), Ao

def gain_range(A, B, K, j=0):
    ks = KGRID; mx, Ao = _scan(A, B, K, j, ks); ok = mx < -1e-9
    i0 = int(np.argmin(abs(ks-1.0)))
    if not ok[i0]: return 0.0, 0.0
    lo = i0
    while lo > 0 and ok[lo-1]: lo -= 1
    hi = i0
    while hi < len(ks)-1 and ok[hi+1]: hi += 1
    def refine(a, b):    # a stable, b unstable
        for _ in range(16):
            c = 0.5*(a+b); mxc, _ = _scan(A, B, K, j, np.array([c])); 
            if mxc[0] < -1e-9: a = c
            else: b = c
        return a
    kmin = 0.0 if lo == 0 else refine(ks[lo], ks[lo-1]); kmax = np.inf if hi == len(ks)-1 else refine(ks[hi], ks[hi+1])
    return float(kmin), float(kmax)

def loop_L(A, B, K, j, w):
    n = A.shape[0]; Ao = A.copy()
    for i in range(B.shape[1]):
        if i != j: Ao = Ao-B[:, i:i+1]@K[i:i+1, :]
    I = np.eye(n); out = np.empty(len(w), complex)
    for i, ww in enumerate(w): out[i] = (K[j:j+1, :]@np.linalg.solve(1j*ww*I-Ao, B[:, j:j+1]))[0, 0]
    return out

def margins(A, B, K, j=0, w=None):
    """GM_dn_dB (gain reduction), GM_up_dB (gain increase), PM_deg, Ms, Mt, wc (rad/s)"""
    w = np.logspace(-1, 3.3, 600) if w is None else w
    kmin, kmax = gain_range(A, B, K, j)
    L = loop_L(A, B, K, j, w); S = 1/np.abs(1+L); T = np.abs(L)/np.abs(1+L)
    mag = np.abs(L); idx = np.where((mag[:-1]-1)*(mag[1:]-1) < 0)[0]; pms = []; wcs = []
    for i in idx:
        ang = np.angle(L[i]); pms.append(abs(np.degrees(np.angle(np.exp(1j*(ang+np.pi)))))); wcs.append(w[i])
    stab = kmax > 1.0 and kmin < 1.0
    gm_dn = (-20*np.log10(kmin) if kmin > 0 else np.inf) if stab else 0.0; gm_up = (20*np.log10(kmax) if np.isfinite(kmax) else np.inf) if stab else 0.0
    return dict(GM_dn_dB=float(gm_dn), GM_up_dB=float(gm_up), PM_deg=float(min(pms)) if pms else float("inf"), Ms=float(S.max()), Mt=float(T.max()), wc=float(max(wcs)) if wcs else 0.0, stable=bool(stab), kmin=kmin, kmax=kmax)

def mimo_sv(A, B, K, w=None):
    """Multiloop input-margin indicator: min over w of sigma_min(I+L) and sigma_min(I+L^-1) at the plant inputs (guaranteed simultaneous GM/PM, Skogestad Sec. 9.2)."""
    w = np.logspace(-1, 3.3, 400) if w is None else w; n = A.shape[0]; I = np.eye(n); m = B.shape[1]; s1 = []; s2 = []
    for ww in w:
        L = K@np.linalg.solve(1j*ww*I-A, B); s1.append(np.linalg.svd(np.eye(m)+L, compute_uv=False).min()); s2.append(np.linalg.svd(np.eye(m)+np.linalg.inv(L), compute_uv=False).min() if abs(np.linalg.det(L)) > 1e-12 else 1.0)
    a = min(s1); b = min(s2)
    gm = (1/(1+a), 1/(1-a)) if a < 1 else (1/(1+a), np.inf)
    return dict(sigma_min_IL=float(a), sigma_min_ILinv=float(b), mgm_dn_dB=float(20*np.log10(1/(1+a))) if a > 0 else -np.inf, mgm_up_dB=float(20*np.log10(1/(1-a))) if a < 1 else np.inf, mpm_deg=float(2*np.degrees(np.arcsin(min(a, 1)/2))))

def disk_margin_alpha(A, B, K, j=0):
    """Skew-0 disk margin of loop j from S/T peaks: alpha = 1/max|S + (1/2)(T)... use Ms-based bound alpha = 1/Ms (sensitivity disk): GM >= Ms/(Ms-1), PM >= 2 asin(1/(2Ms))"""
    m = margins(A, B, K, j); Ms = m["Ms"]; return dict(GM_Ms_dB=float(20*np.log10(Ms/(Ms-1))) if Ms > 1 else np.inf, PM_Ms_deg=float(2*np.degrees(np.arcsin(1/(2*Ms)))), Ms=Ms)
