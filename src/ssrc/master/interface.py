"""Master geometry interface (schema v1).

Source of truth: params/ssrc1_revE.json (the design parameter file).  `resolve()` turns it into ONE flat, solver-neutral geometry
description (SI units, x aft from nose, y starboard, z up), written to geom/ssrc_master.json with a hash of the parameters it came from.
Every geometry generator (OpenVSP, FreeCAD, CadQuery/CFD STL, AVL/XFLR5) reads ONLY this file, never the analysis code, so
adding a generator never needs to know about Design/Layout internals.

    python3 -m ssrc.master.interface            # regenerate geom/ssrc_master.json from params/ssrc1_revE.json
    from ssrc.master import load_master         # read it (checks that it is not stale w.r.t. the params)
"""
import hashlib, json, os, sys, numpy as np
from ..design import ROOT

SCHEMA_VERSION = 1
PARAMS_PATH = os.path.join(ROOT, "params", "ssrc1_revE.json")
MASTER_PATH = os.path.join(ROOT, "geom", "ssrc_master.json")
M_TO_IN = 39.3700787

def params_hash(P=None):
    P = P or json.load(open(PARAMS_PATH)); return hashlib.sha256(json.dumps(P, sort_keys=True).encode()).hexdigest()[:16]

def _surf(s, name, kind, **kw):
    """Trapezoid half-surface description. Two sections (root, tip) joined by a straight LE; airfoil = symmetric biconvex (parabolic-arc) section, y = 2 (t/c) c xi (1-xi) half-thickness, as in ssrc.export_cad."""
    semi = float(s["semi"]); t = float(np.tan(s["sweep_le"]))
    d = dict(name=name, kind=kind, area_m2=float(s["area"]), aspect_ratio=float(s["ar"]), taper=float(s["taper"]), tc=float(s["tc"]),
             span_m=float(s["span"]), semi_m=semi, root_chord_m=float(s["cr"]), tip_chord_m=float(s["ct"]),
             sweep_le_deg=float(np.degrees(s["sweep_le"])), x_le_root_m=float(s["x_le"]), x_le_tip_m=float(s["x_le"]) + t*semi,
             airfoil="biconvex", incidence_deg=0.0, dihedral_deg=0.0, symmetric=(kind != "fin"))
    d.update(kw); return d

def resolve(P=None):
    """Return the resolved master-geometry dict for params P (default: params/ssrc1_revE.json)."""
    from ..export_reve import geometry as _geom      # reuses the verified Rev E derivation (Design + canard_surface + RevE CG)
    from ..reve import load_E
    from ..aero import Aero
    P = P or load_E(); g, d, can, R = _geom(P); A = Aero(d)
    xs = np.linspace(0, d.L, 121)
    fus = dict(length_m=float(d.L), stations=[[float(x), float(np.interp(x, d.x, d.r))] for x in xs],
               max_radius_m=float(d.r.max()), wetted_m2=float(d.fus_wetted()), volume_m3=float(d.fus_volume()))
    # net cross-section area distribution with inlet capture area removed (area-rule 'closed' body used for wave drag and CFD)
    S_net = [[float(x), float(np.interp(x, d.x, np.asarray(A.S_net_closed)))] for x in xs]
    eng = dict(model=g["engine"]["model"], x_face_m=g["engine"]["x_face"], length_m=g["engine"]["length"], diameter_m=g["engine"]["diameter"],
               x_exit_m=g["engine"]["x_face"]+g["engine"]["length"], jet_radius_m=float(d.r_jet))
    inlet = dict(x_lip_m=0.0, capture_area_m2=float(d.inlet_capture_area(P["mission"]["altitude_test_m"])), design_altitude_m=P["mission"]["altitude_test_m"])
    out = dict(schema=SCHEMA_VERSION, name=P["name"], params_file="params/ssrc1_revE.json", params_hash=params_hash(P), frame="x aft from nose tip, y starboard, z up, origin at nose tip",
               units="SI (m, kg, deg); US customary conversions are done by consumers", design_mach=P["mission"]["mach_target"], design_altitude_m=P["mission"]["altitude_test_m"],
               reference=dict(S_ref_m2=float(d.wing["area"]), c_ref_m=float(d.wing["mac"]), b_ref_m=float(d.wing["span"])),
               cg=dict(x_dash_m=g["x_cg_dash"], mass_dash_kg=g["mass_dash_kg"], x_cg_param_m=float(P["cg_frac_L"]*d.L), mtow_kg=P["mission"]["mtow_kg"]),
               fuselage=fus, area_net_closed=dict(units="x [m], S [m2]", data=S_net), inlet=inlet, engine=eng,
               surfaces=[_surf(d.wing, "wing", "wing"), _surf(can, "canard", "canard"), _surf(d.vtail, "fin", "fin", vertical=True)],
               regeneration=["python3 -m ssrc.master.gen_vsp", "python3 -m ssrc.master.gen_freecad", "python3 -m ssrc.master.gen_cfd"])
    return out

def write(P=None, path=MASTER_PATH):
    m = resolve(P); os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(m, open(path, "w"), indent=1); return m

def load_master(path=MASTER_PATH, check=True):
    m = json.load(open(path))
    if check and os.path.abspath(path) == os.path.abspath(MASTER_PATH) and m["params_hash"] != params_hash(): raise RuntimeError("geom/ssrc_master.json is stale: params changed; run python3 -m ssrc.master.interface")
    return m

if __name__ == "__main__":
    m = write(); print("wrote", MASTER_PATH, "hash", m["params_hash"], "surfaces", [s["name"] for s in m["surfaces"]])
