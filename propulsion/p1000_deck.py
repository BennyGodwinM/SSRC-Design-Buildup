"""SSRC-1 propulsion workstream: JetCat P1000-PRO turbojet cycle deck (thrust, fuel flow, EGT, rpm vs Mach and altitude).

Differences from src/ssrc/engine.py (which stays untouched; this module is a stand-alone cross-check):
 * Component efficiencies (eta_c, eta_t) AND T4 are calibrated to THREE datasheet numbers (thrust 1100 N, SFC 0.136 kg/N/h, EGT 750 C),
   so the static EGT matches the datasheet instead of the 842 C the old model gave.
 * Fixed-geometry choked exhaust nozzle is enforced (mass-flow function constant), so T4 and EGT come out of the match at each flight
   condition instead of being held at the static value.
 * Control is physical rpm fraction n (ECU holds n=1 unless EGT cap is hit; then n is reduced to meet the cap).
Run:  python3 propulsion/p1000_deck.py   (from repo root, needs numpy/scipy)
Sources: see propulsion/SOURCES.md.  All thrust numbers are UNINSTALLED net unless stated; installation handled in installation.py.
"""
import json, os, sys
import numpy as np
from scipy.optimize import brentq, least_squares
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
from ssrc.atmos import isa, R

CP_C, CP_H, GAM_H, LHV = 1005.0, 1148.0, 1.333, 43.0e6
# ---- datasheet inputs (JetCat P1000-PRO V1.2 07/2025 [S1]; Basic Technical Information 2023-01-02 [S2]) ----
DS = dict(F=1100.0, mdot=1.8, PR=4.0, sfc=0.136/3600, egt_C=750.0, egt_start_C=900.0, egt_t4_max_C=800.0,
          rpm_max=61500.0, rpm_idle=19000.0, mass_kg=11.0, dia_m=0.234, fuel_ml_min_max=3200.0, fuel_ml_min_idle=550.0,
          ops_max_mach=0.9, ops_max_alt_m=10000.0, start_max_alt_m=6000.0, start_max_v=150.0)

class P1000:
    def __init__(s, flow_exp=1.2, egt_cap_C=750.0, sfc=None, eta_c=0.74, pr0=None, mdot=None, n_idle=19000/61500, duct=None):
        # duct: None = static-calibration value 0.985 everywhere (original Rev E model); else callable h_m -> total-pressure recovery of the flight duct (M>0)
        s.duct = duct
        s.flow_exp = flow_exp; s.cap = egt_cap_C+273.15; s.eta_c = eta_c
        s.sfc = sfc or DS["sfc"]; s.pr0 = pr0 or DS["PR"]; s.md0 = mdot or DS["mdot"]
        s.n_idle = n_idle
        s._calibrate()

    # --- thermodynamics at one point, given rpm fraction n and T4 ---
    def _state(s, T4, M, h, n, eta_c=None, eta_t=None, rig=None):
        eta_c = eta_c or s.eta_c; eta_t = eta_t or s.eta_t
        T0, p0, rho0, a0, _ = isa(h); T0, p0, a0 = float(T0), float(p0), float(a0)
        V0 = M*a0; Tt2 = T0*(1+0.2*M*M); pt0 = p0*(1+0.2*M*M)**3.5
        eta_r = 1 - 0.075*(M-1)**1.35 if M > 1 else 1.0     # MIL-E-5008B fit [S6]; UNVERIFIED primary
        pt2 = pt0*eta_r*(0.985 if (M == 0 or s.duct is None) else s.duct(h)); th2 = Tt2/288.15
        if rig: pt2, Tt2, p0, V0 = rig; th2 = Tt2/288.15      # test-rig plenum: (pt2 [Pa], Tt2 [K], exhaust ambient p0 [Pa], V0 = 0)
        Nc = n/np.sqrt(th2)
        x0 = s.pr0**0.2857-1; PR = (1+x0*Nc**2)**(1/0.2857)
        md = s.md0*(pt2/101325.0)/np.sqrt(th2)*Nc**s.flow_exp
        Tt3 = Tt2*(1+(PR**0.2857-1)/eta_c); pt4 = pt2*PR*0.95
        f = max(CP_H*(T4-Tt3)/(0.97*LHV-CP_H*T4), 0.0)
        dT45 = CP_C*(Tt3-Tt2)/(0.99*CP_H*(1+f)); Tt5 = T4-dT45
        prt = (1-dT45/(T4*eta_t))**(-GAM_H/(GAM_H-1)); pt5 = pt4/prt*0.98
        return dict(T0=T0, p0=p0, V0=V0, Tt2=Tt2, pt2=pt2, PR=PR, md=md, Tt3=Tt3, f=f, Tt5=Tt5, pt5=pt5, Nc=Nc, th2=th2, T4=T4)

    @staticmethod
    def _thrust(st):
        md, f, Tt5, pt5, p0, V0 = st["md"], st["f"], st["Tt5"], st["pt5"], st["p0"], st["V0"]
        mn = md*(1+f)
        if pt5/p0 > 1.893:
            Vj = np.sqrt(2*GAM_H*R/(GAM_H+1)*Tt5); pe = pt5/1.893; Te = Tt5*2/(GAM_H+1); Ae = mn/(pe/(R*Te)*Vj)
            F = mn*Vj+(pe-p0)*Ae-md*V0
        else:
            Vj = np.sqrt(2*CP_H*Tt5*(1-(p0/pt5)**((GAM_H-1)/GAM_H))); F = mn*Vj-md*V0
        return F

    def _noz(s, st):          # choked-nozzle mass-flow function (fixed area => constant)
        return st["md"]*(1+st["f"])*np.sqrt(st["Tt5"])/st["pt5"]

    def _calibrate(s):
        """Two datasheet numbers (thrust, SFC) fix eta_t and T4 for a chosen eta_c (the compressor map is unknown, so eta_c is an
        ensemble parameter). The model total temperature behind the turbine then differs from the datasheet probe EGT (750 C) by a
        constant offset d_egt (probe recovery/radiation, cooling-air mixing, flow-model error). In flight the ECU limit acts on
        probe EGT = Tt5 - d_egt."""
        def res(x):
            et, T4 = x; st = s._state(T4, 0, 0, 1.0, s.eta_c, et)
            return [(s._thrust(st)-DS["F"])/DS["F"], (st["f"]*st["md"]/s._thrust(st)-s.sfc)/s.sfc]
        sol = least_squares(res, [0.82, 1250.0], bounds=([0.5, 900], [0.95, 1700]))
        s.eta_t, s.T4_static = sol.x; s.cal_resid = res(sol.x)
        st0 = s._state(s.T4_static, 0, 0, 1.0); s.Tt5_static = st0["Tt5"]; s.d_egt = st0["Tt5"]-(DS["egt_C"]+273.15)
        s.K = s._noz(st0)

    def _solve_T4(s, M, h, n, rig=None):
        def r(T4): return s._noz(s._state(T4, M, h, n, rig=rig))/s.K-1
        lo, hi = 900.0, 1900.0
        try: return brentq(r, lo, hi)
        except ValueError: return np.nan

    def point(s, M, h, n=1.0, cap=True):
        """Net uninstalled thrust [N], fuel flow [kg/s], EGT [K], etc. ECU: n=1 unless EGT cap exceeded -> reduce n until cap met."""
        T4 = s._solve_T4(M, h, n); st = s._state(T4, M, h, n); lim = False
        if cap and st["Tt5"]-s.d_egt > s.cap+0.5:
            def g(x):
                t = s._solve_T4(M, h, x); return np.nan if np.isnan(t) else s._state(t, M, h, x)["Tt5"]-s.d_egt-s.cap
            xs = np.linspace(0.6, n, 30); gs = [g(x) for x in xs]; ok = [(a, b) for a, b, ga, gb in zip(xs[:-1], xs[1:], gs[:-1], gs[1:]) if ga*gb < 0]
            if ok: n = brentq(g, *ok[-1]); T4 = s._solve_T4(M, h, n); st = s._state(T4, M, h, n); lim = True
        F = s._thrust(st)
        return dict(M=M, h=h, n=n, rpm=n*DS["rpm_max"], F=F, mf=st["f"]*st["md"], md=st["md"], egt_C=st["Tt5"]-s.d_egt-273.15, T4_C=T4-273.15, PR=st["PR"],
                    Tt2=st["Tt2"], pt2=st["pt2"], Nc=st["Nc"], egt_limited=lim, sfc=st["f"]*st["md"]/F*3600 if F > 0 else np.nan)

def deck(e, Ms, hs, **kw):
    return [e.point(M, h, **kw) for h in hs for M in Ms]

if __name__ == "__main__":
    e = P1000()
    print("eta_c %.3f eta_t %.3f T4 %.0f K (%.0f C); d_egt %.0f K; residuals %s" % (e.eta_c, e.eta_t, e.T4_static, e.T4_static-273.15, e.d_egt, np.round(e.cal_resid, 4)))
    for M, h in [(0, 0), (0.6, 0), (0.9, 3000), (1.1, 4000), (1.1, 5000), (1.2, 5000)]:
        p = e.point(M, h); print(M, h, "F %.0f mf %.4f EGT %.0f T4 %.0f n %.3f PR %.2f lim %s" % (p["F"], p["mf"], p["egt_C"], p["T4_C"], p["n"], p["PR"], p["egt_limited"]))

def rig_point(e, pt2_bar, Tt2_K, p0_Pa=101325.0, n=1.0):  # pt2_bar = plenum total pressure upstream of a bellmouth with 0.985 recovery
    """Predicted bare-engine result on a pressurised-plenum rig (no ram drag, exhaust to sea-level ambient)."""
    rig = (pt2_bar*1e5*0.985, Tt2_K, p0_Pa, 0.0)   # 0.985 = same duct/bellmouth loss as the static calibration point
    T4 = e._solve_T4(0, 0, n, rig=rig); st = e._state(T4, 0, 0, n, rig=rig)
    return dict(F=e._thrust(st), mf=st["f"]*st["md"], md=st["md"], egt_C=st["Tt5"]-e.d_egt-273.15, PR=st["PR"], Nc=st["Nc"])


# ---- duct recovery scenarios (inlet_nozzle workstream, PR #27: inlet_nozzle/results/duct_design.json, REPORT.md Sec. 3) ----
# Loss 4.6 % at 3 km (9,840 ft) and 5.2 % at 5 km (16,400 ft) for the Rev E duct; 3.3 % at 3 km with a 0.05 m throat and 2.8 deg half-angle.
# Linear in altitude (outside 3-5 km held at the nearest end value is NOT assumed: extrapolated linearly, clipped to 0-8 %). ASSUMED screening model, +/-25 % on the thrust effect.
def duct_revE(h): return 1-min(max(0.046+(h-3000)/2000*0.006, 0.0), 0.08)
def duct_short(h): return 1-min(max(0.033*(1+(h-3000)/2000*0.13), 0.0), 0.08)
