"""Subsonic-combustion ramjet module (parallel/annular bypass burner) for Mach ~1.0-1.2.  Two independent methods:
 ramjet_numeric : station-by-station with inlet recovery, Rayleigh heat addition in the burner (real flameholder cold loss), nozzle expanded to ambient.
 ramjet_ideal   : closed-form ideal ramjet (Mattingly, Elements of Propulsion, ch.9/10 style) F/mdot0 = a0[ M0 (sqrt(Tt4/T0 ... )) ] as cross-check.
Units SI.  gamma_c 1.4, gamma_b 1.30, cp_b 1250 (ASSUMED burned gas 1500-2000 K)."""
import math, os, sys
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from ssrc.atmos import isa, R
GB, CPB, LHV = 1.30, 1250.0, 43.0e6
def rayleigh(M1, tau, g=GB):
    def ttr(M): return ((1+g*M1*M1)/(1+g*M*M))**2*(M*M/(M1*M1))*((1+(g-1)/2*M*M)/(1+(g-1)/2*M1*M1))
    if ttr(1.0) < tau: return None, None
    M2 = brentq(lambda M: ttr(M)-tau, M1, 1.0)
    pr = (1+g*M1*M1)/(1+g*M2*M2)*((1+(g-1)/2*M2*M2)/(1+(g-1)/2*M1*M1))**(g/(g-1))
    return M2, pr
def ramjet_numeric(M, h, Ac, Tt4, rec_in=0.95, Mb=0.18, cold=0.06, eta_b=0.8, eta_n=0.97, phi=1.0):
    T0, p0, rho0, a0, _ = [float(x) if i != 4 else 0 for i, x in enumerate(isa(h))]
    V0 = M*a0; Tt0 = T0*(1+0.2*M*M); pt0 = p0*(1+0.2*M*M)**3.5
    if M > 1: pt0 *= (1-0.075*(M-1)**1.35)      # shock recovery (MIL-E-5008B fit as in the P1000 deck)
    md = phi*rho0*V0*Ac; pt3 = pt0*rec_in
    tau = Tt4/Tt0; M4, pr = rayleigh(Mb, tau)
    if pr is None: return dict(ok=False)
    mf = md*(CPB*Tt4-1005*Tt0)/(eta_b*LHV-CPB*Tt4); mf = max(mf, 0.0)
    pt4 = pt3*(1-cold)*pr; mn = md+mf
    NPR = pt4/p0
    if NPR > ((GB+1)/2)**(GB/(GB-1)):          # C-D nozzle expanded to ambient (ideal area ratio; eta_n applied to Ve)
        Ve = eta_n*math.sqrt(2*CPB*Tt4*(1-(1/NPR)**((GB-1)/GB)))
    else: Ve = eta_n*math.sqrt(2*CPB*Tt4*(1-(1/NPR)**((GB-1)/GB)))
    F = mn*Ve-md*V0
    # areas: burner flow area (Mb), nozzle throat
    A_b = md*math.sqrt(Tt0)/(math.sqrt(GB/R)*Mb*(1+(GB-1)/2*Mb*Mb)**(-(GB+1)/(2*(GB-1)))*pt3*(1-cold/2))
    mfp = math.sqrt(GB/R)*(2/(GB+1))**((GB+1)/(2*(GB-1))); A_t = mn*math.sqrt(Tt4)/(mfp*pt4)
    return dict(ok=True, F=F, md=md, mf=mf, NPR=NPR, Ve=Ve, V0=V0, A_burner=A_b, D_burner=math.sqrt(4*A_b/math.pi), A_throat=A_t, tau=tau, sfc=mf/F*3600 if F > 0 else float('nan'), Tt0=Tt0, pt0=pt0, M4=M4)
def ramjet_ideal(M, h, Ac, Tt4, pi_d=1.0):
    """Ideal ramjet: isentropic diffuser (pi_d), constant-pressure burner, nozzle ideally expanded; calorically perfect gas gamma=1.4 throughout (textbook)."""
    T0, p0, rho0, a0, _ = [float(x) if i != 4 else 0 for i, x in enumerate(isa(h))]
    g = 1.4; V0 = M*a0; tau_r = 1+0.2*M*M; tau_l = Tt4/T0
    Ve_V0 = math.sqrt(tau_l/tau_r)*M if False else None
    # ideal: Ve = sqrt(2 cp Tt4 (1 - (p0/pt4)^((g-1)/g))), pt4 = pt0*pi_d;  all gas gamma 1.4 cp 1005 here
    pt0 = p0*tau_r**(g/(g-1))*pi_d; Ve = math.sqrt(2*1005*Tt4*(1-(p0/pt0)**((g-1)/g)))
    md = rho0*V0*Ac
    return dict(F=md*(Ve-V0), Ve=Ve, spec=Ve-V0, md=md)
if __name__ == "__main__":
    for M, h in ((1.1, 4000), (1.1, 5000), (1.2, 4000)):
        for Tt4 in (1700, 1900, 2100):
            r = ramjet_numeric(M, h, 0.01, Tt4); i = ramjet_ideal(M, h, 0.01, Tt4)
            print(M, h, Tt4, "F/Ac kN/m2 num %.1f ideal(g1.4) %.1f | md %.2f mf %.3f sfc %.3f NPR %.2f Dburn %.0f mm" % (r["F"]/0.01/1e3, i["F"]/0.01/1e3, r["md"], r["mf"], r["sfc"], r["NPR"], r["D_burner"]*1e3))
