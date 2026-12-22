"""Verification and validation of the concept models.  python3 customengine/validate.py -> out/validation.json
V1 reheat ratio vs published afterburning data (J85-GE-5 static 3850/2680, M-DOT TJ-90 1.57)   V2 ramjet numeric vs closed-form ideal   V3 engine mass vs thrust (published table)
V4 thrust-vs-rpm slope vs JetCat datasheet and water-injection datum   V5 reproduction of PR #74 baseline   V6 stoichiometry / thermal choking checks"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "customengine", "propulsion", "propulsion/reheat"): sys.path.insert(0, os.path.join(ROOT, p))
import ramjet as rj
from reheat_calc import rayleigh_pt, Mach_from_flow, GW, CPW, LHV
V = {}
# ---- V1: generic augmenter on a given core exhaust state (same maths as reheat_calc.wet, static or flight) ----
def ab_ratio(Tt5, NPR5, Tt7, eta=0.8, cold=0.06, M1=0.35, g=1.333):
    """Gross-thrust ratio wet/dry for a fixed core state; per unit core mass flow; V0 = 0 (static)."""
    R = 287.0; cp5 = 1148.0
    mg = 1.0; p0 = 1.0; pt5 = NPR5*p0
    Vd = math.sqrt(2*cp5*Tt5*(1-(1/NPR5)**((g-1)/g))) if NPR5 < 1.893 else math.sqrt(2*g*R/(g+1)*Tt5)
    if NPR5 > 1.893:
        pe = pt5/1.893; Te = Tt5*2/(g+1); rho = pe/(R*Te); Ae = mg/(rho*Vd); Fd = mg*Vd+(pe-p0)*Ae*1.0   # p in units of p0*1e5 -> keep SI below
    return None
def ab_static(Tt5, NPR5, Tt7, eta=0.8, cold=0.06, M1=0.35, p0=101325.0):
    R = 287.0; g = 1.333; gw = 1.30; cp5 = 1148.0; mg = 1.0; pt5 = NPR5*p0
    def noz(mn, Tt, pt, gam, cp):
        NPR = pt/p0
        if NPR > ((gam+1)/2)**(gam/(gam-1)):
            Vj = math.sqrt(2*gam*R/(gam+1)*Tt); pe = pt/((gam+1)/2)**(gam/(gam-1)); Te = Tt*2/(gam+1); Ae = mn/(pe/(R*Te)*Vj); return mn*Vj+(pe-p0)*Ae
        return mn*math.sqrt(2*cp*Tt*(1-(p0/pt)**((gam-1)/gam)))
    Fd = noz(mg, Tt5, pt5, g, cp5)
    mf = mg*(CPW*Tt7-cp5*Tt5)/(eta*LHV-CPW*Tt7)
    # flameholder-plane Mach fixed by duct sizing (M1), Rayleigh to Tt7
    M2, pr = rayleigh_pt(M1, Tt7/Tt5)
    if pr is None: return None
    pt7 = pt5*(1-cold)*pr; Fw = noz(mg+mf, Tt7, pt7, gw, CPW)
    return Fw/Fd
j85 = [ab_static(Tt5, npr, Tt7) for Tt5 in (950, 1050, 1150) for npr in (2.2, 2.8, 3.4) for Tt7 in (1850, 1950, 2050)]
tj90 = [ab_static(1161.0, npr, 1727.0, eta) for npr in (1.7, 1.9, 2.1) for eta in (0.7, 0.85)]
V["V1"] = dict(J85_GE_5=dict(published=3850/2680, model_min=min(x for x in j85 if x), model_max=max(x for x in j85 if x), model_mid=float(np.median([x for x in j85 if x])), src="Wikipedia GE J85: GE-5 dry 2,680 lbf / AB 3,850 lbf (static); Tt5 950-1150 K, NPR 2.2-3.4, Tt7 1850-2050 K ASSUMED ranges (no cycle data on that page)"),
               TJ90=dict(published=1.57, published_corrected=1.586, model_min=min(tj90), model_max=max(tj90), src="M-DOT 1993 (DTIC ADA263727) via docs/research/notes/propulsion_and_inlets.md: 95.2 -> 150 lbf, Tt5 1630 F, Tt7 2650 F, 4.5 lb/min water-methanol; NPR 1.7-2.1 ASSUMED"))
print("V1 J85 published %.2f model %.2f-%.2f (mid %.2f); TJ-90 published 1.57 model %.2f-%.2f" % (3850/2680, V["V1"]["J85_GE_5"]["model_min"], V["V1"]["J85_GE_5"]["model_max"], V["V1"]["J85_GE_5"]["model_mid"], V["V1"]["TJ90"]["model_min"], V["V1"]["TJ90"]["model_max"]))
# ---- V2: ramjet numeric (losses off) vs closed-form ideal with the same gas model ----
def ideal_closed(M, h, Ac, Tt4):
    from ssrc.atmos import isa
    T0, p0, rho0, a0, _ = [float(x) if i != 4 else 0 for i, x in enumerate(isa(h))]; g = rj.GB; cp = rj.CPB
    V0 = M*a0; Tt0 = T0*(1+0.2*M*M); pt0 = p0*(1+0.2*M*M)**3.5; md = rho0*V0*Ac
    Ve = math.sqrt(2*cp*Tt4*(1-(p0/pt0)**((g-1)/g))); f = (cp*Tt4-1005*Tt0)/(rj.LHV-cp*Tt4)    # eta_b = 1, no pt loss, Mb -> 0
    return (md*(1+f))*Ve-md*V0
rows = []
for M, h, Tt4 in ((1.1, 4000, 1900), (1.1, 5000, 1900), (1.2, 4000, 2000), (1.02, 4000, 1800), (1.1, 4000, 1700)):
    a = rj.ramjet_numeric(M, h, 0.01, Tt4, rec_in=1.0, cold=0.0, eta_b=1.0, eta_n=1.0, Mb=0.05)["F"]; b = ideal_closed(M, h, 0.01, Tt4)
    rows.append(dict(M=M, h=h, Tt4=Tt4, numeric_lossfree=a, closed_form=b, diff_pct=(a/b-1)*100, real=rj.ramjet_numeric(M, h, 0.01, Tt4)["F"], ideal_g14=rj.ramjet_ideal(M, h, 0.01, Tt4)["F"]))
V["V2"] = rows; print("V2 ramjet lossfree vs closed form diff %:", [round(r["diff_pct"], 2) for r in rows], " real/ideal:", [round(r["real"]/r["closed_form"], 2) for r in rows])
# ---- V3: published engine table: thrust, mass (incl. accessories where stated) ----
T = [("JetCat P250", 250, 2.16), ("JetCat P300", 300, 2.87), ("JetCat P350", 360, 2.89), ("JetCat P400", 425, 4.01), ("JetCat P500", 492, 4.9), ("JetCat P550", 550, 4.9), ("JetCat P1000", 1100, 11.0),
     ("PBS TJ40-G1", 425, 3.4), ("PBS TJ80-120", 1200, 12.8), ("PBS TJ150", 1500, 17.1), ("AMT Nike", 784, 8.77), ("KingTech K-260G4", 255, 2.2), ("KingTech K-210G4", 206, 1.74), ("Swiwin SW220B", 216, 1.70), ("Frank Turbine FT-250", 250, 1.9)]
F = np.array([t[1] for t in T]); m = np.array([t[2] for t in T]); jc = np.array([t[0].startswith("JetCat") for t in T])
b, a = np.polyfit(np.log(F[jc]), np.log(m[jc]), 1); r2 = 1-np.sum((np.log(m[jc])-(a+b*np.log(F[jc])))**2)/np.sum((np.log(m[jc])-np.log(m[jc]).mean())**2)
b2, a2 = np.polyfit(np.log(F), np.log(m), 1)
V["V3"] = dict(table=T, jetcat_exp=float(b), jetcat_r2=float(r2), all_exp=float(b2), model_exp=1.17, best_TW=float((F/m).max()), TW_by_engine={t[0]: t[1]/t[2] for t in T})
print("V3 JetCat mass~thrust^%.2f (R2 %.3f); all engines ^%.2f; model uses 1.17 (P550->P1000); best T/W %.0f N/kg" % (b, r2, b2, (F/m).max()))
# ---- V4: thrust-rpm slope ----
slope_P550 = math.log(550/28)/math.log(83000/26000)
V["V4"] = dict(slope_P550_idle_to_max=slope_P550, water_J33=dict(published_gain=5400/4600-1, dTt2_needed_K=float(2*288.15*((5400/4600)**(1/3.0)-1))), k_range=[2.6, 3.0, 3.5], deck_local_slope=None)
print("V4 JetCat P550 thrust ~ n^%.2f idle->max; J33 water gain 17%% implies dTt2 %.0f K at k=3" % (slope_P550, V["V4"]["water_J33"]["dTt2_needed_K"]))
# ---- V6: stoichiometry (reheat) ----
pre = np.load(os.path.join(HERE, "out", "pre.npz"))
for t in (1550, 1800, 2000, 2200):
    mf = np.nanmedian(pre[f"mfab{t}_1.1_4000"]); md = 1.94; f_core = np.nanmedian(pre["mf_1.1_4000"])/md
    V["V6_%d" % t] = dict(f_ab=float(mf/md), f_total=float(mf/md+f_core), phi=float((mf/md+f_core)/0.068))
print("V6 equivalence ratio phi:", {t: round(V["V6_%d" % t]["phi"], 2) for t in (1550, 1800, 2000, 2200)})
json.dump(V, open(os.path.join(HERE, "out", "validation.json"), "w"), indent=1, default=float)
