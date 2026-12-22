"""Outer mould line with externals for CFD (Rev G.0). Writes one closed OML solid per external body (fuselage OML incl. swell, main gear fairings, FPV blister,
chute canister, wing, canard, tip fins) as STEP and STL; no boolean fuse (a fused solid is attempted with a 120 s limit). Usage: SSRC_REV=G python3 -m cadasm.export_oml <outdir>"""
import os, sys, json
import cadquery as cq
from .ctx import Ctx
from .geo import band
from . import assemble

def main(outdir):
    c = Ctx(); os.makedirs(outdir, exist_ok=True)
    parts = assemble.all_parts(c); by = {p.pid: p for p in parts}
    fus = band(0.0, c.L, lambda x: 0.0, lambda x: c.r_oml(x), n=int(c.L/0.01)+2)
    bodies = {"fuselage_OML_with_swell": fus}
    for pid in ("GER-501", "GER-502", "AVN-FPVF", "GER-701", "GER-702"):
        if pid in by: bodies[pid] = by[pid].shape
    # lifting surfaces: all parts of the group fused per surface would be slow; use the skin parts only
    for p in parts:
        if p.group in ("WNG", "CAN", "FIN") and p.pid.endswith(("11", "41", "01", "02")) and "root" not in p.name.lower(): bodies[p.pid] = p.shape
    meta = []
    for k, w in bodies.items():
        sh = w.val() if hasattr(w, "val") else w
        cq.exporters.export(cq.Workplane("XY").add(sh), os.path.join(outdir, k+".step")); cq.exporters.export(cq.Workplane("XY").add(sh), os.path.join(outdir, k+".stl"), tolerance=1e-4, angularTolerance=0.1)
        bb = sh.BoundingBox(); meta.append(dict(name=k, volume_m3=sh.Volume(), bbox=[bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax]))
    json.dump(dict(frame="x aft from nose tip, y starboard, z up (m)", rev=c.rev, params_hash=c.params_hash, bodies=meta, note="separate bodies, overlapping at the root joints; fuselage OML is a solid of revolution incl. the +30 mm swell (x 0.15-1.15) and the aft boat-tail; gear is shown retracted behind fairings; no pod (G.0 option B-prime)"), open(os.path.join(outdir, "oml_manifest.json"), "w"), indent=1)
    print("bodies", len(bodies))
if __name__ == "__main__": main(sys.argv[1])
