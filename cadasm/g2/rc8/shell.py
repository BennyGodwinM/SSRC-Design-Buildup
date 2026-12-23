"""rc8 gear fairing shell as built parts, from the d3h6 outer surface (REV_G2_RC8_GEAR.md, structure PR #124 sec 3):
sandwich shell 1.4 mm (1 ply + 1 mm Rohacell + 1 ply, 0.51 kg/m2) inside the CFD outer surface, wheel door and leg-slot door cut from it, 5 ribs per side at 0.20 m pitch, bonded edge flange mass.
usage: SSRC_REV=G2E SSRC_SKIN=... python3 -m cadasm.g2.rc8.shell [fairing folder]   -> cadasm/g2/out/oml3d/gear_rc8/shell/ (STL meshes + STEP solids + shell.json). Units mm."""
import os, sys, json, numpy as np, trimesh, manifold3d as m3
from .meshutil import *
from .pose import stow
FOLDER = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("G3_FAIR_SRC", "gear_d3h6_cadskin")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "oml3d", os.environ.get("G3_DIR", "gear_rc8")); SH = os.path.join(OUT, "shell"); os.makedirs(SH, exist_ok=True)
T_SH = 1.4; AREAL = 0.51; RIB_T = 0.5; RHO_CFRP = 1550.0; RIB_X = (1.50, 1.70, 1.90, 2.10, 2.24); ADH = 0.30   # sandwich mm, kg/m2 (structure sec 3), rib 2 plies, ribs at 0.20 m, film adhesive kg/m2
kin = json.load(open(os.path.join(OUT, "gear_d3_kin.json"))); P = np.array(kin["P"])*1000; kk = np.array(kin["skew_axis_dir"]); Th = np.radians(kin["skew_axis_angle_deg"]); We = np.array(kin["W_ext"])*1000
def rotp(v, f):
    k = kk; th = f*Th; return v*np.cos(th)+np.cross(k, v)*np.sin(th)+k*(k@v)*(1-np.cos(th))
def cyl_between(a, b, r, n=24):
    d = b-a; L = np.linalg.norm(d); c = m3.Manifold.cylinder(L, r, r, n); z = np.array([0, 0, 1.0]); ax = np.cross(z, d/L); s = np.linalg.norm(ax); ang = np.degrees(np.arctan2(s, z@(d/L)))
    if s < 1e-9: ax = np.array([1.0, 0, 0])
    else: ax /= s
    Rm = trimesh.transformations.rotation_matrix(np.radians(ang), ax)[:3, :3]; M = np.hstack([Rm, a[:, None]]); return c.transform(M)
def sweep_tube(r, s0=10.0, s1=275.0, nf=14):
    le = (We-P)/np.linalg.norm(We-P); hulls = []
    for i in range(nf):
        pa = []
        for f in (i/nf, (i+1)/nf):
            u = rotp(le, f); pa.append(cyl_between(P+s0*u, P+s1*u, r))
        hulls.append(m3.Manifold.batch_hull(pa))
    return m3.Manifold.batch_boolean(hulls, m3.OpType.Add)
def box(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))
def comps(m, vmin=5.0):
    return [c for c in m.decompose() if c.volume() > vmin]
def hw_meshes(side="R"):
    """stowed hardware under the fairing (mm): tube, rod, internals, strut, pedestal, pin, housing, wheel/hub, knuckle, latch, stop, bushings, saddle"""
    import cadquery as cq
    mech = os.path.join(OUT, "mech"); out = {}
    fixed = ("MG-105", "MG-108", "MG-109", "MG-110", "MG-114", "MG-115", "MG-117", "MG-118", "MG-119")
    use = ("MG-101", "MG-102", "MG-103", "MG-104", "MG-105", "MG-106", "MG-107", "MG-110", "MG-111", "MG-113", "MG-116", "MG-118", "MG-119")
    for pn in use:
        sh = cq.importers.importStep(os.path.join(mech, pn+".step")).val()
        sh = stow(sh, pn, side)
        vs, tr = sh.tessellate(0.05, 0.2); m = trimesh.Trimesh(np.array([[v.x, v.y, v.z] for v in vs]), np.array(tr), process=True)
        if m.volume < 0: m.invert()
        out[pn] = m
    return out
def run(side="R", folder=FOLDER, with_ribs=True):
    F = load_fair(folder, side); body = to_man(load_solid("BODY_OML", folder)); wing = to_man(load_solid("WING_"+side, folder)); sg = 1 if side == "R" else -1
    Fm = to_man(F); I = Fm.minkowski_difference(sphere(T_SH, 12))
    outer = (Fm-body)-wing; shell = ((Fm-I)-body)-wing                                   # exposed outer solid, exposed sandwich shell
    # wheel door: 66 x 66 mm square under the stowed wheel (x 2085, y +-115), leg slot: 20 mm radius tube sweep (tube r 8 + 2 mm)
    yc = sg*115.0; col = box(2085-33, 2085+33, yc-33, yc+33, -100, 20)
    sw = sweep_tube(10.0)
    if sg < 0: sw = sw.mirror((0, 1, 0))
    wheel_door = shell ^ col; slot_door = (shell-col) ^ sw; main = (shell-col)-sw
    H = hw_meshes(side); hm = {k: to_man(v) for k, v in H.items()}; hwall = m3.Manifold.batch_boolean(list(hm.values()), m3.OpType.Add)
    # clearance of the stowed hardware to the inner surface: volume of (hardware grown by g) outside (inner volume + body + wing)
    free = I+body+wing; clr = {}
    for g in (0.0, 0.5, 1.0, 1.5, 2.0):
        gm = hwall if g == 0 else hwall.minkowski_sum(sphere(g, 8)); clr[g] = round(((gm-free).volume()), 3)
    ribs = {}
    if with_ribs:
        hgrow = hwall.minkowski_sum(sphere(0.8, 8))
        for xr in RIB_X:
            slab = box(xr*1000-RIB_T/2, xr*1000+RIB_T/2, -20 if sg > 0 else -300, 300 if sg > 0 else 20, -120, 60)
            rb = ((((slab ^ I)-body)-wing)-hgrow)-sw-col; ribs[xr] = rb
    return dict(F=F, Fm=Fm, I=I, outer=outer, shell=shell, wheel_door=wheel_door, slot_door=slot_door, main=main, col=col, sw=sw, body=body, wing=wing, hw=H, hwall=hwall, clr=clr, ribs=ribs)
def tosolid(m, name=None):
    """manifold -> cq Solid by sewing triangles (STL reader); None if empty"""
    import cadquery as cq
    from OCP.StlAPI import StlAPI_Reader; from OCP.TopoDS import TopoDS_Shape; from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid; from OCP.TopAbs import TopAbs_SHELL; from OCP.TopExp import TopExp_Explorer; from OCP.TopoDS import TopoDS
    import tempfile
    t = from_man(m); fn = tempfile.mktemp(suffix=".stl"); t.export(fn); sh = TopoDS_Shape(); StlAPI_Reader().Read(sh, fn); os.remove(fn)
    sew = BRepBuilderAPI_Sewing(1e-4); sew.Add(sh); sew.Perform(); res = sew.SewedShape(); ex = TopExp_Explorer(res, TopAbs_SHELL)
    if not ex.More(): return None
    ms = BRepBuilderAPI_MakeSolid(TopoDS.Shell_s(ex.Current())); return cq.Solid(ms.Solid())
def gap_report(H, I, body_t, wing_t, h=1.5):
    """min clearance (mm) of each stowed hardware part to the inner surface of the shell: surface samples (spacing h) that lie outside body and wing, signed distance to the inner volume I (negative = inside the shell wall or beyond it)."""
    from trimesh.proximity import signed_distance
    It = from_man(I); out = {}; bc = body_t.copy(); 
    for k, m in H.items():
        pts, _ = trimesh.sample.sample_surface_even(m, max(200, int(m.area/h**2)))
        keep = ~(body_t.contains(pts) | wing_t.contains(pts))
        if not keep.any(): out[k] = None; continue
        sd = signed_distance(It, pts[keep]); out[k] = round(float(sd.min()), 2)
    return out

def cutface_len(shell, surfs):
    """length (mm) of the shell edge that lands on body/wing: area of shell faces lying on those surfaces / shell thickness"""
    t = from_man(shell); c = t.triangles_center; ar = t.area_faces; on = np.zeros(len(c), bool)
    for sf in surfs:
        _, d, _ = trimesh.proximity.closest_point(sf, c); on |= d < 0.03
    return float(ar[on].sum())/T_SH, float(ar[on].sum())
def main(folder=FOLDER):
    import cadquery as cq, time
    t0 = time.time(); res = {"fairing": folder, "shell_mm": T_SH, "areal_kg_m2": AREAL, "rib_t_mm": RIB_T, "rib_x_m": RIB_X}
    bt = load_solid("BODY_OML", folder)
    for side in ("R", "L"):
        R = run(side, folder); wt = load_solid("WING_"+side, folder); sd = {}
        pieces = {"shell": R["main"], "door_wheel": R["wheel_door"], "door_slot": R["slot_door"]}
        for xr, rb in R["ribs"].items(): pieces["rib_%d" % round(xr*1000)] = rb
        for nm, m in pieces.items():
            t = from_man(m); t.export(os.path.join(SH, "%s_%s.stl" % (nm, side)))
            cs = [c for c in m.decompose() if c.volume() > 0.5] if m.num_tri() else []
            sols = [x for x in (tosolid(c) for c in cs) if x is not None]
            if sols:
                cq.exporters.export(cq.Workplane("XY").add(cq.Compound.makeCompound(sols)), os.path.join(SH, "%s_%s.step" % (nm, side)))
            vol = m.volume(); sd[nm] = dict(vol_mm3=vol, tris=m.num_tri(), pieces=len(cs), step_ok=len(sols) == len(cs))
            if nm.startswith("rib"): sd[nm]["kg"] = vol*1e-9*RHO_CFRP
            else: sd[nm]["area_cm2"] = vol/T_SH/100.0; sd[nm]["kg"] = vol/T_SH*1e-6*AREAL
        L, Acut = cutface_len(R["shell"], [to_trimesh_body(bt), wt]); sd["edge_len_mm"] = L; sd["flange_kg"] = L*1e-3*0.008*ADH
        sd["outer_area_cm2"] = None
        gp = gap_report(R["hw"], R["I"], bt, wt); sd["gap_mm"] = gp; sd["hw_outside_inner_mm3_by_grow"] = R["clr"]
        res[side] = sd; print(side, "done", round(time.time()-t0), flush=True)
    kg = lambda k: sum(res[sd][k]["kg"] for sd in "RL")
    res["pair"] = dict(shell_kg=kg("shell"), door_wheel_kg=kg("door_wheel"), door_slot_kg=kg("door_slot"), ribs_kg=sum(res[sd][k]["kg"] for sd in "RL" for k in res[sd] if k.startswith("rib_")), flange_kg=res["R"]["flange_kg"]+res["L"]["flange_kg"])
    res["pair"]["total_kg"] = sum(res["pair"].values()); json.dump(res, open(os.path.join(SH, "shell.json"), "w"), indent=1, default=float); print(json.dumps(res["pair"], indent=1))
def to_trimesh_body(t): return t
if __name__ == "__main__": main()
