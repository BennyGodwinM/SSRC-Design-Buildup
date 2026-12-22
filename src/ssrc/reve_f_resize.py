"""Rev F resizing trade: airframe as the variable. Starts from the all-lever ladder (reve_f_ladder, retractable gear 1.47 kg) and rescales groups of bill rows with the stated exponents.
Drag anchor: T/D 1.02/1.07/1.11 at M1.1, 3/4/5 km (gear thread PR #81, before pod drag) -> D(3 km) = T/1.02; split into components with ASSUMED fractions, each scaled with its own driver.
Approach speed ~ 125 kt x sqrt((m/m0)/(S/S0)).  python3 -m ssrc.reve_f_resize -> analysis/revF_resize.json   (ASSUMED scalings are labelled; none replaces a CFD/FEA rerun)"""
import json, os, copy
import numpy as np
from .reve import load_E
from .massprops import model as mp
from .design import ROOT
from .reve_f_ladder import LEV, harness
from .reve_f_closure import drop, setkg, add, kg_of

THRUST = {3: 954.9, 4: 883.5, 5: 815.2}      # installed engine thrust at M1.1 [N] (engine_study.json, P1000)
TD0 = {3: 1.02, 4: 1.07, 5: 1.11}             # gear thread PR #81, before pod drag
POD_N = 16.0                                  # ventral avionics pod 10-22 N (avionics PR #78, assumed coefficients)
D0 = THRUST[3]/TD0[3]
# drag components at the reference (ASSUMED split: friction 46 % of total per Rev D; of it 70 % fuselage; wave: body 55 %, surfaces 25 %, fixed (gear bay, blisters, spillage) 20 %)
F_FUS, F_SRF = 0.46*0.70*D0, 0.46*0.30*D0
W_REST = D0-F_FUS-F_SRF; W_BODY, W_SRF, FIXED = 0.55*W_REST, 0.25*W_REST, 0.20*W_REST

def base_rows():
    P = load_E(); rows = harness(copy.deepcopy(mp.get(P, 1.0)["rows"]))
    for lid, risk, nm, fn in LEV: rows = fn(rows)
    return P, rows

def scaled(rows, sL=1.0, sS=1.0, fuel=None, gap_cut=0.0, min_gauge=0.0):
    rr = copy.deepcopy(rows); m0 = sum(r["kg"] for r in rr)
    isfus = lambda i: (i[0] == "S" and i[1:].isdigit() and (int(i[1:]) <= 21 or i == "S21")) or i in ("T01", "T04", "T05", "T10", "T91", "J01", "J02", "J03")
    for r in rr:
        i = r["id"]
        if isfus(i): r["kg"] *= sL
        elif i in ("S22", "S23", "S24", "S33", "S30", "S25", "S31"): r["kg"] *= sS**(1.0 if i in ("S22", "S25") else 0.5)
        elif i in ("S35", "S36", "S37", "S38"): r["kg"] *= sS**0.8
        elif i == "U01" and fuel is not None: r["kg"] = fuel
        elif i == "F01" and fuel is not None: r["kg"] *= fuel/4.5
        elif i == "H01": r["kg"] -= 3.2*gap_cut                  # hot section: gas pipe + skin + blanket ~1.6 kg per 0.5 m of tail gap (propulsion thread)
    m1 = sum(r["kg"] for r in rr); k = (m1/m0)
    for r in rr:
        if r["id"].startswith("G") and r["id"] != "G90": r["kg"] *= k          # gear/brakes sized to MTOW
    if min_gauge:
        for r in rr:
            if r["id"].startswith("S") and r["id"][1:].isdigit() and int(r["id"][1:]) <= 14: r["kg"] *= (1-min_gauge)
    return rr

def td(sL, sS, gap_cut, fuel_scale=1.0):
    out = {}
    d = F_FUS*sL + F_SRF*sS + W_BODY + W_SRF*sS + FIXED + POD_N + 450.0*gap_cut*0 + 450.0*gap_cut   # +450 N per m of tail gap removed (ASSUMED from aft_study: 0.2 m -> +90 N)
    for h in (3, 4, 5): out[h] = THRUST[h]/(d*(THRUST[h]/TD0[h])/D0)     # drag at altitude h scales with the reference run's own D(h)/D(3 km)
    return out

def evaluate(name, notes, P, rows, sL=1.0, sS=1.0, gap_cut=0.0):
    s = mp.roll(rows); mg = mp.margin(rows); gr = mg["margin"]-mg["margin_after_growth"]; S0 = 0.25
    v = 125.0*np.sqrt((s["mass"]/26.4)/sS)
    t = td(sL, sS, gap_cut)
    return dict(name=name, notes=notes, mass_kg=s["mass"], mass_lb=s["mass"]*2.20462, after_growth_margin_kg=25.0-s["mass"]-gr, TD_M11={str(k): round(v_, 3) for k, v_ in t.items()}, approach_kt=float(v), x_cg=s["x_cg"], growth=gr)

def run():
    P, rows = base_rows(); R = []
    R.append(evaluate("R0 Rev F all levers (airframe fixed)", "retractable gear 1.47, no chute, HV70 servos", P, rows))
    R.append(evaluate("R1 shorter fuselage 2.5 m", "fuel annulus 5.15 L -> fuel 4.0 kg: mission ends 0.5 kg short (sim: 4.5 kg already tight)", P, scaled(rows, sL=2.5/2.8, fuel=4.0), sL=2.5/2.8))
    R.append(evaluate("R2 wing, canard, fins x0.8 (S 0.20 m2)", "approach speed up; elevon/servo hinge loads same; flutter easier", P, scaled(rows, sS=0.8), sS=0.8))
    R.append(evaluate("R3 engine 0.2 m aft (tail gap 0.3 m)", "boat-tail drag +90 N (ASSUMED from aft_study); hot section -0.64 kg", P, scaled(rows, gap_cut=0.2), gap_cut=0.2))
    R.append(evaluate("R4 R1+R2 (compact)", "fuel 4.0 kg; approach speed up", P, scaled(rows, sL=2.5/2.8, sS=0.8, fuel=4.0), sL=2.5/2.8, sS=0.8))
    R.append(evaluate("R5 R4 + engine 0.2 m aft + minimum gauge -5 %", "all of the above; fuselage skin at min gauge already (5 % is a bookkeeping hope)", P, scaled(rows, sL=2.5/2.8, sS=0.8, fuel=4.0, gap_cut=0.2, min_gauge=0.05), sL=2.5/2.8, sS=0.8, gap_cut=0.2))
    json.dump(dict(rule_kg=25.0, drag_ref_N=D0, configs=R), open(os.path.join(ROOT, "analysis", "revF_resize.json"), "w"), indent=1, default=float)
    for r in R: print("%-48s %6.2f kg (%5.1f lb) after growth %+5.2f  T/D %s  Vapp %5.1f kt" % (r["name"][:48], r["mass_kg"], r["mass_lb"], r["after_growth_margin_kg"], list(r["TD_M11"].values()), r["approach_kt"]))
if __name__ == "__main__": run()
