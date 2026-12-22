"""Job (c): fuel volume and centroid by station on the G.2 'long' skin (L 2.57 m), full-tank CG check and aft-shift levers.
Run from repo root: python3 -m cadasm.g2.fuelcg  -> out/fuelcg.json. Fuel density 0.80 kg/L (ASSUMED, JP-8/Jet-A, 5.15 kg = 6.44 L as in the tank policy)."""
import os, json, numpy as np
from .oml import G2
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
RHO = 0.80; MFULL = 23.998; MLAND = 19.298; CG_FULL_RC6 = 1.3995; XB = 1.085  # rc6 bill CG 1.4922 at booked centroid 1.085
LOAD = 5.15; SKIN = 0.9  # kg/m2 ASSUMED skin+bladder areal mass of added swell
d = json.load(open(os.path.join(OUT, "study2.json")))["long"]
g = G2(L=2.57, tail_gap=0.72, growth=(np.array(d["knots_x"]), np.array(d["growth_mm"])))
x = g.x; pk = g.pk; dx = x[1]-x[0]

def annulus(swell_mm=0.0, x0=0.08, xs=(0.90, 1.35), ramp=0.05, drop=0.0):
    oml = g.oml.copy()
    if swell_mm:
        w = np.clip((x-(xs[0]-ramp))/ramp, 0, 1)*np.clip((xs[1]+ramp-x)/ramp, 0, 1)
        w = w*(x <= g.tank_end()+ramp)
        oml = oml+swell_mm*1e-3*w
    ri = g.duct_outer()+pk["t_tank_in"]; ro = oml-pk["t_tank_out"]; gap = np.maximum(ro-ri, 0)
    m = (x >= x0) & (x <= g.tank_end())
    A = np.pi*(ro**2-ri**2)*(gap > 0)*m
    xc0, xc1 = pk["spine_cells"]; mc = (x >= xc0) & (x <= xc1)
    Ac = pk["spine_w"]*np.minimum(gap, pk["cell_stack"])*mc*m
    xn0, xn1 = pk["nose_pocket"]; mn = (x >= xn0) & (x <= xn1)
    An = pk["nose_pocket_w"]*np.minimum(gap, 0.05)*mn*m
    xb0, xb1 = pk["x_boards"]; Ab = np.where((x >= xb0) & (x <= xb1) & m, pk["boards_L"]*1e-3/(xb1-xb0), 0)
    a = np.maximum(A-Ac-An-Ab, 0)*pk["usable_frac"]
    area_extra = float(np.trapezoid(2*np.pi*(oml-g.oml)*1.0, x)) if swell_mm else 0.0
    return a, area_extra

def stats(a):
    V = np.trapezoid(a, x); xc_all = np.trapezoid(a*x, x)/V
    # load 5.15 kg = 6.44 L: (i) proportional fill (flexible bladder, all stations), (ii) fill from the nose end (what the rc6 curve assumes)
    Vl = LOAD/RHO*1e-3
    cum = np.cumsum(a)*dx; i = int(np.searchsorted(cum, Vl)); mk = np.arange(len(x)) <= i
    xc_nose = np.trapezoid(a*mk*x, x)/np.trapezoid(a*mk, x) if V >= Vl else np.nan
    # fill from the aft end (aft-first filled, nose cell left for the reserve)
    cumr = np.cumsum(a[::-1])[::-1]*dx; j = int(np.argmax(cumr < Vl)); mk2 = np.arange(len(x)) >= j
    xc_aft = np.trapezoid(a*mk2*x, x)/np.trapezoid(a*mk2, x) if V >= Vl else np.nan
    return dict(usable_L=V*1e3, enough_for_5p15kg=bool(V >= Vl), centroid_full_tank_m=xc_all, centroid_5p15_prop_m=xc_all, centroid_5p15_nose_filled_m=xc_nose, centroid_5p15_aft_filled_m=xc_aft)

def cg_full(xc):  # shift from the rc6 bill (fuel booked at 1.085, bill CG 1.4922) with real centroid
    return 1.4922+LOAD*(xc-XB)/MFULL

if __name__ == "__main__":
    R = {}
    a0, _ = annulus()
    edges = [0.08, 0.30, 0.50, 0.70, 0.90, 1.10, g.tank_end()]
    R["by_station"] = []
    cum = 0
    for lo, hi in zip(edges[:-1], edges[1:]):
        mk = (x >= lo) & (x < hi); v = np.trapezoid(a0*mk, x); cum += v
        R["by_station"].append(dict(x0=lo, x1=round(hi, 3), usable_L=v*1e3, kg_at_0p80=v*1e3*RHO, centroid_m=float(np.trapezoid(a0*mk*x, x)/v), cum_L=cum*1e3))
    # slice table 0.05 m
    R["mean_annulus_cm2_per_station"] = {f"{lo:.2f}": float(np.mean(a0[(x >= lo) & (x < lo+0.1)])*1e4) for lo in np.arange(0.1, g.tank_end(), 0.2)}
    R["baseline"] = stats(a0)
    R["baseline"]["rc6_cg_full_check"] = {k: cg_full(v) for k, v in R["baseline"].items() if k.startswith("centroid_5p15") }
    # levers (full-tank, 5.15 kg load, aft-filled/nose-filled bounds in stats)
    opts = {}
    for nm, kw in {"swell8_x0p9-1p35": dict(swell_mm=8), "swell12": dict(swell_mm=12), "swell15": dict(swell_mm=15),
                   "nose_dry_to_0p30": dict(x0=0.30), "nose_dry_to_0p50": dict(x0=0.50),
                   "nose_dry_0p30_swell12": dict(x0=0.30, swell_mm=12), "nose_dry_0p50_swell15": dict(x0=0.50, swell_mm=15),
                   "nose_dry_0p50_swell20": dict(x0=0.50, swell_mm=20)}.items():
        a, area = annulus(**kw); s = stats(a); s["added_skin_area_m2"] = area
        s["mass_kg"] = area*SKIN
        # CG with the fuel filled forward-first (worst) / proportionally / aft-first(the leveraged case: only meaningful if the tank is full)
        s["cg_full_prop"] = cg_full(s["centroid_5p15_prop_m"])
        s["cg_full_nose_filled"] = cg_full(s["centroid_5p15_nose_filled_m"]) if s["enough_for_5p15kg"] else None
        s["cg_full_aft_filled"] = cg_full(s["centroid_5p15_aft_filled_m"]) if s["enough_for_5p15kg"] else None
        opts[nm] = s
    R["options"] = opts
    # equipment levers on the full CG (dCG = m dx / M)
    R["equipment"] = {"packs_0p70kg_0p45_to_1p15": 0.70*0.70/MFULL, "small_avionics_0p14kg_to_1p15": 0.14*0.70/MFULL,
                      "packs_0p70kg_to_1p30": 0.70*0.85/MFULL, "engine_group_aft_0p07_(B)": 0.025}
    # CG as function of burn for several tank concepts, burn aft-first, reserve 0.45 kg at the end
    json.dump(R, open(os.path.join(OUT, "fuelcg.json"), "w"), indent=1, default=float)
    print(json.dumps(R["baseline"], indent=1, default=float))
    for s in R["by_station"]: print({k: round(v, 3) for k, v in s.items()})
    for k, s in opts.items(): print(k, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in s.items()})
    print(R["equipment"])
