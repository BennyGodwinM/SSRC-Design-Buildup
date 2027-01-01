"""rc8 unlock lanyard, crank and over-centre stop for the folding brace (PR 154 first-order: crank radius 12 mm, stroke 5 mm, about 15 N). Units mm.
Geometry (ASSUMED: the servo MG-105 is a 40 x 36 x 12 housing envelope, no output-shaft geometry exists): horn disc r 12 x 1.5 on the housing broad face nearest the elbow, crank pin r 1.0 at 12 mm radius toward E;
cord 0.8 mm Dyneema from the crank pin to a 3 mm eyelet tab on link 1 at the elbow, drawn in the EXTENDED (locked) pose f = 0, where the unlock happens; stop = 4 x 3 x 2 mm Ti block on the elbow fork bridge at the over-centre limit.
Findings computed here: cord length |E-C| versus leg travel (it is NOT 5 mm), straight-line clearance to body, wing, fixed hardware.
usage: SSRC_REV=G2E G3_DIR=gear_rc8 PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.lanyard"""
import os, json, numpy as np, cadquery as cq, trimesh, manifold3d as m3
from .. import shell as S, brace as B
from ..meshutil import *
from . import brace3 as C
from .brace3_export import V, cylx, fuse, OUTB
def main():
    dz = B.design(np.array(json.load(open("cadasm/g2/rc8/lock/brace3_design.json"))["x"])); ax = C.fit_axes(dz)
    hs = cq.importers.importStep(os.path.join(S.OUT, "mech", "MG-105.step")).val()
    vs, tr = hs.tessellate(0.05, 0.2); hm = trimesh.Trimesh(np.array([[v.x, v.y, v.z] for v in vs]), np.array(tr)); ctr = hm.centroid
    w, vec = np.linalg.eigh(np.cov((hm.vertices-ctr).T)); nax = vec[:, 0]                         # thinnest principal axis = output axis normal (ASSUMED)
    res = dict(housing_centroid=ctr.round(1).tolist(), horn_axis=nax.round(3).tolist(), travel=[])
    out = {}
    for f in (0, 0.25, 0.5, 0.75, 1.0):
        F = C.frames(dz, f, ax); res["travel"].append(dict(f=f, E=F["E"].round(1).tolist()))
    F0 = C.frames(dz, 0.0, ax); E0 = F0["E"]; x1 = F0["x1"]
    # horn on the broad face nearest E
    face = ctr+nax*(0.5*np.ptp(hm.vertices@nax))*np.sign(nax@(E0-ctr)); dirE = E0-face; dirE = dirE-(dirE@nax)*nax; dirE /= np.linalg.norm(dirE)
    pin = face+12.0*dirE+nax*np.sign(nax@(E0-ctr))*1.5
    horn = cq.Solid.makeCylinder(12.0, 1.5, V(face), V(nax*np.sign(nax@(E0-ctr)))); crankpin = cq.Solid.makeCylinder(1.0, 4.0, V(pin-nax*np.sign(nax@(E0-ctr))*1.5), V(nax*np.sign(nax@(E0-ctr))))
    tab = E0+C.unit(np.cross(x1, F0["aE"]))*6.0
    L = float(np.linalg.norm(tab-pin)); cord = cq.Solid.makeCylinder(0.4, L, V(pin), V(C.unit(tab-pin)))
    eye = cq.Solid.makeCylinder(2.0, 1.0, V(tab-F0["aE"]*0.5), V(F0["aE"])).cut(cq.Solid.makeCylinder(0.6, 1.0, V(tab-F0["aE"]*0.5), V(F0["aE"])))
    stop = cq.Solid.makeBox(4.0, 3.0, 2.0).translate(V(E0+C.unit(np.cross(x1, F0["aE"]))*4.0-np.array([2.0, 1.5, 1.0])))
    parts = dict(crank=fuse(horn, crankpin), cord=cord, tab=eye, stop=stop)
    # straight-line clearance of the cord (sleeve r 1.0) to body/wing/fixed hardware in the extended pose
    R = S.run("R", with_ribs=False); body, wing = R["body"], R["wing"]; Hs = S.hw_meshes("R")
    cm = S.cyl_between(pin, tab, 1.0)
    res["cord_len_mm"] = round(L, 1); res["cord_len_vs_travel_mm"] = [round(float(np.linalg.norm(np.array(t["E"])+C.unit(np.cross(x1, F0["aE"]))*0 - pin)), 1) for t in res["travel"]]
    res["cord_vs_body_mm3"] = round((cm ^ body).volume(), 3); res["cord_vs_wing_mm3"] = round((cm ^ wing).volume(), 3)
    res["cord_vs_servo_mm3"] = round((cm ^ to_man(Hs["MG-105"])).volume(), 3); res["cord_vs_pedestal_mm3"] = round((cm ^ to_man(Hs["MG-119"])).volume(), 3)
    res["cord_vs_saddle_mm3"] = round((cm ^ to_man(Hs["MG-110"])).volume(), 3)
    # the same cord end-to-end length at the other leg poses (fixed crank pin, elbow moving)
    res["take_up_mm"] = round(max(res["cord_len_vs_travel_mm"])-min(res["cord_len_vs_travel_mm"]), 1)
    F1 = C.frames(dz, 1.0, ax); E1 = F1["E"]; u1 = C.unit(np.cross(F1["x1"], F1["aE"]))
    tab1 = E1+u1*6.0; eye1 = cq.Solid.makeCylinder(2.0, 1.0, V(tab1-F1["aE"]*0.5), V(F1["aE"])).cut(cq.Solid.makeCylinder(0.6, 1.0, V(tab1-F1["aE"]*0.5), V(F1["aE"])))
    stop1 = cq.Solid.makeBox(4.0, 3.0, 2.0).translate(V(E1+u1*4.0-np.array([2.0, 1.5, 1.0])))
    for nm, sh in (("BRC-405_stowed_R.step", eye1), ("BRC-404_stowed_R.step", stop1)): cq.exporters.export(cq.Workplane("XY").add(sh), os.path.join(OUTB, nm))
    for k, s in parts.items():
        cq.exporters.export(cq.Workplane("XY").add(s), os.path.join(OUTB, "BRC-40%s_R.step" % {"crank": "3", "cord": "2", "tab": "5", "stop": "4"}[k])); res.setdefault("vol_mm3", {})[k] = round(s.Volume(), 2)
    json.dump(res, open(os.path.join(OUTB, "lanyard.json"), "w"), indent=1); print(json.dumps(res, indent=1))
if __name__ == "__main__": main()
