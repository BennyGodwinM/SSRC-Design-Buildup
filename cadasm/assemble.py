"""Collect parts, export STEP per part and the full assembly."""
import os, json
import cadquery as cq
from . import p_fuselage, p_aero, p_sys
from .ctx import ROOT

OUT = os.path.join(ROOT, "cadasm", "out")
COLORS = dict(FUS=(0.82, 0.84, 0.88), INL=(0.45, 0.55, 0.75), PRP=(0.85, 0.35, 0.2), WNG=(0.31, 0.55, 1.0), CAN=(0.17, 0.77, 0.66), FIN=(0.61, 0.53, 0.96), GER=(0.35, 0.35, 0.38), FUL=(0.96, 0.65, 0.14), AVN=(0.94, 0.4, 0.3))

def bom_rows():
    from ssrc.reve import load_E
    from ssrc.massprops import bom as B
    return B.build(load_E())

def all_parts(c, timing=None):
    import time
    parts = []
    for name, fn in (("fuselage", lambda: p_fuselage.build(c)), ("wing", lambda: p_aero.wing(c)), ("canard", lambda: p_aero.canard(c)), ("fins", lambda: p_aero.fins(c)),
                     ("gear", lambda: p_sys.gear(c)), ("wing root frames", lambda: p_sys.wing_root_frames(c)), ("avionics", lambda: p_sys.avionics(c))):
        t = time.time(); parts += fn()
        if timing is not None: timing[name] = round(time.time()-t, 1)
    # design intent: foam is pocketed for the wing servos
    servos = [p for p in parts if p.pid.startswith(("AVN-SVI", "AVN-SVO"))]
    for p in parts:
        if p.pid.startswith(("WNG-141", "WNG-241")):
            for sv in servos:
                if (p.pid[4] == "1") == (sv.pid[-1] == "R"): p.shape = p.shape.cut(sv.shape)
    shafts = {p.pid[4]: p for p in parts if p.pid.startswith("CAN-") and p.pid.endswith("03")}
    for p in parts:
        if p.pid.startswith("CAN-") and p.pid.endswith("02") and p.pid[4] in shafts: p.shape = p.shape.cut(shafts[p.pid[4]].shape)
    from . import cots; cots.annotate(parts)
    ids = [p.pid for p in parts]; assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    return parts

def export_step(parts, outdir=None):
    d = os.path.join(outdir or OUT, "step"); os.makedirs(d, exist_ok=True)
    asm = cq.Assembly(name="SSRC1_RevE_airframe")
    for p in parts:
        cq.exporters.export(p.shape, os.path.join(d, "%s.step" % p.pid))
        asm.add(p.shape, name="%s %s" % (p.pid, p.name), color=cq.Color(*COLORS.get(p.group, (0.5, 0.5, 0.5))))
    asm.save(os.path.join(d, "SSRC1_RevE_assembly.step"))
    return d
