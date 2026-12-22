"""Rev F.1 CFD geometry = Rev E tip-fin canard-delta builder (revE_sweep/geom.py) + external items (all sizes ASSUMED from the
workstream notes; see EXTERNALS below).  Bodies are the inlet-subtracted equivalent body, so each protrusion is built from the
equivalent-body surface out to (OML radius + proud height): frontal area equals the real item, the pedestal fills the gap.
Body axes: x aft, y right, z up, nose at x=0.
  pod      belly avionics pod x 0.40-0.92, 70 mm wide, 24 mm proud (x 0.40-0.62) then 15 mm (x 0.62-0.92)   [avionics_f/PACKAGING.md, PR #78]
  fpv      dorsal FPV fairing x 0.98-1.22, 50 mm wide, 25 mm proud                                          [ASSUMED size; camera x 0.95, PR #78]
  gear     main-gear blisters on the fuselage flanks, x 1.58-1.88, 55 mm proud of the flank, z -0.07..+0.02 [ASSUMED from 82.5 mm wheel, xm 1.72 m, PR #81]
  nose     nose-gear bay blister, belly x 0.04-0.34, 40 mm wide, 20 mm proud                                [ASSUMED, PR #81 bay 0.04-0.34]
"""
import os, sys, json, math, numpy as np, cadquery as cq
from common import ROOT, geom
from ssrc.design import Design
from ssrc.aero import Aero

EXT = dict(
    pod=dict(x0=0.40, x1=0.92, w=0.070, segs=[(0.40, 0.62, 0.024), (0.62, 0.92, 0.015)], ramp_f=0.06, ramp_a=0.10),
    fpv=dict(x0=0.98, x1=1.22, w=0.050, h=0.025, ramp_f=0.05, ramp_a=0.09),
    gear=dict(x0=1.58, x1=1.88, proud=0.055, z0=-0.07, z1=0.02, ramp_f=0.07, ramp_a=0.07),
    nose=dict(x0=0.04, x1=0.34, w=0.040, h=0.020, ramp_f=0.04, ramp_a=0.06),
)


def _prof_box(xs, hs, w, below, r_in, r_out_fn):
    """Profile (x, z) polygon extruded +-w/2 in y. hs = proud height at xs; below=True puts it on the belly (z<0)."""
    s = -1.0 if below else 1.0
    top = [(x, s * (r_out_fn(x) + h)) for x, h in zip(xs, hs)]
    bot = [(x, s * (r_in(x) - 0.004)) for x in xs[::-1]]
    return cq.Workplane("XZ").polyline(top + bot).close().extrude(w / 2, both=True)


def build(params_path, out, items=("pod", "fpv", "gear", "nose"), **kw):
    P = json.load(open(params_path)); d = Design(P); A = Aero(d)
    r_eq = lambda x: float(np.sqrt(max(np.interp(x, d.x, np.asarray(A.S_net_closed)) / np.pi, 1e-6)))
    r_oml = lambda x: float(np.interp(x, d.x, d.r))
    u = geom.build(params=params_path, tipfins=True, tipvar="b_aft60", tipfin_tc=0.030, tip_dx=_tipdx(params_path), **kw)
    for it in items:
        e = EXT[it]
        if it == "pod":
            xs = [0.40, 0.46, 0.62, 0.68, 0.82, 0.92]; hs = [0.0, 0.024, 0.024, 0.015, 0.015, 0.0]   # FC stack then packs; ramps 60 mm / 100 mm
            solid = _prof_box(xs, hs, e["w"], True, r_eq, r_oml)
        elif it in ("fpv", "nose"):
            xs = [e["x0"], e["x0"] + e["ramp_f"], e["x1"] - e["ramp_a"], e["x1"]]; hs = [0, e["h"], e["h"], 0]
            solid = _prof_box(xs, hs, e["w"], it == "nose", r_eq, r_oml)
        elif it == "gear":
            solid = None
            xs = [e["x0"], e["x0"] + e["ramp_f"], e["x1"] - e["ramp_a"], e["x1"]]
            for sgn in (-1, 1):
                pts = [(x, sgn * (r_eq(x) - 0.004)) for x in xs] + [(x, sgn * (r_oml(x) + h)) for x, h in zip(xs[::-1], [0, e["proud"], e["proud"], 0][::-1])]
                pts = [(x, sgn * (r_eq(x) - 0.004)) for x in xs] + [(x, sgn * (r_oml(x) + h)) for x, h in zip(xs[::-1], [0, e["proud"], e["proud"], 0][::-1])]
                b = cq.Workplane("XY").workplane(offset=e["z0"]).polyline(pts).close().extrude(e["z1"] - e["z0"])
                solid = b if solid is None else solid.union(b)
        u = u.union(solid)
    cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12)
    return out


def _tipdx(params_path):
    from common import tip_dx
    return tip_dx(params_path)

if __name__ == "__main__":
    import argparse; ap = argparse.ArgumentParser(); ap.add_argument("params"); ap.add_argument("out"); ap.add_argument("--items", default="pod,fpv,gear,nose"); a = ap.parse_args()
    print(build(a.params, a.out, tuple(i for i in a.items.split(",") if i)))
