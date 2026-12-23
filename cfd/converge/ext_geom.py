"""Rev F.1 CFD geometry = Rev E tip-fin canard-delta builder (revE_sweep/geom.py) + external items (all sizes ASSUMED from the
workstream notes; see EXTERNALS below).  Bodies are the inlet-subtracted equivalent body, so each protrusion is built from the
equivalent-body surface out to (OML radius + proud height): frontal area equals the real item, the pedestal fills the gap.
Body axes: x aft, y right, z up, nose at x=0.
  pod      belly avionics pod x 0.40-0.92, 70 mm wide, 24 mm proud (x 0.40-0.62) then 15 mm (x 0.62-0.92)   [avionics_f/PACKAGING.md, PR #78]
  fpv      dorsal FPV fairing x 0.98-1.22, 50 mm wide, 25 mm proud                                          [ASSUMED size; camera x 0.95, PR #78]
  gear     main-gear blisters on the fuselage flanks, x 1.58-1.88, 45 mm proud of the flank, x 1.45-1.95, z -0.065..+0.02 [ASSUMED from 82.5 mm wheel, xm 1.72 m, PR #81]
  chute    F.2 tail chute canister, dorsal x 2.15-2.40, 60 mm wide, 30 mm proud (ASSUMED)
  nose     nose-gear bay blister, belly x 0.04-0.34, 40 mm wide, 20 mm proud                                [ASSUMED, PR #81 bay 0.04-0.34]
"""
import os, sys, json, math, numpy as np, cadquery as cq
from common import ROOT, geom
from ssrc.design import Design
from ssrc.aero import Aero
from ssrc.export_cad import surface_solid

EXT = dict(   # v2 (2026-12-22 08:00Z): streamlined fairings (ramp length >= 4-5 x height). v1 had 1.3:1 blunt blister ramps and added +1,700 N at M1.1.
    pod=dict(x0=0.40, x1=0.92, w=0.070, ramp_f=0.10, ramp_a=0.12),
    fpv=dict(x0=0.98, x1=1.22, w=0.050, h=0.025, ramp_f=0.09, ramp_a=0.10),
    gear=dict(x0=1.45, x1=1.95, proud=0.045, z0=-0.065, z1=0.020, ramp_f=0.22, ramp_a=0.20),
    chute=dict(x0=2.15, x1=2.40, w=0.060, h=0.030, ramp_f=0.08, ramp_a=0.10),   # ASSUMED dorsal chute canister (F.2, 0.4 m2 chute)
    bprime=dict(x0=0.15, p0=0.45, p1=0.80, x1=1.15, dr=0.030),     # avionics B-prime axisymmetric swell (G0_package_dims.json nose_gear_sharing)
    bprime15=dict(x0=0.15, p0=0.40, p1=0.55, x1=0.80, dr=0.015),    # +15 mm swell forward of x 0.8 m (coordinator 09:19Z)
    bprime20=dict(x0=0.15, p0=0.45, p1=0.80, x1=1.15, dr=0.020),    # trimmed swell (+20 mm), coordinator 08:42Z
    tailR=dict(x0=1.85, xr=1.95, x1=2.50, r=0.080, xb=2.28, rb=0.053, jet=True),   # reheat-on: ABM-1 80 mm module, boat-tail to the 53 mm exit outer radius, plume stand-in
    tailA=dict(x0=1.85, xr=1.95, x1=2.50, r=0.080, jet=False), tailAj=dict(x0=1.85, xr=1.95, x1=2.50, r=0.080, jet=True),   # (a) near-cylindrical 80 mm ABM-1 tail, blunt base annulus around the nozzle
    tailB=dict(x0=1.80, xr=1.90, x1=2.50, r=0.080, xb=2.28, rb=0.060, jet=False), tailBj=dict(x0=1.80, xr=1.90, x1=2.50, r=0.080, xb=2.28, rb=0.060, jet=True),   # (b) fuller tail + short boat-tail
    aprime=dict(),                                                  # avionics A-prime ventral pod, two sections
    gear2=dict(x0=1.159, p0=1.359, p1=1.71, x1=1.91, yc=0.14, w=0.095, d=0.040, zc=-0.0456, n=2.5),   # G0 main gear fairings (gear_f/gear_fairings_G0.json)
    fpv2=dict(x0=1.08, x1=1.17, w=0.026, h=0.009, ramp_f=0.045, ramp_a=0.045),
    nose=dict(x0=0.04, x1=0.34, w=0.040, h=0.020, ramp_f=0.10, ramp_a=0.12),
)


def _prof_box(xs, hs, w, below, r_in, r_out_fn):
    """Profile (x, z) polygon extruded +-w/2 in y. hs = proud height at xs; below=True puts it on the belly (z<0)."""
    s = -1.0 if below else 1.0
    top = [(x, s * (r_out_fn(x) + h)) for x, h in zip(xs, hs)]
    bot = [(x, s * (r_in(x) - 0.004)) for x in xs[::-1]]
    return cq.Workplane("XZ").polyline(top + bot).close().extrude(w / 2, both=True)


def _swell(x0, p0, p1, x1, dr, r_in, n=61):
    xs = np.linspace(x0, x1, n); h = np.where(xs < p0, 0.5 - 0.5 * np.cos(np.pi * (xs - x0) / (p0 - x0)), np.where(xs <= p1, 1.0, 0.5 + 0.5 * np.cos(np.pi * (xs - p1) / (x1 - p1))))
    rs = [max(r_in(float(x)) + dr * float(k), 0.004) for x, k in zip(xs, h)]
    return cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(float(r), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)) for x, r in zip(xs, rs)], True))


def _superellipse_blister(e, n=7, m=40):
    """Lofted blister along x: super-ellipse section (exponent e['n']), ogive ramps (sin), plus an inboard strip to the body for a fillet-like root."""
    xs = np.concatenate([np.linspace(e["x0"], e["p0"], n), np.linspace(e["p1"], e["x1"], n)])
    def sc(x):
        if x < e["p0"]: return math.sin(0.5 * math.pi * (x - e["x0"]) / (e["p0"] - e["x0"]))
        if x > e["p1"]: return math.sin(0.5 * math.pi * (e["x1"] - x) / (e["x1"] - e["p1"]))
        return 1.0
    wires = []
    for x in xs:
        k = max(sc(float(x)), 0.04); a_, b_ = 0.5 * e["w"] * k, 0.5 * e["d"] * k; pts = []
        for t in np.linspace(0, 2 * math.pi, m, endpoint=False):
            c, s_ = math.cos(t), math.sin(t)
            pts.append(cq.Vector(float(x), e["yc"] + a_ * math.copysign(abs(c) ** (2 / e["n"]), c), e["zc"] + b_ * math.copysign(abs(s_) ** (2 / e["n"]), s_)))
        wires.append(cq.Wire.makePolygon(pts, close=True))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))


class _AMod:
    """Wrap an Aero object with a modified equivalent-body area distribution S_net_closed."""
    def __init__(self, A, S): self._A = A; self.S_net_closed = S
    def __getattr__(self, k): return getattr(self._A, k)


def _mod_S(d, S, mods):
    S = np.array(S, float); x = d.x
    if "bm_smooth" in mods or "bm_smoothwaist" in mods:      # replace the nose wall-bevel + duct-ramp kink (x 0.05-0.45) by a Haack-like x^1.5 growth
        i0 = np.searchsorted(x, 0.05); S0 = float(np.interp(0.05, x, S)); S1 = float(np.interp(0.45, x, S)); m = (x >= 0.05) & (x < 0.45)
        S[m] = S0 + (S1 - S0) * ((x[m] - 0.05) / 0.40) ** 1.5
    if "bm_smoothwaist" in mods:                              # -10 mm radius waist at the wing root chord (cosine bell, x 1.60-2.30)
        k = np.where(np.abs(x - 1.95) < 0.35, 0.5 + 0.5 * np.cos(np.pi * (x - 1.95) / 0.35), 0.0); r = np.sqrt(np.maximum(S, 1e-8) / np.pi) - 0.010 * k
        S = np.pi * np.maximum(r, 0.005) ** 2
    return S


CADDIR = "/mnt/project-files/cadasm/g2/oml3d/long"; CADDIR_GEAR = {"cad_gear_d3h5": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3h5_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3h4": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3h4_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3h3": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3h3_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3h2": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3h2_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3i": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3i_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3h": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3h_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_c3b": ("/mnt/project-files/cadasm/g2/oml3d/gear_c3b_cadskin", ("MAINGEAR_FAIRING_C",)), "cad_gear_c2b": ("/mnt/project-files/cadasm/g2/oml3d/gear_c2b_cadskin", ("MAINGEAR_FAIRING_C",)), "cad_gear_c2": ("/mnt/project-files/cadasm/g2/oml3d/gear_c2_cadskin", ("MAINGEAR_FAIRING_C",)), "cad_gear_d3g": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3g_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d": ("/mnt/project-files/cadasm/g2/oml3d/gear_d", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_c": ("/mnt/project-files/cadasm/g2/oml3d/gear_c", ("MAINGEAR_FAIRING_C",)), "cad_gear_d3f": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3f_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3e": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3e_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3d": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3d_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3c": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3c_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3b": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3b_cadskin", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d3": ("/mnt/project-files/cadasm/g2/oml3d/gear_d3", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L")), "cad_gear_d2": ("/mnt/project-files/cadasm/g2/oml3d/gear_d2", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L"))}
CADPART = dict(cad_wing=("WING_R", "WING_L"), cad_canard=("CANARD_R", "CANARD_L"), cad_fin=("UPFIN_R", "UPFIN_L"), cad_spine=("SPINE",), cad_nose=("NOSEGEAR_POCKET",),
               cad_gear=("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L"), cad_chute=("CHUTE_BLISTER_OPTION_A",))


def _cad(name, tscale=1.0, yc=0.0):
    sh_ = cq.importers.importStep(os.path.join(CADDIR, name + ".step")).val().scale(0.001)
    if abs(tscale - 1.0) > 1e-9:     # thickness scaling: wing/canard panels in z about z=0, fins in y about their mid-plane yc
        if name.startswith("UPFIN"): M_ = cq.Matrix([[1, 0, 0, 0], [0, tscale, 0, yc * (1 - tscale)], [0, 0, 1, 0]])
        else: M_ = cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, tscale, 0]])
        sh_ = sh_.transformGeometry(M_)
    return cq.Workplane("XY").add(sh_)


def _swfin(sweep_deg, tscale=1.0, cr=0.1427, ct=0.0573, h=0.2925, x_le=2.1746, tc=0.03, y0=0.198):
    """E1: up fin with the CAD root chord, height, area and thickness but leading-edge sweep sweep_deg (tip LE = x_le + h tan(sweep)); fin TE follows (tip chord fixed)."""
    sf = dict(cr=cr, ct=ct, semi=h, tc=tc * tscale, x_le=x_le, sweep_le=math.radians(sweep_deg)); out = None
    for sg in (-1, 1):
        f = surface_solid(sf, 0, vertical=True).translate((0, sg * y0, 0)); out = f if out is None else out.union(f, clean=False)
    return out


def _gearJ(csv="profiles/gear_J_right.csv", m=36):
    """Main-gear fairing from the station table (x, y_min, y_max, z_min, z_max in mm): super-ellipse sections (n = 2.5), mirrored left/right."""
    a = np.genfromtxt(os.path.join(os.path.dirname(os.path.abspath(__file__)), csv), delimiter=",", names=True); solid = None
    for sg in (1, -1):
        wires = []
        for x, ya, yb, za, zb in zip(a["x_m"], a["y_min_mm"], a["y_max_mm"], a["z_min_mm"], a["z_max_mm"]):
            yc, zc = 0.5e-3 * (ya + yb), 0.5e-3 * (za + zb); hw, hh = max(0.5e-3 * (yb - ya), 0.5e-3), max(0.5e-3 * (zb - za), 0.5e-3); pts = []
            for t in np.linspace(0, 2 * math.pi, m, endpoint=False):
                c, s_ = math.cos(t), math.sin(t); pts.append(cq.Vector(float(x), sg * (yc + hw * math.copysign(abs(c) ** 0.8, c)), zc + hh * math.copysign(abs(s_) ** 0.8, s_)))
            wires.append(cq.Wire.makePolygon(pts, close=True))
        b = cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True)); solid = b if solid is None else solid.union(b, clean=False)
    return solid


def build_cad(params_path, out, items, body_csv, **kw):
    """G.2 CAD skin: body = revolve of CAD S_body_net (inlet capture removed, equivalent body) + CAD wing/canard/up-fin panels + optional CAD blisters.
    items: cad_wing cad_canard cad_fin (airframe) cad_spine cad_nose cad_gear cad_chute (externals) plume (reheat-on stand-in, ASSUMED)."""
    P = json.load(open(params_path)); d = Design(P); A = Aero(d); a_ = np.genfromtxt(body_csv, delimiter=",", names=True)
    Sb = np.interp(d.x, a_["x_m"], a_["S_body_net_m2"]); u = geom._body(d, _AMod(A, Sb))
    items = sorted(items, key=lambda i: 0 if i.partition(":")[0] in CADDIR_GEAR else 1)      # gear fairings first: the OCC union drops part of some fairings (d3g) when the wing is already in
    for it in items:
        base_it, _, opt = it.partition(":")
        if base_it in CADPART:
            ts = float(opt[1:]) if opt.startswith("t") else 1.0
            for nm in CADPART[base_it]: u = u.union(_cad(nm, ts, 0.198 * (1 if nm.endswith("_R") else -1)), clean=False)
        elif base_it in CADDIR_GEAR:      # drag-cut: candidate gear stowage fairings from the gear_c / gear_d CAD variants (STEP in mm)
            for nm in CADDIR_GEAR[base_it][1]: u = u.union(cq.Workplane("XY").add(cq.importers.importStep(os.path.join(CADDIR_GEAR[base_it][0], nm + ".step")).val().scale(0.001).translate(cq.Vector(0.0003, 0, 0.0004))), clean=False)
        elif base_it == "swfin":
            u = u.union(_swfin(float(opt)), clean=False)
        elif it == "gearJ":
            u = u.union(_gearJ(), clean=False)
        elif base_it.startswith("dc_"):
            import dc_geom; p_ = [float(q) for q in opt.split(":")] if opt else []
            if base_it == "dc_wing": u = u.union(dc_geom.wing_item(*p_), clean=False)
            elif base_it == "dc_canard": u = u.union(dc_geom.canard_item(*p_), clean=False)
            elif base_it == "dc_dorsal": u = u.union(dc_geom.dorsal_item(*p_), clean=False)
            elif base_it == "dc_fin": u = u.union(dc_geom.fin_item(*p_), clean=False)
            elif base_it == "dc_fillet": u = u.union(dc_geom.fillet_item(p_[0], lambda x_: float(np.sqrt(max(np.interp(x_, d.x, Sb) / np.pi, 1e-6)))), clean=False)
        elif it == "plumeC":    # drag-cut: plume stand-in closed by a long cone (no flat end cap), x L-0.012 .. L+1.8 m
            Lb = d.L; st = [(Lb - 0.012, 0.047), (Lb + 0.30, 0.055), (Lb + 0.90, 0.045), (Lb + 1.40, 0.025), (Lb + 1.80, 0.004)]
            u = u.union(cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(r_, cq.Vector(x_, 0, 0), cq.Vector(1, 0, 0)) for x_, r_ in st], True)), clean=False)
        elif it in ("plumeX", "plumeD"):   # drag-cut plume variants: X = under-expanded reheat jet (bulges to 75 mm), D = dry jet (35 mm exit, base annulus exposed)
            Lb = d.L; st = {"plumeX": [(Lb - 0.012, 0.047), (Lb + 0.40, 0.075), (Lb + 1.00, 0.060), (Lb + 1.50, 0.030), (Lb + 1.90, 0.004)],
                            "plumeD": [(Lb - 0.012, 0.035), (Lb + 0.20, 0.040), (Lb + 0.80, 0.030), (Lb + 1.30, 0.012), (Lb + 1.60, 0.004)]}[it]
            u = u.union(cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(r_, cq.Vector(x_, 0, 0), cq.Vector(1, 0, 0)) for x_, r_ in st], True)), clean=False)
        elif it == "plume":
            u = u.union(cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(0.047, cq.Vector(d.L - 0.012, 0, 0), cq.Vector(1, 0, 0)), cq.Wire.makeCircle(0.055, cq.Vector(d.L + 0.60, 0, 0), cq.Vector(1, 0, 0))], True)), clean=False)
    cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12); return out


def build(params_path, out, items=("pod", "fpv", "gear", "nose"), body_csv=None, **kw):
    if any(i.startswith("cad_") or i.startswith("dc_") or i == "gearJ" or i.startswith("swfin") for i in items): return build_cad(params_path, out, items, body_csv, **kw)
    P = json.load(open(params_path)); d = Design(P); A = Aero(d)
    r_eq = lambda x: float(np.sqrt(max(np.interp(x, d.x, np.asarray(A.S_net_closed)) / np.pi, 1e-6)))
    r_oml = lambda x: float(np.interp(x, d.x, d.r))
    mods = [i for i in items if i.startswith("bm_")]
    if body_csv:      # body skin from CAD: S_body_net(x) (OML area minus inlet capture), jet NOT subtracted aft (reheat-on plume stand-in is item "plume")
        a_ = np.genfromtxt(body_csv, delimiter=",", names=True); Sb = np.interp(d.x, a_["x_m"], a_["S_body_net_m2"]); _orig = geom._body
        geom._body = lambda d_, A_, nst=120: _orig(d_, _AMod(A_, Sb), nst); mods = ["csv"]
    elif mods:
        _orig = geom._body; geom._body = lambda d_, A_, nst=120: _orig(d_, _AMod(A_, _mod_S(d_, A_.S_net_closed, mods)), nst)
    if "bodyonly" in items:
        u = geom._body(d, A)
        cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12); return out
    u = geom.build(params=params_path, tipfins=True, tipvar="b_aft60", tipfin_tc=0.030, tip_dx=_tipdx(params_path), **kw)
    geom_restore = None
    if mods: geom._body = _orig
    for it in [i for i in items if not i.startswith("bm_")]:
        e = EXT.get(it, {})
        if it == "plume":    # reheat-on plume stand-in (ASSUMED): exit radius 47 mm growing to 55 mm over 0.6 m, starting just inside the body end
            solid = cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(0.047, cq.Vector(d.L - 0.012, 0, 0), cq.Vector(1, 0, 0)), cq.Wire.makeCircle(0.055, cq.Vector(d.L + 0.60, 0, 0), cq.Vector(1, 0, 0))], True))
        elif it in ("tailA", "tailAj", "tailB", "tailBj", "tailR"):
            xs = np.linspace(e["x0"], e["x1"], 60)
            def rr(x):
                r0 = r_eq(e["x0"]); k = min(max((x - e["x0"]) / (e["xr"] - e["x0"]), 0.0), 1.0); r = r0 + (e["r"] - r0) * (0.5 - 0.5 * math.cos(math.pi * k))
                if "xb" in e and x > e["xb"]: r = e["r"] + (e["rb"] - e["r"]) * (x - e["xb"]) / (e["x1"] - e["xb"])
                return max(r, r_eq(x))
            body = cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(float(rr(x)), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)) for x in xs], True))
            # flat base at x1 (loft ends are planar); jet stand-in: solid cylinder of the plume radius (0.0555 m) behind the base
            solid = body
            if e["jet"]:
                pl = cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(0.047, cq.Vector(e["x1"] - 0.01, 0, 0), cq.Vector(1, 0, 0)), cq.Wire.makeCircle(0.055, cq.Vector(e["x1"] + 0.60, 0, 0), cq.Vector(1, 0, 0))], True))
                solid = solid.union(pl, clean=False)       # reheat-on plume stand-in (ASSUMED): exit radius 47 mm (about 1.6 x dry exit area) growing to 55 mm over 0.6 m
        elif it in ("bprime", "bprime20", "bprime15"):
            solid = _swell(e["x0"], e["p0"], e["p1"], e["x1"], e["dr"], r_eq)
        elif it == "aprime":
            xs, hs = [0.215, 0.425, 0.705, 0.80], [0, 0.035, 0.035, 0.0]; g1 = _prof_box(xs, hs, 0.070, True, r_eq, r_oml)
            xs, hs = [0.60, 0.705, 1.02, 1.176], [0, 0.026, 0.026, 0.0]; g2 = _prof_box(xs, hs, 0.092, True, r_eq, r_oml); solid = g1.union(g2)
        elif it == "gear2":
            solid = None
            for sg in (-1, 1):
                b = _superellipse_blister(dict(e, yc=sg * e["yc"]))
                strip = _superellipse_blister(dict(e, yc=sg * 0.085, w=0.10, d=0.036, zc=e["zc"]))     # inboard root strip into the body (fillet stand-in)
                b = b.union(strip); solid = b if solid is None else solid.union(b)
        elif it == "pod":
            xs = [0.40, 0.50, 0.62, 0.70, 0.80, 0.92]; hs = [0.0, 0.024, 0.024, 0.015, 0.015, 0.0]   # FC stack (24 mm) then packs (15 mm); ramps 100 / 120 mm
            solid = _prof_box(xs, hs, e["w"], True, r_eq, r_oml)
        elif it in ("fpv", "nose", "chute", "fpv2"):
            xs = [e["x0"], e["x0"] + e["ramp_f"], e["x1"] - e["ramp_a"], e["x1"]]; hs = [0, e["h"], e["h"], 0]
            solid = _prof_box(xs, hs, e["w"], it == "nose", r_eq, r_oml)
        elif it == "gear":
            solid = None
            xs = [e["x0"], e["x0"] + e["ramp_f"], e["x1"] - e["ramp_a"], e["x1"]]
            for sgn in (-1, 1):
                pts = [(x, sgn * (r_eq(x) - 0.004)) for x in xs] + [(x, sgn * (r_oml(x) + h)) for x, h in zip(xs[::-1], [0, e["proud"], e["proud"], 0][::-1])]
                pts = [(x, sgn * (r_eq(x) - 0.004)) for x in xs] + [(x, sgn * (r_oml(x) + h)) for x, h in zip(xs[::-1], [0, e["proud"], e["proud"], 0][::-1])]
                b = cq.Workplane("XY").workplane(offset=e["z0"]).polyline(pts).close().extrude(e["z1"] - e["z0"])
                solid = b if solid is None else solid.union(b)
        u = u.union(solid, clean=(not it.startswith("tail")))
    cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12)
    return out


def _tipdx(params_path):
    from common import tip_dx
    return tip_dx(params_path)

if __name__ == "__main__":
    import argparse; ap = argparse.ArgumentParser(); ap.add_argument("params"); ap.add_argument("out"); ap.add_argument("--items", default="pod,fpv,gear,nose"); a = ap.parse_args()
    print(build(a.params, a.out, tuple(i for i in a.items.split(",") if i)))
