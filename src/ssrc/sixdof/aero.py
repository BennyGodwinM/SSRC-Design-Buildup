"""Nonlinear aerodynamic + propulsion model for the 6-DOF sim.  Body axes x fwd, y right, z down.  All inputs SI, angles rad.
Coefficient sources: see vehicle.py.  `Veh` owns the database, the uncertainty draw and the mass properties; `Veh.row(M)` returns the table row at Mach M."""
import math, json, numpy as np
from . import vehicle as V
from ..atmos import isa, G0

DEG = math.pi/180.0
def _i(x, xs, ys):
    return float(np.interp(x, xs, ys))

class Veh:
    def __init__(self, db=None, unc=None, params_path=None):
        self.db = db or V.load(params_path); d = self.db; self.unc = dict(unc or {})
        self.S, self.b, self.c = d["S"], d["b"], d["c"]; self.Mg = np.array(d["M"]); self.keys = list(d["tab"].keys()); self.T = np.array([d["tab"][k] for k in self.keys]).T   # [nM, nk]
        self.k = {k: i for i, k in enumerate(self.keys)}
        ms = d["mass"]; self.fg = np.array([r["f"] for r in ms]); self.mt = {k: np.array([r[k] for r in ms]) for k in ("m", "x_cg", "Ixx", "Iyy", "Izz")}
        if _os.environ.get("SSRC_RC6") == "1": self._rc6_mass()
        self.fuel_full = d["fuel_full"]; self.CLg = np.array(d["CLgrid"]); self.CD = np.array(d["CD"])
        ls = d["lowspeed"]; a = np.array(ls["alpha"]); self.ls_a = a*DEG; cl = np.array(ls["CL"]); cm = np.array(ls["Cm"]); s_cl = cl[1]/self.ls_a[1]; s_cm = cm[1]/self.ls_a[1]
        self.ls_dCL = cl-s_cl*self.ls_a; self.ls_dCM = cm-s_cm*self.ls_a; self.xref = ls["xref"]
        self.gear = d["gear"]; self.inst = d["engine_install"]
        # uncertainty scalars (1 = nominal) and additive terms
        u = self.unc; self.dSM = u.get("dSM", 0.0); self.k_cla = u.get("k_cla", 1.0); self.k_md = u.get("k_md", 1.0); self.k_mq = u.get("k_mq", 1.0); self.k_lat = u.get("k_lat", 1.0)
        self.k_da = u.get("k_da", 1.0); self.k_cd = u.get("k_cd", 1.0); self.k_thrust = u.get("k_thrust", 1.0); self.cm0 = u.get("cm0", 0.0); self.dx_cg = u.get("x_cg_m", 0.0)
        self.dm = u.get("dm_kg", 0.0)                       # mass error (kg), dry-mass tolerance
    # ---- mass properties by fuel mass
    def _rc6_mass(self):
        """Rev G.2 rc6 owner CG curve (sixdof/rc6/rc6_cg_curve.csv, burn aft-first, real tank shape): mass = 18.848 kg dry + fuel; x_cg gear down (RC6G=down) or up. Iyy/Izz scaled with mass from the G.0 table; table runs to the 5.5 kg db tank by linear extrapolation."""
        import csv; rows = list(csv.DictReader(open(_os.path.join(_os.path.dirname(__file__), "..", "..", "..", "sixdof", "rc6", ""+_os.environ.get("RC6CSV","rc6_cg_curve.csv")))))
        col = "cg_gear_down_m" if _os.environ.get("RC6G", "up") == "down" else "cg_gear_up_m"
        fk = np.array([float(r["fuel_kg"]) for r in rows])[::-1]; xc = np.array([float(r[col]) for r in rows])[::-1]
        ff = float(self.db["fuel_full"]); fgrid = np.array([0.0, 0.45, 5.15, ff]); fk_ext = np.concatenate([[0.0], fk, [ff]])
        sl0 = (xc[1]-xc[0])/(fk[1]-fk[0]); sl1 = (xc[-1]-xc[-2])/(fk[-1]-fk[-2]); xc_ext = np.concatenate([[xc[0]-sl0*fk[0]], xc, [xc[-1]+sl1*(ff-fk[-1])]])
        fg = fk_ext/ff; m_old = np.interp(fg, self.fg, self.mt["m"]); m_new = float(_os.environ.get("RC6DRY", "18.848"))+fk_ext
        out = {"m": m_new, "x_cg": xc_ext}
        for k in ("Ixx", "Iyy", "Izz"): out[k] = np.interp(fg, self.fg, self.mt[k])*m_new/m_old
        self.fg = fg; self.mt = out
    def mass_props(self, fuel_kg):
        f0 = max(fuel_kg/self.fuel_full, 0.0); f = min(f0, 1.0); o = {k: float(np.interp(f, self.fg, v)) for k, v in self.mt.items()}
        if f0 > 1.0:                                   # what-if: more fuel than the tank holds (linear extrapolation of the last table segment)
            for k, v in self.mt.items(): o[k] += (f0-1.0)*(v[-1]-v[-2])/(self.fg[-1]-self.fg[-2])
        o["m"] += self.dm; o["x_cg"] += self.dx_cg; return o
    def row(self, M):
        Mc = min(max(M, self.Mg[0]), self.Mg[-1]); j = int(np.searchsorted(self.Mg, Mc)); j = min(max(j, 1), len(self.Mg)-1); w = (Mc-self.Mg[j-1])/(self.Mg[j]-self.Mg[j-1])
        r = self.T[j-1]*(1-w)+self.T[j]*w; return r
    def cd_table(self, M, CL):
        Mc = min(max(M, self.Mg[0]), self.Mg[-1]); j = int(np.searchsorted(self.Mg, Mc)); j = min(max(j, 1), len(self.Mg)-1); w = (Mc-self.Mg[j-1])/(self.Mg[j]-self.Mg[j-1])
        row = self.CD[j-1]*(1-w)+self.CD[j]*w; return float(np.interp(CL, self.CLg, row))

import os as _os
_CFD = _os.environ.get("SSRC_CFDLS") == "1"
_GDCL = float(_os.environ.get("GEAR_DCL", "0")); _GDCM = float(_os.environ.get("GEAR_DCM", "0")); _GXR = float(_os.environ.get("GEAR_XREF", "2.0066"))
# G.0 interim low-speed CFD (coordinator 13:06Z, 126 kt, S 0.25, CG 1.4625 m, canard 0): CL(S.25), Cm_cg(S.25 ref), canard slope per deg (from trim angles 6/12.8/21.6 deg)
_CA = [0.0, 8.0, 12.0, 14.0, 16.0, 30.0]
_CL25 = [0.0, 0.259, 0.410, 0.495, 0.576, 0.576]
_CM25 = [0.0, -0.047, -0.068, -0.088, -0.098, -0.098]
_SL25 = [0.0125]*6   # 13:36Z CFD: negative canard linear 0.0125-0.013/deg; positive saturates near +4.3 deg (gain about 0.054 at alpha 12)
_HAGL = [1e9]
_GCL = [0.0, 0.010, 0.027, 0.036, 0.057, 0.057]   # ground minus free (S.25), 13:06Z CFD
_GCM = [0.0, 0.007, -0.026, -0.031, -0.089, -0.089]  # about x 1.50 m
_RC = 0.25*0.4835/(0.20*0.4324); _XC0 = 1.4625
def w_ls(M): return 1.0 if M <= 0.3 else (0.0 if M >= 0.9 else (0.9-M)/0.6)
def canard_fade(a):
    a = abs(a)/DEG; return 1.0 if a <= 12 else (0.3 if a >= 25 else 1.0-0.7*(a-12.0)/13.0)

class Coef:
    """One evaluation of forces and moments (body axes) for a given row/mass-state; surfaces dc, dsym, da in rad."""
    __slots__ = ("L", "D", "Y", "Cm", "Cl", "Cn", "CL", "CD", "CY")

def forces(veh, row, xcg, M, Vt, al, be, p, q, r, dc, dsym, da, gear_down=0.0, kd_extra=0.0):
    k = veh.k; g = lambda n: float(row[k[n]])
    S, b, c = veh.S, veh.b, veh.c
    CLa = g("CLa")*veh.k_cla; CLd = g("CLd")*veh.k_md; x_np = g("x_np")+veh.dSM*c; x_can = g("x_can")
    a_s = 0.44*math.tanh(al/0.44); w = w_ls(M); sgn = 1.0 if al >= 0 else -1.0; aa = min(abs(al), veh.ls_a[-1])
    dCL = sgn*float(np.interp(aa, veh.ls_a, veh.ls_dCL))*w; dCM = sgn*float(np.interp(aa, veh.ls_a, veh.ls_dCM))*w
    xr = veh.xref
    CLwb = CLa*a_s+dCL
    if _CFD and w > 0.0:
        ad = aa/DEG; clc = float(np.interp(ad, _CA, _CL25))*1.25*sgn
        CLwb = (1-w)*CLwb + w*clc
    cf = canard_fade(al); lever = (xcg-x_can)/c; wl = 1.0 if M <= 0.4 else (0.0 if M >= 0.6 else (0.6-M)/0.2)
    Cmd = (wl*CLd*lever+(1-wl)*g("Cm_dcfd")*veh.k_md)
    CL = CLwb+CLd*dc*cf+g("CL_de")*dsym
    Cm_old = (xcg-x_np)/c*CLa*a_s + dCM - dCL*(xr-xcg)/c + Cmd*dc*cf
    if _CFD and w > 0.0:
        cmc = float(np.interp(ad, _CA, _CM25))*_RC*sgn + clc*(xcg-_XC0)/c
        slc = float(np.interp(ad, _CA, _SL25))*_RC*57.2958*float(_os.environ.get('CANK','1.0'))
        dce = max(-25*DEG, min(max(0.0, 16.3*DEG-al), dc))   # canard stalls at local incidence about 16.3 deg (alpha 12 -> +4.3 deg, as CFD)
        Cm_old = (1-w)*Cm_old + w*(cmc + slc*dce)
    if _CFD and w > 0.0:
        gw = max(0.0, 1.0-_HAGL[0]/1.5)*w
        if gw > 0.0:
            dcl = float(np.interp(ad, _CA, _GCL))*1.25*sgn; dcm = float(np.interp(ad, _CA, _GCM))*_RC*sgn + dcl*(xcg-1.50)/c
            CLwb += gw*dcl; Cm_old += gw*dcm; CL += gw*dcl
    Cm = Cm_old + g("Cm_de")*dsym + g("Cm_q")*veh.k_mq*q*c/(2*Vt) + veh.cm0
    if _os.environ.get("GEAR_LSAL") == "1" and (getattr(veh, "use_gdc", False) or _os.environ.get("GEAR_NOM") == "1"):    # d3h6 interim low-speed CFD (126 kt, Sref 0.25, Cm about x 2.0066): dCL = -0.0218-0.00145 a, dCm = 0.0028+0.00195 a (a in deg, alpha 6 and 10 points, extrapolated), converted to S 0.20 / cbar 0.4324 (x1.25, x1.3975)
        ad_ = min(max(al/DEG, 0.0), 14.0); dcl_ = 1.25*(-0.0218-0.00145*ad_); dcm_ = 1.3975*(0.0028+0.00195*ad_)
        if _os.environ.get("GEAR_LSFIN") == "1": dcl_ = 1.25*float(_os.environ.get("LS_KCL", "1.0"))*(-0.0235-0.000725*ad_); dcm_ = 1.3975*float(_os.environ.get("LS_KCM", "1.0"))*(0.0028+0.001675*ad_)
        CL += dcl_; Cm += dcm_-dcl_*(_GXR-xcg)/c      # GEAR_LSFIN: final fine-mesh CFD (PR #144): alpha 6 -0.0279/+0.0128, alpha 10 -0.0308/+0.0195
    elif (_GDCL or _GDCM) and (getattr(veh, "use_gdc", False) or _os.environ.get("GEAR_NOM") == "1"):     # rc8 wing-root gear fairing increments (CFD, about x_ref), ramped in over M0.80-0.95 like the drag: env GEAR_DCL, GEAR_DCM (coefficients on S 0.20 / cbar), GEAR_XREF
        wr = 1.0 if _os.environ.get("GEAR_LS") == "1" else min(max((M-0.80)/0.15, 0.0), 1.0); CL += _GDCL*wr; Cm += wr*(_GDCM-_GDCL*(_GXR-xcg)/c)
    CD = veh.cd_table(M, CL)*veh.k_cd + 0.02*gear_down + veh.db.get('blister_cd', 0.0)*(1.0-gear_down)*min(max((M-0.5)/0.5, 0.0), 1.0) + kd_extra
    bs = 0.3*math.tanh(be/0.3); kl = veh.k_lat
    CY = g("Cy_b")*bs
    # lateral derivatives are stability-axis quantities (ssrc.stability): rates and moments are rotated through the instantaneous alpha
    ca, sa = math.cos(al), math.sin(al); ps = p*ca+r*sa; rs = r*ca-p*sa
    Cn_b = g("Cn_b") + g("Cy_b")*(xcg-g("x_cg"))/b                      # side force acts at a fixed station: CG motion changes the yaw arm
    Cn_r = g("Cn_r")*(1.0+2.7*(g("x_cg")-xcg))                          # fin-arm scaling of yaw damping with CG (plant: -2.68 / -2.36 / -1.97 at 100/60/15 % fuel, M0.25)
    Cl_s = g("Cl_b")*bs*kl + g("Cl_p")*kl*ps*b/(2*Vt) + g("Cl_r")*rs*b/(2*Vt) + g("Cl_da")*veh.k_da*da
    Cn_s = Cn_b*bs*kl + g("Cn_p")*ps*b/(2*Vt) + Cn_r*rs*b/(2*Vt)*kl + 0.009*g("Cl_da")*veh.k_da*da
    Cl = Cl_s*ca-Cn_s*sa; Cn = Cn_s*ca+Cl_s*sa
    return CL, CD, CY, Cm, Cl, Cn

def static_margin(veh, M, xcg):
    r = veh.row(M); return (r[veh.k["x_np"]]+veh.dSM*veh.c-xcg)/veh.c
