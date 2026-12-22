"""Thrust-lever study at M1.05, 9 km (and 8 km) for the P550 + ABM reheat module.  First-principles 1-D model (own, not the P1000-scaled deck):
core state (md, pt5, Tt5) from the P550 geometry file, rating by exponents calibrated to the deck law (thrust ~ (1+ob)^k), reheat by Rayleigh heat addition,
burned-gas properties and dissociation from the Cantera equilibrium table (out/chemA.json), choked or C-D nozzle, installed factor and Reynolds factor from the
predecessor chain.  Each lever: net N delta vs baseline with the SAME sampled parameters (P10/P50/P90).  -> out/levers.json, figs/figL1_levers.png"""
import json, math, os, io, contextlib
import numpy as np
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = json.load(open(os.path.join(HERE, "..", "out", "p550.json")))["geo"]
CA = json.load(open(os.path.join(HERE, "out", "chemA.json")))["equilibrium"]
R = 287.0; LHV = 43.0e6
def atm(h): 
    T = 288.15-6.5e-3*h if h <= 11000 else 216.65; p = 101325*(T/288.15)**5.2559; return T, p, math.sqrt(1.4*R*T)
# burned-gas table: (f_burnt per kg vitiated air) -> Tt7 equilibrium, gamma, R, cp   (eta=1 curve, adiabatic from 1131 K)
FB = np.array([0.0, 0.0188, 0.0283, 0.0377, 0.0471]); TT = np.array([1131.0]+[CA[str(f)]["1.0"]["Tt7"] if str(f) in CA else CA[f]["1.0"]["Tt7"] for f in ("0.0188", "0.0283", "0.0377", "0.0471")])
GM = np.array([1.33]+[CA[f]["1.0"]["gamma"] for f in ("0.0188", "0.0283", "0.0377", "0.0471")]); RR = np.array([287.0]+[CA[f]["1.0"]["R"] for f in ("0.0188", "0.0283", "0.0377", "0.0471")])
def Tt_of(fb): return float(np.interp(fb, FB, TT))
def fb_of(Tt): return float(np.interp(Tt, TT[:4], FB[:4]))      # up to 2225 K (phi 0.90), monotone region
def state(h, M, rate, k, a=1.5, inlet=1.0, extra_dT=85.0):
    """core state with rpm rating `rate`: md ~ (1+r)^a, pt5 ~ (1+r)^b, Tt5 + extra_dT*(r/0.06).  b is set so that dry net thrust gain = (1+r)^k at 6 %."""
    T0, p0, a0 = atm(h); V0 = M*a0; g = GEO[str(h)]
    return dict(T0=T0, p0=p0, V0=V0, md0=g["md"], m50=g["m5"], pt50=g["pt5_kPa"]*1e3, Tt50=g["Tt5"], rate=rate, k=k, a=a, inlet=inlet, dT=extra_dT)
def core(st, b):
    r = st["rate"]; s = (1+r)
    md = st["md0"]*s**st["a"]*st["inlet"]; m5 = st["m50"]*s**st["a"]*st["inlet"]; pt5 = st["pt50"]*s**b*st["inlet"]; Tt5 = st["Tt50"]+st["dT"]*r/0.06
    return md, m5, pt5, Tt5
def nozzle_gross(m, Tt, pt, p0, gam, Rg, Cv=0.98, cd_area_ratio=None, Cvd=0.97):
    """gross thrust N.  convergent choked: Cv on jet velocity; C-D: expanded to ambient (cd_area_ratio=None means ideal expansion to p0 if NPR above design), real Cvd (divergence, friction)."""
    g = gam; crit = ((g+1)/2)**(g/(g-1)); NPR = pt/p0
    if NPR <= crit: V = math.sqrt(2*g/(g-1)*Rg*Tt*(1-(p0/pt)**((g-1)/g))); return Cv*m*V, NPR
    Vs = math.sqrt(2*g*Rg/(g+1)*Tt); pe = pt/crit; Te = Tt*2/(g+1); Ae = m/(pe/(Rg*Te)*Vs)
    if cd_area_ratio is None: return Cv*m*Vs+(pe-p0)*Ae, NPR            # convergent: Cv on momentum term (pressure term kept)
    # C-D with exit/throat area ratio AR (fixed): isentropic exit Mach from AR; exit pressure may be under/over-expanded
    AR = cd_area_ratio; f = lambda M: (1/M)*((2/(g+1))*(1+(g-1)/2*M*M))**((g+1)/(2*(g-1)))-AR
    Me = brentq(f, 1.0001, 4.0); Pe = pt/(1+(g-1)/2*Me*Me)**(g/(g-1)); Te2 = Tt/(1+(g-1)/2*Me*Me); Ve = Me*math.sqrt(g*Rg*Te2); Aex = AR*Ae
    return Cvd*m*Ve+(Pe-p0)*Aex, NPR
def reheat(m5, Tt5, pt5, Tt7, eta, cold, D, eta_d=None):
    """Fuel is METERED for the design efficiency eta_d (default = eta): f = fb_target/eta_d.  Actual burnt fraction f*eta sets the actual Tt7 from the Cantera equilibrium table
    (dissociation included).  Warmer inlet (rating) needs less fuel: adj = cp*dTt5/LHV."""
    eta_d = eta_d or eta; adj = 1300.0*(Tt5-1131.0)/LHV
    f = max(fb_of(Tt7)-adj, 0.0)/eta_d; fb = f*eta+adj; Tt7a = Tt_of(fb); mf = f*m5; mn = m5+mf; gam = float(np.interp(fb, FB, GM)); Rg = float(np.interp(fb, FB, RR))
    A = math.pi/4*D*D; M1 = brentq(lambda M: math.sqrt(gam/Rg)*M*(1+(gam-1)/2*M*M)**(-(gam+1)/(2*(gam-1)))*pt5*(1-cold/2)*A/math.sqrt(Tt5)-m5, 0.01, 0.99)
    tau = Tt7a/Tt5; g = gam
    ttr = lambda M: ((1+g*M1*M1)/(1+g*M*M))**2*(M*M/(M1*M1))*((1+(g-1)/2*M*M)/(1+(g-1)/2*M1*M1))
    if ttr(1.0) < tau: return None
    M2 = brentq(lambda M: ttr(M)-tau, M1, 1.0); pr = (1+g*M1*M1)/(1+g*M2*M2)*((1+(g-1)/2*M2*M2)/(1+(g-1)/2*M1*M1))**(g/(g-1))
    return dict(mf=mf, f=f, pt7=pt5*(1-cold)*pr, gam=gam, Rg=Rg, M1=M1, M2=M2, mn=mn, Tt7a=Tt7a)
BASE = dict(h=9000, M=1.05, rate=0.06, Tt7=2000.0, eta=0.89, cold=0.020, D=0.127, Cv=0.975, AR=None, Cvd=0.97, inlet=1.0, base_rec=0.0, unfuel_loss=0.0, k=3.0, rr=0.876, re_w=0.5, inst=0.937)
def calibrate_b(k, h=9000, M=1.05, a=1.5):
    st = state(h, M, 0.0, k, a); md0, m50, pt50, Tt50 = core(st, 2.0); T0, p0, V0 = st["T0"], st["p0"], st["V0"]
    F0 = nozzle_gross(m50, Tt50, pt50, p0, 1.33, R)[0]-md0*V0
    def dry(b):
        s = state(h, M, 0.06, k, a); md, m5, pt5, Tt5 = core(s, b); return nozzle_gross(m5, Tt5, pt5, p0, 1.33, R)[0]-md*V0
    return brentq(lambda b: dry(b)/F0-(1.06)**k, -8.0, 8.0)
def net(c, dry=False):
    h, M = c["h"], c["M"]; st = state(h, M, c["rate"], c["k"], 1.5, c["inlet"]); b = calibrate_b(c["k"], h, M) if "b" not in c else c["b"]
    md, m5, pt5, Tt5 = core(st, b); p0, V0 = st["p0"], st["V0"]; ram = md*V0
    if dry: return (nozzle_gross(m5, Tt5, pt5, p0, 1.33, R, c["Cv"])[0]-ram)*c["inst"]
    rh = reheat(m5, Tt5, pt5, c["Tt7"], c["eta"], c["cold"], c["D"], c.get("eta_d", 0.89))
    if rh is None: return float("nan")
    Fg, NPR = nozzle_gross(rh["mn"], rh["Tt7a"], rh["pt7"], p0, rh["gam"], rh["Rg"], c["Cv"], c["AR"], c["Cvd"])
    Fg *= (1-c["unfuel_loss"]); F = Fg-ram+c["base_rec"]
    return F*c["inst"]*(1-c["re_w"]*(1-c["rr"])) , rh, NPR
if __name__ == "__main__":
    for k in (2.6, 3.0, 3.5): print("b for k", k, calibrate_b(k))
    r = net(BASE); print("base net N", r[0], "M1", r[1]["M1"], "mf g/s", r[1]["mf"]*1e3, "NPR", r[2])
    print("dry net 6%", net(BASE, dry=True), "dry net 0%", net(dict(BASE, rate=0.0), dry=True))
