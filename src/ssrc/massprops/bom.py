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
    d = Design(P); L = d.L; mm = P["mass_model"]; rows = []; R = rows.append
    mr = {m["id"]: m for m in P.get("mass_reductions", [])}
    eng = d.engine; xe = d.x_eng_face+eng.length/2; Re = eng.diameter/2
    fuel_total = P["mass_kg"]["fuel"] if fuel_kg is None else fuel_kg
    # ---------------- propulsion
    R(_row("P01", "Propulsion", "JetCat P1000-PRO turbojet incl. ECU, pump, valves, harness (data sheet ~11 kg with accessories)", 11.0, "VENDOR", SRC["jc"]+"; propulsion thread (PR #18) reads the V1.2 sheet as ~11,000 g WITH accessories, so the legacy 11.35 + 1.2 kg allowance double counted", xe, shape="CYL", dims=(eng.length, Re, 0)))
    R(_row("P02", "Propulsion", "Engine mounting straps, thrust-frame fittings, fuel/exhaust-gas-temperature connectors", 0.20, "ASSUMED", "not in data sheet; replace by mount design", xe-0.05, 0.0, 0.06, "BOX", (0.15, 0.08, 0.06)))
    ab = 0.50-mr.get("MR6", {}).get("kg", 0.0)
    R(_row("P05", "Propulsion", "Engine battery + BEC (engine-mounted pump variant, MR6)", ab, "ASSUMED", SRC["legacy"]+" 0.5 kg less MR6 0.2 kg", xe-0.25, 0.0, -0.05, "BOX", (0.12, 0.06, 0.04)))
    tg = P["engine"].get("tail_gap", 0.1); tp = mm.get("tailpipe_kg_per_m", 0.0)*max(tg-mm.get("tailpipe_ref_gap_m", 0.1), 0.0)
    fw = mm["firewall_nozzle_kg"]-mr.get("MR2", {}).get("kg", 0.0)
    xn = d.x_eng_face+eng.length
    R(_row("P06", "Propulsion", "Firewall / heat shield (Ti-foil + ceramic)", 0.30, "ASSUMED", SRC["legacy"]+" (firewall+nozzle 0.8 kg minus MR2 0.15)", xn-0.02, shape="CYL", dims=(0.02, 0.12, 0)))
    R(_row("P07", "Propulsion", "Nozzle shell (hollow Ti, MR2)", max(fw-0.30, 0.0), "ASSUMED", SRC["legacy"], xn+0.05, shape="SHELL", dims=(0.10, 0.06, 0)))
    R(_row("P08", "Propulsion", "Tailpipe extension (tail gap %.2f m, 1.0 kg/m over 0.1 m ref)" % tg, tp, "EST", "params mass_model.tailpipe_kg_per_m", xn+0.1+0.5*(tg-0.1), shape="SHELL", dims=(max(tg-0.1, 0.01), 0.06, 0)))
    # ---------------- fuel system
    R(_row("F01", "Fuel", "Fuel bladder / tank cell", 0.10, "ASSUMED", SRC["legacy"]+" (fuel system 0.35 kg less MR3 0.15 = 0.20 kg)", 0.36*L, shape="SHELL", dims=(1.2, 0.05, 0)))
    R(_row("F02", "Fuel", "Fuel lines, filter, vent, fittings", 0.10, "ASSUMED", SRC["legacy"], 0.5*L, shape="CYL", dims=(1.4, 0.01, 0)))
    # ---------------- airframe structure (areal-density rows)
    wet = d.fus_wetted(); k_shell = 0.85*mm["fuselage_shell_kg_m2"]
    xs = np.linspace(0.04, L-0.04, 14); dxs = (xs[1]-xs[0])
    rr = np.interp(xs, d.x, d.r); circ = 2*np.pi*rr; w = circ/circ.sum()
    for j, (xx, ww, r_) in enumerate(zip(xs, w, rr)):
        R(_row("S%02d" % (j+1), "Structure", "Fuselage skin slice %d (sandwich %.2f kg/m2)" % (j+1, k_shell), k_shell*wet*ww, "CALC", SRC["areal"]+"; 2 plies 245 gsm CFRP prepreg + 3 mm Rohacell 31 + film adhesive (typical)", xx, shape="SHELL", dims=(dxs, r_, 0)))
    nfr = 6; kfr = 0.15*mm["fuselage_shell_kg_m2"]*wet/nfr
    for j, f_ in enumerate((0.10, 0.25, 0.45, 0.62, 0.78, 0.90)):
        R(_row("S%02d" % (15+j), "Structure", "Ring frame / bulkhead %d (%.2f L)" % (j+1, f_), kfr, "ASSUMED", SRC["legacy"]+" (frames 15 % of 0.65 kg/m2 shell allowance)", f_*L, shape="CYL", dims=(0.01, float(np.interp(f_*L, d.x, d.r)), 0)))
    xd = 0.5*(d.x_eng_face-0.15); dw = np.pi*(0.05+0.117)*(d.x_eng_face-0.15)*0.98
    duct = mm["duct_kg_m2"]*dw-mr.get("MR1", {}).get("kg", 0.0)
    R(_row("S21", "Structure", "Inlet duct liner (integrated shell, MR1)", duct, "CALC", SRC["areal"]+"; legacy duct area x 0.55 kg/m2 less MR1", xd, shape="SHELL", dims=(d.x_eng_face-0.15, 0.08, 0)))
    # wing: legacy areal x layout scaling is replaced by layup: skins + core + spar/root allowance
    wg = d.wing; ts = P["wing_structure"]["ts_mm"]*1e-3; Sw = wg["area"]
    sk = 2*Sw*ts*RHO_SKIN; hbar = (2/3)*wg["tc"]*0.5*(wg["cr"]+wg["ct"]); core = Sw*max(hbar-2*ts, 0.001)*RHO_CORE
    # allowance for spar caps, root carry-through, hinge ribs: calibrated so the layup reproduces the model wing mass (layout_trade scaling of 6.5 kg/m2 less MR4/MR7)
    f_w = (Sw/0.17)**(-0.351)*(wg["ar"]/1.6)**0.5
    legacy_wing = (mm["wing_kg_m2_planform"]*d.wing["area"]-mr.get("MR4", {}).get("kg", 0)-mr.get("MR7", {}).get("kg", 0))*f_w   # layout_trade applies f_w after the reductions
    allow = legacy_wing-sk-core
    pw = planform(wg, 1); cx, cy, A, Iyy_, Ixx_ = _poly_own(pw, 1.0, "xy")
    m_sk, m_core, m_al = sk, core, allow
    for i, n, k, st, sr in (("S22", "Wing skins (CFRP, %.2f mm/face)" % (ts*1e3), m_sk, "CALC", "areal; layup in params wing_structure"), ("S23", "Wing core (Rohacell 31)", m_core, "CALC", "areal; core density flutter.RHO_CORE"), ("S24", "Wing spars, root carry-through, hinge ribs, fittings", m_al, "ASSUMED", "calibrated remainder vs layout_trade wing mass model")):
        R(_row(i, "Structure", n, k, st, sr, cx, 0.0, 0.0, "POLY_XY", (A, 0, 0), own=(k*Iyy_, k*Ixx_)))
    # canard
    cn = P["layout"]["canard"]; cs = _canard_surf(P)
    mcn = 6.0*cn["area"]*(cn["ar"]/1.8)**0.5
    cx2, cy2, A2, Iy2, Ix2 = _poly_own(planform(cs), 1.0, "xy")
    R(_row("S25", "Structure", "Canard (all-moving, CFRP/foam) incl. shaft", mcn, "CALC", "layout_trade: 6.0 kg/m2 planform x sqrt(AR/1.8)", cx2, 0, 0, "POLY_XY", (A2, 0, 0), own=(mcn*Iy2, mcn*Ix2)))
    # fin
    fm = fin_mass(P); v = d.vtail
    fpoly = [(v["x_le"], 0), (v["x_le"]+np.tan(v["sweep_le"])*v["semi"], v["semi"]), (v["x_le"]+np.tan(v["sweep_le"])*v["semi"]+v["ct"], v["semi"]), (v["x_le"]+v["cr"], 0)]
    cxf, czf, Af, Iyf, Izf = _poly_own(fpoly, 1.0, "xz")
    for i, n, k, st in (("S26", "Fin skins (CFRP)", fm["skin"], "CALC"), ("S27", "Fin core (foam)", fm["core"], "CALC"), ("S28", "Fin spar cap strips", fm["spar"], "CALC"), ("S29", "Fin root fitting, hinge, ribs, rudder allowance", fm["allowance"], "ASSUMED")):
        R(_row(i, "Structure", n, k, st, "flutter.fin_mass layup (params fin_structure)", cxf, 0.0, czf, "POLY_XZ", (Af, 0, 0), own=(k*Iyf, k*Izf)))   # own = (m<x2>, m<z2>)
    R(_row("S30", "Structure", "Elevon hinges + horn hardware", 0.15, "EST", "reve spec elevon_kg 0.15", wg["x_le"]+0.9*wg["cr"], 0, 0, "BOX", (0.05, 0.40, 0.02)))
    R(_row("S31", "Structure", "Belly skid (launch B) + mounts", mm["gear_kg_"+P["options"]["launch"]], "EST", SRC["legacy"], 0.62*L, 0, -0.12, "BOX", (0.5, 0.08, 0.02)))
    R(_row("S32", "Structure", "Fasteners, paint, sealant, potting", mm["fasteners_paint_kg"], "ASSUMED", SRC["legacy"], 0.55*L, shape="CYL", dims=(1.5, 0.08, 0)))
    # ---------------- systems
    xs_ = d.x_eng_face+eng.length
    R(_row("Y01", "Systems", "Elevon servo, left (24 g class digital HV, high torque)", 0.14, "EST", "catalog class; legacy servos 0.6-0.2 (MR5) = 0.4 kg split", wg["x_le"]+0.8*wg["cr"], -0.12, 0, "BOX", (0.04, 0.02, 0.04)))
    R(_row("Y02", "Systems", "Elevon servo, right", 0.14, "EST", "same", wg["x_le"]+0.8*wg["cr"], 0.12, 0, "BOX", (0.04, 0.02, 0.04)))
    R(_row("Y03", "Systems", "Rudder servo", 0.12, "EST", "same", v["x_le"]+0.5*v["cr"], 0, 0.02, "BOX", (0.04, 0.02, 0.04)))
    R(_row("Y04", "Systems", "Canard actuator (servo)", 0.25, "EST", "layout_trade canard +0.25 kg servo allowance", cs["x_le"]+0.15, 0, 0, "BOX", (0.06, 0.04, 0.04)))
    av = [("Y10", "Flight controller FMU (Pixhawk 6X class)", 0.023, "VENDOR", SRC["px4"], 0.10), ("Y11", "FC baseboard (standard)", 0.051, "VENDOR", SRC["px4"], 0.10),
          ("Y12", "GNSS + magnetometer", 0.05, "EST", "catalog class", 0.20), ("Y13", "Air-data probes x2 + hoses (nose boom)", 0.15, "EST", "catalog class", 0.03),
          ("Y14", "RC receivers x2 + telemetry radio", 0.15, "EST", "catalog class", 0.50), ("Y15", "Flight-termination / failsafe unit", 0.15, "ASSUMED", SRC["legacy"], 0.60),
          ("Y16", "Avionics battery (2S LiPo class, ~2 Ah) + switch", 0.34, "EST", "catalog class", 0.45), ("Y17", "Harness, connectors, power distribution", 0.186, "ASSUMED", SRC["legacy"]+" (avionics 1.1 kg remainder)", 0.80)]
    for i, n, k, st, sr, xx in av:
        R(_row(i, "Systems", n, k, st, sr, xx, 0.02 if i in ("Y10", "Y11") else 0.0, 0.0, "BOX", (0.08, 0.05, 0.03)))
    R(_row("Y20", "Systems", "Recovery parachute (brake/recovery) pack", 0.25, "EST", SRC["legacy"]+" (parachute 0.4 kg)", 0.94*L, 0, 0.1, "BOX", (0.15, 0.10, 0.10)))
    R(_row("Y21", "Systems", "Parachute deployment hardware", 0.15, "ASSUMED", SRC["legacy"], 0.94*L-0.05, 0, 0.1, "BOX", (0.10, 0.05, 0.05)))
    # ---------------- fuel (usable + unusable)
    unus = 0.03
    fq = fuel_total*fuel_frac
    R(_row("U01", "Fuel", "Fuel (usable + 3 % unusable), bladder centred", fq, "CALC", "mission.fuel_kg mass_kg.fuel; density %.0f kg/m3" % RHO_FUEL, 0.36*L, shape="CYL", dims=(1.2*max(fuel_frac, 0.05), 0.05, 0)))
    sub = sum(r["kg"] for r in rows)-fq
    R(_row("C01", "Margin", "Contingency (3 % of dry, legacy; positioned at dry CG)", mm["contingency_frac"]*sub, "ASSUMED", "params mass_model.contingency_frac", 0.0, shape="PT", dims=(0, 0, 0)))
    # contingency sits at the CG of all other rows with FULL fuel (CG-neutral at the heaviest state; fixed so FuelBurn in the workbook matches)
    oth = [r for r in rows if r["id"] != "C01"]; fx = fuel_total*1.0
    mm_ = sum(r["kg"] for r in oth)-fq+fx; xr = (sum(r["kg"]*r["x"] for r in oth)-fq*0.36*L+fx*0.36*L)/mm_; rows[-1]["x"] = xr
    return rows

def _canard_surf(P):
    from ..design import _surface
    c = P["layout"]["canard"]; return _surface(c["area"], c["ar"], c["taper"], c.get("tc", 0.04), c["x_le"])
