"""Master geometry interface (schema v1).

Source of truth: params/ssrc1_revE.json (the design parameter file).  `resolve()` turns it into ONE flat, solver-neutral geometry
description (SI units, x aft from nose, y starboard, z up), written to geom/ssrc_master.json with a hash of the parameters it came from.
Every geometry generator (OpenVSP, FreeCAD, CadQuery/CFD STL, AVL/XFLR5) reads ONLY this file, never the analysis code, so
adding a generator never needs to know about Design/Layout internals.

    python3 -m ssrc.master.interface            # regenerate geom/ssrc_master.json from params/ssrc1_revE.json
    from ssrc.master import load_master         # read it (checks that it is not stale w.r.t. the params)
"""
import copy, hashlib, json, os, sys, numpy as np
from ..design import ROOT

SCHEMA_VERSION = 2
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

DIFFUSER_OPTIONS_DEG = (2.8, 3.5)       # half-angle options under study (fuel thread: 2.8 deg frees fuel volume; inlet thread range up to 3.5 deg)

def _duct(P, deg, xs):
    """Duct inner-radius profile for a diffuser half-angle (None = Rev E baseline start at x=0.2 m). Uses Design (honours inlet.diffuser_half_angle_deg)."""
    from ..design import Design
    Q = copy.deepcopy(P); Q.setdefault("inlet", {})
    if deg is None: Q["inlet"].pop("diffuser_half_angle_deg", None)
    else: Q["inlet"]["diffuser_half_angle_deg"] = deg
    d = Design(Q); rd = d.duct_radius(); x1 = d.x_eng_face-0.15; rc = float(np.sqrt(d.inlet_capture_area(P["mission"]["altitude_test_m"])/np.pi))
    x0 = float(d.x[np.argmax(rd > rc+1e-9)]) if np.any(rd > rc+1e-9) else float(x1)
    ang = float(np.degrees(np.arctan((d.r_eng_casing-rc)/max(x1-x0, 1e-9))))
    return dict(half_angle_deg=ang, x_diffuser_start_m=x0, x_diffuser_end_m=float(x1), throat_radius_m=rc, free_annulus_volume_m3=float(d.free_volume()),
                stations=[[float(x), float(np.interp(x, d.x, rd))] for x in xs])

def _inlet(P, d, xs):
    sel = P.get("inlet", {}).get("diffuser_half_angle_deg")
    wall = np.interp(xs, d.x, d.r_min()-d.duct_radius())
    return dict(x_lip_m=0.0, capture_area_m2=float(d.inlet_capture_area(P["mission"]["altitude_test_m"])), design_altitude_m=P["mission"]["altitude_test_m"],
                lip_edge_m=P["inlet"].get("lip_edge_m"), lip_bevel_m=P["inlet"].get("lip_bevel_m"), selected_diffuser_param_deg=sel,
                duct=_duct(P, sel, xs), duct_wall_stations=[[float(x), float(w)] for x, w in zip(xs, wall)],
                diffuser_options={"baseline": _duct(P, None, xs), **{"%.1f deg" % t: _duct(P, t, xs) for t in DIFFUSER_OPTIONS_DEG}})

def _components(P, d):
    """Geometry published by other workstreams (snapshots in geom/external/, see sync_external.py); absent entries are skipped."""
    from .sync_external import load
    c = {}
    g = load("gear")
    if g:
        gd = g["data"]; c["gear"] = dict(source=g["_source"], main_legs=[gd["main_leg_R"], gd["main_leg_L"]], wheel_main=gd["wheel_main"], wheel_nose=gd["wheel_nose"], mount_ring=gd.get("ring"), summary=(load("gear_summary") or {}).get("data"))
    w = load("wing_struct")
    if w:
        gd = w["data"]["geometry"]; c["wing_struct"] = dict(source=w["_source"], spar_front_xi=gd["xi_f"], spar_rear_xi=gd["xi_r"], elevon_y=[gd["y_e1"], gd["y_e2"]], hinge_y=gd["y_hinge"], ribs_y=gd["ribs"], wing_box_start_y=gd["y_b"])
    fs = load("fuselage_struct")
    if fs: c["fuselage_struct"] = dict(source=fs["_source"], zones={k: dict(x0=v["x0"], x1=v["x1"], skin=v["skin"]) for k, v in fs["data"]["zones"].items()})
    fu = load("fuel")
    if fu:
        c["fuel"] = dict(source=fu["_source"], x_tank_m=[0.30, float(d.x_eng_face-0.15)], n_compartments=4, tank_volume_L=fu["data"]["tank_volume_L"], hopper_L=fu["data"]["hopper_L"], diffuser_deg_assumed=fu["data"]["theta_deg"])
    return c

def _apply(P, overrides):
    P = copy.deepcopy(P)
    for k, v in (overrides or {}).items():
        a = P; ks = k.split(".")
        for q in ks[:-1]: a = a.setdefault(q, {})
        a[ks[-1]] = v
    return P

def resolve(P=None, overrides=None):
    """Return the resolved master-geometry dict for params P (default: params/ssrc1_revE.json).
    overrides: dotted-key study overrides applied on top of the params, e.g. {"inlet.diffuser_half_angle_deg": 3.0}; recorded in the output."""
    from ..export_reve import geometry as _geom      # reuses the verified Rev E derivation (Design + canard_surface + RevE CG)
    from ..reve import load_E
    from ..aero import Aero
    P = P or load_E(); H = params_hash(P); P = _apply(P, overrides); g, d, can, R = _geom(P); A = Aero(d)
    xs = np.linspace(0, d.L, 121)
    fus = dict(length_m=float(d.L), stations=[[float(x), float(np.interp(x, d.x, d.r))] for x in xs],
               max_radius_m=float(d.r.max()), wetted_m2=float(d.fus_wetted()), volume_m3=float(d.fus_volume()))
    # net cross-section area distribution with inlet capture area removed (area-rule 'closed' body used for wave drag and CFD)
    S_net = [[float(x), float(np.interp(x, d.x, np.asarray(A.S_net_closed)))] for x in xs]
    eng = dict(model=g["engine"]["model"], x_face_m=g["engine"]["x_face"], length_m=g["engine"]["length"], diameter_m=g["engine"]["diameter"],
               x_exit_m=g["engine"]["x_face"]+g["engine"]["length"], jet_radius_m=float(d.r_jet))
    inlet = _inlet(P, d, xs)
    out = dict(schema=SCHEMA_VERSION, name=P["name"], params_file="params/ssrc1_revE.json", params_hash=H, overrides=overrides or {}, frame="x aft from nose tip, y starboard, z up, origin at nose tip",
               units="SI (m, kg, deg); US customary conversions are done by consumers", design_mach=P["mission"]["mach_target"], design_altitude_m=P["mission"]["altitude_test_m"],
               reference=dict(S_ref_m2=float(d.wing["area"]), c_ref_m=float(d.wing["mac"]), b_ref_m=float(d.wing["span"])),
               cg=dict(x_dash_m=g["x_cg_dash"], mass_dash_kg=g["mass_dash_kg"], x_cg_param_m=float(P["cg_frac_L"]*d.L), mtow_kg=P["mission"]["mtow_kg"]),
               fuselage=fus, area_net_closed=dict(units="x [m], S [m2]", data=S_net), inlet=inlet, engine=eng,
               surfaces=[_surf(d.wing, "wing", "wing"), _surf(can, "canard", "canard"), _surf(d.vtail, "fin", "fin", vertical=True)],
               components=_components(P, d), regeneration=["python3 -m ssrc.master.gen_vsp", "python3 -m ssrc.master.gen_freecad", "python3 -m ssrc.master.gen_cfd"])
    return out

def write(P=None, path=MASTER_PATH, overrides=None):
    m = resolve(P, overrides); os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(m, open(path, "w"), indent=1); return m

def load_master(path=MASTER_PATH, check=True):
    m = json.load(open(path))
    if check and os.path.abspath(path) == os.path.abspath(MASTER_PATH) and m["params_hash"] != params_hash(): raise RuntimeError("geom/ssrc_master.json is stale: params changed; run python3 -m ssrc.master.interface")
    return m

if __name__ == "__main__":
    ov = {"inlet.diffuser_half_angle_deg": float(sys.argv[sys.argv.index("--diffuser")+1])} if "--diffuser" in sys.argv else None
    m = write(overrides=ov); print("wrote", MASTER_PATH, "hash", m["params_hash"], "surfaces", [s["name"] for s in m["surfaces"]])
