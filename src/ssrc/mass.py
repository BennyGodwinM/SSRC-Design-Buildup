"""Mass, CG and inertia roll-up from Design + params['mass_model']. Returns component table (name, kg, x[m], z[m])."""
import numpy as np
from .design import Design
from .flutter import fin_mass

def components(d, fuel_kg=None, fuel_frac=1.0, apply_reductions=True):
    P = d.p; mm = P["mass_model"]; L = d.L
    fuel = (P["mass_kg"]["fuel"] if fuel_kg is None else fuel_kg)*fuel_frac
    e = d.engine
    x_eng = d.x_eng_face + e.length/2
    duct_len = d.x_eng_face - 0.15
    duct_wet = np.pi*(0.05+0.117)*duct_len*0.98
    rows = [
     ("Engine (dry+ECU)", d.n_eng*e.mass, x_eng, 0.0),
     ("Engine accessories (pump,valves,battery)", mm["engine_accessories_kg"], x_eng-0.25, 0.0),
     ("Fuselage shell + frames", mm["fuselage_shell_kg_m2"]*d.fus_wetted(), 0.50*L, 0.0),
     ("Inlet duct", mm["duct_kg_m2"]*duct_wet, 0.5*duct_len, 0.0),
     ("Firewall, tailpipe, nozzle (Ti)", mm["firewall_nozzle_kg"]+mm.get("tailpipe_kg_per_m", 0.0)*max(P["engine"].get("tail_gap", 0.1)-mm.get("tailpipe_ref_gap_m", 0.1), 0.0), 0.93*L, 0.0),
     ("Wing (CFRP sandwich, 2 panels + carry-through)", mm["wing_kg_m2_planform"]*d.wing["area"], d.wing["x_le"]+0.45*d.wing["cr"], 0.0),
     ("Horizontal tail (all-moving)", mm["htail_kg_m2_planform"]*d.htail["area"], d.htail["x_le"]+0.45*d.htail["cr"], 0.0),
     ("Vertical tail", fin_mass(P)["total"], d.vtail["x_le"]+0.45*d.vtail["cr"], 0.15),
     ("Gear (A) / belly skid (B)", mm["gear_kg_"+P["options"]["launch"]], 0.62*L, -0.12),
     ("Control servos (tail x2, rudder, flaps, gear)", mm["servos_kg"], 0.84*L, 0.0),
     ("Avionics (FC, GNSS, air data x2, RC/telem, FTS, battery)", mm["avionics_kg"], 0.17*L, 0.0),
     ("Fuel system (lines, filters, vent)", mm["fuel_system_kg"], 0.5*L, 0.0),
     ("Recovery chute (brake) + hardware", mm["parachute_kg"], 0.94*L, 0.1),
     ("Fasteners, paint, wiring", mm["fasteners_paint_kg"], 0.55*L, 0.0),
     ("Fuel", fuel, P["mass_model"].get("fuel_x_frac", 0.50)*L, 0.0),
    ]
    # Applied mass reductions (params["mass_reductions"]), each tied to a component row; MR1 etc. documented in the workbook
    if apply_reductions:
        rows = [list(r) for r in rows]
        for mr in P.get("mass_reductions", []):
            hit = [r for r in rows if r[0].startswith(mr["row"])]
            assert hit, mr["row"]; hit[0][1] -= mr["kg"]
        rows = [tuple(r) for r in rows]
    sub = sum(r[1] for r in rows)
    rows.append(("Contingency", mm["contingency_frac"]*(sub-fuel), 0.55*L, 0.0))
    return rows

def summary(d, **kw):
    rows = components(d, **kw)
    m = sum(r[1] for r in rows); xcg = sum(r[1]*r[2] for r in rows)/m; zcg = sum(r[1]*r[3] for r in rows)/m
    # inertias about CG (point masses + fuselage-length distributed contribution)
    Iyy = sum(r[1]*((r[2]-xcg)**2+(r[3]-zcg)**2) for r in rows)
    Izz = sum(r[1]*((r[2]-xcg)**2) for r in rows) + 0.0
    Ixx = m*(0.12**2)*1.0 + 0.5*sum(r[1]*(0.1)**2 for r in rows)*0.0
    Ixx = sum(r[1]*(0.10+ (0.25 if 'Wing' in r[0] or 'tail' in r[0] else 0.0)**2) for r in rows)*0.55
    # add own-axis term of long fuselage components
    Iyy += 0.03*m*(d.L**2)/12*0.3; Izz += 0.03*m*(d.L**2)/12*0.3
    return dict(mass=m, x_cg=xcg, z_cg=zcg, Ixx=Ixx, Iyy=Iyy, Izz=Izz, rows=rows)

if __name__ == "__main__":
    d = Design(); s = summary(d)
    for r in s["rows"]: print("%-58s %6.2f kg  x=%.2f" % r[:3])
    print("TOTAL %.2f kg (limit %.1f)  xcg=%.2f m (%.0f %%L)  Iyy=%.2f Ixx=%.2f Izz=%.2f" % (s["mass"], d.p["mission"]["mtow_kg"], s["x_cg"], 100*s["x_cg"]/d.L, s["Iyy"], s["Ixx"], s["Izz"]))
