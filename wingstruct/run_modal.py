"""Modal analysis (root clamped, free elevon on servo spring). python3 -m wingstruct.run_modal"""
import os, re, json, numpy as np
from .geometry import WingGeom, HERE
from .fem import WingFEM
def run(fem=None, tag="base", servo_scale=1.0):
    fem = fem or WingFEM(); fem.masses(); d = os.path.join(HERE, "fea", tag); os.makedirs(d, exist_ok=True)
    p = fem.write(os.path.join(d, "modal.inp"), mode="modal", nfreq=10, extra_mass=(fem.fin_masses() if fem.g.slot else None)); fem.run(p)
    txt = open(os.path.join(d, "modal.dat")).read(); fr = []
    m = re.search(r"E I G E N V A L U E   O U T P U T(.*?)(P A R T|\Z)", txt, re.S)
    for l in m.group(1).splitlines():
        t = l.split()
        if len(t) == 5 and t[0].isdigit(): fr.append(float(t[3]))
    modes = []; cur = None
    for l in txt.splitlines():
        if "displacements (vx,vy,vz)" in l: cur = {}; modes.append(cur); continue
        t = l.split()
        if cur is not None and len(t) == 4:
            try: cur[int(t[0])] = [float(x) for x in t[1:]]
            except ValueError: pass
    if tag == "base": json.dump([{str(k): v for k, v in mm.items()} for mm in modes[:6]], open(os.path.join(HERE, "out", "modal_modes.json"), "w"))
    return dict(freq_Hz=fr, mass_kg_exposed_half=float(sum(fem.node_mass.values())))

def classify():
    """Modes with the servo at nominal stiffness and 100x: elevon-on-servo mode moves, wing modes do not."""
    out = {}
    for sc in (1.0, 100.0):
        f = WingFEM(); f.servo_scale = sc; out[sc] = run(f, tag="modal_servo%g" % sc)["freq_Hz"]
    return out
if __name__ == "__main__":
    r = run(); print(r); json.dump(r, open(os.path.join(HERE, "out", "modal_raw.json"), "w"), indent=1)
