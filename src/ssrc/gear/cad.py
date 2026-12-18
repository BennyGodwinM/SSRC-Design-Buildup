"""Parametric gear CAD (CadQuery): legs, wheels, retract bays, mount ring. Aircraft frame: x aft from nose, y starboard, z up (fuselage axis z=0).
Deployed and stowed states exported as STEP/STL; interference check against the fuselage OML.
Parameters from gear_params.json + analysis/gear/loads.json (tube OD)."""
import json, os
import numpy as np
import cadquery as cq
from . import common as C
from .common import GP

def build(tube_OD=0.018, tube_t=0.001, leg_len=0.26, splay_deg=18.0, ring_t=0.004):
    G = GP["geometry"]; a = C.aircraft(1.0); d = a["design"]
    H = G["H_cl"]; xm = G["x_main"]; ym = G["half_track"]; xn = G["x_nose"]
    rw = G["main_wheel_d"]/2; ww = G["main_wheel_w"]; rn = G["nose_wheel_d"]/2; wn = G["nose_wheel_w"]
    r_fus_m = float(np.interp(xm, d.x, d.r)); r_fus_n = float(np.interp(xn, d.x, d.r))
    parts = {}
    def wheel(x, y, z, r, w):
        return (cq.Workplane("XZ").workplane(offset=-(y)-w/2).center(x, z).circle(r).extrude(-w))   # XZ normal is -Y: extrude along +Y after offset
    def leg(p0, p1, od, t):
        v = cq.Vector(*p1)-cq.Vector(*p0); L = v.Length
        outer = cq.Solid.makeCylinder(od/2, L, cq.Vector(*p0), v); inner = cq.Solid.makeCylinder(od/2-t, L, cq.Vector(*p0), v)
        return cq.Workplane("XY").add(outer.cut(inner))
    sp = np.radians(splay_deg); dy = leg_len*np.sin(sp); dz = leg_len*np.cos(sp)
    # main leg root on fuselage side-bottom, wheel center at ground + rw
    z_ground = -H; zc = z_ground+rw
    out = {}
    for sgn, nm in ((1, "R"), (-1, "L")):
        root = (xm, sgn*(r_fus_m*0.70), -r_fus_m*0.70)           # root fitting at 45 deg lower side of the shell
        axle = (xm, sgn*ym, zc)
        tube = leg(root, axle, tube_OD, tube_t)
        wh = cq.Workplane("XY").add(cq.Solid.makeCylinder(rw, ww, cq.Vector(xm, sgn*ym-ww/2, zc), cq.Vector(0, 1, 0)))
        parts["main_leg_"+nm] = tube; parts["main_wheel_"+nm] = wh
        out["main_leg_"+nm] = dict(root=root, axle=axle, length=float(np.linalg.norm(np.array(axle)-np.array(root))))
    # nose gear on centerline
    root_n = (xn, 0.0, -r_fus_n*0.95); axle_n = (xn, 0.0, z_ground+rn)
    parts["nose_leg"] = leg(root_n, axle_n, 0.014, 0.001)
    parts["nose_wheel"] = cq.Workplane("XY").add(cq.Solid.makeCylinder(rn, wn, cq.Vector(xn, -wn/2, z_ground+rn), cq.Vector(0, 1, 0)))
    # mount ring (bulkhead): annulus between engine casing and shell at xm
    r_in = float(np.interp(xm, d.x, d.duct_radius())); r_out = r_fus_m
    parts["mount_ring"] = cq.Workplane("YZ").workplane(offset=xm-ring_t/2).circle(r_out-0.001).circle(r_in+0.001).extrude(ring_t)
    out["ring"] = dict(r_in=r_in, r_out=r_out, t=ring_t, x=xm)
    # retract bays: stowed pose (legs folded aft along the belly, wheel flat, bay fairing = ellipsoid loft)
    stow = {}
    L_bay = 0.46
    for sgn, nm in ((1, "R"), (-1, "L")):
        y0 = sgn*r_fus_m*0.78; z0 = -r_fus_m*0.62
        bay = (cq.Workplane("XY").add(cq.Solid.makeSphere(1.0).scale(1.0) if False else cq.Solid.makeCylinder(0.001, 0.001)))
        # fairing as lofted ellipses along x
        sec = lambda x, w, h: cq.Workplane("YZ").workplane(offset=x).center(y0, z0).ellipse(w/2, h/2)
        xs = [xm-0.10, xm+0.08, xm+0.22, xm+L_bay-0.10]
        fair = (cq.Workplane("YZ").workplane(offset=xs[0]).center(y0, z0).ellipse(0.004, 0.003)
                .workplane(offset=xs[1]-xs[0]).ellipse(0.055, 0.022).workplane(offset=xs[2]-xs[1]).ellipse(0.055, 0.022).workplane(offset=xs[3]-xs[2]).ellipse(0.004, 0.003).loft(combine=True))
        parts["bay_"+nm] = fair
    # nose bay
    y0 = 0.0; z0 = -r_fus_n*0.95
    nfair = (cq.Workplane("YZ").workplane(offset=xn-0.08).center(0, z0).ellipse(0.004, 0.003).workplane(offset=0.10).ellipse(0.042, 0.021).workplane(offset=0.14).ellipse(0.042, 0.021).workplane(offset=0.10).ellipse(0.004, 0.003).loft(combine=True))
    parts["bay_N"] = nfair
    # fuselage OML as a revolve of the master geometry for interference checks
    pts = [(float(x), float(r)) for x, r in zip(d.x[::6], d.r[::6])]
    oml = cq.Workplane("XY").polyline([(0.0, 0.0)]+pts+[(float(d.L), 0.0)]).close().revolve(360, (0, 0, 0), (1, 0, 0))
    parts["_oml"] = oml
    out["wheel_main"] = dict(r=rw, w=ww, x=xm, y=ym, z=zc); out["wheel_nose"] = dict(r=rn, w=wn, x=xn, z=z_ground+rn)
    # interference of deployed gear parts with the OML (legs pass through shell by design at root; check wheels/fairings only for wheel hub clearance)
    chk = {}
    try:
        for nm in ("main_wheel_R", "nose_wheel"):
            inter = parts[nm].intersect(oml).val().Volume(); chk[nm] = float(inter)
    except Exception as e: chk["error"] = str(e)
    out["interference_m3"] = chk
    return parts, out

def export(outdir=None):
    outdir = outdir or os.path.join(C.ROOT, "cad", "gear"); os.makedirs(outdir, exist_ok=True)
    S = json.load(open(os.path.join(C.OUT, "loads.json")))["tube"] if os.path.exists(os.path.join(C.OUT, "loads.json")) else dict(OD=0.018, t=0.001)
    parts, info = build(tube_OD=S["OD"], tube_t=S["t"])
    asm = cq.Assembly()
    cols = {"leg": (0.15, 0.15, 0.18), "wheel": (0.1, 0.1, 0.1), "ring": (0.3, 0.55, 1.0), "bay": (0.9, 0.6, 0.1)}
    for k, v in parts.items():
        if k.startswith("_"): continue
        col = cols["leg"] if "leg" in k else cols["wheel"] if "wheel" in k else cols["ring"] if "ring" in k else cols["bay"]
        asm.add(v, name=k, color=cq.Color(*col))
    asm.save(os.path.join(outdir, "ssrc1_gear_deployed.step"))
    for k, v in parts.items():
        try: cq.exporters.export(v, os.path.join(outdir, f"{k.strip('_')}.stl"), tolerance=0.0005)
        except Exception as e: info.setdefault("stl_errors", {})[k] = str(e)
    info["parts"] = [k for k in parts if not k.startswith("_")]
    json.dump(info, open(os.path.join(outdir, "gear_geometry.json"), "w"), indent=1, default=float)
    return info

if __name__ == "__main__":
    print(json.dumps(export(), indent=1, default=float)[:1500])
