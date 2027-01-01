"""Well doubler GER-117 seated on the wing lower skin (rc8 CAD fault 1 of REPORT_RC8_CLOSEOUT2.md: the old part was a flat 1.6 mm plate at gear-frame z -0.0187, 9-11 mm below the skin;
the -0.0123 in geard3_parts MG-117 was the old 12.3 mm bulge offset). Units m.
Lower skin outer surface z = -2 tc c xi (1 - xi) (same analytic surface as WNG-111, checked to 0.01 mm at y 0.175); the doubler sits on the INNER face (skin ts above), 1.6 mm thick, follows the surface (spline face extruded along z),
footprint x 2.03-2.14, |y| 0.074-0.175 (clear of the fuselage shell, r 0.0737 at x 2.03; the old clip was 0.0685), 56 mm round well hole at (2.085, +-0.115)."""
import numpy as np, cadquery as cq

XI_MIN = 0.065

def surf(c, ts=None):
    tc = c.w["tc"]
    def z(x, y):
        ch = c.wing_c(y); xi = (x-c.wing_xle(y))/ch
        return -2*tc*ch*xi*(1-xi)
    return z

def doubler(c, sg, ts=0.00075, t=0.0016, x0=2.03, x1=2.14, y0=0.0740, y1=0.175, xc=2.085, yc=0.115, rh=0.028, n=12):
    z = surf(c); xs = np.linspace(x0, x1, n); ys = np.linspace(y0, y1, n)
    pts = [[cq.Vector(float(x), float(y), float(z(x, y)+ts)) for y in ys] for x in xs]
    f = cq.Face.makeSplineApprox(pts, tol=2e-5, smoothing=None, minDeg=3, maxDeg=5)
    sh = cq.Solid.extrudeLinear(f, cq.Vector(0, 0, t))
    w = cq.Workplane("XY").add(sh)
    hole = cq.Workplane("XY").circle(rh).extrude(0.05).translate((xc, yc, -0.03))
    w = w.cut(hole)
    # the forward-outboard corner is ahead of the thin leading edge (half thickness < 1.75 mm there: skin + plate + 0.5 mm would not fit): keep xi >= XI_MIN
    xl = lambda y: max(x0, c.wing_xle(y)+XI_MIN*c.wing_c(y))
    poly = [(xl(y0), y0), (x1+0.01, y0), (x1+0.01, y1), (xl(y1), y1)]
    w = w.intersect(cq.Workplane("XY").polyline(poly).close().extrude(0.05).translate((0, 0, -0.03)))
    if sg < 0: w = w.mirror("XZ")
    return w


def padup(c, sg, r1=0.0400, az0=135.0, az1=240.0, t=0.00075, ts=0.00075+0.0016):
    """Local 6-ply pad-up (0.75 mm) on the inner face of the doubler over the front sector of the well rim (structure PR 149 sec 14.1: GER-102/103/107 notches come within 12 mm of the well edge, 0.0 / 0.0 / 9.8 mm; CAD report REPORT_RC8_STRUCTURE_FIXES.md).
    Annular sector r 28-40 mm, azimuth az0-az1 deg (0 = +x, 90 = +y, so 180 deg = forward of the well), on top of the doubler; the caller cuts it around the hardware, ribs and flanges."""
    base = doubler(c, 1, ts=ts, t=t)
    ring = cq.Workplane("XY").circle(r1).circle(0.028).extrude(0.05).translate((2.085, 0.115, -0.03))
    ang = np.radians(np.linspace(az0, az1, 15)); R0 = 0.06
    poly = [(2.085, 0.115)]+[(2.085+R0*np.cos(a), 0.115+R0*np.sin(a)) for a in ang]
    wedge = cq.Workplane("XY").polyline(poly).close().extrude(0.05).translate((0, 0, -0.03))
    w = base.intersect(ring).intersect(wedge)
    if sg < 0: w = w.mirror("XZ")
    return w
