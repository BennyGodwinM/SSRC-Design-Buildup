"""Rev F.1 CFD geometry = Rev E tip-fin canard-delta builder (revE_sweep/geom.py) + external items (all sizes ASSUMED from the
workstream notes; see EXTERNALS below).  Bodies are the inlet-subtracted equivalent body, so each protrusion is built from the
equivalent-body surface out to (OML radius + proud height): frontal area equals the real item, the pedestal fills the gap.
Body axes: x aft, y right, z up, nose at x=0.
  pod      belly avionics pod x 0.40-0.92, 70 mm wide, 24 mm proud (x 0.40-0.62) then 15 mm (x 0.62-0.92)   [avionics_f/PACKAGING.md, PR #78]
  fpv      dorsal FPV fairing x 0.98-1.22, 50 mm wide, 25 mm proud                                          [ASSUMED size; camera x 0.95, PR #78]
  gear     main-gear blisters on the fuselage flanks, x 1.58-1.88, 45 mm proud of the flank, x 1.45-1.95, z -0.065..+0.02 [ASSUMED from 82.5 mm wheel, xm 1.72 m, PR #81]
  chute    F.2 tail chute canister, dorsal x 2.15-2.40, 60 mm wide, 30 mm proud (ASSUMED)
  nose     nose-gear bay blister, belly x 0.04-0.34, 40 mm wide, 20 mm proud                                [ASSUMED, PR #81 bay 0.04-0.34]
"""
import os, sys, json, math, numpy as np, cadquery as cq
from common import ROOT, geom
from ssrc.design import Design
from ssrc.aero import Aero

EXT = dict(   # v2 (2026-12-22 08:00Z): streamlined fairings (ramp length >= 4-5 x height). v1 had 1.3:1 blunt blister ramps and added +1,700 N at M1.1.
    pod=dict(x0=0.40, x1=0.92, w=0.070, ramp_f=0.10, ramp_a=0.12),
    fpv=dict(x0=0.98, x1=1.22, w=0.050, h=0.025, ramp_f=0.09, ramp_a=0.10),
    gear=dict(x0=1.45, x1=1.95, proud=0.045, z0=-0.065, z1=0.020, ramp_f=0.22, ramp_a=0.20),
    chute=dict(x0=2.15, x1=2.40, w=0.060, h=0.030, ramp_f=0.08, ramp_a=0.10),   # ASSUMED dorsal chute canister (F.2, 0.4 m2 chute)
    nose=dict(x0=0.04, x1=0.34, w=0.040, h=0.020, ramp_f=0.10, ramp_a=0.12),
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
            xs = [0.40, 0.50, 0.62, 0.70, 0.80, 0.92]; hs = [0.0, 0.024, 0.024, 0.015, 0.015, 0.0]   # FC stack (24 mm) then packs (15 mm); ramps 100 / 120 mm
            solid = _prof_box(xs, hs, e["w"], True, r_eq, r_oml)
        elif it in ("fpv", "nose", "chute"):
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
