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

# Inlet geometry (inlet/nozzle workstream, PR #27 inlet_nozzle/): constant-area throat of length x0 at the capture radius, then a straight conical diffuser of
# half-angle theta up to the engine-casing radius (then constant to the engine face). Their recommendation: x0 = 0.05 m, theta = 2.4 deg, plus blow-in doors.
# The Rev E baseline (x0 = 0.20 m, diffuser ending 0.15 m ahead of the face, 2.43 deg) is kept as the reference option.
INLET_DEFAULT = dict(throat_length_m=0.05, diffuser_half_angle_deg=2.4)      # param keys: inlet.throat_len_m, inlet.diffuser_half_angle_deg (Rev E.3 naming)      # used when neither params nor overrides give a selection
INLET_OPTIONS = {"params (Design.duct_radius: throat_len_m, linear to the 0.15 m stop)": None, "Rev E.2 (0.20 m throat, linear)": (0.20, "linear"), "inlet thread: 0.05 m throat, 2.4 deg": (0.05, 2.4), "0.05 m throat, 2.8 deg": (0.05, 2.8), "0.05 m throat, 3.5 deg": (0.05, 3.5), "fuel thread: 2.8 deg, diffuser ends 0.15 m ahead of face": ("end", 2.8)}
# Fuel-thread net annulus (ft_fuel.annulus_volume, constants ASSUMED there): conformal bag between duct wall and skin over x in [0.30, x_face-0.15]
FUEL_NET = dict(t_skin=1.0e-3, t_duct=0.6e-3, clear=0.5e-3, pack=0.88, x0=0.30)
SHELL_BUMP_DEFAULT = dict(dr_m=0.0, x0=0.30)     # the +2.25 mm fuel bulge is now baked into params fuselage.nose_r (reve.REVE fuel_bulge_m); fuselage.shell_bump_dr_m adds a further study bump

def _net_L(d, r, rd, x1, bump):
    c = FUEL_NET; m = (d.x >= c["x0"]) & (d.x <= x1); g = np.maximum(r+bump*m-rd-c["t_skin"]-c["t_duct"]-2*c["clear"], 0.0); rm = rd+c["t_duct"]+c["clear"]+g/2
    return float(np.trapezoid((2*np.pi*rm*g*c["pack"])[m], d.x[m])*1000.0)

OML_RULES = {"follow_duct": "OML = max(Rev E knots, duct radius + wall) (Design.r_min with the selected duct, as in the inlet thread's body CFD): wall annulus stays 8 mm, OML grows where the duct is fatter",
             "hold_revE": "OML held at the Rev E outline while the duct changes: annulus shrinks; needs a new body CFD (not what the inlet thread checked)"}

def _duct(d, P, sel, xs, r_hold):
    """Duct inner-radius profile for selection sel = None (Rev E baseline) or (x0, theta_deg), with the OML under both rules (r_hold = Rev E OML array)."""
    rc = float(np.sqrt(d.inlet_capture_area(P["mission"]["altitude_test_m"])/np.pi)); rcas = float(d.r_eng_casing); x1 = float(d.x_eng_face-0.15)
    rd0 = np.array(d.duct_radius(baseline=True), float); wall = np.array(d.r_min(baseline=True), float)-rd0; rd = rd0.copy()
    if sel is not None:
        x0, th = sel
        if th == "linear": th = float(np.degrees(np.arctan((rcas-rc)/max(x1-x0, 1e-9))))
        if x0 == "end": x0 = max(x1-(rcas-rc)/np.tan(np.radians(th)), 0.20)       # fuel-thread definition: shorter diffuser ending at the same station as Rev E
        th = max(float(th), float(np.degrees(np.arctan((rcas-rc)/max(x1-x0, 1e-9)))))      # steepen if needed so the casing radius is reached by the 0.15 m stop (Rev E.3 engine position)
        rn = np.minimum(rc+np.maximum(d.x-x0, 0.0)*np.tan(np.radians(th)), rcas); rd = np.where(d.x < x1, np.where(d.x < x0, rc, rn), rd0)
        ang = float(th); xs0 = float(x0); xe = float(min(x0+(rcas-rc)/np.tan(np.radians(th)), x1))
    else:
        xs0 = float(d.p["inlet"].get("throat_len_m", 0.20)); xe = x1; ang = float(np.degrees(np.arctan((rcas-rc)/(x1-xs0))))
    r_follow = np.maximum(d._r_knots, rd+wall)
    mb = (d.x >= 0.30) & (d.x <= x1)
    def ann(r): g = np.maximum(np.pi*r**2-np.pi*rd**2, 0); return float(np.trapezoid(g, d.x)), float(np.trapezoid(g[mb], d.x[mb]))
    (vf, bf), (vh, bh) = ann(r_follow), ann(r_hold)
    bump = float(P.get("_shell_bump_dr_m", 0.0))
    return dict(half_angle_deg=ang, fuel_net_annulus_L=dict(no_bump_follow=_net_L(d, r_follow, rd, x1, 0.0), bump_follow=_net_L(d, r_follow, rd, x1, bump), no_bump_hold=_net_L(d, r_hold, rd, x1, 0.0), bump_hold=_net_L(d, r_hold, rd, x1, bump), bump_m=bump, stop_x_m=x1), x_throat_end_m=xs0, x_diffuser_end_m=xe, throat_radius_m=rc, casing_radius_m=rcas,
                annulus_follow_duct=dict(whole_body_m3=vf, fuel_bay_m3=bf, oml_growth_max_m=float(np.max(r_follow-r_hold)), fuselage_volume_delta_m3=float(np.trapezoid(np.pi*(r_follow**2-r_hold**2), d.x))),
                annulus_hold_revE_oml=dict(whole_body_m3=vh, fuel_bay_m3=bh),
                stations=[[float(x), float(np.interp(x, d.x, rd))] for x in xs], _r_follow=r_follow)

def _doors(P):
    """Blow-in doors (inlet workstream): params block inlet.doors if present, else the snapshot of inlet_nozzle/params_doors.json. Flush in the cowl wall: no OML change."""
    from .sync_external import load
    D = P.get("inlet", {}).get("doors"); src = "params inlet.doors"
    if D is None:
        t = load("inlet_doors")
        if not t: return None
        D, src = t["data"], t["_source"]
    D = {k: v for k, v in D.items() if not k.startswith("_")}
    n = int(D["count"]); D["angles_deg"] = [45.0+360.0/n*i for i in range(n)]; D["source"] = src; return D

def _public(dct): return {k: v for k, v in dct.items() if not k.startswith('_')}

def _inlet(P, d, xs, sel, sel_source, r_hold, rule):
    sd = _duct(d, P, sel, xs, r_hold); oml = np.interp(xs, d.x, d.r)
    return dict(x_lip_m=0.0, capture_area_m2=float(d.inlet_capture_area(P["mission"]["altitude_test_m"])), design_altitude_m=P["mission"]["altitude_test_m"],
                lip_edge_m=P["inlet"].get("lip_edge_m"), lip_bevel_m=P["inlet"].get("lip_bevel_m"), selection=dict(throat_length_m=(sel[0] if sel else 0.20), half_angle_deg=(sel[1] if sel else None), source=sel_source),
                duct=_public(sd), duct_to_oml_gap_stations=[[float(x), float(g)] for x, g in zip(xs, oml-np.array([q[1] for q in sd["stations"]]))], doors=_doors(P),
                oml_rule=dict(selected=rule, definitions=OML_RULES), diffuser_options={k: _public(_duct(d, P, v, xs, r_hold)) for k, v in INLET_OPTIONS.items()})

def _hot_section():
    """Aft hot-section layers from the inlet/nozzle workstream (cad_dims.json, thermal study; ASSUMED values): Ti shell, blanket, foil."""
    return dict(source="inlet_nozzle/results/cad_dims.json (PR #27)", skin_Ti_m=0.0008, blanket_m=0.004, foil_m=0.0001, nozzle="fixed convergent, NPR 3.4-3.9", note="engine casing must taper: envelope r 0.081 m at engine exit vs casing 0.117 m (vendor drawing open)")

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
    P = P or load_E(); H = params_hash(P); P = _apply(P, overrides)
    inl = P.get("inlet", {}); th = inl.get("diffuser_half_angle_deg"); x0 = inl.get("throat_len_m", inl.get("throat_length_m"))
    if th is None and x0 is None: sel, src = (INLET_DEFAULT["throat_length_m"], INLET_DEFAULT["diffuser_half_angle_deg"]), "default = inlet thread recommendation (PR #27)"
    elif th is None: sel, src = None, "params inlet.throat_len_m = %.3f m (Design.duct_radius, linear to the stop)" % x0      # Rev E.3 params: duct and OML come straight from Design
    else: sel, src = (x0 if x0 is not None else 0.05, th), "params/overrides"
    P = copy.deepcopy(P); P["inlet"] = {k: v for k, v in inl.items() if k not in ("diffuser_half_angle_deg", "throat_length_m", "doors", "oml_rule")}     # Design must keep the baseline duct/OML
    rule = inl.get("oml_rule", "follow_duct"); assert rule in OML_RULES, rule
    fu_ = P.get("fuselage", {}); bump_dr = float(fu_.get("shell_bump_dr_m", SHELL_BUMP_DEFAULT["dr_m"])); P["_shell_bump_dr_m"] = bump_dr
    g, d, can, R = _geom(P); r_hold = np.array(d.r, float)
    if rule == "follow_duct": d.r = _duct(d, P, sel, np.linspace(0, d.L, 3), r_hold)["_r_follow"]       # OML follows the selected duct (inlet-thread body CFD geometry)
    if bump_dr:                                      # shell-radius bump over the tank length (0.30 m to the 0.15 m stop ahead of the engine face)
        mk = (d.x >= SHELL_BUMP_DEFAULT["x0"]) & (d.x <= d.x_eng_face-0.15); d.r = d.r+bump_dr*mk
    A = Aero(d)
    xs = np.linspace(0, d.L, 121)
    fus = dict(length_m=float(d.L), stations=[[float(x), float(np.interp(x, d.x, d.r))] for x in xs],
               max_radius_m=float(d.r.max()), wetted_m2=float(d.fus_wetted()), volume_m3=float(d.fus_volume()))
    # net cross-section area distribution with inlet capture area removed (area-rule 'closed' body used for wave drag and CFD)
    S_net = [[float(x), float(np.interp(x, d.x, np.asarray(A.S_net_closed)))] for x in xs]
    eng = dict(model=g["engine"]["model"], x_face_m=g["engine"]["x_face"], length_m=g["engine"]["length"], diameter_m=g["engine"]["diameter"],
               x_exit_m=g["engine"]["x_face"]+g["engine"]["length"], jet_radius_m=float(d.r_jet))
    inlet = _inlet(P, d, xs, sel, src, r_hold, rule)
    out = dict(schema=SCHEMA_VERSION, name=P["name"], params_file="params/ssrc1_revE.json", params_hash=H, overrides=overrides or {}, frame="x aft from nose tip, y starboard, z up, origin at nose tip",
               units="SI (m, kg, deg); US customary conversions are done by consumers", design_mach=P["mission"]["mach_target"], design_altitude_m=P["mission"]["altitude_test_m"],
               reference=dict(S_ref_m2=float(d.wing["area"]), c_ref_m=float(d.wing["mac"]), b_ref_m=float(d.wing["span"])),
               cg=dict(x_dash_m=g["x_cg_dash"], mass_dash_kg=g["mass_dash_kg"], x_cg_param_m=float(P["cg_frac_L"]*d.L), mtow_kg=P["mission"]["mtow_kg"]),
               fuselage=fus, area_net_closed=dict(units="x [m], S [m2]", data=S_net), inlet=inlet, engine=eng,
               surfaces=[_surf(d.wing, "wing", "wing"), _surf(can, "canard", "canard"), _surf(d.vtail, "fin", "fin", vertical=True)],
               components=dict(_components(P, d), aft_hot_section=_hot_section()), regeneration=["python3 -m ssrc.master.gen_vsp", "python3 -m ssrc.master.gen_freecad", "python3 -m ssrc.master.gen_cfd"])
    sk = os.environ.get("SSRC_SKIN")        # optional skin override (cadasm/g2/skin_G2_long.json: Rev G.2 packaging skin, fuselage 2.57 m)
    if sk:
        K = json.load(open(sk)); out["fuselage"].update(length_m=float(K["length_m"]), stations=K["stations"], max_radius_m=float(max(r for _, r in K["stations"])))
        out["overrides"] = dict(out.get("overrides") or {}, skin=os.path.basename(sk))
    return out

def write(P=None, path=MASTER_PATH, overrides=None):
    m = resolve(P, overrides); os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(m, open(path, "w"), indent=1); return m

def load_master(path=MASTER_PATH, check=True):
    m = json.load(open(path))
    if check and os.path.abspath(path) == os.path.abspath(MASTER_PATH) and m["params_hash"] != params_hash(): raise RuntimeError("geom/ssrc_master.json is stale: params changed; run python3 -m ssrc.master.interface")
    return m

if __name__ == "__main__":
    ov = {}
    if "--diffuser" in sys.argv: ov["inlet.diffuser_half_angle_deg"] = float(sys.argv[sys.argv.index("--diffuser")+1])
    if "--oml-rule" in sys.argv: ov["inlet.oml_rule"] = sys.argv[sys.argv.index("--oml-rule")+1]
    if "--layout-e3" in sys.argv: ov.update({"engine.tail_gap": 0.5, "engine.aft_taper_frac": 0.45})      # Rev E.3: engine 0.2 m forward, aft taper 45 % (not yet in the params file)
    if "--no-bump" in sys.argv: ov["fuselage.shell_bump_dr_m"] = 0.0
    if "--throat" in sys.argv: ov["inlet.throat_len_m"] = float(sys.argv[sys.argv.index("--throat")+1])
    ov = ov or None
    m = write(overrides=ov); print("wrote", MASTER_PATH, "hash", m["params_hash"], "surfaces", [s["name"] for s in m["surfaces"]])
