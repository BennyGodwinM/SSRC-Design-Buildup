"""Fast parametric aero model for SSRC-1 (subsonic - transonic - supersonic), calibrated against all CFD in the repository.

Everything is a closed-form function of the Design object (params/*.json) and Mach number, so it runs in microseconds and re-flows when the
parameter file changes.  Reference: S = wing area, c = wing MAC.  Angles in rad, coefficients per rad unless noted.  SI inside.

Lift / pitch (component build-up, each piece has its own calibration node table in params/aerofast_cal.json):
  body        isolated-body normal-force slope  CLa_B = (2/S) * [A_end + kappa_B(M) * A_ref],  acts at x = xcp_B(M)  (fractions of body length)
              kappa_B = 0 reproduces Munk slender-body theory (zero net lift for a closed body); the supersonic Euler CFD needs kappa_B > 0
  wing(+body) CLa_W = CLa_surface(M; AR, sweep, taper) * K_wb(M) with K_wb = slender-body wing-body factor (1+r/s)^2 times eta_wb(M); acts at AC(M)
  control     canard (or tail) CLa_C = CLa_surface * S_c/S * eta_c(M); the canard changes the wing's lift by eta_w_canard(M) (VLM, fades supersonic)
  fin         side force only (Cy_beta); not in the longitudinal sums
Drag (all terms in drag-area D/q):
  friction    Raymer/Schlichting (reused from aero.py)           base  Cpb * A_base
  wave        body  : Ward/Hayes slender-body integral of the net area distribution (60-term series) x E_body(M)
              wings : Mach-cut area rule of the lifting surfaces x E_surf(M) ; fin from CFD table when present
  induced     CL^2 / (CLa_eff) supersonic (no leading-edge suction) -> 1/(pi AR e) subsonic, trim drag as a factor
Error bounds: every calibration table also stores a 1-sigma relative error (from the calibration residuals); `bounds()` returns the low/high band.
"""
import json, os, copy
import numpy as np
from ..design import Design, ROOT
from ..aero import Aero
from ..atmos import isa, GAMMA
from .surfaces import cla_surface, cp_x
from ..areaRule import _fourier_drag

CAL_PATH = os.path.join(ROOT, "params", "aerofast_cal.json")

def _interp(M, tab):
    """Piecewise-linear table {'M': [...], 'v': [...]} (clamped)."""
    return float(np.interp(M, tab["M"], tab["v"]))

DEFAULT_CAL = {
    "kappa_B": {"M": [0.3, 0.9, 1.1, 1.3], "v": [0.0, 0.0, 0.0, 0.0]},          # body non-slender lift multiplier (x A_ref)
    "xcp_B_frac": {"M": [0.3, 1.1], "v": [0.45, 0.45]},                         # centre of body lift, fraction of length
    "eta_wb": {"M": [0.3, 1.1], "v": [0.95, 0.95]},                               # wing-body carry-over knock-down
    "dx_wb_m": {"M": [0.3, 1.1], "v": [0.0, 0.0]},                              # shift of the wing+carry-over centre of pressure from the planform AC
    "eta_c": {"M": [0.3, 1.1], "v": [1.0, 1.0]},                                # control-surface effectiveness
    "munk_weight": {"M": [0.3, 0.9, 1.02, 1.4], "v": [1.0, 1.0, 0.0, 0.0]},    # Munk body couple (subsonic) fades to the CFD body lift (supersonic); fade range ASSUMED
    "dx_c_m": {"M": [0.3, 1.1], "v": [0.0, 0.0]},                               # shift of the canard group centre of pressure
    "eta_w_canard": {"M": [0.3, 0.85, 1.2], "v": [0.81, 0.81, 1.0]},            # wing lift in canard wake
    "dx_w_canard_m": {"M": [0.3, 0.85, 1.2], "v": [0.045, 0.045, 0.0]},
    "E_body": {"M": [1.02, 1.1, 1.2, 1.3], "v": [2.2, 2.06, 1.8, 1.7]},         # axisymmetric body-fitted CFD / Ward integral
    "J_body": {"M": [1.02, 1.1, 1.2, 1.3], "v": [0.0018, 0.0017, 0.0015, 0.0014]},   # 3-D minus axisymmetric body drag (junction), D/q m2
    "k_fin": {"M": [1.02, 1.1, 1.2], "v": [8.4, 7.7, 6.7]},                    # fin D/q per m2 (t/c)^2
    "k_hz": {"M": [1.02, 1.1, 1.3], "v": [3.0, 2.8, 2.2]},                     # wing + canard/tail D/q per m2 (t/c)^2
}

def ward_DoQ(x, S, L, nterms=60, ramp=0.01):
    """Ward/Hayes slender-body wave drag D/q [m2] of the area distribution S(x) on [0, L]; an open aft end is closed by a short linear ramp (ramp x L)."""
    l2 = L*(1+ramp); xe = np.append(x, np.linspace(L, l2, 20)[1:]); Se = np.append(S, S[-1]*(1-np.linspace(0, 1, 20)[1:]))
    return float(_fourier_drag(xe, Se, l2, nterms)[0])

def load_cal(path=CAL_PATH):
    cal = copy.deepcopy(DEFAULT_CAL)
    if os.path.exists(path): cal.update(json.load(open(path)).get("tables", {}))
    return cal

class FastAero:
    def __init__(self, P, cal=None, xcg=None, ctrl=None, anchor=True):
        self.P = P; self.anchor = anchor; self.d = Design(P); self.A = Aero(self.d); self.cal = cal or load_cal()
        d = self.d; self.S = d.wing["area"]; self.c = d.wing["mac"]; self.b = d.wing["span"]; self.L = d.L
        lay = P.get("layout", {})
        if ctrl is not None: self.ctrl = ctrl; self.kind = "canard" if ctrl["x_le"] < d.wing["x_le"] else "tail"
        elif lay.get("kind") == "canard":
            from ..reve import canard_surface
            self.ctrl = canard_surface(P); self.kind = "canard"
        else: self.ctrl = d.htail; self.kind = "tail"
        self.fin = d.vtail
        self.S_net = np.maximum(d.fus_area()-self.A.A_cap, 0.0)
        self.A_end = float(self.S_net[-1]); self.A_max = float(self.S_net.max())
        self.xcg = xcg
        w = d.wing; ymac = w["semi"]*(1+2*w["taper"])/(3*(1+w["taper"]))
        self.x_mac_le = w["x_le"]+np.tan(w["sweep_le"])*ymac
        self.r_wing = float(np.interp(w["x_le"]+0.5*w["cr"], d.x, d.r))
        self.tau = min(self.r_wing/w["semi"], 0.9)

    # ------------------------------------------------------------ surfaces
    @staticmethod
    def _ac_frac(M):
        return 0.25 if M < 0.85 else (0.50 if M > 1.2 else 0.25+0.25*(lambda t: 3*t*t-2*t**3)((M-0.85)/0.35))

    def wing_alone(self, M):
        return cla_surface(M, self.d.wing)

    def parts(self, M):
        """Component lift slopes on S [per rad] and their centres of pressure x [m] (body alone; wing + body-carry-over group; control-surface group)."""
        d = self.d; S = self.S; cal = self.cal; L = self.L
        kB = _interp(M, cal["kappa_B"]); CLa_B = 2.0/S*(self.A_end+kB*self.A_max); x_B = _interp(M, cal["xcp_B_frac"])*L
        Kwb = _interp(M, cal["eta_wb"])          # wing + carry-over relative to the isolated gross-planform wing (CFD: 0.74, not the slender-body (1+r/s)^2)
        x_ac = cp_x(M, d.wing)+_interp(M, cal["dx_wb_m"])
        f_w = _interp(M, cal["eta_w_canard"]) if self.kind == "canard" else 1.0
        dx_w = _interp(M, cal["dx_w_canard_m"]) if self.kind == "canard" else 0.0
        CLa_W = self.wing_alone(M)*Kwb*f_w; x_W = x_ac+dx_w
        s = self.ctrl; cla_s = cla_surface(M, s)
        x_s = cp_x(M, s)
        dx_c = _interp(M, cal["dx_c_m"])
        if self.kind == "tail":
            deda = 0.35 if M < 0.9 else (0.12 if M < 1.2 else 0.05); eta = 0.90 if M < 1 else 0.85; fa = eta*(1-deda); fd = eta
        else: fa = fd = _interp(M, cal["eta_c"])
        CLa_C = cla_s*s["area"]/S*fa; CLd_C = cla_s*s["area"]/S*fd
        return dict(body=(CLa_B, x_B), wing=(CLa_W, x_W), ctrl=(CLa_C, x_s+(dx_c if self.kind == "canard" else 0.0)), CLd_C=CLd_C, x_ac_alone=x_ac)

    def munk_couple(self, xcg):
        """Slender-body (Munk) pitching moment of the body per rad, referenced to S c: Cm_alpha,B = 2 (Vol - A_end (L - xcg)) / (S c). Destabilising; exact for subsonic flow
        (net body lift is zero for a closed body), replaced above M~0.9 by the CFD body lift acting at x_B (the CFD body moment already contains it)."""
        vol = float(np.trapezoid(self.S_net, self.d.x)); return 2.0*(vol-self.A_end*(self.L-xcg))/(self.S*self.c)

    def pitch(self, M, xcg=None):
        """CLa, neutral point, static margin (fraction of MAC), Cm_alpha, control power Cm_delta (all per rad). Cm_alpha = sum CLa_i (xcg - x_i)/c + mu(M) Cm_Munk."""
        xcg = self.xcg if xcg is None else xcg; p = self.parts(M); S, c = self.S, self.c
        CLa = sum(p[k][0] for k in ("body", "wing", "ctrl"))
        mu = _interp(M, self.cal["munk_weight"])
        Cm_a = sum(p[k][0]*(xcg-p[k][1]) for k in ("body", "wing", "ctrl"))/c + mu*self.munk_couple(xcg)
        x_np = xcg-Cm_a*c/CLa
        Cm_d = p["CLd_C"]*(xcg-p["ctrl"][1])/c if self.kind == "canard" else -p["CLd_C"]*(p["ctrl"][1]-xcg)/c
        return dict(M=M, CLa=CLa, x_np=x_np, SM=-Cm_a/CLa, Cm_a=Cm_a, Cm_d=Cm_d, mu=mu, parts={k: p[k][0] for k in ("body", "wing", "ctrl")}, xcp={k: p[k][1] for k in ("body", "wing", "ctrl")})

    # ------------------------------------------------------------ drag
    def ward_body(self):
        return ward_DoQ(self.d.x, self.S_net, self.d.L)

    def body_axi_DoQ(self, M):
        """Body pressure drag D/q (lip + outer wall, axisymmetric CFD basis). Anchored on the design's own body-fitted CFD table (params cfd_fuselage) when it has one
        (valid error then ~ table interpolation); otherwise E_body(M) x Ward integral (+/-20 % over 17 variants, see calibration.json)."""
        tab = self.P.get("cfd_fuselage", {}).get("table")
        if self.anchor and tab:
            Ms = sorted(float(k) for k in tab); Ds = [tab[k]["DoQ"] for k in sorted(tab, key=float)]
            return float(np.interp(M, Ms, Ds))
        return self.ward_body()*_interp(M, self.cal["E_body"])

    def surf_sum(self, which):
        """sum(S (t/c)^2) over fin / horizontal lifting surfaces (wing + canard or tail)."""
        d = self.d
        if which == "fin": s = d.vtail; return s["area"]*s["tc"]**2*self.P["vtail"].get("count", 1)
        tot = d.wing["area"]*d.wing["tc"]**2
        tot += (self.ctrl["area"]*self.ctrl["tc"]**2) if self.kind == "canard" else d.htail["area"]*d.htail["tc"]**2
        return tot

    def wave_parts(self, M):
        """Wave+pressure drag area D/q [m2] by component at Mach M (body, fin, horizontal surfaces). CFD-calibrated for M>=1.02, transonic rise below (ASSUMED)."""
        c = self.cal; Mq = max(M, 1.02)
        body = self.body_axi_DoQ(Mq)+_interp(Mq, c["J_body"]); fin = self.surf_sum("fin")*_interp(Mq, c["k_fin"]); hz = self.surf_sum("hz")*_interp(Mq, c["k_hz"])
        tot = dict(body=body, fin=fin, hz=hz)
        if M < 1.02:
            Mc = self.A._Mcrit(); s = float(np.clip((M-Mc)/(1.02-Mc), 0, 1)); tot = {k: v*s**3 for k, v in tot.items()}
        return tot

    def wave_DoQ(self, M): return sum(self.wave_parts(M).values())

    def drag(self, M, CL=0.0, h=3000.0, parts_extra=None):
        A = self.A; A.h = h; S = self.S
        fr = A.friction_DA(M)/S; bs = A.base_DA(M)/S
        wv = self.wave_DoQ(M)/S
        a = self.pitch(M, self.xcg if self.xcg is not None else 0.0)["CLa"] if self.xcg is not None else self.parts(M)["wing"][0]
        k = 1.0/(np.pi*self.d.wing["ar"]*0.75) if M < 0.9 else 1.0/max(a, 1e-3)
        cdi = CL*CL*k*1.2
        return dict(fric=fr, base=bs, wave=wv, ind=cdi, total=fr+bs+wv+cdi)

# ------------------------------------------------------------------------------------------------ uncertainty
# Subsonic (no CFD): corner enumeration of the theory factors.  Supersonic: the calibration reproduces the CFD, so the band is the CFD's own uncertainty: mesh ladder
# (25 mm -> 12.5 mm cells moved CLa by +5 % and NP by 0.04 m; see analysis/aerofast/mesh_ladder.json) taken as +-6 % CLa and +-0.05 m NP, canard authority between the CFD value
# (under-resolved canard) and 3x it (about linear theory).  Between M0.9 and M1.1 the two bands are blended and the supersonic one doubled (no CFD at M<1.02).
BANDS_SUB = dict(eta_wb=(0.90, 1.05), eta_c=(0.85, 1.15), munk=(0.90, 1.10))
NP_BAND_SUP = 0.05; CLA_BAND_SUP = 0.06; CMD_HIGH_SUP = 3.0

def _bounds_sub(F, M, xcg):
    import itertools, copy as _c
    res = []
    for corner in itertools.product(*[(0, 1)]*3):
        c = _c.deepcopy(F.cal)
        for flag, key, tab in zip(corner, ("eta_wb", "eta_c", "munk"), ("eta_wb", "eta_c", "munk_weight")):
            f = BANDS_SUB[key][flag]; c[tab]["v"] = [v*f for v in c[tab]["v"]]
        res.append(FastAero(F.P, cal=c, xcg=xcg, anchor=F.anchor).pitch(M, xcg))
    return res

def bounds(F, M, xcg=None):
    """(nominal, low, high) of CLa, NP, SM, Cm_delta at Mach M."""
    xcg = F.xcg if xcg is None else xcg; nom = F.pitch(M, xcg); c = F.c
    sub = _bounds_sub(F, min(M, 0.9) if M < 0.9 else M, xcg) if M < 0.9 else None
    if M < 0.9:
        g = lambda k: (min(r[k] for r in sub), max(r[k] for r in sub)); out = {k: (nom[k],)+g(k) for k in ("CLa", "x_np", "Cm_d")}
    else:
        w = 2.0 if M < 1.1 else 1.0
        out = dict(CLa=(nom["CLa"], nom["CLa"]*(1-w*CLA_BAND_SUP), nom["CLa"]*(1+w*CLA_BAND_SUP)), x_np=(nom["x_np"], nom["x_np"]-w*NP_BAND_SUP, nom["x_np"]+w*NP_BAND_SUP), Cm_d=(nom["Cm_d"], nom["Cm_d"], nom["Cm_d"]*(1+(CMD_HIGH_SUP-1)*min(1.0, (M-0.85)/0.17))))
    out["SM"] = tuple((x-xcg)/c for x in out["x_np"]); out["M"] = M
    return out
