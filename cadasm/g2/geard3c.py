"""gear_d3c: low-drag main-gear fairings (coordinator 23:37Z, drag-cut CFD: gear_d3 12.3 mm bulge + 30 mm blends = +75 N at M1.05/8 km).
Changes vs gear_d3 (well hole, doubler and pivot structure unchanged): bulge height 12.3 -> 9.3 mm (wheel-top gap 3 -> 1.5 mm, door gap 3 -> 1.5 mm; ASSUMED allowed, gear thread to confirm),
lateral blends 30 -> 60 mm on the bulge (6.5:1) and 75 mm on the leg cover (cover depth 15 mm -> 5:1; the cover was a half-ellipse with a vertical edge), fore ramp of the cover starts at x 1.58 (was 1.66),
cover/bulge crossover x 1.95-2.035 kept (cover 15 -> bulge 9.3 = 6.0 mm step over 85 mm), aft ramp 165 mm on 9.3 mm (17:1)."""
import math, numpy as np, cadquery as cq
from . import geard3 as G
from .gearvar import wing_half_t
S = G.S
PC = dict(G.P); PC.update(x0=1.58, xc0=1.70, xc1=1.95, xb0=2.035, xb1=2.135, x1=2.30, b_cover=0.015, hf_c=0.020, wb_c=0.075, hf=0.030, wb=0.060, b_bulge=0.0093)
def build_side(g, sg, p=PC):
    R = lambda x: float(np.interp(x, g.x, g.oml))
    def center(x):
        yb = min(p["y_leg"], 0.95*R(x)); zb = -math.sqrt(max(R(x)**2-yb**2, 0))
        t = np.clip((x-p["xc1"])/(p["xb0"]-p["xc1"]), 0, 1); s = t*t*(3-2*t)
        yw = p["y_wheel"]; zw = -float(wing_half_t(x, yw)); return yb+(yw-yb)*s, zb+(zw-zb)*s
    xs = [p["x0"], p["xc0"], p["xc1"], p["xb0"], p["xb1"], p["x1"]]; wt = [0, 0, 0, 1, 1, 1]; sc = [0.03, 1, 1, 1, 1, 0.03]
    if "w0" in p: xs = [p["x0"], p["xc0"], p["xb1"], p["x1"]]; wt = [0]*4; sc = [0.03, 1, 1, 0.03]
    X = np.unique(np.concatenate([np.linspace(p["x0"], p["x1"], 56), xs])); ws = []
    for x in X:
        w = np.interp(x, xs, wt); k = np.interp(x, xs, sc); yc, zc = center(x)
        yc_, dc = G.prof_trap(p["hf_c"], p["wb_c"], p["b_cover"]); yb_, db = G.prof_trap(p["hf"], p["wb"], p["b_bulge"])
        # common parameter: normalised half-width -> both profiles sampled at 21 points over [-1, 1]
        y = (1-w)*yc_/(p["hf_c"]+p["wb_c"])+w*yb_/(p["hf"]+p["wb"]); wid = (1-w)*(p["hf_c"]+p["wb_c"])+w*(p["hf"]+p["wb"]); y = y*wid
        d = ((1-w)*dc+w*db)*k
        if "sw_ramp" in p:   # d3f: swept, LE-parallel front: depth ramps up from 0 at x = LE(|y|) - sw_lead over sw_ramp (smoothstep), every point on its own LE-parallel line
            def _k(xx, yy_):
                t = np.clip((xx-(1.6745+2.04*abs(yy_)-p["sw_lead"]))/p["sw_ramp"], 0, 1); return max(t*t*(3-2*t), 0.03)
            d = np.array([dd*_k(x, yc+yy) for yy, dd in zip(y, d)])
        if "w0" in p:   # d3g: teardrop, one continuous section family: cosine-blend profile, half-width W(x) linear w0 -> w1 over x0..xw1, constant depth, centre path follows leg to wheel over xs0..xs1
            W = p["w0"]+(p["w1"]-p["w0"])*float(np.clip((x-p["x0"])/(p["xw1"]-p["x0"]), 0, 1)); y2, d2 = G.prof_trap(0.5*W, 0.5*W, p["b_bulge"]); y, d = y2, d2*np.interp(x, xs, sc)
            if "dtab" in p:
                dx, dd = zip(*p["dtab"]); W = float(np.interp(x, *zip(*p["wtab"]))); fr = float(np.interp(x, *zip(*p["ftab"]))) if "ftab" in p else 0.5; y2, d2 = G.prof_trap(fr*W, (1-fr)*W, 1.0); y = y2; d = d2*float(np.interp(x, dx, dd)); t = float(np.clip((x-p["xs0"])/(p["xs1"]-p["xs0"]), 0, 1)); s_ = t*t*(3-2*t)
                yb = min(p["y_leg"], 0.95*R(x)); zb = -math.sqrt(max(R(x)**2-yb**2, 0)); yc = yb+(p["y_wheel"]-yb)*s_; zc = zb+(-float(wing_half_t(x, p["y_wheel"]))-zb)*s_
            if "d0" in p: d = d2*(p["d0"]/p["b_bulge"]+(1-p["d0"]/p["b_bulge"])*float(np.clip((x-p["x0"])/(p["xw1"]-p["x0"]), 0, 1)))*np.interp(x, [p["xb1"], p["x1"]], [1, 0.03])**(x > p["xb1"])
            t = float(np.clip((x-p["xs0"])/(p["xs1"]-p["xs0"]), 0, 1)); s_ = t*t*(3-2*t); yb = min(p["y_leg"], 0.95*R(x)); zb = -math.sqrt(max(R(x)**2-yb**2, 0)); yc = yb+(p["y_wheel"]-yb)*s_; zc = zb+(-float(wing_half_t(x, p["y_wheel"]))-zb)*s_
        pts = [cq.Vector(x*S, sg*(yc+yy)*S, (zc-dd)*S) for yy, dd in zip(y, d)]
        pts = pts[::-1] if sg < 0 else pts
        ws.append(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.makeLoft(ws, True), X

PD = dict(PC); PD.update(b_bulge=0.0103, xc1=1.88)   # gear_d3d: 2.0 mm gaps (bulge 10.3 mm), cover-to-bulge crossover starts 70 mm earlier (155 mm long) so cover and bulge are one continuous fairing

# gear_d3e (coordinator 00:39Z, drag-cut CFD: d3c +115 N, d3 +75 N, drag at x 1.90-2.00, |y| 0.08-0.15 where the LE x = 1.6745 + 2.04|y| crosses the bulge): bulge narrowed to the 56 mm wheel footprint (flat half 28 + blend 25 = 53 mm, outer edge y 0.168)
# and starting aft of LE + 0.03 m at every y it covers (full height from x 2.05 m: LE(0.168) + 0.03 = 2.047); leg cover narrowed (flat 10 + blend 40 = 50 mm half-width) and the cover-to-bulge crossover moved aft (x 1.95-2.05).
PE = dict(PD); PE.update(hf=0.028, wb=0.025, hf_c=0.010, wb_c=0.040, xc1=1.95, xb0=2.05, xb1=2.14)

# gear_d3f (coordinator 01:21Z, d3d +78.5 N: 80 % at the cover ahead of the LE and the LE crossing): d3e plus cover height 15 -> 10 mm and a swept LE-parallel front: depth is zero at LE(|y|) - 0.10 m and
# reaches full height 0.12 m later (smoothstep), so no face stands across the flow at the LE. ASSUMED: leg tube 18 mm sits partly proud of the body; the leg fairing MG-112 then carries the cover role ahead of x about 1.75 m.
PF = dict(PE); PF.update(b_cover=0.010, sw_lead=0.10, sw_ramp=0.12)

# gear_d3g (coordinator 02:11Z, d3e +69.4 N: 19.8 cm2 forward-facing at the swept LE crossing): one continuous teardrop, no cover/bulge step or crossover. Cosine-blend section, half-width 28.5 -> 53 mm linear over x 1.58-2.05 (about 3 deg per side),
# constant depth 10.3 mm (= bulge height; ASSUMED the 18 mm leg tube sits partly proud ahead of x about 1.8 and MG-112 carries the shell), centre path blends leg (y 0.082) -> wheel (y 0.115) over x 1.70-2.05, depth ramps in over 1.58-1.70 and out over x 2.14-2.40.
PG = dict(PD); PG.update(w0=0.0285, w1=0.053, xw1=2.05, xs0=1.70, xs1=2.05, b_bulge=0.0103, xb1=2.14, x1=2.40)

# gear_d3h (coordinator 06:49Z, fit check PR #123 addendum 4): deep-leg teardrop. Depth along the leg line = required table x 1.74..2.04 (round 18 mm tube 16.9/19.3/22.8/23.5/24.3/23.1/20.2/15.5/14.0/12.0) scaled x0.885 (peak 21.5 mm) for the OVAL 22x14 tube with 7 mm standoff,
# wheel bulge 13.1 mm held x 2.00-2.14, ramp in 1.55-1.74 (>= 14.5 mm at x 1.70 for the saddle pedestal 8 mm and drive blister 14 mm at 1.68-1.72), closure to x 2.40. Half-width (CFD guidance 06:52Z: grow the flank early, slow in 1.8-2.0) 10 mm at 1.50, 20 at 1.58, 36 at 1.70, 46 at 1.80, 53 at 2.00 (about 4.6 deg per side ahead of 1.7, 1.4 deg per side after 1.8); depth and width curvature monotonic around the pivot (no turn-away). Leg line y 0.0893 -> 0.115 over x 1.74-2.085.
_T = [(1.74, 16.9), (1.78, 19.3), (1.82, 22.8), (1.86, 23.5), (1.90, 24.3), (1.94, 23.1), (1.98, 20.2)]
def _dtab(k, groove=0.0):
    pts = [(1.50, 0.0005), (1.55, 2.0), (1.70, 14.5)]+[(x, d*k) for x, d in _T]+[(2.00, 13.1), (2.14, 13.1), (2.40, 0.5)]
    return [(x, max(d-groove*(1.55 < x < 2.00), 0.5 if x > 2.3 else 2.0 if x < 1.6 else 13.1 if x >= 2.0 else 0)/1000) for x, d in pts]
PH = dict(PG); PH.update(dtab=_dtab(0.885), wtab=[(1.50, 0.010), (1.58, 0.020), (1.70, 0.036), (1.80, 0.046), (2.00, 0.053), (2.14, 0.053), (2.40, 0.053)], y_leg=0.0893, xs0=1.74, xs1=2.085, x0=1.50, x1=2.40, xb1=2.14)
# gear_d3i: as d3h but the leg tube recessed 6 mm into a groove in the body skin / wing-body junction between pivot and wheel well (gear and structure threads must check: shell cut-out, doubler, skin stiffness, heat) -> depth along the leg line reduced by 6 mm (floor 13.1 at the wheel).
PI = dict(PH); PI.update(dtab=_dtab(0.885, 6.0))

# gear_d3h2 (coordinator 07:12Z, fit check addendum 5): d3h with depth corrections as an upper envelope, mm along the leg line (smooth, no dip): 1.68-1.72 16.5 (drive housing), 1.74 19.3, 1.76-1.78 >= 19.3/19.5, 1.84 >= 21, 1.96-1.98 +0.9, 2.00 17.9 (>= 17.6), 2.02-2.06 17.5 (rod and hub block), then 13.1 at the wheel bulge by x 2.14. Width law unchanged.
PH2 = dict(PH); PH2.update(dtab=[(x, d/1000) for x, d in [(1.50, 2.0), (1.55, 2.0), (1.64, 12.0), (1.68, 16.5), (1.72, 16.5), (1.74, 19.3), (1.76, 19.4), (1.78, 19.6), (1.82, 20.9), (1.86, 21.4), (1.90, 21.5), (1.94, 20.9), (1.96, 20.4), (1.98, 19.2), (2.00, 17.9), (2.02, 17.6), (2.06, 17.4), (2.10, 15.4), (2.14, 13.1), (2.40, 0.5)]])

# gear_d3h3 (coordinator 07:19Z, fit check on d3h2): depth raised to give every station >= 1.7 mm oval margin (+0.2 at 1.74, +0.2 1.78, +0.4 1.80, +0.9 1.84, +0.5 1.86, +0.8 1.96, +2.3 1.98, +3.3 2.00, +3.2 2.02-2.06 for rod/hub) and a flat-bottomed section at x 1.66-1.78
# (flat fraction 0.8 of the half-width, 10 % blend) with half-width 44 mm at 1.68 and 48 at 1.74 so the 40 x 40 pedestal and drive housing edges (+-20 mm, corner at x 1.72) are inside. Smooth: rise to 1.86, flat 21.9-21.5 to 1.98, gentle fall to the 13.1 mm bulge at 2.14.
PH3 = dict(PH2); PH3.update(dtab=[(x, d/1000) for x, d in [(1.50, 2.0), (1.55, 2.0), (1.64, 12.5), (1.68, 17.0), (1.72, 17.5), (1.74, 19.5), (1.76, 19.6), (1.78, 19.9), (1.80, 20.7), (1.82, 21.0), (1.84, 22.1), (1.86, 21.9), (1.90, 21.9), (1.94, 21.7), (1.96, 21.5), (1.98, 21.5), (2.00, 21.2), (2.02, 20.8), (2.06, 20.6), (2.10, 17.0), (2.14, 13.1), (2.40, 0.5)]],
   wtab=[(1.50, 0.010), (1.58, 0.020), (1.66, 0.034), (1.68, 0.044), (1.74, 0.048), (1.80, 0.049), (2.00, 0.053), (2.14, 0.053), (2.40, 0.053)], ftab=[(1.50, 0.5), (1.62, 0.5), (1.66, 0.8), (1.78, 0.8), (1.86, 0.5)])
