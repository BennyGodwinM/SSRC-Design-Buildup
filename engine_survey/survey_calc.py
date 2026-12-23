"""Rev F.2 engine survey: MTOW and dash probability for candidate turbojet layouts.  Run from repo root:
   SSRC_REV=F2 python3 engine_survey/survey_calc.py        -> engine_survey/out/survey.json
Needs propulsion/ (p1000_deck, weight/engine_uncertainty, reheat/out/reheat.json) from PR #82 (branch claude/project-thread-8chx8u).
Method (all ASSUMED where flagged): thrust of a candidate = n x generic-cycle thrust ratio (src/ssrc/engine.py cycle, pr0 per class) x the P1000 Monte-Carlo
thrust draws (propulsion/weight/engine_uncertainty.draw, same 400 samples), times a candidate extrapolation factor N(1,0.04) (generic cycle +-15 % at M>1 is the model's own caveat)
and multi-engine installation 0.99^(n-1).  Drag = revE_perf D_cfd x N(1,0.06) x body-area factor.  MTOW = F.2 bill 27.52 kg + 1.12 x (engine-group change + fuel change)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src")); sys.path.insert(0, os.path.join(ROOT, "propulsion")); sys.path.insert(0, os.path.join(ROOT, "propulsion", "weight"))
from ssrc.engine import Engine
from engine_uncertainty import draw
F2_MTOW = 27.52; SPIRAL = 1.12; FUEL_F2 = 5.2; INST_P1000 = 12.34 - 11.00   # engine group minus the engine itself, kg
SFC_REF = 0.1265                    # P1000 JetCat 2024 table: 2.32 kg/min x 60 / 1100 N
R0 = 0.117 + 0.045                  # F.2 max fuselage radius ~ engine radius + skin/fuel annulus (ASSUMED)
ALT = bool(os.environ.get("ALT"))      # ALT=1: dash at 6-10 km, idle fuel scaled with core size (coordinator 2026-12-22)
CONDS = [(M, h) for M in (1.05, 1.1) for h in (6000, 7000, 8000, 9000, 10000)] if ALT else [(M, h) for M in (1.02, 1.1, 1.2) for h in (3000, 4000, 5000)]
# id, label, n, F_each N, m_each kg (as used), acc_add kg each (ECU/pump where the datasheet mass is bare, ASSUMED), L m, D m, sfc kg/N/h, pr0, extra sigma, availability, source
C = [
 ("P1000", "JetCat P1000-PRO (baseline)", 1, 1100, 11.00, 0.0, .444, .234, .1265, 4.0, 0.0, "hobby dealers; quote", "JetCat datasheet V1.2 / 2024 table"),
 ("TJ80_120", "PBS TJ80-120", 1, 1200, 12.80, 0.8, .636, .235, .125, 4.0, 0.04, "OEM/defence; quote", "PBS brochure 24-01 (900-1200 N, 12.8 kg)"),
 ("TJ100", "PBS TJ100", 1, 1175, 17.60, 0.8, .636, .272, .126, 4.0, 0.04, "OEM/defence; quote", "PBS brochure 24-01 (1100-1250 N)"),
 ("TJ150", "PBS TJ150", 1, 1500, 17.10, 0.8, .636, .272, .120, 4.0, 0.04, "OEM/defence; quote", "PBS brochure 24-01"),
 ("NIKE", "AMT Nike (single)", 1, 784, 8.77, 0.8, .524, .201, .145, 3.8, 0.06, "AMT; quote", "AMT Nike (Wikipedia: 784 N, 8.77 kg dry); SFC ASSUMED"),
 ("NIKE2", "2 x AMT Nike", 2, 784, 8.77, 0.8, .524, .201, .145, 3.8, 0.06, "AMT; quote", "as above"),
 ("P550x1", "JetCat P550-GH (single)", 1, 550, 4.90, 0.0, .416, .1786, .144, 3.8, 0.0, "hobby dealers", "JetCat 2024 table"),
 ("P550x2", "2 x JetCat P550-PRO-GH", 2, 550, 4.90, 0.0, .416, .1786, .144, 3.8, 0.0, "hobby dealers", "JetCat 2024 table"),
 ("P500x2", "2 x JetCat P500-PRO-GH", 2, 492, 4.90, 0.0, .416, .1786, .145, 3.8, 0.0, "hobby dealers", "JetCat 2024 table"),
 ("P400x3", "3 x JetCat P400-PRO-GH-LN", 3, 425, 4.14, 0.0, .376, .1484, .147, 3.8, 0.0, "hobby dealers", "JetCat 2024 table"),
 ("P300x4", "4 x JetCat P300-PRO-GH", 4, 300, 2.87, 0.0, .377, .132, .157, 3.55, 0.0, "hobby dealers", "JetCat 2024 table"),
 ("TJ40x2", "2 x PBS TJ40-G1", 2, 425, 3.40, 0.5, .304, .147, .147, 3.8, 0.04, "OEM/defence; quote", "PBS brochure 24-01"),
 ("TJ40x3", "3 x PBS TJ40-G1", 3, 425, 3.40, 0.5, .304, .147, .147, 3.8, 0.04, "OEM/defence; quote", "PBS brochure 24-01"),
 ("USMT3", "3 x USMT-400", 3, 400, 3.75, 0.5, .355, .150, .150, 3.8, 0.06, "new US maker 2026, no price/dates", "Janes AFA 2026 report; SFC ASSUMED"),
 ("SW220x5", "5 x Swiwin SW220B", 5, 216, 1.70, 0.4, .275, .116, .183, 3.3, 0.05, "hobby, GBP 2,900 each", "Sussex Model Centre listing (660 g/min)"),
 ("K260x5", "5 x KingTech K-260G4", 5, 255, 2.20, 0.4, .299, .120, .179, 3.3, 0.05, "hobby, USD 3,730 each (back-order)", "Helidirect listing (760 g/min)"),
]
KCL = {1: 1.0, 2: 2.0, 3: 2.155, 4: 2.414, 5: 2.70, 6: 3.0}   # cluster radius multiple of one engine diameter (circle packing)
perf = json.load(open(os.path.join(ROOT, "analysis", "revE_perf.json"))); D = {(r["M"], r["h"]): r["D_cfd"] for r in perf["rows"]}
if ALT:   # drag at altitude: CFD value at 4 km x main-chain Perf drag ratio (F.2 params)
    from ssrc.design import Design, load
    from ssrc.performance import Perf
    from ssrc.mass import summary
    _P = load(); _d = Design(_P); _pf = Perf(_d); _m = summary(_d)["mass"]-0.5*_P["mass_kg"]["fuel"]
    for (M, h) in CONDS: D[(M, h)] = D[(1.1, 4000.0)]*_pf.drag(M, h, _m)/_pf.drag(1.1, 4000, _m)
rh = json.load(open(os.path.join(ROOT, "propulsion", "reheat", "out", "reheat.json")))
RH = {(c["M"], c["h"]): c["ratio"] for c in rh["cases"] if c["eta"] == 0.8 and c["Tt7"] == 1550.0}
S = draw(400, 11); n = S["n"]
F1000 = {}
for M, h in CONDS:
    F1000[(M, h)] = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]
def gen(F, m, pr0, d, L): return Engine("x", F, 1.65e-3*F, m, d, L, 0.14, pr0=pr0)
base_cyc = {k: gen(1100, 12.5, 4.0, .234, .55).perf(k[0], k[1], install=1.0)[0] for k in CONDS}
rng = np.random.default_rng(3); out = {"cands": [], "assump": dict(F2_MTOW=F2_MTOW, spiral=SPIRAL, fuel_f2=FUEL_F2, reheat_mass_net=1.92, reheat_fuel_20s=0.78)}
def evaluate(c, reheat=False, rh_ratio=None, rh_mass=None, rh_fuel=None, rating=1.0, credit=True, tag=''):
    cid, lab, nn, Fe, me, acc, L, d, sfc, pr0, xs, av, src = c
    e = gen(Fe, me, pr0, d, L); mtot = nn*(me+acc)
    inst_g = INST_P1000*nn*(d/0.234)*0.9 if nn > 1 or d != 0.234 else INST_P1000
    fuel = FUEL_F2*sfc/SFC_REF if not ALT else FUEL_F2*(0.43*(nn*Fe/1100)*(1.0 if cid == 'P1000' else 1.1)+0.57*sfc/SFC_REF); dm = (mtot-11.0)+(inst_g-INST_P1000)
    if reheat:
        dm += rh_mass if rh_mass is not None else 1.92*(nn*Fe/1100)*(1+0.15*(nn-1)); fuel += rh_fuel if rh_fuel is not None else 0.78*(nn*Fe/1100)
    mtow = F2_MTOW+SPIRAL*(dm+(fuel-FUEL_F2))
    pack = {1: 1.0, 2: 0.82, 3: 0.78, 4: 0.76, 5: 0.74}.get(nn, 0.72); rb = np.sqrt(nn*np.pi*d*d/4/pack/np.pi)+0.045; rscale = max((rb/R0)**2, 0.85); dfac = 1.0 if os.environ.get("NO_BODY_PENALTY") else 1+0.55*(rscale-1)   # equivalent-area radius (area rule), ASSUMED packing
    if not credit: dfac = max(dfac, 1.0)
    row = dict(id=cid+("+RH" if reheat else "")+tag, label=lab+(" + dash reheat" if reheat else ""), n=nn, F_static=nn*Fe, m_engines=mtot, install_group=inst_g, fuel_kg=fuel, mtow=mtow, margin_25=25.0-mtow, TW=nn*Fe/mtot,
               L=L, d=d, sfc=sfc, bay_radius_scale=rscale, drag_factor=dfac, avail=av, source=src, td={}, p={})
    xr = rng.normal(1.0, 0.04 if xs == 0 else xs, n) if cid != "P1000" else np.ones(n)
    xr = np.clip(xr, 0.8, 1.2)
    for k in CONDS:
        r = nn*e.perf(k[0], k[1], install=1.0)[0]/base_cyc[k]    # n x thrust ratio vs P1000 generic cycle (each cycle is calibrated to its own static thrust)
        F = F1000[k]*r*xr*0.99**(nn-1)*((rh_ratio if rh_ratio else RH.get(k, 1.3)) if reheat else 1.0)*rating
        td = F/(D[k]*np.clip(rng.normal(1, 0.06, n), 0.5, None)*dfac); td = td[np.isfinite(td)]
        row["td"][f"{k[0]}_{k[1]}"] = [float(np.percentile(td, q)) for q in (10, 50, 90)]; row["p"][f"{k[0]}_{k[1]}"] = float((td >= 1).mean())
    return row
for c in C:
    out["cands"].append(evaluate(c))
RHC = {"P1000", "P550x2", "TJ40x3", "P400x3", "NIKE2", "P550x1"}
for c in C:
    if c[0] in RHC: out["cands"].append(evaluate(c, reheat=True))
if ALT:
    P550 = [c for c in C if c[0] == "P550x1"][0]
    for nm, rr, mass, fuel_, rat in (("G_M105_30s_r6", 1.55, 3.4, 0.035*30, 1.15), ("G2_M105_30s_r6_gain1.4", 1.40, 3.4, 0.035*30, 1.15), ("G3_M105_30s_r4", 1.55, 3.4, 0.035*30, 1.10), ("G4_M105_30s_norate", 1.55, 3.4, 0.035*30, 1.0), ("A_theirs", 1.55, 1.25, 0.035*20, 1.10), ("B_45s", 1.55, 1.25, 0.035*45, 1.10), ("C_45s_x2dashes", 1.55, 1.25, 0.035*90, 1.10), ("D_45s_norating", 1.55, 1.25, 0.035*45, 1.0), ("E_45s_gain1.3", 1.30, 1.25, 0.035*45, 1.10)):
        for cr in (False, True):
            r = evaluate(P550, reheat=True, rh_ratio=rr, rh_mass=mass, rh_fuel=fuel_, rating=rat, credit=cr, tag=f"_{nm}_{'credit' if cr else 'nocredit'}"); out["cands"].append(r)
            print(f"{r['id']:34s} MTOW={r['mtow']:5.2f} fuel={r['fuel_kg']:.2f} dash 6-10km:" + "/".join(f"{r['p'][f'1.1_{h}']:.2f}" for h in (6000,7000,8000,9000,10000)) + "  M1.05: " + "/".join(f"{r['p'][f'1.05_{h}']:.2f}" for h in (6000,7000,8000,9000,10000)))
# bounding case: how much thrust is needed for P(T/D>=1)=0.8 at M1.1, 4 km dry, and what would the engine weigh at the best T/W seen
ks = np.linspace(0.5, 2.0, 91); k4 = (1.1, 8000) if ALT else (1.1, 4000)
pk = [float(((lambda t: t[np.isfinite(t)])(F1000[k4]*k/(D[k4]*np.clip(rng.normal(1, .06, n), .5, None)))>=1).mean()) for k in ks]
k80 = float(np.interp(0.8, pk, ks)); k50 = float(np.interp(0.5, pk, ks))
out["bound"] = dict(thrust_mult_P50=k50, thrust_mult_P80=k80, F_P50=1100*k50, F_P80=1100*k80, curve=[[float(a), float(b)] for a, b in zip(ks, pk)])
# hypothetical engine: thrust for P50/P80 at best-in-class thrust-to-weight (incl. accessories), SFC as P1000, same envelope as P1000 (drag factor 1)
hyp = []
for TW in (97, 125, 150):
    for nm, Fh in (("P50", out["bound"]["F_P50"]), ("P80", out["bound"]["F_P80"])):
        m = Fh/TW; fuel = FUEL_F2; dm = m-11.0
        hyp.append(dict(TW=TW, target=nm, F=Fh, engine_kg=m, mtow=F2_MTOW+SPIRAL*dm))
out["hyp"] = hyp
json.dump(out, open(os.path.join(HERE, "out", "survey_alt.json" if ALT else ("survey_nobody.json" if os.environ.get("NO_BODY_PENALTY") else "survey.json")), "w"), indent=1)
for r in out["cands"]:
    ph = (6000, 7000, 8000, 9000, 10000) if ALT else (3000, 4000, 5000)
    print(f"{r['id']:10s} F={r['F_static']:6.0f} m_eng={r['m_engines']:5.2f} fuel={r['fuel_kg']:4.2f} MTOW={r['mtow']:5.2f} ({r['margin_25']:+.2f})  P(dash) by alt=" + "/".join(f"{r['p'][f'1.1_{h}']:.2f}" for h in ph))
print(out["bound"]["F_P50"], out["bound"]["F_P80"])
