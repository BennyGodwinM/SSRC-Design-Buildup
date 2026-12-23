"""Export gear_d3h6 / gear_d3h7: fairing STL by mesh (build_mesh, seconds; OCC loft of these sections takes tens of minutes), all other bodies copied unchanged from gear_d3h5_cadskin (same CAD skin).
usage: SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json python3 -m cadasm.g2.export_h6 h6|h7 outdir"""
import os, sys, json, shutil, numpy as np
from ..ctx import Ctx
from . import geard3h6 as H6, oml3d as O
from .study2 import make
var, out = sys.argv[1], sys.argv[2]
c = Ctx(refresh_master=False); st = np.array(c.st); R = json.load(open(os.path.join(os.path.dirname(O.OUT), "study2.json")))["long"]
g, _ = make("long", np.array(R["growth_mm"])); g.oml = np.interp(g.x, st[:, 0], st[:, 1])
H6.set_hw(); H6.set_axis(0.0015 if var == "h7" else 0.0); H6.set_noroof(var == "h8"); P = {"h6": H6.PH6, "h7": H6.PH7, "h8": H6.PH8}[var]
src = "/mnt/project-files/cadasm/g2/oml3d/gear_d3h5_cadskin/"; os.makedirs(out, exist_ok=True)
for f in os.listdir(src):
    if f.endswith((".stl", ".step")) and not f.startswith("MAINGEAR_FAIRING") and not f.startswith("G2_long"): shutil.copy(src+f, out)
mR, Xs = H6.build_mesh(g, 1, P); mL, _ = H6.build_mesh(g, -1, P)
mR.export(out+"/MAINGEAR_FAIRING_R.stl"); mL.export(out+"/MAINGEAR_FAIRING_L.stl"); print(var, "watertight", mR.is_watertight, mL.is_watertight, "x", mR.bounds[:, 0], "stations", len(Xs), "P", P)
