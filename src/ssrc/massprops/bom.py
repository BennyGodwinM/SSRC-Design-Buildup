"""Component bill of mass for Rev E. Every row: id, group, name, kg, status, source, x/y/z centre [m, body axes: x aft from nose, y right, z up], shape + dims.
Status: VENDOR (data sheet), CALC (areal density x geometry from this model), EST (engineering estimate, catalog class), ASSUMED (placeholder, replace by weighing).
Parametric rows (structure) are computed from params/ssrc1_revE.json so geometry changes flow through."""
import numpy as np
from ..design import Design
from ..flutter import fin_mass, RHO_SKIN, RHO_CORE

RHO_FUEL = 800.0   # kg/m3, Jet-A1/kerosene (typical 775-840)
SRC = dict(
 jc="JetCat P1000-PRO data sheet V1.2 (hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf): ~11 kg, dia 234 mm, max EGT 750 C",
 px4="PX4 docs Pixhawk 6X (docs.px4.io/v1.14/en/flight_controller/pixhawk6x.html): FMU 23 g, standard baseboard 51 g",
 legacy="params mass_model (Rev A-D legacy lumped value), split here by ASSUMED fractions",
 areal="areal-density layup, params mass_model/fin_structure/wing_structure",
)

def _row(i, g, n, kg, st, src, x, y=0.0, z=0.0, shape="PT", dims=(0, 0, 0), own=None):
    return dict(id=i, group=g, name=n, kg=float(kg), status=st, source=src, x=float(x), y=float(y), z=float(z), shape=shape, dims=tuple(float(v) for v in dims), own=own)

def _poly_own(poly_xy, m, axes):
    """Own inertia (about its own centroid) of a uniform thin plate with polygon vertices; axes = ('x','y') plane in body axes (planform xy or side xz).
    Returns centroid (a,b), and dict of inertia about body axes through the centroid: plate in xy plane -> Ixx=m<y2>, Iyy=m<x2>, Izz=m<x2+y2>; in xz plane -> Ixx=m<z2>, Iyy=m<x2+z2>, Izz=m<x2>."""
    P = np.array(poly_xy, float); x, y = P[:, 0], P[:, 1]; x1, y1 = np.roll(x, -1), np.roll(y, -1); cr = x*y1-x1*y
    A = cr.sum()/2; cx = ((x+x1)*cr).sum()/(6*A); cy = ((y+y1)*cr).sum()/(6*A)
    Ixx_a = ((y**2+y*y1+y1**2)*cr).sum()/12; Iyy_a = ((x**2+x*x1+x1**2)*cr).sum()/12     # area second moments about origin: int y^2, int x^2
    Sy2 = Ixx_a-A*cy**2; Sx2 = Iyy_a-A*cx**2; Sy2, Sx2 = abs(Sy2)/abs(A), abs(Sx2)/abs(A)   # per-area normalised <y^2>, <x^2> about centroid
    return (cx, cy, abs(A), m*Sx2, m*Sy2)

def planform(surf, span_sign=1):
    """Vertices of a trapezoidal half/full planform from Design surface dict (cr, ct, semi, x_le, sweep_le). Returns full-span polygon in (x, y)."""
    cr, ct, s, x0, sw = surf["cr"], surf["ct"], surf["semi"], surf["x_le"], surf["sweep_le"]; dx = np.tan(sw)*s
    return [(x0, 0), (x0+dx, s), (x0+dx+ct, s), (x0+cr, 0), (x0+dx+ct, -s), (x0+dx, -s)]

def build(P, fuel_kg=None, fuel_frac=1.0):
    d = Design(P); L = d.L; XF = P.get("layout", {}).get("fuel_x_fwd_frac", 0.36)   # fuel tank centroid fraction of length (single source: params layout.fuel_x_fwd_frac)
    mm = P["mass_model"]; rows = []; R = rows.append
    mr = {m["id"]: m for m in P.get("mass_reductions", [])}
    eng = d.engine; xe = d.x_eng_face+eng.length/2; Re = eng.diameter/2
    fuel_total = P["mass_kg"]["fuel"] if fuel_kg is None else fuel_kg
    # ---------------- propulsion
    R(_row("P01", "Propulsion", "JetCat P1000-PRO turbojet incl. ECU, pumps, solenoids, filter, starter", 11.35, "VENDOR", SRC["jc"]+"; coordinator/propulsion: ECU, pumps, valves, filter, starter integrated in 11.35 kg", xe, shape="CYL", dims=(eng.length, Re, 0)))
    ext = [("P02", "Engine battery 4S LiPo (external)", 0.45, -0.05, 0.12, 0.06, 0.04), ("P03", "Engine oil system (external)", 0.10, 0.05, 0.05, 0.06, 0.04), ("P04", "Engine-side relief valve and short fuel lines (filter counted in F03)", 0.05, 0.0, 0.40, 0.03, 0.03), ("P05", "Engine wiring (external)", 0.10, 0.0, 0.50, 0.02, 0.02)]
    for i, n, k, y_, a_, b_, c_ in ext:
        R(_row(i, "Propulsion", n, k, "EST", "propulsion thread (PR #18): JetCat V1.2 p.1, Basic Technical Info 2023 p.3/p.7, PRO Engines 2024 table: ECU, pumps, solenoids, filter, starter are inside the 11.35 kg; externals ~0.8 kg", xe-0.25 if i == "P02" else xe-0.1, y_, -0.05 if i == "P02" else 0.04, "BOX", (a_, b_, c_)))
    tg = P["engine"].get("tail_gap", 0.1); tp = mm.get("tailpipe_kg_per_m", 0.0)*max(tg-mm.get("tailpipe_ref_gap_m", 0.1), 0.0)
    fw = mm["firewall_nozzle_kg"]-mr.get("MR2", {}).get("kg", 0.0)
    xn = d.x_eng_face+eng.length
    R(_row("P06", "Propulsion", "Firewall / heat shield (Ti-foil + ceramic)", 0.30, "ASSUMED", SRC["legacy"]+" (firewall+nozzle 0.8 kg minus MR2 0.15)", xn-0.02, shape="CYL", dims=(0.02, 0.12, 0)))
    R(_row("P07", "Propulsion", "Nozzle shell (hollow Ti, MR2)", max(fw-0.30, 0.0), "ASSUMED", SRC["legacy"], xn+0.05, shape="SHELL", dims=(0.10, 0.06, 0)))
    # P08 tailpipe extension removed: covered by the fuselage thread Z5 Ti aft tube (0.20 kg, x 2.5-2.8 m), agreed with that thread
    # ---------------- fuel system
    FT = "fuel/thermal thread PR #25 (fuel_thermal/chapter.json 'Bottom-up fuel system mass', 0.75 kg)"
    for i, n, k, xx, dm in (("F01", "Bladder bags, 4 compartments (0.20 mm TPU)", 0.442, XF*L, (1.2, 0.05, 0)), ("F02", "Collector/hopper 0.25 L (PA12, vane, level pins)", 0.060, 0.45*L, (0.15, 0.04, 0)), ("F03", "Feed line, filter, shutoff, fittings", 0.100, 0.5*L, (1.4, 0.01, 0)),
                            ("F04", "Vent, relief, ground fill and drain fittings", 0.040, XF*L, (0.3, 0.02, 0)), ("F05", "Fuel-level sensor + wiring", 0.030, XF*L, (0.2, 0.01, 0)), ("F06", "Compartment bulkheads/lids (CFRP 0.4 mm)", 0.080, XF*L, (1.2, 0.09, 0))):
        R(_row(i, "Fuel", n, k, "CALC", FT, xx, shape="CYL", dims=dm))
    # ---------------- airframe structure (areal-density rows)
    # Fuselage structure from the fuselage thread (PR #23, fuselage/SSRC1_Fuselage_Structure.xlsx 'Mass' sheet): 3.089 kg vs the 1.053 kg legacy shell+frames allocation. Static values; refresh from that workbook when it changes.
    FS = "fuselage thread PR #23, lean2 variant (fuselage/data/sizing_lean2.json, 2.20 kg)"; wet = d.fus_wetted(); k_shell = 1.09/wet
    xs = np.linspace(0.04, L-0.04, 14); dxs = (xs[1]-xs[0])
    rr = np.interp(xs, d.x, d.r); circ = 2*np.pi*rr; w = circ/circ.sum()
    for j, (xx, ww, r_) in enumerate(zip(xs, w, rr)):
        R(_row("S%02d" % (j+1), "Structure", "Fuselage skin slice %d (sandwich CFRP; Ti aft tube spread over slices)" % (j+1), 1.09*ww, "CALC", FS+" (lean2 update: sandwich Z2-Z4, Ti 0.4 mm + Inconel 0.4 mm aft tube 0.354 kg incl.; total structure 2.20 kg); 1.09 kg split by circumference", xx, shape="SHELL", dims=(dxs, r_, 0)))
    kfr = 0.11/6
    for j, f_ in enumerate((0.10, 0.25, 0.45, 0.62, 0.78, 0.90)):
        R(_row("S%02d" % (15+j), "Structure", "Ring frame %d (%.2f L)" % (j+1, f_), kfr, "CALC", FS+"; ring frames 0.11 kg split equally", f_*L, shape="CYL", dims=(0.01, float(np.interp(f_*L, d.x, d.r)), 0)))
    xf = d.x_eng_face
    for i, n, k, xx, shp, dm in (("T01", "Longerons", 0.14384, 0.45*L, "CYL", (1.2, 0.09, 0)), ("T02", "Engine mount rings x2 (Ti)", 0.20, xf+0.25, "CYL", (0.5, 0.117, 0)), ("T03", "Mount tabs / flexures", 0.06, xf+0.25, "CYL", (0.3, 0.117, 0)),
                                 ("T04", "Hatches x3 incl. fasteners", 0.14, 0.45*L, "CYL", (1.5, 0.08, 0)), ("T05", "Circumferential joints (24 of 96 flange bolts deleted per joints PR #41)", 0.14-0.0336, 0.55*L, "CYL", (1.6, 0.11, 0)), ("T06", "Canard shaft bulkhead (Al 7075)", 0.06, P["layout"]["canard"]["x_le"]+0.15, "CYL", (0.02, 0.08, 0)),
                                 ("T08", "Inlet lip ring (Al 7075)", 0.04, 0.03, "CYL", (0.01, 0.05, 0)), ("T09", "Ti radiation foil + purge hardware (wraps casing)", 0.09, xf+0.25, "SHELL", (0.5, 0.12, 0))):
        R(_row(i, "Structure", n, k, "CALC", FS, xx, shape=shp, dims=dm))
    xd = 0.5*(d.x_eng_face-0.15); dw = np.pi*(0.05+0.117)*(d.x_eng_face-0.15)*0.98
    duct = mm["duct_kg_m2"]*dw-mr.get("MR1", {}).get("kg", 0.0)
    R(_row("T10", "Structure", "Duct stiffening rings (duct stays 0.3 mm)", 0.035, "CALC", FS+"; increment on S21", xd, shape="SHELL", dims=(d.x_eng_face-0.15, 0.08, 0)))
    R(_row("S21", "Structure", "Inlet duct liner (integrated shell, MR1)", duct, "CALC", SRC["areal"]+"; legacy duct area x 0.55 kg/m2 less MR1", xd, shape="SHELL", dims=(d.x_eng_face-0.15, 0.08, 0)))
    # wing: legacy areal x layout scaling is replaced by layup: skins + core + spar/root allowance
    wg = d.wing; ts = P["wing_structure"]["ts_mm"]*1e-3; Sw = wg["area"]
    sk = 2*Sw*ts*RHO_SKIN; hbar = (2/3)*wg["tc"]*0.5*(wg["cr"]+wg["ct"]); core = Sw*max(hbar-2*ts, 0.001)*RHO_CORE
    # allowance for spar caps, root carry-through, hinge ribs: calibrated so the layup reproduces the model wing mass (layout_trade scaling of 6.5 kg/m2 less MR4/MR7)
    f_w = (Sw/0.17)**(-0.351)*(wg["ar"]/1.6)**0.5
    legacy_wing = (mm["wing_kg_m2_planform"]*d.wing["area"]-mr.get("MR4", {}).get("kg", 0)-mr.get("MR7", {}).get("kg", 0))*f_w   # layout_trade applies f_w after the reductions
    allow = legacy_wing-sk-core
    pw = planform(wg, 1); cx, cy, A, Iyy_, Ixx_ = _poly_own(pw, 1.0, "xy")
    # Wing structure from the wing-structure thread (PR #26, wingstruct/out/wing_structure_results.json): 1.002 kg incl. hardware and root frames vs the 1.124 kg legacy wing line.
    WS = "wing rework PR #43 (wingstruct/out/wing_structure_results.json 'mass', 1.215 kg)"; xr = wg["x_le"]+0.45*wg["cr"]
    R(_row("S22", "Structure", "Wing panels: skins, spar caps, webs, ribs, foam, 2 pivoting elevon panels per side (6-ply skin + root-to-fin 0-deg patch, CFRP over Rohacell 71)", 0.49520, "CALC", WS, cx, 0.0, 0.0, "POLY_XY", (A, 0, 0), own=(0.49520*Iyy_, 0.49520*Ixx_)))
    R(_row("S23", "Structure", "Wing root bolts", 0.072, "CALC", WS, xr, 0.0, 0.0, "BOX", (0.30, 0.10, 0.02)))
    R(_row("S24", "Structure", "Wing root doublers, tip-fin fitting and patch (variant-b fins: 8 extra 0-deg plies, wing total 1.249 kg per PR #43)" if P.get("tipfins") else "Wing root doublers, tip-fin fitting and patch (1.215 kg wing)", 0.33535 if P.get("tipfins") else 0.30135, "CALC", WS, xr, 0.0, 0.0, "BOX", (0.35, 0.20, 0.02)))
    R(_row("S33", "Structure", "Wing root frames (in fuselage)", 0.22, "CALC", WS+"; fuselage thread to confirm no overlap with T07", xr, 0.0, 0.0, "CYL", (0.35, 0.115, 0)))
    R(_row("S30", "Structure", "Elevon pivot bearings, hinges, pins, horns and linkage (4 bearings per wing, 2 horns)", 0.126, "CALC", WS+" (replaces the 0.15 kg elevon hardware row)", wg["x_le"]+0.9*wg["cr"], 0, 0, "BOX", (0.05, 0.40, 0.02)))
    # canard
    cn = P["layout"]["canard"]; cs = _canard_surf(P)
    mcn = 6.0*cn["area"]*(cn["ar"]/1.8)**0.5
    cx2, cy2, A2, Iy2, Ix2 = _poly_own(planform(cs), 1.0, "xy")
    R(_row("S25", "Structure", "Canard (all-moving, CFRP/foam) incl. shaft", mcn, "CALC", "layout_trade: 6.0 kg/m2 planform x sqrt(AR/1.8)", cx2, 0, 0, "POLY_XY", (A2, 0, 0), own=(mcn*Iy2, mcn*Ix2)))
    # fin
    v = d.vtail   # centre fin geometry only used to place a few rows; the centre fin is DELETED in the baseline (PR #40)
    tf = P.get("tipfins")
    if tf:   # E.6: outboard tip-fin pairs from params (variant b), mass per fin from the fin thread
        for j, f in enumerate(tf["fins"]):
            R(_row("S3%d" % (5+j), "Structure", "Tip fin %s %s (CFRP shell, caps, webs, rudder on up fins)" % (f["role"], "L" if f["side"] < 0 else "R"), f["mass_kg"], "CALC", "fin thread PR #40 params/tipfins (variant b)", f["x_le_root_m"]+0.45*f["root_chord_m"], f["y_station_m"], f["vertical_sign"]*0.4*f["height_m"], "BOX", (f["root_chord_m"], 0.01, f["height_m"])))
    else:    # fallback: PR #40 E.4 tip fins as static values
        TF = "tip-fin thread PR #40 (params/tipfins.json, fin/tipbase_struct.py)"
        for fid, role, sg, ys, hh, xle, ct, cr_, sw, kg_ in (("S26", "up", -1, -0.221359, 0.277968, 2.424483, 0.095731, 0.239327, 27.3206, 0.233522), ("S27", "up", 1, 0.221359, 0.277968, 2.424483, 0.095731, 0.239327, 27.3206, 0.233522),
                                                              ("S28", "down", -1, -0.221359, 0.14, 2.424483, 0.095731, 0.239327, 45.7265, 0.157932), ("S29", "down", 1, 0.221359, 0.14, 2.424483, 0.095731, 0.239327, 45.7265, 0.157932)):
            zs = 1.0 if role == "up" else -1.0; dxt = np.tan(np.radians(sw))*hh
            poly = [(xle, 0.0), (xle+dxt, zs*hh), (xle+dxt+ct, zs*hh), (xle+cr_, 0.0)]
            cxf, czf, Af, Iyf, Izf = _poly_own(poly, 1.0, "xz")
            R(_row(fid, "Structure", "Tip fin %s %s (CFRP skins, caps, webs; rudder on up fins)" % (role, "L" if sg < 0 else "R"), kg_, "CALC", TF, cxf, ys, zs*abs(czf), "POLY_XZ", (Af, 0, 0), own=(kg_*Iyf, kg_*Izf)))
    # Landing gear: retractable tricycle in 3 external bays, bottom-up build-up from the gear thread (PR #22, gear/chapter.json; range 1.12-2.51 kg). Replaces the 0.35 kg belly skid.
    LB_ = 0.45359237; sx_ = L/2.8; xm, xn, ym = (2.08, 0.30, 0.24) if P.get("revF") else (2.12, 0.80, 0.24)   # Rev F: gear thread PR #81 stations (nose 0.30 m retracting forward, mains 2.08 m); main station scaled with fuselage length
    if P.get("revF"): xm = P["revF"]["main_x_m"] if P["revF"].get("main_x_m") else xm*sx_
    G = [("G01", "Main legs (carbon tube + lugs)", 0.11, "m", -0.15, (0.30, 0.02, 0.02)), ("G02", "Main shock units / dampers", 0.35, "m", -0.17, (0.12, 0.03, 0.03)), ("G03", "Main wheels + tires, 3.9 in", 0.49, "m", -0.27, (0.02, 0.05, 0.05)), ("G04", "Main brakes (disc + caliper)", 0.35, "m", -0.27, (0.04, 0.05, 0.05)),
         ("G05", "Main retract actuators", 0.73*2/3, "m", -0.10, (0.06, 0.03, 0.03)), ("G06", "Main bay fairings and doors", 0.44*2/3, "m", -0.10, (0.45, 0.10, 0.04))]
    for i, n, lb, k, z_, dm in G:
        for sgn, side in ((-1, "L"), (1, "R")):
            R(_row(i+side, "Structure", n+" "+side, 0.5*lb*LB_, "ASSUMED", "gear thread PR #22 mass build-up (nominal, range -35 %/+48 %)", xm, sgn*ym, z_, "BOX", dm))
    for i, n, lb, z_, dm in (("G07", "Nose leg + wheel + steering servo", 0.62, -0.18, (0.06, 0.04, 0.35)), ("G08", "Nose retract actuator", 0.73/3, -0.08, (0.05, 0.03, 0.03)), ("G09", "Nose bay fairing and doors", 0.44/3, -0.08, (0.30, 0.08, 0.04))):
        R(_row(i, "Structure", n, lb*LB_, "ASSUMED", "gear thread PR #22 mass build-up", xn, 0.0, z_, "BOX", dm))
    R(_row("G10", "Structure", "Gear mount ring / bulkhead + lugs", 0.49*LB_, "ASSUMED", "gear thread PR #22 (fea_ring)", xm, 0.0, 0.0, "CYL", (0.02, 0.11, 0)))
    R(_row("G11", "Structure", "Gear wiring, sequence valve, battery share", 0.15*LB_, "ASSUMED", "gear thread PR #22", 0.5*L, 0.0, 0.0, "CYL", (1.0, 0.01, 0)))
    R(_row("S32", "Structure", "Fasteners, paint, sealant, potting", mm["fasteners_paint_kg"], "ASSUMED", SRC["legacy"], 0.55*L, shape="CYL", dims=(1.5, 0.08, 0)))
    # ---------------- systems
    xs_ = d.x_eng_face+eng.length
    # Avionics thread (PR #21, avionics/out/avionics.json): qty x unit mass; datasheet masses for servos, cells, GNSS; others ASSUMED there
    A = [("Y01a", "Elevon servo inboard L, Volz DA 26 (28 V)", 0.27, "VENDOR", "avionics PR #39 panels.py: DA 26 inboard (85 % of hinge moment); 4 servos total 0.600 kg", wg["x_le"]+wg["cr"]-0.06, -0.17, 0.0, (0.06, 0.04, 0.04)), ("Y01b", "Elevon servo outboard L, Volz DA 15-N-12", 0.03, "VENDOR", "avionics PR #39: DA 15-N-12 outboard (15 % of hinge moment), 0.030 kg each by difference from the 0.600 kg total", wg["x_le"]+wg["cr"]-0.06, -0.27, 0.0, (0.06, 0.04, 0.04)),
         ("Y02a", "Elevon servo inboard R, Volz DA 26", 0.27, "VENDOR", "same", wg["x_le"]+wg["cr"]-0.06, 0.17, 0.0, (0.06, 0.04, 0.04)), ("Y02b", "Elevon servo outboard R, Volz DA 15-N-12", 0.03, "VENDOR", "avionics PR #39", wg["x_le"]+wg["cr"]-0.06, 0.27, 0.0, (0.06, 0.04, 0.04)),
         ("Y03L", "Rudder servo L, up tip fin (83 g, 3:1 horn)", 0.083, "VENDOR", "avionics PR #21 update; placed in the tip fin per PR #40", 2.55*(L/2.8), -0.221, 0.10, (0.04, 0.02, 0.04)), ("Y04", "Canard actuator, Volz DA 26-30-5024", 0.27, "VENDOR", "datasheet (avionics PR #21)", cs["x_le"]+0.15, 0.0, 0.0, (0.06, 0.04, 0.04)),
         ("Y05", "Horns, pushrods, hinges, canard shaft bearings", 0.10, "ASSUMED", "avionics PR #21 LNK (elevon hardware S30 kept separate)", wg["x_le"]+0.9*wg["cr"], 0.0, 0.0, (0.10, 0.30, 0.02)),
         ("Y10", "Flight computer CubePilot Cube Orange+ + carrier", 0.080, "ASSUMED", "avionics PR #21 (module mass not listed)", 0.10, 0.0, 0.0, (0.09, 0.05, 0.03)),
         ("Y12", "GNSS Holybro H-RTK F9P Helical x2", 0.116, "VENDOR", "Holybro spec 58 g each", 0.20, 0.0, 0.0, (0.08, 0.06, 0.03)), ("Y13", "Air-data nodes x2 (STM32 + 2x MS5803)", 0.024, "ASSUMED", "avionics PR #21", 0.06, 0.0, 0.0, (0.05, 0.03, 0.02)),
         ("Y14", "Pitot-static probes x2 (stainless)", 0.050, "ASSUMED", "avionics PR #21", 0.03, 0.0, 0.0, (0.05, 0.04, 0.02)), ("Y15", "ExpressLRS receivers x3 (2x 900 MHz, 1x 2.4 GHz)", 0.013, "ASSUMED", "avionics PR #21", 0.50, 0.0, 0.0, (0.03, 0.03, 0.01)),
         ("Y16", "Antennas x3", 0.024, "ASSUMED", "avionics PR #21", 2.55, 0.0, 0.05, (0.05, 0.05, 0.02)), ("Y17", "Flight-termination board", 0.025, "ASSUMED", "avionics PR #21", 0.60, 0.0, 0.0, (0.05, 0.04, 0.02)),
         ("Y18", "DC-DC converters x2 (28 V to 5.3 V)", 0.040, "ASSUMED", "avionics PR #21", 0.45, 0.0, 0.0, (0.05, 0.04, 0.02)), ("Y19", "Power distribution board", 0.035, "ASSUMED", "avionics PR #21", 0.45, 0.0, 0.0, (0.06, 0.05, 0.02)),
         ("Y06", "Avionics packs x2, 7S1P Molicel P28A (0.351 kg each)", 0.702, "EST", "Molicel P28A datasheet via avionics PR #21", 0.45, 0.0, -0.03, (0.18, 0.08, 0.05))]
    NORUD = bool(P.get("layout", {}).get("no_rudder", False))   # SAS thread PR #38: yaw by differential elevon, rudder servos/DC-DC removed
    for i, n, k, st, sr, xx, yy, zz, dm in A:
        if NORUD and i in ("Y03L", "Y03R"): continue
        R(_row(i, "Systems", n, k, st, sr, xx, yy, zz, "BOX", dm))
    R(_row("Y23", "Systems", "Canard shaft angle sensor", 0.005, "ASSUMED", "avionics PR #21 update (anti-backlash spring dropped)", cs["x_le"]+0.15, 0.0, 0.0, "BOX", (0.02, 0.02, 0.02)))
    R(_row("Y24", "Systems", "Independent CAN gyros", 0.006, "EST", "avionics PR #39", 0.10, 0.0, 0.0, "BOX", (0.02, 0.02, 0.01)))
    if not NORUD: R(_row("Y22", "Systems", "12 V DC-DC for rudder servos", 0.020, "ASSUMED", "avionics PR #21 update", v["x_le"]+0.3*v["cr"], 0.0, 0.0, "BOX", (0.04, 0.03, 0.02)))
    for sgn, sd in ((-1, "L"), (1, "R")):
        R(_row("Y07"+sd, "Systems", "Elevon lead mass balance "+sd+" (balanced-elevon option)", 0.044, "EST", "avionics thread note (PR #21, balanced-elevon option): 2 x 0.044 kg", wg["x_le"]+0.9*wg["cr"]-0.02, sgn*0.25, 0.0, "PT", (0, 0, 0)))
    # Joint detail FEA (PR #41, joints/out/mass_delta.json): net +0.285 kg; fin root frame line (T07, 0.10) deleted above, 24 flange bolts removed from T05.
    JS = "joint FEA thread PR #41 (joints/out/mass_delta.json)"; xj = 2.50*(L/2.8)
    for i, n, k, xx, yy, shp, dm in (("J01", "Belly hatch local face-ply patch (2-ply faces)", 0.021528, 0.45*L, 0.0, "CYL", (0.33, 0.08, 0)), ("J02", "Side hatch local face-ply patches x2 (3-ply faces)", 0.119787, 0.50*L, 0.0, "CYL", (0.38, 0.08, 0)), ("J03", "Hatch hoop bands (2.5 mm CFRP)", 0.00837, 0.48*L, 0.0, "CYL", (0.3, 0.08, 0)),
                                 ("J04", "Aft-tube lap collar (Ti 0.4 mm x 20 mm)", 0.018905, xj, 0.0, "SHELL", (0.02, 0.11, 0)), ("J05", "BMI 4-ply lap doubler (70 mm)", 0.016729, xj, 0.0, "SHELL", (0.07, 0.11, 0)), ("J06", "48 x M3 Ti bolts at the hot joint", 0.0528, xj, 0.0, "SHELL", (0.02, 0.11, 0)),
                                 ("J07", "Wing aft root stand-offs x4 (Ti post + polyimide break)", 0.044559, 2.62*(L/2.8), 0.0, "BOX", (0.05, 0.30, 0.04))):
        R(_row(i, "Structure", n, k, "CALC", JS, xx, yy, 0.0 if i != "J08" else 0.05, shp, dm))
    R(_row("Y91", "Systems", "Blow-in doors x4 (inlet, spring flaps, 2.2 in2 total)", 0.040, "EST", "inlet/nozzle thread PR #27 inlet_nozzle/params_doors.json", 0.086, shape="CYL", dims=(0.02, 0.052, 0)))
    R(_row("T91", "Structure", "Tailpipe sleeve (10 mm blanket sleeve, option A) for 0.5 m tailpipe", 0.12, "EST", "fuel/thermal thread PR #25 (aft shell option A +0.12 kg)", L-0.25, shape="CYL", dims=(0.5, 0.08, 0)))
    R(_row("Y20", "Systems", "Recovery parachute (brake/recovery) pack", 0.25, "EST", SRC["legacy"]+" (parachute 0.4 kg)", 0.94*L, 0, 0.1, "BOX", (0.15, 0.10, 0.10)))
    R(_row("Y21", "Systems", "Parachute deployment hardware", 0.15, "ASSUMED", SRC["legacy"], 0.94*L-0.05, 0, 0.1, "BOX", (0.10, 0.05, 0.05)))
    if P.get("revF"):   # Rev F: levers and compact scaling live in massprops/revf.py (params/ssrc1_revF.json "revF" block)
        from . import revf; rows[:] = revf.apply(rows, P["revF"])
    # ---------------- fuel (usable + unusable)
    unus = 0.03
    fq = fuel_total*fuel_frac
    R(_row("U01", "Fuel", "Fuel (usable + 3 % unusable), bladder centred", fq, "CALC", "mission.fuel_kg mass_kg.fuel; density %.0f kg/m3" % RHO_FUEL, XF*L, shape="CYL", dims=(1.2*max(fuel_frac, 0.05), 0.05, 0)))
    sub = sum(r["kg"] for r in rows)-fq
    R(_row("C01", "Margin", "Contingency (3 % of dry, legacy; positioned at dry CG)", mm["contingency_frac"]*sub, "ASSUMED", "params mass_model.contingency_frac", 0.0, shape="PT", dims=(0, 0, 0)))
    # contingency sits at the CG of all other rows with FULL fuel (CG-neutral at the heaviest state; fixed so FuelBurn in the workbook matches)
    oth = [r for r in rows if r["id"] != "C01"]; fx = fuel_total*1.0
    mm_ = sum(r["kg"] for r in oth)-fq+fx; xr = (sum(r["kg"]*r["x"] for r in oth)-fq*XF*L+fx*XF*L)/mm_; rows[-1]["x"] = xr
    return rows

def _canard_surf(P):
    from ..design import _surface
    c = P["layout"]["canard"]; return _surface(c["area"], c["ar"], c["taper"], c.get("tc", 0.04), c["x_le"])
