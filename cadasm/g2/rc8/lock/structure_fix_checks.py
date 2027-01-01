"""Structure PR 149 sec 14 checks on the rc8 part set: (1) doubler GER-117 notch distance to the 56 mm well edge, (2) rib lower return flange landing on the 6-ply rim, (3) strip WNG-112.
usage: env as cadasm/HANDOFF.md (rc8 structure fixes section); python3 -m cadasm.g2.rc8.lock.structure_fix_checks  -> cadasm/g2/rc8/lock/structure_fix_checks.json. Units: mm in the output."""
import os, json, numpy as np, trimesh, cadquery as cq
from cadasm.ctx import Ctx
from cadasm import assemble
from cadasm.g2.rc8 import doubler as DB
XC, YC, RW, RIM = 2.085, 0.115, 0.028, 0.0185
def tess(sh, tol=0.00005):
    vs, tr = sh.tessellate(tol, 0.1); return np.array([[v.x, v.y, v.z] for v in vs]), np.array(tr)
def rad(p, sg): return np.hypot(p[:, 0]-XC, p[:, 1]-sg*YC)
def main():
    c = Ctx(); parts = assemble.all_parts(c); by = {p.pid: p for p in parts}; out = {}
    for sd, sg in (("R", 1), ("L", -1)):
        un = DB.doubler(c, sg); res = {}
        for hw in ("GER-102", "GER-103", "GER-107"):
            h = by[hw+sd].shape; hg = h
            for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                for s in (-1, 1): hg = hg.union(h.translate((a[0]*3e-4*s, a[1]*3e-4*s, a[2]*3e-4*s)))
            try: nt = un.intersect(hg)
            except Exception as ex: res[hw] = "intersect failed "+str(ex)[:40]; continue
            if not nt.vals() or nt.val().Volume() < 1e-13: res[hw] = dict(notch_vol_mm3=0.0, note="hardware does not cut the doubler"); continue
            v, _ = tess(nt.val()); r = rad(v, sg)*1000
            res[hw] = dict(notch_vol_mm3=round(nt.val().Volume()*1e9, 2), min_dist_to_well_edge_mm=round(float(r.min()-RW*1000), 2), max_r_mm=round(float(r.max()), 1))
        # doubler after the cuts: remaining material is continuous within 12 mm of the well edge? sample points in the ring 28..40 mm and test inside the cut doubler
        d = by["GER-117"+sd].shape
        if "GER-117P"+sd in by: d = d.union(by["GER-117P"+sd].shape)
        d = d.val(); v, tr = tess(d); m = trimesh.Trimesh(v, tr, process=True)
        ang = np.linspace(0, 2*np.pi, 720, endpoint=False); zs = np.array([d.BoundingBox().zmin, d.BoundingBox().zmax]).mean()
        miss = {}
        for rr in (29.0, 34.0, 39.0, 40.0):
            if sd == 'L': break
            pts = np.c_[XC+rr*1e-3*np.cos(ang), sg*YC+rr*1e-3*np.sin(ang), np.full(720, zs)]
            # z of plate mid at each point: use ray vertical test (contains at a z from the surface model)
            z = np.array([DB.surf(c)(p[0], p[1])+0.00075+0.0008 for p in pts]); pts[:, 2] = z
            inside = m.contains(pts); miss[rr] = dict(fraction_covered=round(float(inside.mean()), 3), gaps_deg=[round(float(a), 0) for a in np.degrees(ang[~inside])[::5]][:30])
        res["coverage_of_ring_by_cut_doubler"] = miss; res["pad_vol_mm3"] = round(by["GER-117P"+sd].shape.val().Volume()*1e9, 1) if "GER-117P"+sd in by else None; res["doubler_mass_kg"] = by["GER-117"+sd].mass() if hasattr(by["GER-117"+sd], "mass") else None
        # rib flanges
        h = "1" if sd == "R" else "2"
        for k in ("F", "A"):
            f = by.get("WNG-%s3%s%s" % (h, k, sd))
            if f is None: continue
            v, _ = tess(f.shape.val()); zmin = v[:, 2].min(); low = v[v[:, 2] < zmin+0.00075+1e-5]; r = rad(low, sg)*1000
            # plan extent of the lower tab
            res["flange_"+k] = dict(lower_tab_plan_r_min_mm=round(float(r.min()), 2), lower_tab_plan_r_max_mm=round(float(r.max()), 2), x_range_mm=[round(float(low[:, 0].min()*1000), 2), round(float(low[:, 0].max()*1000), 2)], y_range_mm=[round(float(low[:, 1].min()*1000), 2), round(float(low[:, 1].max()*1000), 2)], z_bottom_mm=round(float(zmin*1000), 3), width_along_x_mm=None)
        out[sd] = res
    s = by.get("WNG-112")
    if s is not None: out["strip"] = dict(vol_cm3=round(s.shape.val().Volume()*1e6, 3), mass_kg=s.mass(), bbox=[round(x*1000, 1) for x in (s.shape.val().BoundingBox().xmin, s.shape.val().BoundingBox().xmax, s.shape.val().BoundingBox().ymin, s.shape.val().BoundingBox().ymax, s.shape.val().BoundingBox().zmin, s.shape.val().BoundingBox().zmax)])
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "structure_fix_checks.json"), "w"), indent=1); print(json.dumps(out, indent=1))
if __name__ == "__main__": main()
