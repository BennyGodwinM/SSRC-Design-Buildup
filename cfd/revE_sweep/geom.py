"""Rev E CFD geometry with control-surface deflections (closed solids, body axes: x aft, y right, z up, nose at x = 0).

Sign conventions (all recorded in the database):
  canard  d_c  : all-moving, pivot at 30 % root chord, + = trailing edge down (incidence up -> more lift on the canard)
  elevon  d_e  : both wing elevons, 25 % chord, outboard 60 % of the semi-span, + = trailing edge down (symmetric)
  aileron d_a  : same surfaces, right TE down / left TE up for d_a > 0
  rudder  d_r  : 30 % chord, fin height 0.15..1.0 of the semi-span, + = trailing edge to the right (+y)
Usage: python3 geom.py <out.stl> [canard=10] [elevon=10] [aileron=10] [rudder=10]
"""
import sys, os, math, numpy as np, cadquery as cq
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
from ssrc.reve import load_E, canard_surface
from ssrc.design import Design
from ssrc.aero import Aero
from ssrc.export_cad import surface_solid

ELEVON_CF, ELEVON_Y0 = 0.25, 0.40
RUDDER_CF, RUDDER_Z0 = 0.30, 0.15
CANARD_PIVOT = 0.30


def _body(d, A, nst=120):
    xs = np.linspace(0.0, d.L - 0.004, nst)
    r = np.maximum(np.sqrt(np.maximum(np.interp(xs, d.x, np.asarray(A.S_net_closed)) / np.pi, 0)), 0.0035)
    return cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(float(rr), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)) for x, rr in zip(xs, r)], True))


def _prism(pts_xy, z0, z1):
    w = cq.Workplane("XY").workplane(offset=z0).polyline(pts_xy).close().extrude(z1 - z0)
    return w


def _rot(wp, p0, p1, deg):
    return wp.rotate(cq.Vector(*p0).toTuple(), cq.Vector(*p1).toTuple(), deg)


def build(canard=0.0, elevon=0.0, aileron=0.0, rudder=0.0, out=None, canard_off=False):
    P = load_E(); d = Design(P); A = Aero(d); can = canard_surface(P); w = d.wing; vt = d.vtail
    body = _body(d, A)
    # ---- wing with elevons
    wing = surface_solid(w, 0)
    de_r, de_l = elevon + aileron, elevon - aileron
    if abs(de_r) + abs(de_l) > 0:
        semi = w["semi"]; tanle = math.tan(w["sweep_le"])
        def xle(y): return w["x_le"] + tanle * y
        def chord(y): return w["cr"] + (w["ct"] - w["cr"]) * y / semi
        def xte(y): return xle(y) + chord(y)
        ya, yb = ELEVON_Y0 * semi, 1.02 * semi
        def hinge(y): return xte(y) - ELEVON_CF * chord(y)
        big = 0.06
        for sgn, dd in ((+1, de_r), (-1, de_l)):
            poly = [(hinge(ya), sgn * ya), (xte(ya) + 0.05, sgn * ya), (xte(yb) + 0.05, sgn * yb), (hinge(yb), sgn * yb)]
            pr = _prism(poly, -big, big)
            flap = wing.intersect(pr)
            wing = wing.cut(pr)
            if abs(dd) > 1e-9:
                p0 = (hinge(ya), sgn * ya, 0); p1 = (hinge(yb), sgn * yb, 0)
                if sgn < 0: p0, p1 = p1, p0        # axis always points toward +y so + = TE down on both sides
                flap = _rot(flap, p0, p1, dd)
            wing = wing.union(flap)
    # ---- fin with rudder
    fin = surface_solid(vt, 0, vertical=True)
    if abs(rudder) > 1e-9:
        semi = vt["semi"]; tanle = math.tan(vt["sweep_le"])
        def xle(z): return vt["x_le"] + tanle * z
        def chord(z): return vt["cr"] + (vt["ct"] - vt["cr"]) * z / semi
        def xte(z): return xle(z) + chord(z)
        def hinge(z): return xte(z) - RUDDER_CF * chord(z)
        za, zb = RUDDER_Z0 * semi, 1.02 * semi
        pr = cq.Workplane("XZ").polyline([(hinge(za), za), (xte(za) + 0.05, za), (xte(zb) + 0.05, zb), (hinge(zb), zb)]).close().extrude(0.06, both=True)
        rud = fin.intersect(pr); fin = fin.cut(pr)
        rud = _rot(rud, (hinge(za), 0, za), (hinge(zb), 0, zb), rudder)   # axis points +z: + = TE toward +y
        fin = fin.union(rud)
    # ---- canard (all moving)
    cn = surface_solid(can, 0)
    if abs(canard) > 1e-9:
        xp = can["x_le"] + CANARD_PIVOT * can["cr"]
        cn = _rot(cn, (xp, 0, 0), (xp, 1, 0), canard)
    u = body.union(wing).union(fin)
    if not canard_off: u = u.union(cn)
    if out:
        cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12)
        # per-surface STLs (undeflected) for distance refinement of the fine mesh
        for n, sf, v in (("wing", w, False), ("htail", can, False), ("vtail", vt, True)):
            cq.exporters.export(surface_solid(sf, 0, vertical=v), out.replace(".stl", f"_{n}.stl"), tolerance=0.0006, angularTolerance=0.08)
    return u


if __name__ == "__main__":
    kw = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:]}
    if 'canard_off' in kw: kw['canard_off'] = bool(kw['canard_off'])
    build(out=sys.argv[1], **kw)
