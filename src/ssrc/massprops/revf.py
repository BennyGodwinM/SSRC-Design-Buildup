"""Rev F bill-of-mass levers (applied by bom.build when params carry a "revF" block; single mass source stays bom.py).
Each lever: id, risk tier (L low, M medium, H high = bench test/vendor/waiver), text, row transform. Sources: structlight/LEVERS.md (PR #76), avionics PR #78, gear PR #81, propulsion thread, JetCat data sheet V1.2.
Compact scaling (sL fuselage length ratio, sS lifting-surface area ratio) from analysis/revF_resize.json (ASSUMED exponents)."""
import copy
def drop(rows, pred): return [r for r in rows if not pred(r)]
def setkg(rows, i, kg):
    for r in rows:
        if r["id"] == i: r["kg"] = kg
    return rows
def add(rows, i, n, kg, x, st="EST"): rows.append(dict(id=i, group="Structure", name=n, kg=kg, status=st, source="Rev F lever", x=x, y=0.0, z=0.0, shape="PT", dims=(0, 0, 0), own=None)); return rows
def scale_rows(rows, pred, k):
    for r in rows:
        if pred(r["id"]): r["kg"] *= k
    return rows
def kg_of(rows, i): return sum(r["kg"] for r in rows if r["id"] == i)
def sub(ids, dk):
    def f(r):
        for q in r:
            if q["id"] in ids: q["kg"] = max(q["kg"]-dk/len(ids), 0.0)
        return r
    return f
TF = ["S35", "S36", "S37", "S38"]; UP = ["S35", "S36"]
LEV = [
 ("S1", "L", "Tip-fin root patch starts at 34 % chord (FE-proven, structlight W1)", sub(["S24"], 0.124)),
 ("S2", "L", "Tip-fin wing doubler counted twice (fin mass vs wing S24)", sub(TF, 0.12)),
 ("S3", "M", "Canard bottom-up vs 6 kg/m2 rule (S25 0.27 -> 0.16)", sub(["S25"], 0.11)),
 ("S5", "M", "Tip-fin hardware 0.060 -> 0.035 kg, rudder horns deleted", sub(TF, 0.13)),
 ("S7", "M", "Mount-ring wall 0.6 mm, longeron caps 6x1.8", lambda r: sub(["T02"], 0.06)(sub(["T01"], 0.04)(r))),
 ("S8", "M", "Paint/fastener allowance 0.35 -> 0.25", lambda r: setkg(r, "S32", 0.25)),
 ("S9", "M", "Up-fin skin 1.5 -> 1.2 mm (GVT needed)", sub(UP, 0.06)),
 ("V1", "M", "Packs to larger 21700 cells for FPV load (avionics PR #78 update: net avionics saving 0.54 kg; bench test BT-06)", lambda r: setkg(r, "Y06", 0.702-0.198)),
 ("N2", "M", "F.2: 0.4 m2 drag chute kept, 0.25 kg installation (six-DOF PR #80 landing MC; gear PR #81)", lambda r: setkg(setkg(r, "Y20", 0.25*0.25/0.40), "Y21", 0.25*0.15/0.40)),
 ("N3", "M", "F.2: belly-pod cut-out CFRP rim caps and end frames +0.12 kg (structlight/CANARD_F2.md)", lambda r: add(r, "Y94", "Avionics pod cut-out rim caps/end frames", 0.12, 0.65, "EST")),
 ("N4", "M", "F.2: 5.5 mm fuel shell bump +0.01 kg structure", lambda r: add(r, "S39", "Fuel shell bump structure", 0.01, 1.0, "CALC")),
 ("V2", "M", "Lighter GNSS pair", lambda r: setkg(r, "Y12", 0.116-0.101)),
 ("V3", "M", "Y05 hardware double-count with S30/S25", lambda r: setkg(r, "Y05", 0.04)),
 ("V4", "M", "BECs and carrier", sub(["Y18"], 0.036)),
 ("V5", "H", "Servos to HV70 class, one per canard panel and inboard elevons (-0.478; avionics PR #78; fallback DA 26 +0.478)", sub(["Y01a", "Y02a", "Y04"], 0.478)),
 ("E1", "M", "Engine at data-sheet 11.00 kg (bom 11.35)", lambda r: setkg(r, "P01", 11.00)),
 ("E2", "M", "Share engine battery with avionics (P02 -> +0.20 kg on pack)", lambda r: add(drop(r, lambda q: q["id"] == "P02"), "Y90", "Avionics pack upsized for engine ECU", 0.20, 0.45)),
 ("E3", "M", "Oil premixed in fuel: delete P03 (vendor to confirm)", lambda r: drop(r, lambda q: q["id"] == "P03")),
 ("G1", "M", "COTS-first retractable gear planning value 1.60 kg (PR #81: 3x JP Hobby ER-150 retracts, COTS brake wheels; range 1.21-2.08)", lambda r: scale_rows(r, lambda i: i.startswith("G"), 1.60/1.69)),
 ("AM", "M", "Amateur-workshop allowance: bought TPU bladders, outsourced welded aft tube blank, heavier face cloth (structlight/DFM.md nets +0.3 kg, worst +0.8)", lambda r: add(r, "AM01", "Amateur-build allowance (DFM review, +0.3 kg net of structure levers)", 0.30, 1.2, "EST")),
 ("H1", "M", "Hot section re-estimate: gas pipe + Ti/IN625 skin + 4 mm blanket (propulsion thread) net over bill rows (+0.75, range +0.6..+0.9)", lambda r: add(r, "H01", "Hot-section increment over bill (pipe 0.3+0.2, blanket 0.09, midpoint)", 0.75, 2.6)),
 ("N1", "M", "F.2: hot section and mount rows 1.80 -> 1.19 kg (propulsion PR #82): H01 net +0.75 -> +0.14", lambda r: setkg(r, "H01", 0.14)),
 ("N5", "M", "F.2: gear PR #81 ER-200 retracts + 90 mm custom oleo struts + smaller brake rotor: gear 1.84 kg (gear plus chute 2.09 kg nominal, P50 2.15)", lambda r: scale_rows(r, lambda i: i.startswith("G"), 1.84/1.60)),
 ("G2", "M", "Rev G: single JetCat P550-GH group 5.40 kg incl. ECU/pump/starter (table 4.90 + 0.5 ASSUMED), reheat module 3.4 kg + 0.3 kg relight/controller (customengine PR #92, replaces nozzle shell P07), install rows scaled by casing diameter 0.76",
  lambda r: add(scale_rows(setkg(setkg(r, "P01", 5.40), "P07", 0.0), lambda i: i in ("P04", "P05", "P06", "T02", "T03", "T09", "T91", "H01"), 0.76), "P08", "Reheat module: liner, flameholder, spray bar, two-position nozzle, relight/controller", 3.70, 2.6, "ASSUMED")),
 ("G3", "M", "Rev G: ER-150 retracts (landing mass about 18 kg): gear 1.60 -> 1.50 kg (gear thread must confirm loads)", lambda r: scale_rows(r, lambda i: i.startswith("G"), 1.50/1.60)),
 ("G4", "M", "Rev G: 0.31 m2 drag chute (stop energy scales with mass)", lambda r: scale_rows(r, lambda i: i in ("Y20", "Y21"), 0.31/0.40)),
 ("G5", "M", "Rev G: booked deltas from tracker: avionics A1 +0.20 (dedicated engine pack) and A2 -0.104 (2x HV70 canard), structure S2 +0.097, high-altitude links +0.19", lambda r: add(r, "Y95", "Booked deltas A1+A2+S2+links (WEIGHT_TRACKER)", 0.096+0.097+0.19, 1.2, "EST")),
 ("G6", "M", "Rev G.1: reheat module booked as M6 (0.7 m duct, 0.5 mm film-cooled liner, one-shot nozzle) gross 3.02 kg + 0.30 kg relight/controller (avionics G0: controller package 0.395, possible 0.2 kg pump overlap) = 3.32 kg; M5 0.5 m duct (2.61 + 0.10) stays an opportunity -0.6 kg pending burner efficiency >= 0.72 (customengine PR #92 REPORT_P550_G0)", lambda r: setkg(r, "P08", 3.02+0.30)),
 ("G7", "M", "Rev G.1: gear PR #81 G.0 1.95 kg incl. chute: gear 1.73 kg (mains ER-200, nose ER-150) + chute 0.22 kg", lambda r: scale_rows(scale_rows(r, lambda i: i.startswith("G"), 1.73/1.50), lambda i: i in ("Y20", "Y21"), 0.22/(0.25*0.31/0.40))),
 ("G8", "M", "Rev G.1: avionics G0 net -0.151 kg against the G.0 bill (engine controller +0.095 vs 0.30 in P08, 15 km links -0.150, 4S1P P28A pack -0.096): booked deltas row 0.383 -> 0.232", lambda r: setkg(r, "Y95", 0.383-0.151)),
 ("X1", "H", "Delete recovery parachute (0.40 kg); Boom/FAA range requirement unresolved", lambda r: drop(r, lambda q: q["id"] in ("Y20", "Y21"))),
 ("G9", "M", "Rev G.2 PROVISIONAL: ABM-1 127 mm + O6 reheat module: 2.79 net (0.10 relight + 0.10 controller inside) + 0.075 ECU replacement + 0.12 O6 gutter/staged fuel + 0.04 fibre/aerogel = 3.025 kg (customengine abm 48c4286)", lambda r: setkg(r, "P08", 3.025)),
 ("G10", "M", "Rev G.2 PROVISIONAL: structure net on G.0 at 28 kPa: hatches -0.17, down fins -0.15, Ti root frames +0.08, aerogel (in G9, not here), corner doubler +0.01, slip doubler -0.006, 24-ply up-fin patch +0.104, shell-as-structure -0.07 = -0.12 net per structure thread 08:46Z (aerogel +0.09 already counted in G9)", lambda r: add(r, "S40", "Rev G.2 structure net delta (BUILD_STRUCTURE 10.7)", -0.12+0.09, 1.0, "EST")),
 ("G11", "M", "Rev G.2 PLACEHOLDER: fuller tail / engine forward 0.07 m for ABM-1 (CAD fit 08:42Z), +0.05 kg, +10 N drag not in chain", lambda r: add(r, "S41", "Fuller aft body for ABM-1 (placeholder)", 0.05, 2.3, "ASSUMED")),
 ("G12", "M", "Rev G.2 rc1: structure net vs G.0 +0.115 kg (structure 09:52Z BUILD_STRUCTURE 10.8: tank skin 3-ply +0.07, tail +0.015, chute hardpoint +0.01, servo cut-out doublers +0.02, hatches/down fins/frames net) + 0.015 gear/chute blisters; tail length also in sL scaling (about 0.05 kg, possible 0.04 kg double count)", lambda r: add(r, "S40", "Rev G.2 rc1 structure net delta vs G.0 (BUILD_STRUCTURE 10.8)", 0.115+0.015, 1.0, "EST")),
 ("G14", "M", "Rev G.2 final: gear kinematics settled, gear + chute 1.94 kg vs 1.95 booked (135 kt touchdown design, coordinator 11:55Z)", lambda r: add(r, "S42", "Gear correction vs G7 1.95 kg (1.94 kg booked)", -0.01, 1.7, "EST")),
 ("G15", "M", "Rev G.2 final: avionics firm set vs G.0 set: X10 elevon and chute-door servos -0.106, harness -0.010, controller +0.060 (8 % rating, staged valves, accelerometer) = -0.056 kg (avionics_f/G2_AVIONICS_FIRM.md)", lambda r: add(r, "Y97", "Avionics firm set delta vs G.0 set (G2_AVIONICS_FIRM)", -0.056, 0.4, "EST")),
 ("G16", "M", "Rev G.2 final: R-lite module 2.96 kg unconditional (incl. relight and 0.05 kg controller allowance); 2.80 with rig-gated items (PR #92 R3.2)", lambda r: setkg(r, "P08", 2.96)),
 ("G17", "M", "Rev G.2 rc3: up-fin root 40-ply solid CFRP plug with 8 cap plies for 17 % load scatter (BUILD_STRUCTURE 10.9, +0.22 kg vs 8-ply patch = +0.12 over the 24 plies booked in G10)", lambda r: add(r, "S43", "Up-fin root plug, 17 % scatter (BUILD_STRUCTURE 10.9)", 0.12, 1.0, "EST")),
 ("G18", "M", "Rev G.2 rc5: reheat module net 2.956 kg booked at its real centroid x 2.16 m (customengine/abm/CG_ITEMS.md: items 3.16 kg at 2.153, less stock tail pipe 0.354 at 1.80, plus relight 0.10 at 1.55 and controller 0.05 at 1.20; last three positions assumed); was x 2.60", lambda r: [x.update(x=2.16) for x in r if x["id"] == "P08"] and r),
 ("G19", "M", "Rev G.2 rc5: planned layout B' (engine, module, firewall, chute 0.07 m aft, fuselage 2.64 m, tank annulus extended aft) + sump + nose leg +60 mm: body +0.065 kg, nose sump +0.02, gear plus chute 1.96 vs 1.94 (+0.02); CG_TRAVEL.md. Aerodynamic geometry stays 2.57 m (drag neutral ASSUMED)", lambda r: (add(add(add([x.update(x=x["x"]+0.07) for x in r if x["id"] in ("P01", "P08", "P06", "Y20")] and r, "S44", "Layout B' fuselage +0.07 m (skin, frames, duct liner)", 0.065, 2.3, "ASSUMED"), "S45", "Nose reserve sump and pickup (B')", 0.02, 0.3, "ASSUMED"), "S46", "Gear: nose leg +60 mm, main leg 0.35 m (gear thread 15:21Z)", 0.02, 1.0, "EST"))),
 ("G13", "M", "Rev G.2 rc1: avionics layout L (boards x 0.20-0.50, dorsal cells, servo buried): +0.066 kg (avionics thread 09:24Z)", lambda r: add(r, "Y96", "Avionics layout L increment", 0.066, 0.4, "EST")),
 ("G20", "M", "Rev G.2 rc6: main gear d2 (wing-root stowage, custom skew-axis retract, KST X10 Pro): gear + chute 1.68 kg vs rc5 1.96 (-0.28, gear_d2_mass_G2.json); PLANNING books half the saving (-0.14 kg, actuator 0.08 kg per side assumed) plus the wheel-well cap doubler and doubled root rib +0.075 kg (range 0.04-0.11, BUILD_STRUCTURE 10.15)", lambda r: add(add(r, "S47", "Gear d2 vs rc5 gear+chute 1.96 kg, planning half of -0.28 kg (GEAR_D2)", -0.14, 1.75, "ASSUMED"), "S48", "d2 wheel-well local doubler + root rib, midpoint of 0.04-0.11 kg (BUILD_STRUCTURE 10.15)", 0.075, 1.9, "ASSUMED")),
 ("G21", "M", "Rev G.2 rc6: up-fin patch aft-only 16-ply with 235 mm fin (0.9 % P(fail), BUILD_STRUCTURE 10.14) at the mass of the old 8-ply patch: removes the 24-ply patch +0.104 (in G10) and the 40-ply plug +0.12 (G17) = -0.224 kg; elevon servo foil heat shield +0.01", lambda r: add(add(r, "S49", "Up-fin patch: remove 24-ply (+0.104) and 40-ply plug (+0.12), rc6 aft-only 16-ply (BUILD_STRUCTURE 10.14)", -0.224, 2.25, "EST"), "S50", "Elevon servo foil heat shield (BUILD_STRUCTURE 10.14)", 0.01, 2.2, "EST")),
 ("G22", "M", "Rev G.2 rc6.1: avionics firm set (avionics_f/G2_RC6_AVIONICS.md): net +0.079 kg vs the G.0 set (rudder servos +0.080, three separate 8 V rails +0.055); replaces G15's -0.056 (so +0.135 vs rc5); credible after bench -0.106 kg, dual canard servos (+0.060) and rudder blister not booked", lambda r: setkg(r, "Y97", 0.079)),
 ("G23", "M", "Rev G.2 rc7: verified accounting recoveries (docs/revG/REV_G2_RC7.md): P01 5.40 -> 5.00 (JetCat P550-PRO-GH published 4.90 kg incl. ECU, pump, solenoids, filter, spark, EGT; the +0.5 was ASSUMED), T91 sleeve for the removed 0.5 m tailpipe -0.081 and H01 P1000-era hot-section increment -0.106 (ABM-1 module P08 carries liner, shield, insulation, tail pipe credit -0.354 and CAD aft skin is booked in S slices), Y94 pod cut-out rim -0.12 (no pod in layout L). S41 fuller-tail placeholder 0.05 -> 0.015 (grown-tail OML peak +5.3 mm over skin_G2_long; the +18.4 mm was against the G.0 tail)", lambda r: setkg(setkg(setkg(setkg(setkg(r, "P01", 5.00), "T91", 0.0), "H01", 0.0), "Y94", 0.0), "S41", 0.015)),
 ("G24", "M", "Rev G.2 rc7: gear pivot saddle (Ti 1.5 mm feathered, 100 x 80), pedestal, band 1.2 x 25 mm, hinge lug plates: +0.16 kg per airframe vs booked (structure FIN_PIVOT_REPORT, PR #117); well doubler 12-ply + rim 0.049 replaces the 0.075 planning midpoint in S48; optional 18-ply +0.039 NOT booked (back-drive holding-torque bench test)", lambda r: setkg(add(r, "S52", "Gear pivot saddle/pedestal/band/lug plates over booked (PR #117)", 0.16, 1.74, "EST"), "S48", 0.049)),
 ("G25", "M", "Rev G.2 rc7: delete rudder servos (R1 +0.080 in the avionics firm set) and the fin-root servo blister (+20-26 N screening drag, never booked): yaw damping by elevon differential, six-DOF landing 22/24 with it (rc6_yaw.json); one X10 per canard panel stays (R3 dual servo +0.060 not booked, elevon-only pitch lands 22/24 after a jam with nz feedback cut to 30 %, rc6_canfail.json)", lambda r: setkg(r, "Y97", 0.079-0.080)),
 ("G26", "M", "Rev G.2 rc8: wing-root gear_d3h (enclosing deep-leg teardrop, oval 22 x 14 mm leg tube, 13.1 mm wheel bulge): reconciled leg (structure PR #124 section 7): 7075-T6 round tube 16 x 1.5 constant section, 10 mm solid Ti rod with gland insert, MG-106 down-lock strut carries 830 N transverse (-0.145 kg vs the 24 x 15 oval bar; thin-ply shell NOT booked) plus sandwich shell +0.045 kg over d3; net +0.010 kg; drag booked +29 N; belly option dropped as no better (docs/revG/REV_G2_RC8_GEAR.md)", lambda r: add(r, "S53", "Gear d3h enclosing fairing and 16 mm round leg tubes and d3h6 sandwich shell +0.027 and Ti rod stack +0.029 over booked vs d3 (REV_G2_RC8_GEAR, CAD part set PR 138)", 0.025, 1.9, "ASSUMED")),
]
def harness(r): return add(r, "Y92", "Wiring harness (avionics PR #78: 0.361 kg excludes engine power and gear wiring; ~0.015 overlap)", 0.34, 1.2, "EST")

def apply(rows, rf):
    """rf = P["revF"]: dict(levers=[ids] or None for all, sL, sS, fuel_kg)."""
    rows = harness(rows); want = rf.get("levers")
    NEW = ("N1", "N2", "N3", "N4", "N5", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9", "G10", "G11", "G12", "G13", "G14", "G15", "G16", "G17", "G18", "G19", "G20", "G21", "G22", "G23", "G24", "G25", "G26")   # F.2 levers: only when listed explicitly (keeps F.1 reproducible)
    for lid, risk, nm, fn in LEV:
        if (want is None and lid not in NEW) or (want is not None and lid in want): rows = fn(rows)
    sL, sS = rf.get("sL", 1.0), rf.get("sS", 1.0); m0 = sum(r["kg"] for r in rows)
    isfus = lambda i: (i[0] == "S" and i[1:].isdigit() and int(i[1:]) <= 21) or i in ("T01", "T04", "T05", "T10", "T91", "J01", "J02", "J03")
    for r in rows:
        i = r["id"]
        if isfus(i): r["kg"] *= sL
        elif i in ("S22", "S25"): r["kg"] *= sS
        elif i in ("S23", "S24", "S33", "S30", "S31"): r["kg"] *= sS**0.5
        elif i in ("S35", "S36", "S37", "S38"): r["kg"] *= sS**0.8
        elif i == "F01" and rf.get("fuel_kg"): r["kg"] *= rf["fuel_kg"]/4.5
    # gear mass is nearly flat with MTOW (gear thread PR #81 param_f.gear_mass): not rescaled
    return rows
