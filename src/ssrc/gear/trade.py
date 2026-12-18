"""Gear concept trade: drag at M1.1 and effect on T/D, mass, rule/operations risk. SI inside."""
import json, os
import numpy as np
from ..atmos import isa, G0
from . import common as C
from .common import GP
from . import loads

def q_at(h, M):
    T, p, rho, a, mu = isa(h); return float(0.5*1.4*p*M*M), float(a), float(rho)

def drag_fixed(faired=False):
    G = GP["geometry"]; S = loads.size_main(); OD = S["tube"]["OD"]
    wm = G["main_wheel_d"]*G["main_wheel_w"]; wn = G["nose_wheel_d"]*G["nose_wheel_w"]
    leg_m = (G["H_cl"]-0.0)*OD*0.9; leg_n = (G["H_cl"]-0.0)*0.014
    if faired: cw, cl, f = 0.45, 0.35, "wheel pants + leg fairings (Cd 0.45 / 0.35 on frontal)"
    else: cw, cl, f = 1.2, 1.3, "bare wheels and tube legs (Cd 1.2 / 1.3 on frontal, supersonic cylinder/bluff-body, Hoerner Fluid-Dynamic Drag ch. 3, 16)"
    CdA = 2*wm*cw+wn*cw+2*leg_m*cl+leg_n*cl
    return float(CdA), f

def drag_blisters(M=1.1, h=3000.0, long_fairings=True):
    """Retracted gear in streamlined external bays. Wave drag: Sears-Haack equivalent body for each bay (with interference factor 1.5 on a body surface),
    friction: flat-plate Cf on wetted area."""
    q, a, rho = q_at(h, M); G = GP["geometry"]
    bays = [dict(name="main (each)", l=0.46, w=0.11, hh=0.045, n=2), dict(name="nose", l=0.34, w=0.085, hh=0.042, n=1)]
    D = 0.0; rows = []
    for b in bays:
        A = np.pi/4*b["w"]*b["hh"]; V = 0.45*A*b["l"]            # ellipse section, 0.45 prismatic fullness
        Dw = q*(9*np.pi/2)*(V/b["l"]**2)**2*1.5               # Sears-Haack x interference
        Sw = 0.5*np.pi*(3*(b["w"]/2+b["hh"])-np.sqrt((3*b["w"]/2+b["hh"])*(b["w"]/2+3*b["hh"])))*b["l"]*0.5   # half-ellipse perimeter x length (outer half only)
        Re = rho*M*a*b["l"]/(1.458e-6*isa(h)[0]**1.5/(isa(h)[0]+110.4)); Cf = 0.455/(np.log10(Re)**2.58)/(1+0.2*0.4*M*M)**0.467
        Df = q*Cf*Sw*1.15
        rows.append(dict(name=b["name"], n=b["n"], V=float(V), Dwave=float(Dw), Dfric=float(Df), each=float(Dw+Df)))
        D += b["n"]*(Dw+Df)
    # leg/wheel rise through door cut-outs: seal gaps ~ 0.5 % extra
    return float(D), rows

def tdrat(D_extra, h, M=1.1):
    P = json.load(open(os.path.join(C.ROOT, "analysis", "revE_perf.json")))
    r = [x for x in P["rows"] if abs(x["h"]-h) < 1 and abs(x["M"]-M) < 1e-6][0]
    return dict(T=r["T"], D=r["D_cfd"], TD0=r["T"]/r["D_cfd"], TD=r["T"]/(r["D_cfd"]+D_extra))

def run():
    M = 1.1; out = {"M": M, "options": {}}
    for h in (3000.0, 4000.0, 5000.0):
        q, a, rho = q_at(h, M); out.setdefault("q", {})[str(int(h))] = q
    rowsm = loads.mass_buildup(loads.size_main()["tube"], loads.size_main()["leg_len"])
    rowsf = loads.mass_buildup(loads.size_main()["tube"], loads.size_main()["leg_len"], retract=False)
    mR = loads.totals(rowsm); mF = loads.totals(rowsf)
    opts = []
    CdA_bare, fb = drag_fixed(False); CdA_f, ff = drag_fixed(True)
    Dret, brow = drag_blisters(M, 3000.0)
    def Dq(CdA, h): return CdA*q_at(h, M)[0]
    cfg = {
     "A1 Retractable tricycle (3 streamlined external bays)": dict(mass=mR, D={h: Dret*q_at(h, M)[0]/q_at(3000.0, M)[0] for h in (3000.0, 4000.0, 5000.0)}, reuse=5, rule=5, ops=4, note="Baseline for runway operation; bays outside the 8 mm shell because the engine fills the body."),
     "A2 Fixed tricycle, bare": dict(mass=mF, D={h: Dq(CdA_bare, h) for h in (3000.0, 4000.0, 5000.0)}, reuse=5, rule=5, ops=5, note=fb),
     "A3 Fixed tricycle, fully faired": dict(mass=dict(lo=mF["lo"]+0.15, nom=mF["nom"]+0.30, hi=mF["hi"]+0.45), D={h: Dq(CdA_f, h) for h in (3000.0, 4000.0, 5000.0)}, reuse=5, rule=5, ops=5, note=ff),
     "B1 Belly skid + takeoff dolly dropped on the runway": dict(mass=dict(lo=0.30, nom=0.40, hi=0.55), D={h: 5.0*q_at(h, M)[0]/q_at(3000.0, M)[0] for h in (3000.0, 4000.0, 5000.0)}, reuse=3, rule=1, ops=3, note="Needs Boom to accept a ground-left dolly as not 'gear shed in flight'; not asked (Benny: no Boom query)."),
     "B2 Belly skid + rail/cradle launch (Rev A-D Option B)": dict(mass=dict(lo=0.30, nom=0.35, hi=0.50), D={h: 5.0*q_at(h, M)[0]/q_at(3000.0, M)[0] for h in (3000.0, 4000.0, 5000.0)}, reuse=3, rule=1, ops=2, note="Needs written Boom confirmation of cradle launch; 3-g/ 100 ft rail impulse not studied."),
    }
    names = list(cfg)
    for n in names:
        c = cfg[n]; row = dict(name=n, mass=c["mass"], note=c["note"], D_N={str(int(h)): float(v) for h, v in c["D"].items()})
        row["TD"] = {str(int(h)): tdrat(c["D"][h], h)["TD"] for h in c["D"]}
        row["TD0"] = {str(int(h)): tdrat(0.0, h)["TD0"] for h in c["D"]}
        # scores 1-5
        mass_over = c["mass"]["nom"]-0.35-0.30           # kg over the free margin relative to Rev E skid baseline
        s_mass = 5 if mass_over <= 0 else 4 if mass_over < 0.3 else 3 if mass_over < 0.8 else 2 if mass_over < 1.4 else 1
        td4 = row["TD"]["4000"]; s_perf = 5 if td4 >= 1.08 else 4 if td4 >= 1.04 else 3 if td4 >= 1.0 else 2 if td4 >= 0.9 else 1
        row["scores"] = dict(perf=s_perf, mass=s_mass, rule=c["rule"], reuse=c["reuse"], ops=c["ops"])
        w = dict(perf=0.30, mass=0.20, rule=0.20, reuse=0.15, ops=0.15)
        row["score"] = float(sum(w[k]*row["scores"][k] for k in w)); row["weights"] = w
        row["gate_fail"] = bool(row["TD"]["5000"] < 1.0)
        if row["gate_fail"]: row["score"] = 0.0
        row["mass_over_free_kg"] = float(mass_over)
        opts.append(row)
    out["options"] = opts; out["blister_rows"] = brow; out["blister_D3km_N"] = Dret; out["CdA_bare"] = CdA_bare; out["CdA_faired"] = CdA_f
    out["free_mass_kg"] = 0.35+0.30
    json.dump(out, open(os.path.join(C.OUT, "trade.json"), "w"), indent=1); return out

if __name__ == "__main__":
    o = run()
    for r in o["options"]: print(r["name"], {k: round(v, 3) for k, v in r["mass"].items()}, r["D_N"], {k: round(v, 3) for k, v in r["TD"].items()}, round(r["score"], 2))
    print(o["blister_rows"], o["CdA_bare"], o["CdA_faired"])
