"""SAS workstream: flight-condition plant models for Rev E (canard-delta), built from the parametric Rev E stability model (ssrc.reve.RevE).
Everything is SI inside; reports convert to US customary. Sign convention: body axes, canard delta > 0 = nose up (Cm_d > 0), elevon da > 0 = right roll,
rudder dr > 0 = nose right (Cn_dr > 0 per ssrc.stability sign).  Uncertainty knobs (dSM, k_md, k_mq, k_cla, k_lat) scale the *derivatives*, not the geometry."""
import copy, json, os, numpy as np
from dataclasses import dataclass, field
from ..reve import load_E, RevE
from ..atmos import isa, G0
from ..stability import _cla_surface

P_E = load_E()
_MP = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "..", "analysis", "sas", "inputs", "massprops_revE_PR17.json")))["fuel_table"]
MASS_SOURCE = "native"      # merged base (PR #12 branch c221867) already uses the PR #17 bottom-up mass model inside reve.py; "massprops" = apply PR17 snapshot (analysis/sas/inputs) on top (legacy of this thread)
def massprops(frac):
    fr = [r["fuel_frac"] for r in _MP][::-1]; out = {}
    for k in ("mass", "x_cg", "Ixx", "Iyy", "Izz", "Ixz"): out[k] = float(np.interp(frac, fr, [r[k] for r in _MP][::-1]))
    return out

# flight-condition envelope: (name, Mach, altitude m, aft split, fuel fraction)   -- fuel 3.70 kg at 100 %; dash starts ~60 %, lands at 15 %
ENVELOPE = [
    ("takeoff", 0.25, 0.0, 0.0, 1.00), ("climb_0.4", 0.40, 1500.0, 0.0, 0.95), ("landing_app", 0.28, 0.0, 0.0, 0.15), ("landing_app_30", 0.28, 0.0, 0.0, 0.30),
    ("climb_0.6", 0.60, 3000.0, 0.0, 0.90), ("accel_0.8", 0.80, 3000.0, 0.0, 0.80), ("trans_0.9", 0.90, 3000.0, 0.0, 0.75), ("trans_0.95", 0.95, 3000.0, 0.0, 0.70),
    ("trans_1.0", 1.00, 3000.0, 0.0, 0.65), ("dash_1.05_60", 1.05, 3000.0, 0.0, 0.60), ("dash_1.1_60", 1.10, 3000.0, 0.0, 0.60), ("dash_1.1_30", 1.10, 3000.0, 0.0, 0.30),
    ("dash_1.1_5km", 1.10, 5000.0, 0.0, 0.60), ("dash_1.2_60", 1.20, 3000.0, 0.0, 0.60), ("dash_1.2_5km_30", 1.20, 5000.0, 0.0, 0.30),
    ("placard_SL_1.09_30", 1.09, 0.0, 0.0, 0.30), ("placard_1.3_4km_30", 1.30, 4000.0, 0.0, 0.30)]   # placard (flutter PR #24): q <= 85 kPa below 10,000 ft, M <= 1.3 above

@dataclass
class Plant:
    name: str; M: float; h: float; V: float; q: float; m: float; Ixx: float; Iyy: float; Izz: float; S: float; b: float; c: float
    CLa: float; CLd: float; Cm_a: float; Cm_d: float; Cm_q: float; SM: float
    Cy_b: float; Cl_b: float; Cn_b: float; Cl_p: float; Cn_r: float; Cl_r: float; Cn_p: float; Cl_da: float; Cn_dr: float; Cy_dr: float; Cn_da: float
    x_cg: float = 0.0; lever_c: float = 0.0; rho: float = 0.0; a: float = 0.0; dx_cg: float = 0.0; x_v_lever: float = 0.0
    # --- dimensional longitudinal short-period derivatives
    @property
    def Za(self): return -self.q*self.S*self.CLa/(self.m*self.V)
    @property
    def Zd(self): return -self.q*self.S*self.CLd/(self.m*self.V)
    @property
    def Ma(self): return self.q*self.S*self.c*self.Cm_a/self.Iyy
    @property
    def Mq(self): return self.q*self.S*self.c*self.c/(2*self.V)*self.Cm_q/self.Iyy
    @property
    def Md(self): return self.q*self.S*self.c*self.Cm_d/self.Iyy
    @property
    def nz_a(self): return self.q*self.S*self.CLa/(self.m*G0)      # g per rad alpha
    @property
    def nz_d(self): return self.q*self.S*self.CLd/(self.m*G0)      # g per rad canard (direct lift)
    def A_sp(self): return np.array([[self.Za, 1.0], [self.Ma, self.Mq]])
    def B_sp(self): return np.array([[self.Zd], [self.Md]])
    def p_unstable(self):
        ev = np.linalg.eigvals(self.A_sp()); return float(max(ev.real)) if max(ev.real) > 0 else 0.0
    # --- lateral: x = [beta, p, r, phi]; inputs [da, dr]
    def A_lat(self):
        q, S, b, m, V = self.q, self.S, self.b, self.m, self.V
        Yb = q*S*self.Cy_b/(m*V); Lb = q*S*b*self.Cl_b/self.Ixx; Nb = q*S*b*self.Cn_b/self.Izz
        k = q*S*b*b/(2*V)
        return np.array([[Yb, 0, -1, G0/V], [Lb, k*self.Cl_p/self.Ixx, k*self.Cl_r/self.Ixx, 0], [Nb, k*self.Cn_p/self.Izz, k*self.Cn_r/self.Izz, 0], [0, 1, 0, 0]])
    def B_lat(self):
        q, S, b, m, V = self.q, self.S, self.b, self.m, self.V
        return np.array([[0.0, q*S*self.Cy_dr/(m*V)], [q*S*b*self.Cl_da/self.Ixx, 0.0], [q*S*b*self.Cn_da/self.Izz, q*S*b*self.Cn_dr/self.Izz], [0.0, 0.0]])
    def Lda(self): return self.q*self.S*self.b*self.Cl_da/self.Ixx          # rad/s^2 per rad
    def Lp(self): return self.q*self.S*self.b**2/(2*self.V)*self.Cl_p/self.Ixx
    def perturbed(self, dSM=0.0, k_md=1.0, k_mq=1.0, k_cla=1.0, k_lat=1.0, k_da=1.0, k_dr=1.0):
        p = copy.copy(self); p.CLa = self.CLa*k_cla; p.CLd = self.CLd*k_md; p.Cm_d = self.Cm_d*k_md
        # SM shift: Cm_a = -SM*CLa  -> Cm_a_new = -(SM+dSM)*CLa_new
        p.Cm_a = -(self.SM+dSM)*p.CLa; p.SM = self.SM+dSM; p.Cm_q = self.Cm_q*k_mq
        p.Cn_b = self.Cn_b*k_lat; p.Cl_b = self.Cl_b*k_lat; p.Cl_p = self.Cl_p*k_lat; p.Cn_r = self.Cn_r*k_lat
        p.Cl_da = self.Cl_da*k_da; p.Cn_dr = self.Cn_dr*k_dr; p.Cy_dr = self.Cy_dr*k_dr
        return p

def elevon_derivs(R, M, D):
    """Wing elevon roll power (25 % chord, outboard 60 % span, effectiveness 0.5), same model as reve_analysis.roll_control but returned per rad of antisymmetric deflection (each side +-delta)."""
    w = R.d.wing; cla = _cla_surface(M, w["ar"], w["sweep_le"], w["taper"])
    frac = 0.25*0.6; tau = 0.5*(1.0 if M < 0.9 else 0.85); y_cp = 0.5*w["semi"]*1.6/1.0*0.5+0.35*w["semi"]
    return -cla*frac*tau*(y_cp/w["span"])

def build(name, M, h, aft=0.0, frac=1.0, P=None, mass_source=None):
    P = P or P_E; R = RevE(P, aft); R.set_fuel(aft, frac); D = R.pitch(M, h); Ds = R.st.derivs(M, h); d = R.d; ms = R.ms
    T, p, rho, a, mu = isa(h); V = M*float(a); q = 0.5*float(rho)*V*V; b = d.wing["span"]; lv = R.st.x_v-ms["x_cg"]
    Cn_dr = Ds["Cn_dr"]; Cy_dr = -Cn_dr*b/lv
    mass_source = mass_source or MASS_SOURCE; m_, Ix, Iy, Iz = float(ms["mass"]), float(ms["Ixx"]), float(ms["Iyy"]), float(ms["Izz"]); c = d.wing["mac"]
    CLa, CLd, Cm_a, Cm_d, Cm_q, SM = (float(D[k]) for k in ("CLa", "CLd", "Cm_a", "Cm_d", "Cm_q", "SM")); xcg = float(ms["x_cg"]); lever = float(D["lever"]); dx = 0.0
    if mass_source == "massprops":
        mp = massprops(frac); dx = mp["x_cg"]-xcg; m_, Ix, Iy, Iz, xcg = mp["mass"], mp["Ixx"], mp["Iyy"], mp["Izz"], mp["x_cg"]
        SM = SM-dx/c; Cm_a = -SM*CLa; lever = lever+dx; Cm_d = CLd*lever/c       # neutral point and canard position fixed; CG moves
    return Plant(name=name, M=M, h=h, V=V, q=q, m=m_, Ixx=Ix, Iyy=Iy, Izz=Iz, S=d.wing["area"], b=b, c=c,
                 CLa=CLa, CLd=CLd, Cm_a=Cm_a, Cm_d=Cm_d, Cm_q=Cm_q, SM=SM,
                 Cy_b=float(Ds["Cy_b"]), Cl_b=float(Ds["Cl_b"]), Cn_b=float(Ds["Cn_b"]), Cl_p=float(Ds["Cl_p"]), Cn_r=float(Ds["Cn_r"]), Cl_r=float(Ds["Cl_r"]), Cn_p=float(Ds["Cn_p"]),
                 Cl_da=float(elevon_derivs(R, M, Ds)), Cn_dr=float(Cn_dr), Cy_dr=float(Cy_dr), Cn_da=0.0, x_v_lever=float(lv), x_cg=xcg, lever_c=lever/c, dx_cg=dx, rho=float(rho), a=float(a))

_CACHE = {}
def envelope():
    if not _CACHE:
        for (n, M, h, aft, fr) in ENVELOPE: _CACHE[n] = build(n, M, h, aft, fr)
    return _CACHE

if __name__ == "__main__":
    for n, p in envelope().items():
        ev = np.linalg.eigvals(p.A_sp()); el = np.linalg.eigvals(p.A_lat())
        print("%-15s M%.2f h%5.0f q%6.0f SM%6.1f%% pole %5.2f Ma%7.1f Md%6.0f Mq%6.2f nz_d/nz_a %.3f | Lda %.0f Lp %.1f Nb %.1f Ndr %.0f DRz %.2f" % (n, p.M, p.h, p.q, 100*p.SM, p.p_unstable(), p.Ma, p.Md, p.Mq, p.nz_d/p.nz_a, p.Lda(), p.Lp(), p.q*p.S*p.b*p.Cn_b/p.Izz, p.q*p.S*p.b*p.Cn_dr/p.Izz, max([(-e.real/abs(e)) for e in el if e.imag > 0] or [9])))
