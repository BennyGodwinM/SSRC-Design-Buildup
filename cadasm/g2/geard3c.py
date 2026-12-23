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

# gear_d3h (task 2): d3g with the depth also tapered linearly 2.0 -> 10.3 mm over x 1.58-2.05 (about 1.0 deg rise, below the 1.5 deg stagnation threshold), so no fore ramp or step; width growth as d3g. Cross-section area then grows about quadratically (cone-like teardrop).
PH = dict(PG); PH.update(d0=0.002)
