"""Belly main-gear fairings that actually ENCLOSE the stowed wheels (coordinator 05:19-05:32Z; gear_c CFD +40.4 N, bar about +25 N).
FINDING: gear_c's 112 x 26 ellipse centred on the belly line does not enclose the wheels: the flat wheels (50 dia, 20 thick, y +-0.003..0.053, bottom z -0.123, door -0.1246) stand at |y| 0.053 where the ellipse is only 8.5 mm deep and the round body has already risen to z -0.082.
The enclosure is the region between the body circle and a flat door plane z -0.1246 over |y| <= w, i.e. rounded-bottom rectangle: 33.9 cm2 (not 22.9) for the side-by-side layout.
Section: closed polygon, flat bottom at z_bot, vertical sides with corner radius rc, top inside the body. Growth: similar scaling s = sqrt(smoothstep) of the section depth below the belly line and of the half-width (area growth smooth, no step), plateau at the flat door plane, closure by smoothstep back to the belly line.
Variants (dict P): w half-width, zb flat bottom, x = (growth start, plateau start, plateau end, closure end).
G3_VARIANT=c2 / c2b / c3b python3 -m cadasm.g2.oml_cad"""
import numpy as np, cadquery as cq
from . import oml3d as O
S = O.S
sm = lambda t: (lambda u: u*u*(3-2*u))(np.clip(t, 0, 1))
PC2 = dict(w=0.0546, zb=-0.1246, rc=0.008, x=(1.00, 1.50, 1.70, 2.10))     # option A shrink strut, wheels side by side, collapsed wheel x about 1.55
PC2B = dict(w=0.0546, zb=-0.1246, rc=0.008, x=(0.80, 1.045, 1.55, 2.00))   # option B arm + rocker folded forward in line, wheel x 1.095
PC3B = dict(w=0.045, zb=-0.1206, rc=0.008, x=(0.80, 1.045, 1.60, 2.00))    # option B tandem, 90 mm wide (arm tubes beside the wheels), wheel top 4 mm into the gap
def section(x, R, w, zb, rc, s):
    ws_ = max(w*s, 5e-4); zbot = -R+(zb+R)*s; zt = -0.5*R; r = min(rc*s, ws_*0.9, 0.5*(zt-zbot))
    pts = [(-ws_, zt)]
    for a in np.linspace(np.pi, 1.5*np.pi, 7): pts.append((-ws_+r+r*np.cos(a), zbot+r+r*np.sin(a)))
    for a in np.linspace(1.5*np.pi, 2*np.pi, 7): pts.append((ws_-r+r*np.cos(a), zbot+r+r*np.sin(a)))
    pts.append((ws_, zt))
    return cq.Wire.makePolygon([cq.Vector(x*S, y*S, z*S) for y, z in pts], close=True)
def build(g, p):
    x0, x1, x2, x3 = p["x"]; xs = np.unique(np.concatenate([np.linspace(x0, x3, 90), [x1, x2]])); ws = []
    for x in xs:
        R = float(np.interp(x, g.x, g.oml))
        if x <= x1: s = np.sqrt(sm((x-x0)/(x1-x0))); zb = p["zb"]
        elif x <= x2: s = 1.0; zb = p["zb"]
        else: s = 1.0; zb = p["zb"]+(-R-p["zb"])*sm((x-x2)/(x3-x2))     # bottom rises to the belly line, then width follows
        wfac = 1.0 if x <= x2 else 1-sm((x-x2)/(x3-x2))
        ws.append(section(x, R, p["w"]*max(wfac, 0.02), zb, p["rc"], max(s, 0.02)))
    return cq.Solid.makeLoft(ws, True)
