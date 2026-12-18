"""Static and dynamic stability and control model (parametric, Mach-dependent) for SSRC-1.

Method: component buildup (wing-body-tail) with slender-body (Munk) fuselage terms, Raymer/DATCOM-style trends, supersonic linear theory.
Every coefficient is a function of Mach and the Design object, so any change in params/ssrc1.json re-flows here.
Uncertainty is carried as a dict (nominal, low, high) for the key margins; confidence is LOW-MEDIUM until panel/CFD data (Phase 2b).
Sign convention: body axes, X fwd, Y right, Z down; Cm_alpha<0 stable; Cn_beta>0 stable; Cl_beta<0 stable. Coefficients per rad.
Reference: S = wing area, c = wing MAC, b = wing span.
"""
import numpy as np
from .atmos import isa, G0
from .aero import Aero
from .mass import summary

def _cla_surface(M, ar, sweep_le, taper):
    """Lift-curve slope per rad on the surface's own area (linear theory + subsonic Helmbold-Raymer blend)."""
    if M < 0.85:
        b = np.sqrt(1-M*M)
        return 2*np.pi*ar/(2+np.sqrt(4+(ar*b)**2*(1+np.tan(sweep_le*0.9)**2/b**2)))
    if M < 1.15:
        lo, hi = _cla_surface(0.8, ar, sweep_le, taper), _cla_surface(1.2, ar, sweep_le, taper)
        t = (M-0.85)/0.30; return lo+(hi-lo)*(3*t*t-2*t**3)
    beta = np.sqrt(M*M-1); ab = ar*beta
    sup = 4/beta*(1-1/(2*ab)) if ab > 1 else min(np.pi*ar/2*(1+0.5*(1-ab)), 4/beta)
    mm = beta/max(np.tan(sweep_le), 1e-6)
    if mm < 1.0:     # subsonic leading edge: the supersonic-edge formula above over-predicts. Delta-wing result (Jones/Lomax) CLa = pi AR/(2 E(k)), k^2 = 1-m^2, m = beta/tan(LE sweep),
        from scipy.special import ellipe      # blended into the supersonic-edge value over m = 0.8..1 so CLa is continuous when the edge turns sonic
        dl = float(np.pi*ar/(2*ellipe(1-mm*mm))); w = float(np.clip((mm-0.8)/0.2, 0, 1))
        lo_ = _cla_surface(0.8, ar, sweep_le, taper)      # low-speed swept value: linear theory keeps CLa at least this high through M=1 for low-aspect-ratio swept surfaces
        return max(dl, lo_)*(1-w)+sup*w
    return sup

def _ac_frac(M, sw):
    """Wing aerodynamic centre as fraction of MAC: 0.25 subsonic, ->0.50-0.55 supersonic (flat-plate/delta trend, Mason; Concorde 5.5 % root chord shift)."""
    if M < 0.85: return 0.25
    if M > 1.20: return 0.50
    t = (M-0.85)/0.35; return 0.25+0.25*(3*t*t-2*t**3)

class Stab:
    def __init__(self, d, A=None, mass_state=None):
        self.d = d; self.A = A or Aero(d)
        ms = mass_state or summary(d); self.m = ms["mass"]; self.x_cg = ms["x_cg"]; self.I = (ms["Ixx"], ms["Iyy"], ms["Izz"])
        w, h, v = d.wing, d.htail, d.vtail
        self.S, self.c, self.b = w["area"], w["mac"], w["span"]
        # MAC leading-edge location along x
        ymac = w["semi"]*(1+2*w["taper"])/(3*(1+w["taper"]))
        self.x_mac_le = w["x_le"] + np.tan(w["sweep_le"])*ymac
        ymac_h = h["semi"]*(1+2*h["taper"])/(3*(1+h["taper"]))
        self.x_ac_t_le = h["x_le"] + np.tan(h["sweep_le"])*ymac_h
        self.x_t = self.x_ac_t_le + 0.45*h["mac"]       # tail aerodynamic centre (mid-range)
        ymac_v = v["semi"]*(1+2*v["taper"])/(3*(1+v["taper"]))
        self.x_v = v["x_le"] + np.tan(v["sweep_le"])*ymac_v + 0.40*v["mac"]
        self.z_v = ymac_v
        self.VB = float(np.trapezoid(d.fus_area(), d.x))                           # fuselage volume (external)
        self.A_end = float(d.fus_area()[-1])
        # body lift/Munk: use net-of-engine-flow effect via capture area (inlet normal force ~ A_cap)
        self.A_cap = self.A.A_cap

    def derivs(self, M, h=None):
        d = self.d; w, ht, vt = d.wing, d.htail, d.vtail
        A = self.A; S, c, b = self.S, self.c, self.b
        cla_w = A.CLalpha_wing(M)
        rs = d.r[np.argmin(np.abs(d.x-w["x_le"]))]/w["semi"]
        Kwb = (1+rs)**2*0.7
        CLa_wb = cla_w*Kwb
        x_ac = self.x_mac_le + _ac_frac(M, w["sweep_le"])*c
        # downwash and dynamic pressure ratio at tail
        deda = 0.35 if M < 0.9 else (0.12 if M < 1.2 else 0.05)
        eta = 0.90 if M < 1 else 0.85
        cla_t = _cla_surface(M, ht["ar"], ht["sweep_le"], ht["taper"])
        CLa_t = cla_t*(ht["area"]/S)*eta*(1-deda)
        CLd_t = cla_t*(ht["area"]/S)*eta                      # all-moving: tau = 1
        # fuselage slender-body (Munk) pitching moment: positive (destabilising)
        Cm_B = 2*(self.VB - self.A_end*(d.L - self.x_cg))/(S*c)
        Cm_a = CLa_wb*(self.x_cg-x_ac)/c + Cm_B - CLa_t*(self.x_t-self.x_cg)/c
        CLa = CLa_wb + CLa_t
        SM = -Cm_a/CLa
        Cm_d = -CLd_t*(self.x_t-self.x_cg)/c
        CL_d = CLd_t
        Cm_q = -2*CLa_t*((self.x_t-self.x_cg)/c)**2*(1/1.0) - 0.9*CLa_wb*((self.x_cg-x_ac)/c)**2*0 - 0.6*(self.VB/(S*c))*0.5
        # --- lateral-directional
        cla_v = _cla_surface(M, vt["ar"], vt["sweep_le"], vt["taper"])
        sig = 0.0                                              # sidewash ignored (conservative)
        Cy_b_v = -cla_v*(vt["area"]*d.p["vtail"]["count"]/S)*0.9*(1+sig)
        lv = self.x_v - self.x_cg
        Cn_b_v = -Cy_b_v*lv/b
        Cn_b_B = -2*(self.VB - self.A_end*(d.L-self.x_cg))/(S*b)    # Munk, destabilising (<0)
        Cn_b_w = 0.0
        Cn_b = Cn_b_v + Cn_b_B + Cn_b_w
        Cy_b = Cy_b_v - 2*(self.A_end)/S*0.5
        # dihedral effect: sweep (Cl_beta_Lambda ~ -CL*tan(L)/..), vertical tail height, wing-body position (mid-wing 0)
        CLtrim = self.m*G0/(max(self._q(M, h), 1.0)*S)
        Cl_b = -0.04*CLtrim/0.1*np.tan(w["sweep_le"])*0.25 + Cy_b_v*self.z_v/b - 0.02      # Rev E: sign fixed (fin above CG: Cy_b_v<0 gives NEGATIVE, stabilising Cl_b); earlier revisions had an extra (-1)
        # damping (strip-theory style, low confidence)
        Cl_p = -(cla_w/12)*(1+3*w["taper"])/(1+w["taper"])*0.5
        Cn_r = 2*Cy_b_v*(lv/b)**2 - 0.01      # Rev E: sign fixed (fin yaw damping is NEGATIVE Cn_r; Cy_b_v<0). Earlier revisions had an extra (-1), giving a spurious unstable Dutch roll
        Cl_r = 0.1*CLtrim + 0.0
        Cn_p = -0.05*CLtrim
        # lateral control: differential tail (taileron) + rudder
        Cl_da = -0.5*cla_t*(ht["area"]/S)*(self.x_t-self.x_cg)*0 - 0.5*cla_t*(ht["area"]/S)*(ht["semi"]*0.6/b)*eta
        Cn_dr = -Cy_b_v*lv/b*0.9*0.6/0.9     # rudder 60 % chord effectiveness vs all-moving fin
        tf = d.p.get("tipfins")
        if tf:   # Rev E.4: outboard up/down fin pairs replace the centre fin (params/tipfins.json, fin thread PR #40): side-force slope per fin, rolling arm = height above the wing plane
            Cy_i, Cn_i, Cl_i, Cr_i, Cd_i = 0.0, 0.0, 0.0, 0.0, 0.0
            for f in tf["fins"]:
                hf = f["height_m"]; Af = f["area_m2"]; lam = f["taper"]; crf = f["root_chord_m"]; ar_f = hf*hf/Af
                mac_f = (2/3)*crf*(1+lam+lam*lam)/(1+lam); ym = hf*(1+2*lam)/(3*(1+lam)); x_f = f["x_le_root_m"]+np.tan(np.radians(f["sweep_le_deg"]))*ym+0.40*mac_f; z_f = f["vertical_sign"]*ym
                cy = -_cla_surface(M, ar_f, np.radians(f["sweep_le_deg"]), lam)*(Af/S)*0.9; l_f = x_f-self.x_cg
                Cy_i += cy; Cn_i += -cy*l_f/b; Cl_i += cy*z_f/b; Cr_i += 2*cy*(l_f/b)**2
                if f["role"] == "up": Cd_i += -cy*l_f/b*0.9*0.6/0.9
            Cn_b += Cn_i-Cn_b_v; Cy_b += Cy_i-Cy_b_v; Cl_b += Cl_i-Cy_b_v*self.z_v/b; Cn_r += Cr_i-2*Cy_b_v*(lv/b)**2; Cn_dr = Cd_i; Cn_b_v = Cn_i
        return dict(M=M, CLa_wb=CLa_wb, CLa_t=CLa_t, CLa=CLa, CLd=CL_d, Cm_a=Cm_a, Cm_d=Cm_d, Cm_q=Cm_q, SM=SM, x_ac=x_ac,
                    Cm_B=Cm_B, Cn_b=Cn_b, Cn_b_v=Cn_b_v, Cn_b_B=Cn_b_B, Cy_b=Cy_b, Cl_b=Cl_b, Cl_p=Cl_p, Cn_r=Cn_r, Cl_r=Cl_r, Cn_p=Cn_p,
                    Cl_da=Cl_da, Cn_dr=Cn_dr, CLtrim=CLtrim)

    def _q(self, M, h):
        h = self.A.h if h is None else h
        T, p, rho, a, mu = isa(h); return 0.5*float(rho)*(M*float(a))**2

    def trim(self, M, h=None):
        D = self.derivs(M, h); CLt = D["CLtrim"]
        # [CLa CLd; Cm_a Cm_d][alpha; delta] = [CL; -Cm0]
        Mx = np.array([[D["CLa"], D["CLd"]], [D["Cm_a"], D["Cm_d"]]])
        al, de = np.linalg.solve(Mx, np.array([CLt, 0.0]))
        return np.degrees(al), np.degrees(de), D

    def hinge_moment(self, M, h=None, alpha_t_deg=None):
        """Tail pivot torque per half-surface [N m]; CP shifts 0.25c (subsonic) -> 0.45c (supersonic). Pivot at param fraction of local MAC."""
        ht = self.d.htail; q = self._q(M, h)
        al, de, D = self.trim(M, h)
        a_t = np.radians(alpha_t_deg if alpha_t_deg is not None else abs(de)+abs(al)*0.7)
        cla_t = _cla_surface(M, ht["ar"], ht["sweep_le"], ht["taper"])
        cp = 0.25 if M < 0.85 else (0.45 if M > 1.2 else 0.25+0.20*((M-0.85)/0.35))
        piv = self.d.p["htail"].get("pivot_frac", 0.40)
        return q*(ht["area"]/2)*cla_t*a_t*(cp-piv)*ht["mac"]

def modes(S, M, h=None):
    """6-DOF linearised modes (decoupled long. & lat.) at level trim. Returns dict of eigen-descriptors."""
    d = S.d; D = S.derivs(M, h); q = S._q(M, h)
    T, p, rho, a, mu = isa(S.A.h if h is None else h); V = M*float(a)
    m = S.m; Ixx, Iyy, Izz = S.I; Sref, c, b = S.S, S.c, S.b
    # longitudinal (short-period approximation + phugoid from point mass)
    Mq = q*Sref*c*c/(2*V)*D["Cm_q"]/Iyy; Ma = q*Sref*c/Iyy*D["Cm_a"]
    Za = -q*Sref*D["CLa"]/(m*V)
    A_sp = np.array([[Za, 1.0], [Ma, Mq]])
    ev = np.linalg.eigvals(A_sp)
    wn = np.sqrt(abs(np.linalg.det(A_sp))); zeta = -(ev.real.sum()/2)/wn if wn > 0 else np.nan
    # lateral: states [beta, p, r, phi]
    Yb = q*Sref*D["Cy_b"]/(m*V); Lb = q*Sref*b*D["Cl_b"]/Ixx; Nb = q*Sref*b*D["Cn_b"]/Izz
    Lp = q*Sref*b*b/(2*V)*D["Cl_p"]/Ixx; Np = q*Sref*b*b/(2*V)*D["Cn_p"]/Izz
    Lr = q*Sref*b*b/(2*V)*D["Cl_r"]/Ixx; Nr = q*Sref*b*b/(2*V)*D["Cn_r"]/Izz
    A_lat = np.array([[Yb, 0, -1, G0/V], [Lb, Lp, Lr, 0], [Nb, Np, Nr, 0], [0, 1, 0, 0]])
    el = np.linalg.eigvals(A_lat)
    dr = [e for e in el if abs(e.imag) > 1e-6]
    wd = abs(dr[0]) if dr else np.nan; zd = -dr[0].real/abs(dr[0]) if dr else np.nan
    return dict(M=M, V=V, sp_wn=wn, sp_zeta=zeta, sp_ev=ev, dr_wn=wd, dr_zeta=zd, lat_ev=el, A_lat=A_lat, A_sp=A_sp, Cn_b=D["Cn_b"])

if __name__ == "__main__":
    from .design import Design
    d = Design(); S = Stab(d)
    print("xcg=%.2f  MAC_LE=%.2f  x_t=%.2f  x_v=%.2f  VB=%.3f" % (S.x_cg, S.x_mac_le, S.x_t, S.x_v, S.VB))
    print(" M   SM%   Cm_a  Cn_b    alpha  delta  Hmax_Nm  SP wn  zeta  DR wn zeta")
    for M in (0.2, 0.5, 0.8, 0.95, 1.05, 1.2, 1.3):
        al, de, D = S.trim(M, 0.0 if M < 0.3 else None); md = modes(S, M)
        print("%.2f %5.1f %6.2f %6.2f  %6.2f %6.2f  %6.1f  %6.1f %5.2f %6.1f %5.2f" % (M, 100*D["SM"], D["Cm_a"], D["Cn_b"], al, de, S.hinge_moment(M), md["sp_wn"], md["sp_zeta"], md["dr_wn"], md["dr_zeta"]))
