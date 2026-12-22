"""Interference of gear_d3 mech parts (extended pose, right side) with the engine casing + 4.1 mm blanket revolve. python3 -m cadasm.g2.geard3_cas d3 d3b"""
import os, sys, glob, json, numpy as np, cadquery as cq
from . import oml3d as O
from ..ctx import Ctx
c = Ctx(refresh_master=False)
xs = np.linspace(1.40, 2.0, 61); pts = [(float(x)*1000, (c.r_env(float(x))+0.0041)*1000) for x in xs]
prof = cq.Workplane("XY").polyline([(0, 0)]+pts+[(pts[-1][0], 0)]).close().revolve(360, (0, 0, 0), (1, 0, 0)).val()
res = {}
for tag in sys.argv[1:]:
    d = os.path.join(O.OUT, "gear_"+tag if not tag.startswith("gear_") else tag, "mech"); out = {}
    for f in sorted(glob.glob(os.path.join(d, "MG-*.step"))):
        if "LH" in f: continue
        s = cq.importers.importStep(f).val(); v = s.intersect(prof).Volume()/1000
        out[os.path.basename(f)[:6]] = round(v, 2)
    res[tag] = out; print(tag, {k: v for k, v in out.items() if v > 0.001}, "total cm3", round(sum(out.values()), 2))
