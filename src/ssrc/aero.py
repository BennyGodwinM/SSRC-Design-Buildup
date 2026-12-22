"""Parametric drag/lift model for SSRC-1 from the Design object. Valid M 0.2-1.4, thin slender configuration.

Drag buildup (every term is traceable in docs/report section 6):
  CD0 = friction (Raymer compressible flat plate + form factor, roughness cutoff) + wave (area-rule Mach-cut solver for M>=1.12,
        Raymer/Mason-style transonic rise below) + base + excrescence + inlet/duct internal (counted in thrust loss)
  CDi = CL^2 / CLalpha_eff (supersonic: no leading-edge suction) blended to 1/(pi AR e) subsonic; + trim drag
Uncertainty carried explicitly: +/-15 % on CD0 supersonic, widened to +/-25 % M 0.95-1.12 (Whitcomb/Holdaway: 10-20 counts).
"""
import numpy as np
from .atmos import isa, GAMMA
from .areaRule import wave_drag_DoQ, sears_haack_DoQ, _fourier_drag

def cf_flat(Re, M, l, k):
    Re_cut = 38.21*(l/k)**1.053
    Re_e = min(Re, Re_cut)
    return 0.455/((np.log10(Re_e))**2.58*(1+0.144*M*M)**0.65)

def form_factors(d):
    ffw = lambda s, M: (1+0.6/0.4*s["tc"]+100*s["tc"]**4)*(1.34*M**0.18*np.cos(s["sweep_le"]*0.9)**0.28)
    f = d.L/(2*d.r.max())
    ffb = 0.9+5/f**1.5+f/400
    return ffw, ffb

class Aero:
    def __init__(self, d, h=None):
        self.d = d
        self.h = d.p["mission"]["altitude_test_m"] if h is None else h
        self.A_cap = d.inlet_capture_area(self.h)
        self._wave_cache = {}
        self._build_area()

    def _build_area(self):
        d = self.d
        S = d.fus_area() - self.A_cap
        S = np.maximum(S, 0)
        # nose lip: area rises from 0 at x=0 (thin cowl)  -> S(0)=pi r0^2 - A_cap ~ small positive; clamp
        self.S_net = S
        self.A_base = max(float(S[-1]), 0.0)
        self.S_net_closed = S - np.linspace(0, 1, len(S))**2*S[-1]   # linear/quad closure of residual base area
        self.A_base_exposed = max(float(d.fus_area()[-1] - d.A_jet), 0.0)

    # ---------------- wave drag
    def wave_DoQ(self, M):
        """D/q [m2] from area rule. Mach-cut solver for M>=1.12; transonic blend below."""
        d = self.d
        key = round(float(M), 3)
        if key in self._wave_cache: return self._wave_cache[key]
        if M < 1.12:
            Mh = 1.12
            ref = self._solve(Mh)
            # Raymer/Mason-style transonic hump: peak ~1.23x the M=1.2 value at M1.1 (AeroSandbox transonic module), below Mcrit zero
            Mcrit = self._Mcrit()
            peak = ref*1.25
            if M <= Mcrit: val = 0.0
            elif M < 1.0:
                val = 20*(M-Mcrit)**4*self.d.Sref*0 + peak*((M-Mcrit)/(1.0-Mcrit))**4*0.85
            else:
                t = (M-1.0)/0.12
                val = peak*0.85 + (ref - peak*0.85)*(3*t*t-2*t**3)   # smooth to M=1.12 value
        else:
            val = self._solve(M)
        self._wave_cache[key] = val
        return val

    def _solve(self, M):
        d = self.d
        v = wave_drag_DoQ(M, d.L, d.x, self.S_net_closed, d.planforms(), nphi=7)
        tab = d.p.get("cfd_fuselage", {}).get("table", {})
        if tab:
            # Fuselage pressure drag from axisymmetric Euler CFD of the real open-inlet body (lip + outer wall). The truncated-series area rule
            # under-predicts blunt-ended and boat-tailed bodies (4x on the previous aft body), so only the wing/tail increment is taken from it.
            vf = wave_drag_DoQ(M, d.L, d.x, self.S_net_closed, [], nphi=1)
            Ms = sorted(float(k) for k in tab); Ds = [tab[str(k) if str(k) in tab else repr(k)]["DoQ"] for k in Ms]
            wt = d.p.get("cfd_wing_tail")
            if wt and "fin_table" in wt:
                # Component form (Rev C): wing + horizontal tail + body-junction interference from the 3-D CFD at M1.1, scaled with 1/beta (linear theory);
                # fin from fin-on-cylinder CFD at M1.02/1.1/1.2 (the fin sits near sonic normal Mach, so 1/beta is not valid for it), held flat above M1.2.
                b11 = np.sqrt(wt["M"]**2-1)
                other = wt["other_DoQ"]*b11/np.sqrt(max(M*M-1, 1e-3))
                tab = wt["fin_table"]; Mf = sorted(float(k) for k in tab); Df = [tab[repr(k)] if repr(k) in tab else tab[str(k)] for k in Mf]
                inc = other + float(np.interp(M, Mf, Df))
            elif wt:   # CFD wing/tail/interference increment, scaled by 1/beta from the CFD Mach number
                inc = wt["DoQ"]*np.sqrt(wt["M"]**2-1)/np.sqrt(max(M*M-1, 1e-3))
            else: inc = (v-vf)*1.10
            sc = float(d.p.get("cfd_inc_scale", 1.0))   # Rev G.2: increment (wing, fins, canard, junction) recalibrated to the converged 3-D Euler splits of F.2 and G.0 at M1.05, 9 km (cfd/converge, PR #86): x1.87 ASSUMED to hold for M >= 1.0, blended in over M 0.95-1.0
            if sc != 1.0: t = float(np.clip((M-0.95)/0.05, 0, 1)); sc = 1.0+(sc-1.0)*t*t*(3-2*t)
            return inc*sc + float(np.interp(M, Ms, Ds))
        return v*1.10   # E factor: 10 % for non-ideal pressure recovery/ shock-boundary-layer effects (ASSUMED, +/-)

    def _Mcrit(self):
        d = self.d; w = d.wing
        kappa = 0.87  # supercritical-ish thin biconvex ASSUMED
        Mdd = kappa/np.cos(w["sweep_le"]*0.85) - w["tc"]/np.cos(w["sweep_le"]*0.85)**2 - 0.0   # Korn, CL~0
        # body-dominated: also limited by fineness; take min with slender-body onset
        return min(Mdd-0.108, 0.88)

    # ---------------- friction
    def friction_DA(self, M):
        """Return friction drag area (Cd*S) [m2] total with form factors and excrescence."""
        d = self.d; T, p, rho, a, mu = isa(self.h); V = M*float(a); k = d.p["surface"]["roughness_m"]
        ffw, ffb = form_factors(d)
        tot = 0.0
        # fuselage
        Re = float(rho)*V*d.L/float(mu); tot += cf_flat(Re, M, d.L, k)*ffb*d.fus_wetted()
        for s in (d.wing, d.htail):
            Re = float(rho)*V*s["mac"]/float(mu); tot += cf_flat(Re, M, s["mac"], k)*ffw(s, M)*2.0*s["area"]*(1+0.25*s["tc"])
        s = d.vtail; Re = float(rho)*V*s["mac"]/float(mu); tot += cf_flat(Re, M, s["mac"], k)*ffw(s, M)*2.0*s["area"]*(1+0.25*s["tc"])*d.p["vtail"]["count"]
        return tot*(1+d.p["surface"]["excrescence_frac"])

    def base_DA(self, M):
        cpb = -0.16 if M > 1 else -0.10 -0.06*max(M-0.6, 0)/0.4
        return -cpb*self.A_base_exposed

    # ---------------- lift
    def CLalpha_wing(self, M):
        """Wing (reference-area) lift slope per rad: linear supersonic with low-AR slender limit, subsonic Helmbold/Polhamus blend."""
        w = self.d.wing; AR = w["ar"]
        if M < 0.85:
            b = np.sqrt(1-M*M); k = 1.0
            return 2*np.pi*AR/(2+np.sqrt(4+(AR*b/k)**2*(1+np.tan(w["sweep_le"]*0.9)**2/b**2)))
        elif M < 1.15:
            lo = self.CLalpha_wing(0.8); hi = self.CLalpha_wing(1.2)
            t = (M-0.85)/0.30; return lo + (hi-lo)*(3*t*t-2*t**3)
        beta = np.sqrt(M*M-1)
        a_inf = 4/beta
        ab = AR*beta
        return min(a_inf*(1-1/(2*ab))*1.0 if ab > 1 else np.pi*AR/2*(1+0.0), np.pi*AR/2*(1+0.5*max(0, 1-ab)))*1.0 if ab < 1 else a_inf*(1-1/(2*ab))

    def CLalpha_total(self, M):
        d = self.d; w = d.wing
        rs = d.r[np.argmin(np.abs(d.x-w["x_le"]))]/w["semi"]
        Kwb = (1+rs)**2*0.7   # slender-body carry-over, 30 % knock-down for body-boundary-layer/non-slender
        return self.CLalpha_wing(M)*Kwb

    # ---------------- drag polar
    def cd_parts(self, M, CL=None, q=None):
        d = self.d; S = d.Sref
        Wf = self.wave_DoQ(M)
        fr = self.friction_DA(M); bs = self.base_DA(M)
        d0 = (fr + bs)/S
        wv = Wf/S
        if CL is None: CL = 0.0
        a = self.CLalpha_total(M)
        if M < 0.9: k = 1/(np.pi*d.wing["ar"]*0.75) + 0
        else: k = 1/a
        cdi = CL*CL*k*1.2          # +20 % trim/ interference
        return dict(fric=fr/S, base=bs/S, wave=wv, ind=cdi, total=d0+wv+cdi)

    def drag(self, M, W, h=None):
        h = self.h if h is None else h
        T, p, rho, a, mu = isa(h); V = M*float(a); q = 0.5*float(rho)*V*V
        CL = W/(q*self.d.Sref)
        c = self.cd_parts(M, CL)
        return q*self.d.Sref*c["total"], c, q, CL

if __name__ == "__main__":
    from .design import Design
    d = Design(); A = Aero(d)
    print("A_cap %.4f  A_base_exp %.5f  Swet_fus %.2f" % (A.A_cap, A.A_base_exposed, d.fus_wetted()))
    W = 24.9*9.81*0.8
    print(" M    CDwave  CDfric   CDtot   D[N]   Tinst[N]  T/D")
    for M in (0.6, 0.8, 0.9, 1.0, 1.05, 1.1, 1.2, 1.3):
        D, c, q, CL = A.drag(M, W)
        T = d.engine.perf(M, A.h, install=d.p["engine"]["install_loss"])[0]*d.n_eng
        print("%.2f  %.4f  %.4f  %.4f  %6.0f  %6.0f  %.2f   CL=%.3f" % (M, c["wave"], c["fric"], c["total"], D, T, T/D, CL))
