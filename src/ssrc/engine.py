"""Simplified single-spool turbojet cycle model, calibrated to a rated static sea-level point.

Purpose: Mach/altitude dependence of net thrust and fuel flow for micro-turbojets whose data sheets
give only static numbers. Uncertainty +/-15 % on installed thrust at M>1 (no component maps).

Assumptions (all documented in report Sec. 5):
 * Compressor speed is limited at the mechanical maximum, so corrected speed N/sqrt(theta2) falls with ram temperature.
   Pressure-rise parameter scales with corrected speed squared; corrected flow scales with corrected speed**FLOW_EXP.
 * Turbine inlet temperature T4 held at the static value (controller / metallurgy limit).
 * Convergent nozzle, choked when NPR>1.893; nozzle area matched by continuity.
 * Inlet recovery per MIL-E-5008B for a pitot inlet; installation losses as a constant factor.
"""
import numpy as np
from dataclasses import dataclass
from scipy.optimize import brentq
from .atmos import isa, GAMMA, R

CP_C, CP_H = 1005.0, 1148.0
GAM_H = 1.333
LHV = 43.0e6
FLOW_EXP = 1.2

@dataclass
class Engine:
    name: str
    thrust_sl: float      # N static SL ISA (bare)
    mdot_sl: float        # kg/s
    mass: float           # kg (dry, with ECU/pump estimates)
    diameter: float       # m
    length: float         # m
    sfc_sl: float         # kg/N/h
    pr0: float = 3.6      # static compressor pressure ratio (assumed)
    eta_c: float = 0.74
    eta_t: float = 0.82
    t4: float = None      # calibrated
    source: str = ""
    ab_T: float = None    # reheat (afterburner) exit total temperature [K]; None = dry engine
    ab_eta: float = 0.85  # reheat combustion efficiency (ASSUMED; small flame holders are poor, cf. Wren MW54 afterburner tests)
    ab_dp: float = 0.05   # cold-flow total-pressure loss of reheat duct + flame holder (ASSUMED)
    rating_gain: float = 1.0   # Rev G: dash rpm/EGT rating thrust multiplier applied with reheat (ASSUMED)

    def __post_init__(self):
        self.t4 = self._calibrate()

    def _cycle(self, T4, M, h, throttle=1.0, ab=True):
        T0, p0, rho0, a0, _ = isa(h); T0=float(T0); p0=float(p0); a0=float(a0)
        V0 = M*a0
        Tt2 = T0*(1+0.2*M*M); pt0 = p0*(1+0.2*M*M)**3.5
        if M > 1: eta_r = 1 - 0.075*(M-1)**1.35
        else: eta_r = 1.0
        pt2 = pt0*eta_r*0.985              # inlet recovery * duct loss
        th2 = Tt2/288.15
        Nc = 1/np.sqrt(th2)                # corrected speed ratio at max physical rpm
        # pressure ratio: (PR^((g-1)/g) - 1) ~ Nc^2 (work coefficient)
        x0 = self.pr0**(0.2857) - 1
        PRc = (1 + x0*Nc**2*throttle**0.5)**(1/0.2857)
        mdot = self.mdot_sl*(pt2/101325.0)/np.sqrt(th2)*Nc**(FLOW_EXP-0.0)*(0.5+0.5*throttle)
        Tt3 = Tt2*(1 + (PRc**0.2857-1)/self.eta_c)
        T4t = min(T4, Tt3 + throttle*(T4-Tt3))
        pt4 = pt2*PRc*0.95
        # fuel: energy balance (burner eff 0.97)
        f = CP_H*(T4t - Tt3)/(0.97*LHV - CP_H*T4t)*1.0
        f = max(f, 0.0)
        # turbine drives compressor
        dT45 = CP_C*(Tt3-Tt2)/(0.99*CP_H*(1+f))
        Tt5 = T4t - dT45
        if Tt5 <= 0: return 0.0, 0.0, mdot
        prt = (1 - dT45/(T4t*self.eta_t))**(-GAM_H/(GAM_H-1))
        pt5 = pt4/prt*0.98
        self._last_Tt5 = Tt5; self._last_pt4 = pt4
        Tt7, pt7 = Tt5, pt5; fab = 0.0
        if self.ab_T and ab and throttle >= 0.999 and self.ab_T > Tt5:
            # reheat: fuel added per kg of core air, hot (Rayleigh-type) loss grows with temperature ratio; variable-area nozzle assumed (choked area opens ~ sqrt(Tt7)*pt5/pt7)
            fab = (1+f)*CP_H*(self.ab_T-Tt5)/(self.ab_eta*LHV-CP_H*self.ab_T)
            pt7 = pt5*(1-self.ab_dp-0.04*(self.ab_T/Tt5-1)); Tt7 = self.ab_T
            f = f + fab                                  # total fuel per kg air for the exit mass flow / fuel bookkeeping
        npr = pt7/p0
        if npr > 1.893:
            Vj = np.sqrt(2*GAM_H*R/(GAM_H+1)*Tt7)
            pe = pt7/1.893; Te = Tt7*2/(GAM_H+1)
            rhoe = pe/(R*Te)
            Ae = mdot*(1+f)/(rhoe*Vj)
            F = mdot*(1+f)*Vj + (pe-p0)*Ae - mdot*V0
        else:
            Vj = np.sqrt(2*CP_H*Tt7*(1-(p0/pt7)**((GAM_H-1)/GAM_H)))
            F = mdot*((1+f)*Vj - V0)
        if fab > 0: F *= self.rating_gain
        mf = f*mdot
        return F, mf, mdot

    def _calibrate(self):
        def err(T4):
            F, mf, md = self._cycle(T4, 0.0, 0.0, ab=False)
            return F - self.thrust_sl
        # mass flow is an input at static; scale handled by mdot_sl
        return brentq(err, 900, 1900)

    def perf(self, M, h, throttle=1.0, install=0.97):
        """Installed net thrust [N] and fuel flow [kg/s] (x install losses on thrust)."""
        F, mf, md = self._cycle(self.t4, M, h, throttle)
        return install*F, mf, md

ENGINES = {
 # Manufacturer data sheets (JetCat PRO 2024 table, P550/P1000 data sheets; see docs/research/notes/propulsion_and_inlets.md).
 # "+" in mass = ECU, pump, valves, starter allowance ASSUMED (0.9-1.2 kg). Lengths ASSUMED from table scaling.
 "P300": Engine("JetCat P300-PRO", 300, 0.50, 2.87+0.7, 0.130, 0.30, 0.146, pr0=3.55, source="JetCat PRO 2024 table; accessories ASSUMED"),
 "P400": Engine("JetCat P400-PRO-LN", 425, 0.67, 4.01+0.8, 0.150, 0.36, 0.148, pr0=3.8, source="JetCat PRO 2024 table; accessories ASSUMED"),
 "P550": Engine("JetCat P550-PRO-GH", 550, 0.93, 4.90+0.9, 0.175, 0.40, 0.144, pr0=3.8, source="JetCat P550-PRO data sheet; accessories ASSUMED"),
 "P1000": Engine("JetCat P1000-PRO", 1100, 1.80, 11.35+1.2, 0.234, 0.55, 0.136, pr0=4.0, source="JetCat P1000-PRO data sheet; accessories, length ASSUMED"),
 "TJ100": Engine("PBS TJ100", 1200, 2.2, 17.6, 0.272, 0.625, 0.116, pr0=4.0, source="PBS TJ100 (Wikipedia 1100-1250 N, 17.6 kg); mdot ASSUMED; exceeds practical mass budget"),

 # ---- Rev D engine study options (analysis/engine_study.json). Reheat modules are ASSUMED designs: no commercial micro-reheat exists.
 "P1000AB": Engine("JetCat P1000-PRO + reheat module", 1100, 1.80, 11.35+1.2+2.4, 0.234, 0.55+0.45, 0.136, pr0=4.0, ab_T=1450.0, source="P1000 data sheet + ASSUMED 0.45 m, 2.4 kg reheat module with variable nozzle"),
 "P550AB": Engine("JetCat P550-PRO + reheat module", 550, 0.93, 4.90+0.9+1.8, 0.175, 0.40+0.40, 0.144, pr0=3.8, ab_T=1450.0, source="P550 data sheet + ASSUMED 0.40 m, 1.8 kg reheat module"),
 # Rev G (customengine PR #92, invention/p550): single P550-GH + 2000 K dash reheat (0.40 m, two-position nozzle), 6 % rpm rating ~ x1.12 thrust (report samples 1.07-1.20)
 "P550RG": Engine("JetCat P550-PRO-GH + 2000 K dash reheat", 550, 0.93, 4.90+0.5+3.4, 0.1786, 0.416, 0.144, pr0=3.8, ab_T=2000.0, ab_eta=0.80, ab_dp=0.06, rating_gain=1.19, source="JetCat 2024 table + PR #92 reheat module (ASSUMED); rating gain = deck law (1+r)^k, r 6 %, k 2.6-3.5 mean 3.05 -> x1.16-1.23 (G.2 rc2 correction; was 1.12 = a 4 % rating)"),
 "TJ150": Engine("PBS TJ150", 1500, 2.6, 17.1, 0.272, 0.636, 0.116, pr0=4.0, source="PBS TJ150 (1500 N, 17.1 kg, 636 mm, 272 mm: pbs.cz / Wikipedia); mdot, SFC ASSUMED"),
}

if __name__ == "__main__":
    for k, e in ENGINES.items():
        print(k, "T4=%.0f K" % e.t4, "SFC_sl=%.3f kg/N/h (data %.3f)" % (e.perf(0,0)[1]/e.perf(0,0)[0]*3600, e.sfc_sl))
        for h in (0, 3000):
            print("  h=%d:" % h, " ".join("M%.1f:%4.0fN" % (m, e.perf(m, h)[0]) for m in (0, .6, .9, 1.0, 1.2, 1.4)))
