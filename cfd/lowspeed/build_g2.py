"""Fuse the G.2 'long' OML bodies (mm, STEP in /mnt/project-files/cadasm/g2/oml3d/long) into one closed STL in metres for CFD.
python3 build_g2.py <out.stl> [wing_shift_mm=0]   Wing panels and upper fins move together by wing_shift (fins re-seated on the wing). Chute blister option A excluded."""
import sys, os, cadquery as cq, pyvista as pv, numpy as np
SRC = os.environ.get("G2_SRC", "/mnt/project-files/cadasm/g2/oml3d/long"); out = sys.argv[1]; dx = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
names = ["BODY_OML", "SPINE", "NOSEGEAR_POCKET", "MAINGEAR_FAIRING_L", "MAINGEAR_FAIRING_R", "WING_L", "WING_R", "CANARD_L", "CANARD_R", "UPFIN_L", "UPFIN_R"]
if len(sys.argv) > 3 and sys.argv[3] == "core": names = ["BODY_OML", "WING_L", "WING_R", "CANARD_L", "CANARD_R", "UPFIN_L", "UPFIN_R"]   # no spine, nose pocket or gear fairings
core = ["BODY_OML", "WING_L", "WING_R", "CANARD_L", "CANARD_R", "UPFIN_L", "UPFIN_R"]
if len(sys.argv) > 3 and sys.argv[3] == "fair": names = core + ["MAINGEAR_FAIRING_L", "MAINGEAR_FAIRING_R"]
if len(sys.argv) > 3 and sys.argv[3] == "spk": names = core + ["SPINE", "NOSEGEAR_POCKET"]
if os.path.exists(os.path.join(SRC, "MAINGEAR_FAIRING_C.step")): names = [("MAINGEAR_FAIRING_C" if n == "MAINGEAR_FAIRING_L" else n) for n in names if n != "MAINGEAR_FAIRING_R"]
moved = {"WING_L", "WING_R", "UPFIN_L", "UPFIN_R"}
u = None
for n in names:
    s = cq.importers.importStep(os.path.join(SRC, n + ".step")).val()
    if n in moved and dx: s = s.translate(cq.Vector(dx, 0, 0))
    u = s if u is None else u.fuse(s)
    print(n, "volume cm3 %.0f" % (u.Volume() / 1e3), flush=True)
u = u.clean()
tmp = out + ".mm.stl"; cq.exporters.export(cq.Workplane("XY").add(u), tmp, tolerance=0.5, angularTolerance=0.12)
m = pv.read(tmp); m.points = np.asarray(m.points) * 1e-3; m.save(out, binary=False); os.remove(tmp)
m = pv.read(out); print("bounds m", [round(x, 3) for x in m.bounds], "cells", m.n_cells, "watertight", m.n_open_edges == 0)
