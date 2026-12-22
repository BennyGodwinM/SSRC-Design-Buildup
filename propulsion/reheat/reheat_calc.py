"""SSRC-1 P1000 dash-only reheat (afterburner) option: performance, fuel, hot-section transient, mass.  Run from repo root: python3 propulsion/reheat/reheat_calc.py
Method: engine core state (pt5, Tt5, mass flow) from the calibrated deck (propulsion/p1000_deck.py, Rev E duct recovery). Reheat module = diffuser + dump flameholder
(V-gutter ring) + spray bar + liner + two-position/variable nozzle that keeps pt5 equal to the dry value (turbine sees no change). Rayleigh heat addition with combustion
efficiency eta_ab, plus a cold total-pressure loss (flameholder/diffuser). US customary + SI in report.  UNVERIFIED: eta_ab, cold loss, cp (ASSUMED, see report)."""
import json, math, os, sys
import numpy as np
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src")); sys.path.insert(0, os.path.join(ROOT, "propulsion"))
from p1000_deck import P1000, duct_revE, GAM_H, R, LHV
CPW = 1250.0; GW = 1.30      # cp, gamma of burned gas over 1100-1700 K (typical; ASSUMED)
G0 = 9.80665
def rayleigh_pt(M1, tau, g=GW):
    """Return (M2, pt2/pt1) for Rayleigh heat addition giving Tt2/Tt1 = tau from inlet Mach M1."""
    def ttr(M): return ((1+g*M1*M1)/(1+g*M*M))**2*(M*M/(M1*M1))*((1+(g-1)/2*M*M)/(1+(g-1)/2*M1*M1))
    Mc = 1.0
    if ttr(Mc) < tau: return None, None     # thermally choked
    M2 = brentq(lambda M: ttr(M)-tau, M1, Mc)
    pr = (1+g*M1*M1)/(1+g*M2*M2)*((1+(g-1)/2*M2*M2)/(1+(g-1)/2*M1*M1))**(g/(g-1))
    return M2, pr
def Mach_from_flow(md, Tt, pt, A, g=GW):
    f = lambda M: math.sqrt(g/R)*M*(1+(g-1)/2*M*M)**(-(g+1)/(2*(g-1)))*pt*A/math.sqrt(Tt)-md
    return brentq(f, 0.01, 0.99)
def wet(eng, M, h, Tt7, eta=0.8, cold=0.06, A_duct=math.pi/4*0.140**2):
    p = eng.point(M, h); st = eng._state(eng._solve_T4(M, h, p["n"]), M, h, p["n"])
    mg = st["md"]*(1+st["f"]); Tt5, pt5, p0, V0 = st["Tt5"], st["pt5"], st["p0"], st["V0"]
    # dry thrust with same core state, pt5 ideal-expanded (deck definition)
    F_dry = eng._thrust(st)
    # reheat fuel: eta*LHV*mf = (mg+mf)*cp7*Tt7 - mg*cp5*Tt5 -> solve mf
    cp5 = 1148.0
    mf = (mg*(CPW*Tt7-cp5*Tt5))/(eta*LHV-CPW*Tt7)
    M1 = Mach_from_flow(mg, Tt5, pt5*(1-cold/2), A_duct)        # flameholder-plane Mach (diffuser loss share)
    tau = Tt7/Tt5; M2, pr = rayleigh_pt(M1, tau)
    if pr is None: return dict(ok=False, M1=M1)
    pt7 = pt5*(1-cold)*pr
    mn = mg+mf
    # nozzle: choked? (always at these pressure ratios), exit expansion to ambient
    g = GW; NPR = pt7/p0
    if NPR > ((g+1)/2)**(g/(g-1)):
        Vj = math.sqrt(2*g*R/(g+1)*Tt7); pe = pt7/((g+1)/2)**(g/(g-1)); Te = Tt7*2/(g+1); Ae = mn/(pe/(R*Te)*Vj)
        Fg = mn*Vj+(pe-p0)*Ae
    else:
        Vj = math.sqrt(2*CPW*Tt7*(1-(p0/pt7)**((g-1)/g))); Fg = mn*Vj
    F = Fg-st["md"]*V0
    # nozzle throat area needed (choked): A8 = mn*sqrt(Tt7)/(mfp*pt7)
    mfp = math.sqrt(g/R)*(2/(g+1))**((g+1)/(2*(g-1)))
    A8w = mn*math.sqrt(Tt7)/(mfp*pt7)
    mfd = math.sqrt(GAM_H/R)*(2/(GAM_H+1))**((GAM_H+1)/(2*(GAM_H-1))); A8d = mg*math.sqrt(Tt5)/(mfd*pt5)
    return dict(ok=True, M=M, h=h, F_dry=F_dry, F_wet=F, ratio=F/F_dry, mf_dry=st["f"]*st["md"], mf_ab=mf, M1=M1, M2=M2, pt7_pt5=pt7/pt5, Tt5=Tt5, Tt7=Tt7, A8_wet_m2=A8w, A8_dry_m2=A8d,
                area_ratio=A8w/A8d, NPR=NPR, sfc_wet=(st["f"]*st["md"]+mf)/F*3600 if F>0 else None, egt_probe_dry=p["egt_C"])
if __name__ == "__main__":
    eng = P1000(duct=duct_revE)
    perf = json.load(open(os.path.join(ROOT, "analysis/revE_perf.json"))); Dm = {(r["h"], r["M"]): r["D_cfd"] for r in perf["rows"]}
    out = {"cases": [], "assump": dict(cp_burned=CPW, gamma_burned=GW, eta=[0.65, 0.8, 0.9], cold_loss=0.06, A_duct_m2=math.pi/4*0.14**2, duct_dia_mm=140)}
    for h in (3000, 4000, 5000):
        for M in (0.9, 1.02, 1.1, 1.2):
            for Tt7 in (1400.0, 1550.0, 1700.0):
                for eta in (0.65, 0.8, 0.9):
                    r = wet(eng, M, h, Tt7, eta)
                    if r["ok"]:
                        D = Dm.get((float(h), M)); r.update(eta=eta, TD_dry=r["F_dry"]*0.935/D if D else None, TD_wet=r["F_wet"]*0.935/D if D else None, D=D)
                    r.update(case=dict(M=M, h=h, Tt7=Tt7, eta=eta)); out["cases"].append(r)
    # headline: Tt7 1550, eta 0.8
    for r in out["cases"]:
        if r["ok"] and r["case"]["Tt7"] == 1550.0 and r["case"]["eta"] == 0.8 and r["case"]["M"] in (0.9, 1.02, 1.1) and r["case"]["h"] in (3000, 4000, 5000):
            print(r["case"]["M"], r["case"]["h"], "dry %.0f wet %.0f ratio %.2f mf_ab %.4f M1 %.2f pt7/pt5 %.3f A8 x%.2f SFCw %.2f TD %s->%s" % (r["F_dry"], r["F_wet"], r["ratio"], r["mf_ab"], r["M1"], r["pt7_pt5"], r["area_ratio"], r["sfc_wet"], None if r["TD_dry"] is None else round(r["TD_dry"], 2), None if r["TD_wet"] is None else round(r["TD_wet"], 2)))
    json.dump(out, open(os.path.join(HERE, "out/reheat.json"), "w"), indent=1, default=float)
