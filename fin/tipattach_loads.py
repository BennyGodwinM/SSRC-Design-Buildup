"""Ultimate root load set and root outline for the tip fins (wing-thread interface).
Frame: x aft, y right, z up (right-handed), origin at fin root, reference point = 50 % root chord on the wing plane.
Loads are ULTIMATE (limit x 1.5) and act on the fin; the wing sees the same load with the reaction sign.
Fy, Mx from the structural load case (tipbase_struct.json); Fx from fin share of CFD drag (1000 N/m2 at M1.1, 3 km);
Fz = inertial 6 g x 1.5; My, Mz from assumed centres of pressure (ASSUMED: Fy cp at 35 % MAC, Fx cp at fin centroid height)."""
import json, math
P = json.load(open('params/tipfins.json'))
import os
S = json.load(open('fin/results/final_b_chosen.json')) if os.path.exists('fin/results/final_b_chosen.json') else json.load(open('fin/results/tipbase_struct.json'))
G = 9.80665; NZ = 6.0; ULT = 1.5; DRAG_PER_M2 = 110.0/0.11
out = {}
for role in ("up", "down"):
    f = next(x for x in P["fins"] if x["role"] == role); s = S[role]
    h = f["height_m"]; lam = f["taper"]; cr = f["root_chord_m"]; sgn = f["vertical_sign"]
    zc = sgn*h*(1+2*lam)/(3*(1+lam)); mac = s["g"]["mac"]
    xle = f["x_le_root_m"]; xref = xle+0.5*cr
    x_mac_le = xle+abs(zc)*math.tan(math.radians(f["sweep_le_deg"]))
    x_cp = x_mac_le+0.35*mac; x_cg = x_mac_le+0.40*mac
    Fy = s["Fy_ult"]; Mxm = s["M_root_ult"]
    Fx = ULT*DRAG_PER_M2*f["area_m2"]; m = s["mass"]["total"]-s["mass"]["wing_local_doubler"]
    Fz = -sgn*ULT*NZ*G*m            # inertia opposes the lift direction of the aircraft's +Nz pull
    zcp = Mxm/Fy*sgn
    out[role] = dict(
        per_fin_ultimate_loads_for_plus_y_side_force=dict(Fx_N=Fx, Fy_N=Fy, Fz_N=Fz, Mx_Nm=-zcp*Fy, My_Nm=zcp*Fx-(x_cg-xref)*Fz, Mz_Nm=(x_cp-xref)*Fy*-1.0*-1.0),
        notes="Reverse Fy, Mx, Mz for sideslip to the other side; apply the same sign flip to the mirrored fin (loads on both fins act together in the pair case, in opposition for a roll-coupled case). Fx drag always aft (+x).",
        z_cp_m=zcp, x_cp_m=x_cp, x_ref_m=xref, rudder_hinge_moment_ult_Nm=s["H_hinge_max"]*ULT if role == "up" else 0.0,
        mass_kg=m, wing_doubler_kg=s["mass"]["wing_local_doubler"], cg=dict(x_m=x_cg, y_m=f["y_station_m"], z_m=zc))
# root outline on the wing box
fu = next(x for x in P["fins"] if x["role"] == "up"); cr0 = fu["root_chord_m"]; xle0 = fu["x_le_root_m"]; xte0 = xle0+cr0
cw = 0.2659188; xle_w = 2.397908
out["root_outline"] = dict(
    frame="x aft from nose; fin root station y = +-0.2214 m; slot in elevon panel 0.214-0.228 m (15 mm)",
    fin_root_chord_m=[xle0, xte0], local_wing_chord_m=cw, wing_le_x_m=xle_w,
    on_box_30_62pct_x_m=[xle_w+0.30*cw, xle_w+0.62*cw], fin_attach_x_m=[xle0, min(xte0, xle_w+0.62*cw)],
    fin_root_thickness_m=fu["tc"]*cr0, slot_clearance_each_side_m=(0.015-fu["tc"]*cr0)/2,
    aft_of_62pct="fin aft part (rudder region) passes through the slot on a rear-spar extension; no contact with panels",
    attachment="2 bearings per panel per wing thread; double rib at y 0.214 and 0.228")
out["rudder_hinge_load_path"] = "Rudder hinge moment and servo reaction stay inside the fin; they reach the wing only as part of Fy/Mz above (deflected-rudder side force already in Fy_ult)."
out["status"] = "ASSUMED where noted; Fy/Mx from the structural load case"
json.dump(out, open('fin/results/tipattach.json', 'w'), indent=1)
P["wing_interface"] = out; json.dump(P, open('params/tipfins.json', 'w'), indent=1)
print(json.dumps({k: out[k] for k in ("up", "down")}, indent=1)[:1800]); print(out["root_outline"])
