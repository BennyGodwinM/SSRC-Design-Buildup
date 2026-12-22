"""SSRC-1 Rev E manufacturing plan, costed BOM, schedule, test articles and budget options.
Run from repo root:  python3 mfg/build_mfg.py   -> mfg/out/*, mfg/chapter.json, mfg/SSRC1_RevE_Manufacturing_Plan.html, .xlsx
Status key for prices: SOURCED (vendor web page, URL in SRC), CLASS (typical catalog class from engineering experience, quote needed), ASSUMED (placeholder).
Options: L = lean, B = baseline, F = full. All USD, 2026-12 dollars, no tax/shipping (add 8 % in contingency)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
from ssrc.design import Design
P = json.load(open(os.path.join(ROOT, "params", "ssrc1_revE.json")))
D = Design(P)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
LB = 2.20462; IN = 39.3701; FT = 3.28084; M2FT2 = 10.7639
OPT = ["L", "B", "F"]; OPTN = {"L": "Lean", "B": "Baseline", "F": "Full"}

SRC = {
 "rw": "Rock West Composites, T700S 12K plain-weave 250F epoxy prepreg, 50 in wide, 382 gsm: $84.99/yd (1), $81.79 (2-4), $76.59 (5+). https://www.rockwestcomposites.com/14049-d-group.html (fetched 2026-12-18)",
 "ec": "Easy Composites US, Rohacell 71 IG-F PMI foam, 625 x 312 x 3 mm sheet from $46.75; UK list GBP 34.40 ex VAT/sheet (176.41 GBP/m2). https://www.easycomposites.us/core-materials ; https://www.easycomposites.co.uk/Rohacell71-IG-F-PMI-Foam-Core",
 "jc": "JetCat P1000-PRO data sheet V1.2 and vendor listing (https://orkes.eu/product/jetcat-p1000-pro/ ; price not machine-readable). Engine price is a class estimate: obtain a quote.",
 "cl": "Catalog-class estimate (typical hobby/aerospace-supplier pricing, not yet quoted)",
 "as": "Assumed placeholder pending quote",
}

# ---------------------------------------------------------------- geometry-driven quantities (flow from params)
Sw = D.wing["area"]; Sc = P["layout"]["canard"]["area"]; Sf = D.vtail["area"]; wet = D.fus_wetted()
PLY_M2 = 0.9144 * 1.27             # one yard of 50 in wide fabric
PLYS = dict(wing=8, canard=6, fin=5, fus=4)
fab_m2 = 2*Sw*PLYS["wing"] + 2*Sc*PLYS["canard"] + 2*Sf*PLYS["fin"] + wet*PLYS["fus"] + 1.5   # +1.5 m2 spars, ribs, frames, doublers
WASTE = 1.30
fab_yd = fab_m2*WASTE/PLY_M2
foam_L = (Sw*0.010 + Sc*0.006 + Sf*0.008)*1.6*1000   # litres incl. 1.6x machining waste (mean core thickness assumed)
foam_cost = foam_L*(46.75/(0.625*0.312*0.003*1000))     # $/L from the 3 mm sheet price
rock_unit = lambda yd: 76.59 if yd >= 5 else 81.79

# ---------------------------------------------------------------- part-by-part process plan
# (id, group, part, process, material, mass_kg (massprops), tool, hours L/B/F)
PARTS = [
 ("W1", "Wing", "Wing panels L/R with elevon", "CNC-cut Rohacell 71 core, 8-ply T700 skins, vacuum bag + oven cure in 2-part mold", "T700S prepreg, Rohacell 71", 0.419+0.0, "T1", (60, 50, 40)),
 ("W2", "Wing", "Wing spars (30 % and 75 % c) and 5 ribs", "Flat CFRP plate cured on glass, CNC-routed, bonded in-mold", "T700S prepreg", 0.0, "T2", (14, 12, 10)),
 ("W3", "Wing", "Root frames, doublers, bolts", "CNC 7075-T6 and CFRP plate, bolted carry-through", "7075-T6, CFRP plate", 0.072+0.167+0.22, "-", (16, 14, 12)),
 ("W4", "Wing", "Elevon hinges, pins, horns", "CNC 7075 / stainless, bought hinge pins", "7075, 17-4PH", 0.124, "-", (8, 6, 6)),
 ("C1", "Canard", "All-moving canard + Al 7075 shaft", "Foam core + 6-ply T700 in 2-part mold, shaft bonded and pinned", "T700S, Rohacell 71, 7075", 6.0*Sc*(P["layout"]["canard"]["ar"]/1.8)**0.5, "T3", (14, 12, 10)),
 ("V1", "Fin", "Fin and rudder (0.11 m2)", "Foam core + CFRP skins (5 ply) + spar strips; rudder cut after cure", "T700S, Rohacell 71", 0.587, "T4", (20, 16, 14)),
 ("F1", "Fuselage", "Fuselage shell zones Z1-Z4 (nose to aft bay)", "CFRP/foam sandwich in 2-piece female mold per zone, bonded circumferential joints", "T700S, PMI/PET foam", 1.09, "T5", (80, 64, 52)),
 ("F2", "Fuselage", "Inlet duct liner (0.5 mm CFRP)", "CFRP laid up on printed wash-out mandrel, dissolved after cure", "T700S, PVA mandrel", 0.30, "T6", (14, 12, 10)),
 ("F3", "Fuselage", "Ring frames x6, longerons, hatches x3", "Waterjet CFRP plate, bonded; hatches with printed latches", "CFRP plate, PA12-CF", 0.11+0.144+0.14, "-", (24, 20, 18)),
 ("F4", "Fuselage", "Aft hot tube (Ti 0.4 mm + Inconel 0.4 mm)", "Outsourced: waterjet, roll, TIG-weld, slip joint at x = 2.55 m", "Ti 6Al-4V sheet, Inconel 625 sheet", 0.354, "-", (6, 5, 4)),
 ("F5", "Fuselage", "Engine mount rings x2, tabs, firewall, nozzle shell", "Outsourced CNC Ti 6Al-4V rings; Ti foil firewall formed in-house", "Ti 6Al-4V, Ti foil", 0.20+0.06+0.30, "-", (10, 8, 8)),
 ("F6", "Fuselage", "Thermal protection: aerogel, ceramic blanket, radiation foil", "Wrapped and taped in place after engine alignment", "Aerogel blanket, Ti foil", 0.09+0.12, "-", (8, 6, 6)),
 ("F7", "Fuselage", "Inlet lip ring, canard bulkhead, small Al parts", "CNC 7075-T6", "7075-T6", 0.04+0.06, "-", (8, 6, 6)),
 ("U1", "Fuel", "Bladder (4 compartments), collector, bulkheads", "TPU film welded or printed; collector printed PA12; bulkheads CFRP", "TPU 0.20 mm, PA12, CFRP", 0.442+0.060+0.080, "-", (16, 14, 12)),
 ("U2", "Fuel", "Feed line, filter, shutoff, vent, fittings, level sensor", "Bought components, plumbed and leak-tested at 2x working pressure", "Stainless/Viton fittings", 0.100+0.040+0.030, "-", (10, 8, 8)),
 ("G1", "Gear", "Main legs, shocks, wheels, brakes, retracts x2", "Bought actuators, wheels, brakes; CFRP tube legs; printed fairings", "CFRP tube, bought gear", 1.69*0.75, "-", (30, 24, 20)),
 ("G2", "Gear", "Nose gear, bay doors, mount ring, valve", "CNC 7075 mount ring; printed doors with CFRP skin", "7075, PA12-CF", 1.69*0.25, "-", (14, 12, 10)),
 ("A1", "Avionics", "Flight computer, GNSS x2, air-data nodes, RX x3, FTS board, DC-DC, PDB", "Bought modules on printed carriers; harness built to MIL-style crimp", "COTS modules", 0.080+0.116+0.024+0.013+0.025+0.040+0.035+0.020, "-", (30, 26, 22)),
 ("A2", "Avionics", "Servos: elevon x2, rudder x2, canard (Volz)", "Bought; mounts printed PA12-CF then flight-test machined", "COTS servos", 0.156*2+0.166+0.27, "-", (10, 8, 8)),
 ("A3", "Avionics", "Avionics packs (7S1P P28A x2), pitot probes x2, antennas", "Pack spot-welded and potted in-house or bought pre-built", "Molicel P28A, SS tube", 0.702+0.050+0.024, "-", (8, 6, 6)),
 ("R1", "Recovery", "Parachute, deployment bag and hardware", "Bought parachute; hardware and mount printed/CNC", "COTS", 0.25+0.15, "-", (6, 5, 5)),
 ("E1", "Propulsion", "JetCat P1000-PRO + externals (battery, oil, relief valve, wiring)", "Bought; installed with rubber-isolated mount, alignment jig", "COTS", 11.35+0.45+0.10+0.05+0.10, "-", (12, 10, 10)),
 ("I1", "Integration", "Fasteners, paint, sealant, potting, decals", "Final finishing and weighing", "-", 0.38, "-", (30, 24, 20)),
]

# ---------------------------------------------------------------- tooling (cash USD per option, status)
TOOLS = [
 ("T1", "Wing mold (2 halves) + CNC foam-core jig", "L: printed CF-nylon halves + epoxy tooling coat; B: CNC tooling board (350 F); F: CNC aluminum", (900, 1900, 5200), "CLASS"),
 ("T2", "Spar/rib plate press plate, router fixtures", "Flat glass or aluminum plate, vacuum frame", (150, 250, 600), "CLASS"),
 ("T3", "Canard mold + shaft jig", "Same technology as T1", (250, 600, 1500), "CLASS"),
 ("T4", "Fin/rudder mold", "Same technology as T1", (350, 800, 2200), "CLASS"),
 ("T5", "Fuselage zone molds Z1-Z4 (female, split)", "L: printed segments; B: CNC tooling board, 4 zones; F: CNC aluminum zones", (900, 3600, 9500), "CLASS"),
 ("T6", "Inlet duct wash-out mandrel", "Printed PVA/HIPS or cast wax", (80, 150, 300), "CLASS"),
 ("T7", "Cure oven (250 F, 1 F/min ramp, 8 ft long usable)", "L: insulated box + PID controller; B: used industrial oven; F: outsourced autoclave cures", (700, 2800, 6500), "ASSUMED"),
 ("T8", "Vacuum pumps, bags, sensors, thermocouple loggers", "Two-stage rotary vane pump, 8-channel logger", (450, 900, 900), "CLASS"),
 ("T9", "Assembly jig / fuselage cradle with CG-weigh points", "Welded steel cradle, three load cells", (500, 900, 1600), "CLASS"),
 ("T10", "Engine alignment jig + mount fixtures", "CNC Al jig referencing the mount rings", (150, 300, 600), "CLASS"),
]

# ---------------------------------------------------------------- materials and purchased items
def mat_items():
    L = []
    yd = {"L": np.ceil(fab_yd), "B": np.ceil(fab_yd*1.25), "F": np.ceil(fab_yd*2.0)}   # B: +25 % rework/scrap; F: spare wing, fin, 2nd fuselage set
    L.append(("M1", "T700S 12K plain-weave 250F prepreg (50 in, 382 gsm)", "yd", yd, lambda o: yd[o]*rock_unit(yd[o]), "SOURCED", SRC["rw"]))
    fl = {"L": foam_L, "B": foam_L*1.25, "F": foam_L*2.0}
    L.append(("M2", "Rohacell 71 IG-F core (volume priced from 3 mm sheet)", "L", fl, lambda o: fl[o]*(46.75/(0.625*0.312*0.003*1000)), "SOURCED", SRC["ec"]))
    for i, n, u, q, pr, st in (
        ("M3", "Vacuum consumables (peel ply, breather, bag, tape, release, film adhesive)", "lot", (1, 1, 2), 450, "CLASS"),
        ("M4", "Sandwich foam for fuselage (PET/PMI), duct mandrel stock", "lot", (1, 1, 2), 380, "CLASS"),
        ("M5", "7075-T6 bar/plate (shaft, lip, root frames, gear ring)", "lot", (1, 1, 2), 320, "CLASS"),
        ("M6", "Ti 6Al-4V sheet/bar + Inconel 625 sheet (aft tube, rings, foil)", "lot", (1, 1, 2), 900, "CLASS"),
        ("M7", "Aerogel blanket, ceramic blanket, Ti radiation foil", "lot", (1, 1, 2), 380, "CLASS"),
        ("M8", "Filament/powder: PA12-CF, TPU, PVA (printed parts)", "lot", (1, 1, 2), 260, "CLASS"),
        ("M9", "Fasteners, inserts, bearings, adhesives, paint, sealant, potting", "lot", (1, 1.4, 2.2), 420, "CLASS")):
        qq = dict(zip(OPT, q)); L.append((i, n, u, qq, (lambda p, qq=qq: (lambda o: qq[o]*p))(pr), st, SRC["cl"]))
    return L

BUY = [
 ("B1", "JetCat P1000-PRO turbojet (flight engine)", (1, 1, 1), 13500, "ASSUMED", SRC["jc"]),
 ("B2", "Second engine for rig/endurance and spare (rig runs consume life)", (0, 0, 1), 13500, "ASSUMED", SRC["jc"]),
 ("B3", "Engine externals: 4S pack, oil, relief valve, wiring, rebuild/service kit", (1, 1.5, 2.5), 450, "CLASS", SRC["cl"]),
 ("B4", "Servos: 2x ServoMax20HD, 2x rudder 83 g, 1x Volz DA 26", (1, 1.2, 2.0), 2300, "CLASS", SRC["cl"]),
 ("B5", "Avionics: Cube Orange+, 2x F9P GNSS, ELRS x3, air-data, DC-DC, PDB, FTS, cells and harness", (1, 1.2, 2.0), 1900, "CLASS", SRC["cl"]),
 ("B6", "Landing gear bought items: wheels, brakes, shocks, retract actuators", (1, 1.3, 2.0), 1700, "CLASS", SRC["cl"]),
 ("B7", "Recovery parachute system", (1, 1, 2), 450, "CLASS", SRC["cl"]),
 ("B8", "Telemetry, ground station, video, FPV", (1, 1.5, 2.5), 600, "CLASS", SRC["cl"]),
 ("B9", "Outsourced machining: Ti rings x2, aft tube roll/weld, Al CNC (shop labor)", (1, 1.3, 2.5), 2100, "CLASS", SRC["cl"]),
 ("B10", "Outsourced printing (MJF/SLA) for parts above printer envelope", (0.5, 1, 2), 500, "CLASS", SRC["cl"]),
]

# ---------------------------------------------------------------- test articles
TESTS = [
 ("X1", "Coupons: tension, compression, ILSS, sandwich flatwise, bonded joint (about 40 coupons)", "L: in-house 3-point bend + shear fixtures only; B: outsourced ASTM set; F: full ASTM set + QC lot", (400, 2500, 6000), "CLASS", "before first part; sets skin allowables used by wing/fin FEA"),
 ("X2", "Wing sub-box and root-joint static test to 1.5 x limit (6 g)", "Sand-bag/whiffle-tree rig, strain gauges", (300, 1200, 2800), "CLASS", "after W1-W3; validates FEA, MS +1.8 baseline"),
 ("X3", "Fin root and aft-tube moment test (691 N.m; K >= 9.6 kN.m/rad)", "Cantilever rig, dial gauges", (150, 600, 1500), "CLASS", "validates installed f1 >= 67 Hz"),
 ("X4", "Hot-section thermal article: engine bay mock-up, thermocouples, 10 min full-power run", "Mock-up on thrust stand", (200, 900, 2200), "CLASS", "checks 4 mm shell clearance, aerogel, Ti/Inconel joint slip"),
 ("X5", "Thrust rig Phase A: static stand, load cell, EGT, fuel flow, 2 days", "Per docs/thrust_rig_test_plan.md Sec. 3.1", (1800, 3200, 4800), "CLASS", "first purchased engine; settles EGT 842 C vs 750 C"),
 ("X6", "Thrust rig Phase B: ram plenum, blower/compressor rental (B2-B5: 50 kW; B6-B7: 130 kW)", "Per rig plan TBL 4.1; air supply is the cost driver", (0, 8500, 32000), "ASSUMED", "Lean skips; Baseline covers M1.1 at 16,400 ft or better; Full adds M1.2 points"),
 ("X7", "Ground vibration test (GVT) of complete airframe + fin/canard mode check", "L: tap test + 6 accelerometers; B: rented shaker + DAQ; F: shaker + 24 channels", (800, 3500, 7500), "CLASS", "flutter placard rests on it"),
 ("X8", "Gear drop/retraction cycling test and brake test rig", "Drop frame at 1.5 x landing mass", (250, 600, 1200), "CLASS", "gear thread SM cases"),
 ("X9", "Avionics HIL bench, servo-loop frequency response (>= 100-150 rad/s), RF range test", "PX4 SITL/HIL, function generator, scope", (0, 1200, 3000), "CLASS", "supersonic short period ~50 rad/s"),
 ("X10", "Weight and CG determination (three load cells, pendulum for Iyy)", "Uses assembly cradle T9", (100, 300, 600), "CLASS", "mass cap 54.89 lb (24.9 kg)"),
 ("X11", "Range, travel, insurance, waivers, chase, recovery crew (test campaign)", "Class estimate, depends on range chosen by Benny", (3000, 8000, 18000), "ASSUMED", "5 test days baseline, 10 full"),
]

# ---------------------------------------------------------------- schedule (weeks, baseline) with dependencies
# id, name, group, weeks (L/B/F), predecessors
SCHED = [
 ("S00", "Design freeze (Rev E.3 closed, mass/launch decision)", "Plan", (2, 2, 2), []),
 ("S01", "Engine order + quote loop (lead time ASSUMED 12 wk)", "Procure", (12, 12, 12), []),
 ("S02", "Materials order (prepreg freezer-stored, foam, metals)", "Procure", (3, 3, 3), ["S00"]),
 ("S03", "Coupons + allowables", "Test", (3, 3, 3), ["S02"]),
 ("S04", "Tooling build (molds, jigs, oven, vacuum)", "Tooling", (6, 5, 4), ["S00"]),
 ("S05", "Thrust rig Phase A build + test", "Test", (4, 3, 3), ["S01"]),
 ("S06", "Thrust rig Phase B (ram plenum)", "Test", (0, 4, 5), ["S05"]),
 ("S07", "Wing + canard build", "Build", (6, 5, 4), ["S03", "S04"]),
 ("S08", "Fin + rudder build", "Build", (4, 3, 3), ["S03", "S04"]),
 ("S09", "Fuselage zones + duct + frames", "Build", (10, 8, 6), ["S03", "S04"]),
 ("S10", "Outsourced Ti/Inconel parts", "Outsource", (6, 5, 5), ["S00"]),
 ("S11", "Gear bench build + drop test", "Build", (6, 5, 4), ["S00"]),
 ("S12", "Avionics bench, harness, HIL", "Avionics", (8, 6, 5), ["S00"]),
 ("S13", "Structural proof tests (wing, fin, aft tube)", "Test", (3, 3, 2), ["S07", "S08", "S09"]),
 ("S14", "Integration: engine, fuel, avionics, gear, thermal", "Integration", (6, 5, 4), ["S13", "S10", "S11", "S12", "S05"]),
 ("S15", "Weigh, CG, GVT, taxi + brake tests", "Test", (3, 3, 2), ["S14"]),
 ("S16", "Flight-readiness review + range scheduling", "Ops", (3, 3, 3), ["S15", "S06"]),
 ("S17", "Flight test campaign (build-up to M1.1 dash)", "Ops", (8, 6, 6), ["S16"]),
]
def schedule(o):
    k = OPT.index(o); fin = {}; st = {}
    for sid, n, g, w, pre in SCHED:
        s = max([fin[p] for p in pre], default=0); st[sid] = s; fin[sid] = s + w[k]
    return st, fin
def critical(o):
    k = OPT.index(o); st, fin = schedule(o); end = max(fin.values()); path = []
    cur = [s for s in fin if fin[s] == end][0]
    while cur:
        path.append(cur); pre = [p for p in dict((x[0], x[4]) for x in SCHED)[cur] if fin[p] == st[cur]]
        cur = pre[0] if pre else None
    return path[::-1], end

# ---------------------------------------------------------------- cost roll-up
def costs():
    rows = []
    for tid, n, how, c, stt in TOOLS: rows.append(("Tooling", tid, n, dict(zip(OPT, c)), stt, how))
    for i, n, u, q, f, stt, s in mat_items(): rows.append(("Materials", i, n+" [qty L/B/F: %s]" % "/".join("%.0f" % q[o] for o in OPT), {o: f(o) for o in OPT}, stt, s))
    for i, n, q, p, stt, s in BUY: rows.append(("Purchased", i, n, {o: q[OPT.index(o)]*p for o in OPT}, stt, s))
    for i, n, how, c, stt, why in TESTS: rows.append(("Test articles", i, n, dict(zip(OPT, c)), stt, how+"; "+why))
    return rows
ROWS = costs()
UNC = {"SOURCED": (0.90, 1.00, 1.15), "CLASS": (0.80, 1.00, 1.45), "ASSUMED": (0.70, 1.00, 2.00)}   # triangular low/mode/high multipliers
def total(o, grp=None): return sum(r[3][o] for r in ROWS if grp is None or r[0] == grp)
def mc(o, n=20000, seed=7):
    rng = np.random.default_rng(seed); t = np.zeros(n)
    for g, i, nm, c, st, _ in ROWS:
        lo, md, hi = UNC[st]
        if c[o] > 0: t += rng.triangular(lo, md, hi, n)*c[o]
    t *= rng.triangular(1.0, 1.08, 1.20, n)   # shipping, tax, small-parts creep
    return t
HOURS = {o: sum(p[7][OPT.index(o)] for p in PARTS) for o in OPT}
SHADOW = 40.0   # $/h own-labor shadow rate, shown separately, not cash

def summary():
    s = {}
    for o in OPT:
        t = mc(o); cash = total(o)
        s[o] = dict(cash=cash, tooling=total(o, "Tooling"), materials=total(o, "Materials"), purchased=total(o, "Purchased"), tests=total(o, "Test articles"),
                    p10=float(np.percentile(t, 10)), p50=float(np.percentile(t, 50)), p80=float(np.percentile(t, 80)), p95=float(np.percentile(t, 95)),
                    hours=HOURS[o], labor_shadow=HOURS[o]*SHADOW, weeks=critical(o)[1], crit=critical(o)[0],
                    airframes={"L": 1, "B": 1, "F": 2}[o])
    return s
S = summary()

# ---------------------------------------------------------------- figures
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
C = dict(blue="#2F6FEB", amber="#E0900A", teal="#139C84", coral="#D8492F", violet="#7A63DB", text="#0B0C0E", muted="#5B6068", border="#E3E5E9")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": C["border"], "axes.labelcolor": C["muted"], "xtick.color": C["muted"], "ytick.color": C["muted"], "axes.grid": True, "grid.color": C["border"], "grid.linewidth": 0.6, "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False})
def fig_cost():
    fig, ax = plt.subplots(figsize=(7.2, 3.8)); bot = np.zeros(3)
    for g, col in (("Purchased", C["blue"]), ("Materials", C["teal"]), ("Tooling", C["amber"]), ("Test articles", C["violet"])):
        v = np.array([total(o, g) for o in OPT]); ax.bar([OPTN[o] for o in OPT], v/1000, bottom=bot/1000, color=col, label=g, width=0.55); bot += v
    for i, o in enumerate(OPT): ax.text(i, bot[i]/1000+1, "$%s k" % format(bot[i]/1000, ",.1f"), ha="center", color=C["text"], fontsize=9)
    ax.set_ylabel("Cash cost, USD thousand"); ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.12), fontsize=8)
    fig.text(0.01, 0.01, "Source: mfg/build_mfg.py; prices per TBL 3.1-3.4 (SOURCED/CLASS/ASSUMED). No labor, no tax.", fontsize=6.5, color=C["muted"]); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(OUT, "fig_cost.png"), dpi=150); plt.close(fig)
def fig_risk():
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for o, col in zip(OPT, (C["teal"], C["blue"], C["violet"])):
        t = mc(o)/1000; ax.hist(t, bins=70, alpha=0.75, color=col, label="%s  P50 $%.0f k, P80 $%.0f k" % (OPTN[o], np.percentile(t, 50), np.percentile(t, 80)))
    ax.set_xlabel("Total program cash cost, USD thousand"); ax.set_ylabel("Samples (20,000)"); ax.legend(frameon=False, fontsize=8)
    fig.text(0.01, 0.01, "Triangular multipliers per price status: SOURCED 0.90/1.00/1.15, CLASS 0.80/1.00/1.45, ASSUMED 0.70/1.00/2.00; x(1.00/1.08/1.20) for tax and shipping.", fontsize=6.5, color=C["muted"]); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(OUT, "fig_risk.png"), dpi=150); plt.close(fig)
def fig_gantt(o="B"):
    st, fin = schedule(o); k = OPT.index(o); crit, end = critical(o); cmap = dict(Plan=C["muted"], Procure=C["amber"], Test=C["violet"], Tooling=C["teal"], Build=C["blue"], Outsource=C["amber"], Avionics=C["teal"], Integration=C["blue"], Ops=C["coral"])
    fig, ax = plt.subplots(figsize=(7.4, 5.0)); n = len(SCHED)
    for i, (sid, nm, g, w, pre) in enumerate(SCHED):
        ax.barh(n-1-i, w[k], left=st[sid], color=cmap[g], edgecolor=C["text"] if sid in crit else "none", linewidth=1.4 if sid in crit else 0, height=0.62)
        ax.text(st[sid]+w[k]+0.4, n-1-i, "%s %d wk" % (sid, w[k]), va="center", fontsize=7, color=C["muted"])
    ax.set_yticks(range(n)); ax.set_yticklabels([s[1][:44] for s in SCHED][::-1], fontsize=7); ax.set_xlabel("Weeks from go (%s option; outlined = critical path; total %d wk)" % (OPTN[o], end)); ax.set_xlim(0, end+8)
    fig.text(0.01, 0.005, "Durations are planning estimates (own labor, 1 builder + helpers). Engine lead time ASSUMED.", fontsize=6.5, color=C["muted"]); fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(os.path.join(OUT, "fig_gantt.png"), dpi=150); plt.close(fig)
def fig_parts():
    g = {}
    for p in PARTS: g[p[1]] = g.get(p[1], 0)+p[7][1]
    fig, ax = plt.subplots(figsize=(7.2, 3.3)); ks = sorted(g, key=g.get); ax.barh(ks, [g[k] for k in ks], color=C["blue"], height=0.6)
    for i, k in enumerate(ks): ax.text(g[k]+2, i, "%d h" % g[k], va="center", fontsize=8, color=C["text"])
    ax.set_xlabel("Build labor, hours (baseline)"); fig.text(0.01, 0.01, "Source: PARTS table, mfg/build_mfg.py; hours are engineering estimates for one skilled builder.", fontsize=6.5, color=C["muted"]); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(OUT, "fig_hours.png"), dpi=150); plt.close(fig)
fig_cost(); fig_risk(); fig_gantt("B"); fig_parts()
st_, fin_ = schedule("B")

# ---------------------------------------------------------------- Excel (live formulas for totals)
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
wb = Workbook(); HDR = Font(bold=True, color="FFFFFF"); FILL = PatternFill("solid", fgColor="2F6FEB")
def head(ws, cols):
    ws.append(cols)
    for c in ws[1]: c.font = HDR; c.fill = FILL
ws = wb.active; ws.title = "Costed_BOM"; head(ws, ["Group", "ID", "Item", "Lean USD", "Baseline USD", "Full USD", "Price status", "Source / basis"])
for g, i, n, c, stt, s in ROWS: ws.append([g, i, n, round(c["L"], 2), round(c["B"], 2), round(c["F"], 2), stt, s])
r = ws.max_row
for g in ("Purchased", "Materials", "Tooling", "Test articles"): ws.append([g+" subtotal", "", "", *["=SUMIF($A$2:$A$%d,\"%s\",%s$2:%s$%d)" % (r, g, col, col, r) for col in "DEF"]])
ws.append(["TOTAL CASH", "", "", "=SUM(D2:D%d)" % r, "=SUM(E2:E%d)" % r, "=SUM(F2:F%d)" % r])
ws.column_dimensions["C"].width = 70; ws.column_dimensions["H"].width = 90
w2 = wb.create_sheet("Process_Plan"); head(w2, ["ID", "Group", "Part", "Process", "Material", "Mass lb", "Mass kg (massprops)", "Tooling", "Hours L", "Hours B", "Hours F"])
for p in PARTS: w2.append([p[0], p[1], p[2], p[3], p[4], round(p[5]*LB, 2), round(p[5], 3), p[6], *p[7]])
n2 = w2.max_row; w2.append(["", "", "TOTAL", "", "", "=SUM(F2:F%d)" % n2, "=SUM(G2:G%d)" % n2, "", "=SUM(I2:I%d)" % n2, "=SUM(J2:J%d)" % n2, "=SUM(K2:K%d)" % n2])
w2.append(["", "", "Own-labor shadow rate USD/h (not cash)", SHADOW]); w2.append(["", "", "Shadow labor value, USD", "", "", "", "", "", "=I%d*D%d" % (n2+1, n2+2), "=J%d*D%d" % (n2+1, n2+2), "=K%d*D%d" % (n2+1, n2+2)])
w2.column_dimensions["C"].width = 55; w2.column_dimensions["D"].width = 80
w3 = wb.create_sheet("Schedule"); head(w3, ["ID", "Task", "Group", "Weeks L", "Weeks B", "Weeks F", "Predecessors", "Start wk (B)", "Finish wk (B)"])
for sid, nm, g, w, pre in SCHED: w3.append([sid, nm, g, *w, ",".join(pre), st_[sid], fin_[sid]])
w3.append(["", "Critical path total (computed per option in report)", "", S["L"]["weeks"], S["B"]["weeks"], S["F"]["weeks"]]); w3.column_dimensions["B"].width = 60
w4 = wb.create_sheet("Cost_Risk"); head(w4, ["Metric", "Lean", "Baseline", "Full"])
for lab, key in (("Cash (nominal)", "cash"), ("P10", "p10"), ("P50", "p50"), ("P80", "p80"), ("P95", "p95"), ("Labor hours", "hours"), ("Critical path weeks", "weeks")): w4.append([lab, *[round(S[o][key], 0) for o in OPT]])
w4.append([]); w4.append(["Multipliers (low, mode, high)"]); 
for k, v in UNC.items(): w4.append([k, *v])
w5 = wb.create_sheet("Quantities"); head(w5, ["Quantity", "Value", "Unit", "Basis"])
for q in (("Wing planform area", Sw*M2FT2, "ft2", "params ssrc1_revE.json"), ("Canard area", Sc*M2FT2, "ft2", "params"), ("Fin area", Sf*M2FT2, "ft2", "params"), ("Fuselage wetted area", wet*M2FT2, "ft2", "Design.fus_wetted()"), ("Prepreg fabric area incl. 1.5 m2 internals", fab_m2*M2FT2, "ft2", "plies wing 8, canard 6, fin 5, fuselage 4"), ("Prepreg to buy (30 % waste)", fab_yd, "yd of 50 in", "1 yd = 11.8 ft2"), ("Rohacell volume incl. 1.6x machining waste", foam_L, "L", "mean thickness wing 10, canard 6, fin 8 mm (ASSUMED)")):
    w5.append([q[0], round(q[1], 2), q[2], q[3]])
w5.column_dimensions["A"].width = 50; w5.column_dimensions["D"].width = 50
wb.save(os.path.join(HERE, "SSRC1_RevE_Manufacturing_Workbook.xlsx"))

# ---------------------------------------------------------------- numbers for text
def usd(x): return "$" + format(round(x), ",")
crit_B = critical("B")[0]
json.dump(dict(summary=S, quantities=dict(fab_yd=fab_yd, foam_L=foam_L, fab_m2=fab_m2)), open(os.path.join(OUT, "mfg.json"), "w"), indent=1, default=float)

# ---------------------------------------------------------------- HTML report (benny-brand, light)
def tbl(head_, rows_, cls=""):
    return "<table%s><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (cls, "".join("<th>%s</th>" % h for h in head_), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows_))
parts_tbl = tbl(["ID", "Part", "Process", "Material", "Mass lb (kg)", "Tool", "Hours L/B/F"], [[p[0], p[2], p[3], p[4], "%.2f (%.2f)" % (p[5]*LB, p[5]), p[6], "/".join(str(h) for h in p[7])] for p in PARTS])
tool_tbl = tbl(["ID", "Tool", "Method (Lean / Baseline / Full)", "Lean", "Base", "Full", "Status"], [[t[0], t[1], t[2], usd(t[3][0]), usd(t[3][1]), usd(t[3][2]), t[4]] for t in TOOLS])
mat_tbl = tbl(["ID", "Item", "Lean", "Base", "Full", "Status"], [[r[1], r[2], usd(r[3]["L"]), usd(r[3]["B"]), usd(r[3]["F"]), r[4]] for r in ROWS if r[0] == "Materials"])
buy_tbl = tbl(["ID", "Item", "Lean", "Base", "Full", "Status"], [[r[1], r[2], usd(r[3]["L"]), usd(r[3]["B"]), usd(r[3]["F"]), r[4]] for r in ROWS if r[0] == "Purchased"])
test_tbl = tbl(["ID", "Test article", "Lean", "Base", "Full", "Status", "Purpose / basis"], [[r[1], r[2], usd(r[3]["L"]), usd(r[3]["B"]), usd(r[3]["F"]), r[4], r[5]] for r in ROWS if r[0] == "Test articles"])
opt_tbl = tbl(["", "Lean", "Baseline", "Full"], [
  ["Philosophy", "One airframe, printed molds, no Phase B rig, tap-test GVT", "One airframe + rework allowance, CNC tooling-board molds, Phase B rig at 50 kW, shaker GVT", "Two airframe sets, aluminum molds, second engine, 130 kW rig for M1.2 points, 24-ch GVT"],
  ["Cash total (nominal)"]+[usd(S[o]["cash"]) for o in OPT],
  ["Purchased / Materials / Tooling / Tests"]+["%s / %s / %s / %s" % tuple(usd(S[o][k]) for k in ("purchased", "materials", "tooling", "tests")) for o in OPT],
  ["Cost P50 / P80 / P95"]+["%s / %s / %s" % (usd(S[o]["p50"]), usd(S[o]["p80"]), usd(S[o]["p95"])) for o in OPT],
  ["Build labor, hours (shadow value at $%d/h)" % SHADOW]+["%d (%s)" % (S[o]["hours"], usd(S[o]["labor_shadow"])) for o in OPT],
  ["Critical path, weeks to end of flight campaign"]+[str(S[o]["weeks"]) for o in OPT],
  ["Airframes built"]+[str(S[o]["airframes"]) for o in OPT],
  ["What you give up", "No rig data at flight Mach; a crash ends the program; M1.2 unproven; no spare engine", "No M1.2 rig points; single airframe loss still costly", "Money; longer procurement of the aluminum tools and second engine"],
])
sched_tbl = tbl(["ID", "Task", "Weeks L/B/F", "Predecessors", "Start-finish wk (B)"], [[s[0], s[1], "/".join(str(x) for x in s[3]), ", ".join(s[4]) or "-", "%d-%d" % (st_[s[0]], fin_[s[0]])] for s in SCHED])
sources_html = "".join("<li>%s</li>" % v for v in SRC.values())
HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>SSRC-1 Rev E Manufacturing Plan</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet">
<style>:root{--bg:#fff;--surf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--am:#A85F00}
body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--tx);background:var(--bg);margin:0}main{max-width:980px;margin:0 auto;padding:40px 28px}
h1{font:500 30px 'IBM Plex Serif',Georgia,serif;margin:4px 0 10px}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:36px 0 6px;border-top:1px solid var(--bd);padding-top:18px}h3{font:600 15px 'IBM Plex Sans';margin:18px 0 4px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}.name{font:700 14px 'Instrument Sans',system-ui;letter-spacing:-.025em}
table{border-collapse:collapse;width:100%%;font-size:12px;margin:8px 0}th{text-align:left;font:11px 'IBM Plex Mono',monospace;color:var(--mu);border-bottom:1px solid var(--bd);padding:4px 6px}td{border-bottom:1px solid var(--bd);padding:4px 6px;vertical-align:top}
figure{margin:14px 0}figure img{max-width:100%%}figcaption,.note{font:11px 'IBM Plex Mono',monospace;color:var(--mu)}.k{color:var(--am);font-weight:600}.rule{width:48px;height:1.5px;background:var(--bl);margin:6px 0 14px}
footer{margin-top:40px;border-top:1px solid var(--bd);padding-top:10px;color:var(--mu);font:11px 'IBM Plex Mono',monospace}</style></head><body><main>
<div class="tag">SSRC-1 Rev E.3 · Manufacturing and cost · DRAFT</div><h1>Manufacturing plan, costed bill of materials and build schedule</h1><div class="name">Benny</div><div class="rule"></div>
<h2><span class="tag">SECTION 1</span><br>Summary</h2>
<p>Three budget options build the Rev E.3 canard-delta from the part list in the bottom-up mass model (<code>docs/massprops</code>). Nominal cash cost: <span class="k">%(cL)s lean</span>, <span class="k">%(cB)s baseline</span>, <span class="k">%(cF)s full</span> (no labor, no tax). Baseline P80 including price uncertainty, tax and shipping: %(p80B)s. Critical path to the end of the flight campaign: %(wL)d / %(wB)d / %(wF)d weeks.</p>
<p>The engine dominates every option. Its price is <b>ASSUMED</b> at %(eng)s (the vendor listing is not machine-readable): get a JetCat quote first, because it moves the totals more than any tooling choice. The Phase B thrust-rig air supply is the second largest swing (%(rigB)s baseline, %(rigF)s full).</p>
<p>Composite quantities flow from <code>params/ssrc1_revE.json</code>: wing %(sw).2f ft² (%(swm).3f m²), canard %(sc).2f ft², fin %(sf).2f ft², fuselage wetted %(wet).1f ft² (%(wetm).2f m²) give %(fab).0f yd of 50 in prepreg to buy (%(fabm).1f m² laid up, 30 %% waste) and %(foam).1f L of Rohacell 71 before rework allowance.</p>
<h2><span class="tag">SECTION 2</span><br>Part-by-part process plan</h2>
<p>Original airframe: 3D print for jigs, mandrels, brackets and non-structural hardware; composites for all primary structure; CNC for metal fittings and foam cores. Masses are from the bottom-up model (massprops); hours are estimates for one skilled builder.</p>
<div class="tag">TBL 2.1</div>%(parts)s
<figure><img src="out/fig_hours.png"><figcaption>FIG 2.1 Baseline build labor by group. Estimates, not measured.</figcaption></figure>
<h3>Build sequence</h3><ol>
<li><b>Freeze and order.</b> Close the Rev E.3 mass and launch decision (27.2 kg full-fuel against the 24.9 kg cap; only a launch change closes it). Order engine, prepreg (freezer storage, 0 F, tracked out-time), Rohacell, metals.</li>
<li><b>Coupons first.</b> Cure the T700S/Rohacell coupon set with the same oven recipe (250 F cure); confirm skin allowables used in wing FEA (+1.8 margin baseline) before cutting any part.</li>
<li><b>Tooling.</b> Mill or print molds from the CAD (<code>docs/master</code>), then oven and vacuum system commissioning with a thermocouple map of a dummy layup.</li>
<li><b>Parallel part builds.</b> Wing and canard (S07), fin (S08), fuselage zones with duct mandrel (S09); Ti/Inconel parts outsourced (S10); gear (S11) and avionics (S12) on benches.</li>
<li><b>Proof tests</b> (S13) before integration: wing sub-box to 1.5 x limit, fin root and aft-tube moment test.</li>
<li><b>Integration</b> (S14): engine on alignment jig, aerogel/blanket wrap, fuel system leak test, gear retraction, avionics harness, control-surface rigging; final CG on the cradle load cells.</li>
<li><b>Ground test</b> (S15): weigh (cap 54.89 lb), GVT, servo frequency response, taxi and brake tests, engine run in the airframe.</li></ol>
<h3>Interfaces to watch</h3><ul>
<li>Hot/cold joint at x = 2.55 m must slip: rigid joint gives roughly 24 ksi thermal stress (fuselage thread).</li>
<li>Aerogel and 4 mm shell gap around the engine casing must be built to the thermal thread allowance; mock-up test X4 verifies before the real aft bay is closed.</li>
<li>Wing root frame S33 and fin root frame T07 must not double count in the mass roll-up (massprops note).</li>
<li>Fuel volume (3.58 L whole annulus) fits only with the +2.5 mm shell bump for 5.13 L; mold T5 must include it.</li></ul>
<h2><span class="tag">SECTION 3</span><br>Costed bill of materials</h2>
<h3>Tooling</h3><div class="tag">TBL 3.1</div>%(tool)s
<h3>Materials</h3><div class="tag">TBL 3.2</div>%(mat)s
<h3>Purchased items and outsourced work</h3><div class="tag">TBL 3.3</div>%(buy)s
<p class="note">Status key: SOURCED = vendor page read 2026-12-18 (URLs in Sec. 7). CLASS = typical catalog class, quote needed. ASSUMED = placeholder.</p>
<h2><span class="tag">SECTION 4</span><br>Test articles</h2><div class="tag">TBL 4.1</div>%(test)s
<h2><span class="tag">SECTION 5</span><br>Budget options and cost risk</h2><div class="tag">TBL 5.1</div>%(opt)s
<figure><img src="out/fig_cost.png"><figcaption>FIG 5.1 Cash cost by category and option.</figcaption></figure>
<figure><img src="out/fig_risk.png"><figcaption>FIG 5.2 Monte Carlo cost distribution (20,000 samples).</figcaption></figure>
<h3>Cost-risk reading</h3><ul>
<li><b>Largest uncertainty:</b> engine price (ASSUMED) and Phase B air supply (ASSUMED, %(rigB)s to %(rigF)s).</li>
<li><b>Largest consequence:</b> losing the single airframe in Lean or Baseline means a rebuild of roughly 60 to 70 %% of materials and labor (molds are reusable; engine and avionics may survive); Full builds a spare wing, fin and fuselage set.</li>
<li><b>Recommendation:</b> Baseline. It buys the rig data that settles EGT (842 C model vs 750 C limit) and a flight-Mach thrust point at M1.1, which the design point depends on. Add the second engine from Full only if the Phase A run shows EGT margin below zero.</li></ul>
<h2><span class="tag">SECTION 6</span><br>Schedule</h2><div class="tag">TBL 6.1</div>%(sched)s
<figure><img src="out/fig_gantt.png"><figcaption>FIG 6.1 Baseline build schedule. Critical path: %(crit)s.</figcaption></figure>
<p class="note">Engine lead time (12 wk), cure times and own-labor throughput are assumptions. Lean is longer because tooling and fuselage run serially; Full shortens by splitting crews.</p>
<h2><span class="tag">SECTION 7</span><br>Sources, assumptions and open items</h2>
<ul>%(src)s</ul>
<ul><li>All prices exclude tax and shipping; the Monte Carlo adds 0-20 %%.</li><li>Own labor excluded from cash; shadow rate $%(sh)d/h shown in workbook.</li><li>No access to quotes: replace CLASS and ASSUMED rows in the workbook (Costed_BOM) and rerun <code>python3 mfg/build_mfg.py</code>.</li><li>Open: engine quote and lead time, oven decision (own vs outsourced cure), range choice (drives X11), whether Benny already owns a CNC and printer envelope sizes.</li></ul>
<footer><span class="name">Benny</span> · 2026-12-18 · TBL/FIG numbering per section · DRAFT</footer></main></body></html>""" % dict(
  cL=usd(S["L"]["cash"]), cB=usd(S["B"]["cash"]), cF=usd(S["F"]["cash"]), p80B=usd(S["B"]["p80"]), wL=S["L"]["weeks"], wB=S["B"]["weeks"], wF=S["F"]["weeks"], eng=usd(13500),
  rigB=usd(8500), rigF=usd(32000), sw=Sw*M2FT2, swm=Sw, sc=Sc*M2FT2, sf=Sf*M2FT2, wet=wet*M2FT2, wetm=wet, fab=fab_yd, fabm=fab_m2, foam=foam_L, parts=parts_tbl, tool=tool_tbl, mat=mat_tbl, buy=buy_tbl, test=test_tbl,
  opt=opt_tbl, sched=sched_tbl, crit=" > ".join(crit_B), src=sources_html, sh=SHADOW, airB=usd(S["B"]["cash"]*0.35))
open(os.path.join(HERE, "SSRC1_RevE_Manufacturing_Plan.html"), "w").write(HTML)

# ---------------------------------------------------------------- chapter.json
sc = lambda o: S[o]
chapter = dict(id="manufacturing", title="Manufacturing, cost and build plan", owner="Plan manufacturing, cost and build", status="draft",
 abstract="Part-by-part process plan, tooling, sourced materials list, test articles and three budget options for SSRC-1 Rev E.3. Nominal cash cost %s lean, %s baseline, %s full (no labor or tax); baseline P80 %s. Critical path %d / %d / %d weeks. Engine price and Phase B rig air supply are the dominant unquoted items." % (usd(sc("L")["cash"]), usd(sc("B")["cash"]), usd(sc("F")["cash"]), usd(sc("B")["p80"]), sc("L")["weeks"], sc("B")["weeks"], sc("F")["weeks"]),
 results=[dict(name="Cash cost lean / baseline / full", us="%s / %s / %s" % (usd(sc("L")["cash"]), usd(sc("B")["cash"]), usd(sc("F")["cash"])), si="", source="mfg/out/mfg.json"),
          dict(name="Baseline cost P50 / P80 / P95", us="%s / %s / %s" % (usd(sc("B")["p50"]), usd(sc("B")["p80"]), usd(sc("B")["p95"])), si="", source="Monte Carlo, mfg/build_mfg.py"),
          dict(name="Prepreg to buy (T700S 50 in)", us="%.0f yd" % fab_yd, si="%.1f m2 laid up" % fab_m2, source="params/ssrc1_revE.json areas, ply counts"),
          dict(name="Build labor lean / baseline / full", us="%d / %d / %d h" % tuple(HOURS[o] for o in OPT), si="", source="mfg PARTS table (estimate)"),
          dict(name="Critical path weeks L / B / F", us="%d / %d / %d" % tuple(sc(o)["weeks"] for o in OPT), si="", source="mfg SCHED")],
 tables=[dict(caption="Budget options", head=["", "Lean", "Baseline", "Full"], rows=[["Cash"]+[usd(sc(o)["cash"]) for o in OPT], ["P80"]+[usd(sc(o)["p80"]) for o in OPT], ["Weeks"]+[str(sc(o)["weeks"]) for o in OPT]]),
         dict(caption="Test articles (baseline cash)", head=["ID", "Article", "Baseline"], rows=[[t[0], t[1][:70], usd(t[3][1])] for t in TESTS])],
 figures=[dict(path="out/fig_cost.png", caption="Cash cost by category and option", source="mfg/build_mfg.py"), dict(path="out/fig_risk.png", caption="Monte Carlo cost distribution", source="mfg/build_mfg.py"), dict(path="out/fig_gantt.png", caption="Baseline build schedule", source="mfg/build_mfg.py"), dict(path="out/fig_hours.png", caption="Baseline build labor by group", source="mfg/build_mfg.py")],
 animations=[], body_md="Full plan: mfg/SSRC1_RevE_Manufacturing_Plan.html; costed workbook mfg/SSRC1_RevE_Manufacturing_Workbook.xlsx (Costed_BOM, Process_Plan, Schedule, Cost_Risk, Quantities).",
 sources=[dict(key="RockWest", cite="Rock West Composites, T700S 12K plain-weave 250F prepreg product page, fetched 2026-12-18", url="https://www.rockwestcomposites.com/14049-d-group.html"), dict(key="EasyComp", cite="Easy Composites, Rohacell 71 IG-F and core materials, fetched 2026-12-18", url="https://www.easycomposites.us/core-materials"), dict(key="JetCat", cite="JetCat P1000-PRO data sheet V1.2", url="https://www.jetcat.de/en/products/produkte/jetcat/kategorien/professional/P1000-PRO")],
 open_items=["Obtain JetCat P1000-PRO quote and lead time (price ASSUMED)", "Quote Phase B air-supply rental (ASSUMED)", "Decide oven: own, buy used, or outsource cures", "Benny to confirm CNC/printer envelopes and range choice (drives X11)", "Replace CLASS prices with quotes as they arrive"])
json.dump(chapter, open(os.path.join(HERE, "chapter.json"), "w"), indent=1)
print({o: (round(S[o]["cash"]), round(S[o]["p80"]), S[o]["weeks"], S[o]["hours"]) for o in OPT}, "yd", round(fab_yd, 1), "foam L", round(foam_L, 2), crit_B)
