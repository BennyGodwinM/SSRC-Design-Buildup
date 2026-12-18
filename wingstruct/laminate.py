"""Classical laminate theory + ply failure indices. Plane-stress, symmetric laminates, angles in degrees (0 = spanwise)."""
import numpy as np

def Qmat(m):
    E1, E2, G12, n12 = m["E1"], m["E2"], m["G12"], m["nu12"]; n21 = n12*E2/E1; d = 1-n12*n21
    return np.array([[E1/d, n12*E2/d, 0], [n12*E2/d, E2/d, 0], [0, 0, G12]])

def T(th):  # stress transformation global->ply
    c, s = np.cos(np.radians(th)), np.sin(np.radians(th))
    return np.array([[c*c, s*s, 2*c*s], [s*s, c*c, -2*c*s], [-c*s, c*s, c*c-s*s]])

def Qbar(Q, th):
    Ti = np.linalg.inv(T(th)); R = np.diag([1, 1, 2.0])
    return Ti @ Q @ R @ T(th) @ np.linalg.inv(R)

class Laminate:
    def __init__(self, mat, angles, name=""):
        self.m, self.angles, self.name = mat, list(angles), name
        self.t = len(angles)*mat["t_ply"]; Q = Qmat(mat)
        self.A = sum(Qbar(Q, a)*mat["t_ply"] for a in angles)
        self.Qeq = self.A/self.t                    # membrane-equivalent plane-stress stiffness
        S = np.linalg.inv(self.Qeq)
        self.E1 = 1/S[0, 0]; self.E2 = 1/S[1, 1]; self.G12 = 1/S[2, 2]; self.nu12 = -S[0, 1]/S[0, 0]
        self.rho_area = self.t*mat["rho"]; self.Q = Q
    def ply_fi(self, sig):
        """sig = [s11,s22,t12] laminate-axes smeared stress (Pa). Returns per-ply (max-stress and Tsai-Wu-ish Hashin) failure indices; worst."""
        eps = np.linalg.solve(self.Qeq, np.asarray(sig, float))   # midplane strain (membrane-dominated)
        kd = self.m["knock_down"]; Xt, Xc, Yt, Yc, S = [self.m[k]*kd for k in ("Xt", "Xc", "Yt", "Yc", "S")]
        worst = 0.0; det = []
        for a in sorted(set(self.angles)):
            s = self.ply_stress(a, eps)
            s1, s2, t = s
            fi_f = (s1/Xt if s1 >= 0 else -s1/Xc)
            fi_m = (s2/Yt if s2 >= 0 else -s2/Yc)
            fi_h = np.sqrt(max((s2/Yt)**2 if s2 >= 0 else (s2/Yc)**2, 0)+(t/S)**2)
            fi = max(fi_f, fi_m*0.0+fi_h)   # fibre or matrix/shear (Hashin-like, interaction in matrix mode)
            det.append((a, float(fi_f), float(fi_h))); worst = max(worst, fi)
        return float(worst), det
    def ply_stress(self, a, eps):
        # strain in laminate axes -> ply axes -> ply stress
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
        Te = np.array([[c*c, s*s, c*s], [s*s, c*c, -c*s], [-2*c*s, 2*c*s, c*c-s*s]])
        return self.Q @ (Te @ eps)

def shear_buckle_check(lam, a, b):
    """Simply-supported orthotropic panel shear buckling, ks ~ 5.35+4(a/b<=1 ->) conservative isotropic-equivalent; returns N_xy_cr [N/m]."""
    E = lam.E1; nu = 0.3; D = E*lam.t**3/(12*(1-nu**2))*0.6  # 0.6: +-45-heavy laminate bending reduction (ASSUMED)
    ar = max(a, b)/min(a, b); ks = 5.35+4.0/ar**2
    return ks*np.pi**2*D/min(a, b)**2
