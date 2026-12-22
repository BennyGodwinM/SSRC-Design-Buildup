"""Rev E CFD geometry with control-surface deflections (closed solids, body axes: x aft, y right, z up, nose at x = 0).

Sign conventions (all recorded in the database):
  canard  d_c  : all-moving, pivot at 30 % root chord, + = trailing edge down (incidence up -> more lift on the canard)
  elevon  d_e  : both wing elevons, 25 % chord, outboard 60 % of the semi-span, + = trailing edge down (symmetric)
  aileron d_a  : same surfaces, right TE down / left TE up for d_a > 0
  rudder  d_r  : 30 % chord, fin height 0.15..1.0 of the semi-span, + = trailing edge to the right (+y)
Usage: python3 geom.py <out.stl> [canard=10] [elevon=10] [aileron=10] [rudder=10]
"""
import sys, os, math, json, numpy as np, cadquery as cq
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


TIP = dict(y=0.22135943621178655, up_h=0.27796753097668625, dn_h=0.14, cr=0.2393269229172887, ct=0.09573076916691547,
           sweep_deg=27.320571610636733, dn_sweep_deg=45.72650276456645, x_le=2.424482739859418, tc=0.045, cf=0.32)   # params/tipfins.json (PR #40)


VARIANT = {}
TIP_DX = 0.0


def _tipfin(side, up, rudder):
    t = TIP; h = t["up_h"] if up else t["dn_h"]
    sf = dict(cr=t["cr"], ct=t["ct"], semi=h, tc=t["tc"], x_le=t["x_le"] + TIP_DX, sweep_le=math.radians(t["sweep_deg"] if up else t["dn_sweep_deg"]))
    if VARIANT:
        f = [q for q in VARIANT["fins"] if q["role"] == ("up" if up else "down")][0]
        h = f["height_m"]; sf = dict(cr=f["root_chord_m"], ct=f["tip_chord_m"], semi=h, tc=t["tc"] if not VARIANT.get("tc") else VARIANT["tc"], x_le=f["x_le_root_m"] + TIP_DX, sweep_le=math.radians(f["sweep_le_deg"]))
    fin = surface_solid(sf, 0, vertical=True)
    if abs(rudder) > 1e-9:
        tanle = math.tan(sf["sweep_le"])
        chord = lambda z: sf["cr"] + (sf["ct"] - sf["cr"]) * z / h
        xte = lambda z: sf["x_le"] + tanle * z + chord(z)
        hinge = lambda z: xte(z) - t["cf"] * chord(z)
        za, zb = 0.12 * h, 1.02 * h
        pr = cq.Workplane("XZ").polyline([(hinge(za), za), (xte(za) + 0.05, za), (xte(zb) + 0.05, zb), (hinge(zb), zb)]).close().extrude(0.06, both=True)
        rud = fin.intersect(pr); fin = fin.cut(pr)
        fin = fin.union(_rot(rud, (hinge(za), 0, za), (hinge(zb), 0, zb), rudder))
    if not up: fin = fin.mirror("XY")
    return fin.translate((0, side * t["y"], 0))


def build(canard=0.0, elevon=0.0, aileron=0.0, rudder=0.0, out=None, canard_off=False, tipfins=False, tipfin_tc=None, tipvar=None, params=None, tip_dx=0.0, wing_frac=None, canard_area=None, elevon_cf=None, elevon_span=None):
    global TIP_DX, ELEVON_CF, ELEVON_Y0
    TIP_DX = tip_dx
    if elevon_cf: ELEVON_CF = elevon_cf
    if elevon_span: ELEVON_Y0 = 1.0 - elevon_span
    if tipfin_tc: TIP["tc"] = tipfin_tc
    if tipvar:
        VARIANT.clear(); VARIANT["fins"] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tipfins_variants.json")))[tipvar]; VARIANT["tc"] = tipfin_tc or VARIANT["fins"][0]["tc"]
    if params:
        P = json.load(open(params))
        if wing_frac is not None: P['wing']['x_le_root_frac'] = wing_frac
        if canard_area is not None: P['layout']['canard']['area'] = canard_area
    else:
        P = load_E()
    d = Design(P); A = Aero(d); can = canard_surface(P); w = d.wing; vt = d.vtail
    body = _body(d, A)
    # ---- wing with elevons
    wing = surface_solid(w, 0)
    de_r, de_l = elevon + aileron, elevon - aileron
    if abs(de_r) + abs(de_l) > 0:
        semi = w["semi"]; tanle = math.tan(w["sweep_le"])
        def xle(y): return w["x_le"] + tanle * y
        def chord(y): return w["cr"] + (w["ct"] - w["cr"]) * y / semi
        def xte(y): return xle(y) + chord(y)
        def hinge(y): return xte(y) - ELEVON_CF * chord(y)
        big = 0.06
        spans = [(ELEVON_Y0 * semi, 1.02 * semi)] if not tipfins else [(ELEVON_Y0 * semi, TIP["y"] - 0.012), (TIP["y"] + 0.012, 1.02 * semi)]
        for sgn, dd in ((+1, de_r), (-1, de_l)):
          for ya, yb in spans:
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
    if tipfins: fin = None
    elif abs(rudder) > 1e-9:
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
    u = body.union(wing)
    if tipfins:
        for side in (-1, 1):
            for up in (True, False): u = u.union(_tipfin(side, up, rudder))
    else: u = u.union(fin)
    if not canard_off: u = u.union(cn)
    if out:
        cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12)
        # per-surface STLs (undeflected) for distance refinement of the fine mesh
        for n, sf, v in (("wing", w, False), ("htail", can, False), ("vtail", vt, True)):
            cq.exporters.export(surface_solid(sf, 0, vertical=v), out.replace(".stl", f"_{n}.stl"), tolerance=0.0006, angularTolerance=0.08)
    return u


if __name__ == "__main__":
    kw = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:]}
    for k in ('canard_off','tipfins'):
        if k in kw: kw[k] = bool(kw[k])
    build(out=sys.argv[1], **kw)
