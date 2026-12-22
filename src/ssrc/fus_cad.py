"""Parametric fuselage structure CAD (CadQuery): shells per zone (revolved from design.r profile), ring frames, Ti mount rings, longerons, hatch cut-outs, lip ring.
Parameters come from params/ssrc1_revE.json (geometry) and fus_size.DESIGN (structure). Writes fuselage/cad/*.step and fuselage/data/fus_design.json (FreeCAD-macro input).
python3 -m ssrc.fus_cad"""
import os, json, numpy as np
import cadquery as cq
from .fus_core import FusGeom, OUT, MAT
from .fus_size import DESIGN, PLY
CAD = os.path.join(os.path.dirname(OUT), "cad"); os.makedirs(CAD, exist_ok=True)

def shell_zone(G, d, n=24):
    t = d.get("t_metal", d["plies"]*PLY); xs = np.linspace(d["x0"], d["x1"], n); r = np.array([float(G.rad(x)) for x in xs])
    pts = [(x, ri) for x, ri in zip(xs, r)]+[(x, ri-t) for x, ri in zip(xs[::-1], r[::-1])]
    return cq.Workplane("XY").polyline(pts).close().revolve(360, (0, 0, 0), (1, 0, 0))

def ring(x, r_out, h, w, t=None):
    wp = cq.Workplane("YZ").workplane(offset=x).circle(r_out).circle(r_out-h).extrude(w)
    return wp

def build():
    G = FusGeom(); parts = {}; info = {}
    for z, d in DESIGN.items():
        s = shell_zone(G, d)
        if z.startswith("Z2"):   # avionics belly hatch 0.25 x 0.09 m at x 0.35-0.60 (bottom, z<0)
            cut = cq.Workplane("XY").box(0.25, 0.09, 0.2, centered=(False, True, False)).translate((0.36, 0, -0.2)); s = s.cut(cut)
        if z.startswith("Z4"):   # two side access hatches 0.30 x 0.08 each side at x 2.0-2.3 (y = +/- r)
            for sgn in (1, -1): s = s.cut(cq.Workplane("XY").box(0.30, 0.2, 0.08, centered=(False, False, True)).translate((2.0, 0.0 if sgn > 0 else -0.2, 0)))
        parts[z] = s
        fr = []
        w, h, t, m = d["fr"]
        for x in np.arange(d["x0"], d["x1"]-1e-6, d["pitch"]):
            if x > 1e-6: fr.append(ring(float(x), float(G.rad(x))-(d.get("t_metal", d["plies"]*PLY)), h, w)); 
        info[z] = dict(frames=len(fr))
        for i, f in enumerate(fr): parts[f"{z} frame{i}"] = f
    e = G.eng
    for k, off in enumerate((0.10, 0.40)): parts[f"MR{k+1} Ti mount ring"] = ring(e["x0"]+off, float(G.rad(e["x0"]+off))-0.0005, 0.012, 0.008)
    # lip ring Al7075 at the nose (0-0.15)
    r0 = lambda x: float(G.rad(x)); parts["lip ring Al7075"] = cq.Workplane("XY").polyline([(0, r0(0)), (0.15, r0(0.15)), (0.15, r0(0.15)-0.0015), (0, r0(0)-0.001)]).close().revolve(360, (0, 0, 0), (1, 0, 0))
    # longerons: 4 caps 8x2 mm along hatch zones
    for nm, (x0, x1, th) in {"avionics longeron A": (0.30, 0.65, 25), "avionics longeron B": (0.30, 0.65, -25), "engine longeron A": (1.95, 2.40, 70), "engine longeron B": (1.95, 2.40, -70)}.items():
        r = float(G.rad(0.5*(x0+x1))); parts[nm] = cq.Workplane("XY").box(x1-x0, 0.008, 0.002, centered=(False, True, True)).translate((x0, r*np.sin(np.radians(th))*0.0, -(r-0.002) if "avionics" in nm else (r-0.002)))
    asm = cq.Assembly(name="SSRC1_fuselage_structure")
    for k, v in parts.items(): asm.add(v, name=k)
    asm.save(os.path.join(CAD, "ssrc1_fuselage_structure.step"))
    for z in DESIGN: cq.exporters.export(parts[z], os.path.join(CAD, z.split()[0]+"_shell.step"))
    vol = {k: float(v.val().Volume()) for k, v in parts.items() if hasattr(v.val(), "Volume")}
    json.dump(dict(zones={z: {k: v for k, v in d.items()} for z, d in DESIGN.items()}, engine=G.eng, length=G.L, n_parts=len(parts), volumes_m3=vol, frames=info), open(os.path.join(OUT, "fus_design.json"), "w"), indent=1, default=float)
    print("parts", len(parts), "frames", info)
    return parts
if __name__ == "__main__": build()
