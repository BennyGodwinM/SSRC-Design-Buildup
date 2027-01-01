"""rc8 flush band MG-115 and flush saddle MG-110 (units mm). d3h6 outer surface is NOT touched.
Band: recessed in a joggle 0.8 deep (outer ply 0.24 + 0.56 of the 1.0 mm core; the inner ply is not touched), 11 deg walls, follows the body cone, cross-section 30.0 mm2 as before (41.5 mm at the surface, 33.5 mm at the floor).
Saddle: the part under the fairing is kept; the parts of the plate that lay outside the fairing are replaced by a 0.8 mm apron sunk flush with the body OML.
usage: python3 -m cadasm.g2.rc8.flush  -> cadasm/g2/out/oml3d/gear_rc8/flush/ (STL + STEP + flush.json)"""
import os, sys, json, numpy as np, trimesh, manifold3d as m3
from .meshutil import *
from .pose import stow
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "oml3d", os.environ.get("G3_DIR", "gear_rc8")); FL = os.path.join(OUT, "flush"); os.makedirs(FL, exist_ok=True)
DEPTH = float(os.environ.get("G3_FLUSH_DEPTH", 0.8)); XC = 1740.0; W_TOP = float(os.environ.get("G3_BAND_W", 41.5)); WALL = float(os.environ.get("G3_BAND_WALL", 4.0)); RHO_TI = 4430.0
def hw(pn, side="R"):
    import cadquery as cq
    sh = stow(cq.importers.importStep(os.path.join(OUT, "mech", pn+".step")).val(), pn, side); v, t = sh.tessellate(0.05, 0.2)
    m = trimesh.Trimesh(np.array([[a.x, a.y, a.z] for a in v]), np.array(t), process=True)
    if m.volume < 0: m.invert()
    return m
def body_radius(b, X):
    R = []
    for x in X:
        s = b.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]); R.append(np.hypot(s.vertices[:, 1], s.vertices[:, 2]).mean())
    return np.array(R)
def revolve(profile):
    """profile: list of (x, r) polygon, revolved about the x axis -> manifold"""
    cs = m3.CrossSection([[r, x] for x, r in profile]); m = m3.Manifold.revolve(cs, 180)     # axis = Z, r along X
    R = trimesh.transformations.rotation_matrix(np.radians(90), [0, 1, 0])[:3, :3]           # z -> x
    return m.transform(np.hstack([R, np.zeros((3, 1))]))
def main(folder=os.environ.get("G3_FAIR_SRC", "gear_d3h6_cadskin")):
    b = load_solid("BODY_OML", folder); Bm = to_man(b); res = {"fairing": folder, "depth_mm": DEPTH}
    X = np.arange(1650, 1831, 10.0); R = body_radius(b, X); rb = lambda x: float(np.interp(x, X, R))
    # ---- band: trapezoid in (x, depth) following the cone
    xs = np.linspace(XC-W_TOP/2, XC+W_TOP/2, 42); floor0, floor1 = XC-W_TOP/2+WALL, XC+W_TOP/2-WALL
    prof = [(XC-W_TOP/2, rb(XC-W_TOP/2)), (XC+W_TOP/2, rb(XC+W_TOP/2)), (floor1, rb(floor1)-DEPTH), (floor0, rb(floor0)-DEPTH)]
    # cone: add intermediate top points so the outer surface follows the body (linear in x over this width)
    band = revolve(prof).rotate((0, 0, 0)) if False else None
    top = [(x, rb(x)) for x in np.linspace(XC-W_TOP/2, XC+W_TOP/2, 12)]; bot = [(x, rb(x)-DEPTH) for x in np.linspace(floor1, floor0, 8)]
    band = revolve(top+bot); res["band_full_ring_vol_mm3"] = band.volume()
    # full ring: revolve(180) gives half; mirror-union
    band_full = band+band.rotate((180, 0, 0)); res["band_full_ring_vol_mm3"] = band_full.volume(); res["band_area_mm2"] = band_full.volume()/(2*np.pi*rb(XC))
    res["band_old_vol_mm3"] = 16952.62
    # ---- saddle
    S = hw("MG-110", "R"); F = load_fair(folder, "R"); Sm = to_man(S); Fm = to_man(F)
    core = Sm-(Sm-Fm-Bm)                       # the part inside fairing or body
    outp = Sm-Fm-Bm; res["saddle_outside_old_mm3"] = outp.volume(); apron_parts = []
    for c in outp.decompose():
        if c.volume() < 1.0: continue
        v = np.asarray(c.to_mesh().vert_properties)[:, :3]; r = np.hypot(v[:, 1], v[:, 2]); rr = np.array([rb(x) for x in v[:, 0]])
        pts = np.vstack([np.c_[v[:, 0], v[:, 1]*(rr-dd)/r, v[:, 2]*(rr-dd)/r] for dd in (DEPTH+0.3, -0.3)])
        hull = trimesh.Trimesh(pts).convex_hull; apron_parts.append(to_man(hull))
    ap = m3.Manifold.batch_boolean(apron_parts, m3.OpType.Add)
    # layer = body OML minus DEPTH: ring from rb-DEPTH to rb over the saddle x range (full circle) ∩ apron hull
    lay = revolve([(x, rb(x)) for x in np.arange(1680, 1801, 10.0)]+[(x, rb(x)-DEPTH) for x in np.arange(1800, 1679, -10.0)]); lay = lay+lay.rotate((180, 0, 0))
    apron = (ap ^ lay) ^ Sm.minkowski_sum(sphere(0.0001, 4)) if False else (ap ^ lay)
    # keep only apron inside the original plate footprint (planform): clip by the plate extruded radially = plate hull projected; plate bounds are enough here
    sb = S.bounds; apron = apron ^ (m3.Manifold.cube((sb[1, 0]-sb[0, 0], sb[1, 1]-sb[0, 1]+2, sb[1, 2]-sb[0, 2]+2)).translate((sb[0, 0], sb[0, 1]-1, sb[0, 2]-1)))
    saddle_new = core+apron
    res["saddle_old_vol_mm3"] = Sm.volume(); res["saddle_core_mm3"] = core.volume(); res["apron_mm3"] = apron.volume(); res["saddle_new_vol_mm3"] = saddle_new.volume()
    res["saddle_dm_kg_pair"] = 2*(saddle_new.volume()-Sm.volume())*RHO_TI*1e-9; res["band_dm_kg"] = (band_full.volume()-16952.62)*RHO_TI*1e-9
    # exposure check: everything outside fairing and body
    ex_s = saddle_new-Fm-Bm; ex_b = band_full-Fm-Bm
    res["saddle_outside_new_mm3"] = ex_s.volume(); res["band_outside_new_mm3"] = ex_b.volume()
    # rad. clearance: deepest point below OML vs skin inner face (1.48 mm sandwich, ply 0.24)
    res["recess_depth_mm"] = DEPTH; res["skin_sandwich_mm"] = 1.48; res["remaining_under_recess_mm"] = 1.48-DEPTH
    for nm, m in (("band_flush", band_full), ("saddle_flush_R", saddle_new), ("apron_R", apron)):
        from_man(m).export(os.path.join(FL, nm+".stl"))
    json.dump(res, open(os.path.join(FL, "flush.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
if __name__ == "__main__": main()
