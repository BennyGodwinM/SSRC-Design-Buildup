"""Drag-cut experiment geometry (thread "Cut transonic drag with CFD experiments").  Hooked into ext_geom.build_cad via the items below.
Items (all on top of the CAD G.2 long skin, body axes: x aft, y right, z up, nose x = 0):
  dc_wing:<tc0>:<tc1>    CAD-equivalent wing (delta, straight TE at x 2.3173 m, root LE 1.6745 m, tip LE 2.2513 m at y 0.2828 m) with t/c from tc0 (root) to tc1 (tip)
  dc_canard:<tc0>:<tc1>  CAD-equivalent canard (root LE 0.555 m, TE 0.8317 m, tip LE 0.7197 m at y 0.1749 m)
  dc_fin:<tc0>:<tc1>[:sweep]  up fins (root LE 2.1746 m, cr 0.1427 m, tip chord 0.0573 m, h 0.2925 m, y 0.198 m); optional LE sweep, tip chord fixed
  dc_fillet:<R_mm>       constant-radius fillet between wing root and body, x 1.6745-2.3173 m, faded to zero over the last 40 mm at each end
The biconvex-parabolic section is the one used by ssrc.export_cad.surface_solid and by the CAD panels (checked: root thickness 25.6 mm = 4 % of 0.6428 m)."""
import math, numpy as np, cadquery as cq

WING = dict(x0=1.6745, cr=0.6428, xt=2.2513, ct=0.0660, semi=0.2828)
CANARD = dict(x0=0.555, cr=0.2767, xt=0.7197, ct=0.1120, semi=0.1749)
FIN = dict(x0=2.1746, cr=0.1427, ct=0.0573, semi=0.2925, y0=0.198)


def _wire(x, c, span, half_t, vertical, y0=0.0, n=17):
    xs = np.linspace(0, 1, n); half = 2 * half_t * c * xs * (1 - xs)       # half_t = t/c fraction (2*tc*c*xi*(1-xi) is the semi-thickness, as in surface_solid)
    if not vertical:
        up = [cq.Vector(x + c * a, span, h) for a, h in zip(xs, half)]; lo = [cq.Vector(x + c * a, span, -h) for a, h in zip(xs[::-1], half[::-1])][1:-1]
    else:
        up = [cq.Vector(x + c * a, y0 + h, span) for a, h in zip(xs, half)]; lo = [cq.Vector(x + c * a, y0 - h, span) for a, h in zip(xs[::-1], half[::-1])][1:-1]
    return cq.Wire.makePolygon(up + lo, close=True)


def _surf(S, tc0, tc1, vertical=False, sweep_deg=None, mirror=True, ysign=(1, -1)):
    """Ruled loft root->tip with t/c varying linearly in span; optional new LE sweep keeps root chord, height and tip chord (E1)."""
    xt = S["xt"] if sweep_deg is None else S["x0"] + S["semi"] * math.tan(math.radians(sweep_deg))
    w0 = _wire(S["x0"], S["cr"], 0.0, tc0, vertical, S.get("y0", 0.0)); w1 = _wire(xt, S["ct"], S["semi"], tc1, vertical, S.get("y0", 0.0))
    sol = cq.Workplane("XY").add(cq.Solid.makeLoft([w0, w1], True))
    if vertical:
        out = None
        for sg in ysign:
            f = sol.translate((0, 0, 0)) if sg > 0 else sol.mirror("XZ")
            out = f if out is None else out.union(f, clean=False)
        return out
    return sol.union(cq.Workplane("XY").add(sol.val().mirror("XZ")), clean=False) if mirror else sol


def fin_sweep_fix():
    """FIN tip LE for a given sweep: x0 + h tan(sweep); the present CAD fin has tip LE 2.2701 m, i.e. sweep atan(0.0955/0.2925) = 18.1 deg."""
    return math.degrees(math.atan((2.2701 - FIN["x0"]) / FIN["semi"]))


def wing_item(tc0, tc1): return _surf(dict(WING), tc0, tc1)
def canard_item(tc0, tc1): return _surf(dict(CANARD), tc0, tc1)
def fin_item(tc0, tc1, sweep=None, h=None, cr=None, ct=None):
    """Optional h (height), cr (root chord, TE kept at 2.3174 m) and ct (tip chord) for the shorter-fin variants."""
    S = dict(FIN); S["xt"] = 2.2701
    if h is not None: S["semi"] = h
    if cr is not None: S["x0"] = 2.3155 - cr; S["cr"] = cr
    if ct is not None: S["ct"] = ct
    return _fin_pair(S, tc0, tc1, sweep)


def _fin_pair(S, tc0, tc1, sweep):
    xt = S["xt"] if sweep is None else S["x0"] + S["semi"] * math.tan(math.radians(sweep)); out = None
    for sg in (1, -1):
        w0 = _wire(S["x0"], S["cr"], 0.0, tc0, True, sg * S["y0"]); w1 = _wire(xt, S["ct"], S["semi"], tc1, True, sg * S["y0"])
        f = cq.Workplane("XY").add(cq.Solid.makeLoft([w0, w1], True)); out = f if out is None else out.union(f, clean=False)
    return out


def fillet_item(R_mm, r_body, tc=0.04, nst=36, fade=0.040):
    """Wing-root fillet along the real junction curve: at station x the wing meets the body at y = r(x), where the local chord is c(y) = cr + (ct-cr) y/semi and LE(y) = x0 + (xt-x0) y/semi.
    Streamwise section: wall at y_w (body radius, taken vertical), wing semi-thickness h(x) from the biconvex section at that y; concave quarter-circle R between wall and wing face
    on both sides of the wing; R faded to zero over `fade` m at the LE and TE ends of the junction."""
    R0 = R_mm * 1e-3; W = WING; te = W["x0"] + W["cr"]
    le = lambda y: W["x0"] + (W["xt"] - W["x0"]) * y / W["semi"]; ch = lambda y: W["cr"] + (W["ct"] - W["cr"]) * y / W["semi"]
    xs_all = np.linspace(W["x0"], te, 400); xa = next(x for x in xs_all if x >= le(r_body(float(x))))   # first x where the body surface meets the wing LE
    xs = np.linspace(xa + 0.003, te - 0.003, nst); wires = []
    for x in xs:
        r = r_body(float(x)); c = ch(r); xi = min(max((x - le(r)) / c, 0.0), 1.0); h = 2 * tc * c * xi * (1 - xi)
        R = max(R0 * min(1.0, (x - xa) / fade, (te - x) / fade), 0.0008)
        h = max(h - 0.0006, 0.0004); zc = h + R; yw = math.sqrt(max(r * r - zc * zc, 1e-6)); yf = yw + R
        pts = [(yf + R * math.cos(math.pi + t * math.pi / 2), zc + R * math.sin(math.pi + t * math.pi / 2)) for t in np.linspace(0, 1, 9)]
        up = [(yw - 0.004, zc)] + pts; sec = up + [(y, -z) for y, z in up[::-1]]
        wires.append(cq.Wire.makePolygon([cq.Vector(float(x), float(y), float(z)) for y, z in sec], close=True))
    right = cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))
    return right.union(cq.Workplane("XY").add(right.val().mirror("XZ")), clean=False)


def dorsal_item(sweep_deg=45.0, tc=0.03, area=0.07, x_root_le=1.85, x_root_te=2.40, taper_tip_chord=0.11, r_body=0.07, embed=0.015):
    """E5 centreline dorsal fin: exposed root chord x 1.85-2.40 m on the body top (r = 0.07 m), tip chord 0.11 m, exposed height h from area = 0.5 (cr + ct) h, LE sweep as given,
    TE straight between the root and tip TE stations; built from z = r - embed (buried in the body) to the tip.  Biconvex section, t/c = tc."""
    cr, ct = x_root_te - x_root_le, taper_tip_chord; h = 2 * area / (cr + ct); t = math.tan(math.radians(sweep_deg))
    le = lambda z: x_root_le + (z - r_body) * t; xt_le = le(r_body + h); te = lambda z: x_root_te + (z - r_body) * ((xt_le + ct) - x_root_te) / h
    zs = [r_body - embed, r_body + h]; ws = [_wire(le(z), te(z) - le(z), z, tc, True, 0.0) for z in zs]
    return cq.Workplane("XY").add(cq.Solid.makeLoft(ws, True))
