"""Rev G.2 packaging: axisymmetric OML recut and annulus/fuel-volume model (parametric, SI, m).
OML = duct (inner flow radius rd) + duct wall + tank wall + bump, floors for the avionics board bay, engine bay and the ABM-1 tail.
Everything here that is not in params/ssrc1_revG2.json or the cited input files is a PK entry flagged ASSUMED."""
import os, sys, json, copy
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
from ssrc.design import Design, load

PK = dict(
    t_duct=0.0006,        # ASSUMED duct skin (duct_kg_m2 0.55 / 1.55 g/cc ~ 0.35 mm, 0.6 mm carried)
    t_tank_out=0.0020,    # 0.5 solid skin + 0.25 TPU + 1.25 clearance (coordinator, agreed by structure)
    t_tank_in=0.0005,     # ASSUMED inner bladder wall + clearance against the duct
    bump=0.0016,          # coordinator, x 0.30 to 1.40 (ends 0.15 m ahead of the engine face when the face moves)
    x_bump0=0.30, x_bump_ramp=0.05,
    gap_boards=0.0092, t_skin=0.0005,   # avionics layout L: net gap 9.2 mm for 7 mm boards (G0_package_dims.json)
    x_boards=(0.20, 0.50),
    eng_wall=0.008,       # master rule over the casing (4 mm + wall_extra 4 mm), kept in the engine bay
    t_skin_tail=0.0004,   # ASSUMED aft skin (DFM: 0.25-0.4 mm laser-welded)
    tail_gap=0.72,        # engine/flange 0.07 m forward of params (0.65) so the 0.72 m ABM-1 ends at x = 2.50
    tank_x0=0.08, tank_stop=0.08,   # agreed with the Rev G owner: nose zone and stop zone fuelled (strict config overrides to 0.30 / 0.15)
    L=None, growth=None,          # L: fuselage length (2.57 = engine at master station, tail +0.07 m); growth: (x knots, mm) uniform-or-shaped growth over the frozen master skin
    usable_frac=0.93,     # ASSUMED bladder fold, 4 bulkheads x 3 mm, ullage 3 %
    boards_L=0.43,        # fuel volume lost to the board bay (avionics thread)
    spine_w=0.028, spine_x=(0.12, 1.17), spine_cells=(0.20, 0.98), cell_stack=0.02355,  # 21.55 + holder 1 + skin 1
    abm_variant="A as booked: D 127 const, L 0.40", abm_flange=1.85, abm_diffuser=0.20,
    nose_pocket=(0.45, 0.725), nose_pocket_w=0.056,   # nose gear folds aft, wheel flat (gear_fairings_G0.json: pivot 0.45, wheel stows at x 0.68)
    bump_override=None,
)

def _smooth(y, x, w):
    dx = x[1]-x[0]; n = max(int(round(w/dx)) | 1, 3)
    k = np.hanning(n+2)[1:-1]; k /= k.sum()
    yp = np.pad(y, (n//2, n//2), mode="edge")
    return np.convolve(yp, k, mode="valid")

def _runmax(y, x, w):
    dx = x[1]-x[0]; n = max(int(round(w/dx)) | 1, 3); h = n//2
    yp = np.pad(y, (h, h), mode="edge"); out = np.empty_like(y)
    for i in range(len(y)): out[i] = yp[i:i+n].max()
    return out

def abm_req():
    import csv
    rows = list(csv.DictReader(open("/mnt/project-files/customengine/abm/envelope_required.csv")))
    v = [r for r in rows if r["variant"] == PK["abm_variant"]]
    xs = np.array([float(r["x_m"]) for r in v])-1.85; rs = np.array([float(r["req_blanketed_nozzle_mm"])/1e3 for r in v])
    # csv diffuser is 0.112 m; the O6 module has a 0.20 m diffuser (REPORT_ABM_R2): stretch it, burner and nozzle follow
    d0, d1 = 0.1119, PK["abm_diffuser"]
    sx = np.where(xs <= d0, xs*d1/d0, xs-d0+d1)
    return sx+1.85, rs

class G2:
    def __init__(self, **kw):
        self.pk = dict(PK); self.pk.update(kw); pk = self.pk
        P = load(os.path.join(ROOT, "params", "ssrc1_revG2.json"))
        P0 = copy.deepcopy(P)
        P["engine"]["tail_gap"] = pk["tail_gap"]
        if pk["L"]:
            f = 2.5/pk["L"]; P["fuselage"]["length"] = pk["L"]; P["fuselage"]["nose_x"] = [v*f for v in P["fuselage"]["nose_x"]]
            for k in ("wing", "htail", "vtail"): P[k]["x_le_root_frac"] *= f
            P["cg_frac_L"] *= f
        self.P = P; self.d = Design(P); self.d0 = Design(P0)       # d0 = params as frozen (engine at tail_gap 0.65)
        d = self.d; self.x = d.x.copy(); x = self.x
        self.L = d.L; self.xf = d.x_eng_face; self.xe = self.xf+d.engine.length; self.r_cas = d.r_eng_casing
        self.rd = d.duct_radius(baseline=True)          # inner flow radius (inlet), cone over the tail
        self.r_master = d.r.copy()
        self.r_master0 = np.interp(self.x, self.d0.x, self.d0.r)
        self._build()

    def tank_end(self): return self.xf-self.pk["tank_stop"]

    def bump_profile(self):
        pk = self.pk; x = self.x; b = pk["bump"] if pk["bump_override"] is None else pk["bump_override"]
        x1 = min(1.40, self.tank_end())
        up = np.clip((x-(pk["x_bump0"]-pk["x_bump_ramp"]))/pk["x_bump_ramp"], 0, 1)
        dn = np.clip((x1+pk["x_bump_ramp"]-x)/pk["x_bump_ramp"], 0, 1)
        return b*up*dn

    def _build(self):
        pk = self.pk; x = self.x; d = self.d
        td, tt, bump = pk["t_duct"], pk["t_tank_out"], self.bump_profile()
        rd_in = np.where(x < self.xf, self.rd, self.r_cas)
        floor = np.zeros_like(x)
        # inlet / tank region: duct outer + tank wall + bump
        floor = rd_in+td+tt+bump
        # lip region keeps the master knife-edge cowl wall
        # avionics board bay (layout L): net gap 9.2 mm + outer skin
        xb0, xb1 = pk["x_boards"]
        bay = np.clip((x-(xb0-0.03))/0.03, 0, 1)*np.clip((xb1+0.03-x)/0.03, 0, 1)
        floor = np.maximum(floor, (rd_in+td+pk["gap_boards"]+pk["t_skin"])*bay+floor*(1-bay))
        # engine bay and pre-chamber: casing + 8 mm from tank end (blended in over 0.10 m)
        eb = np.clip((x-(self.tank_end()))/0.10, 0, 1)
        floor = np.where(x > self.tank_end(), np.maximum(floor, (self.r_cas+pk["eng_wall"])*eb+floor*(1-eb)), floor)
        xt = self.xf+d.P["engine"]["aft_taper_frac"]*d.engine.length if hasattr(d, "P") else self.xf+0.45*d.engine.length
        self.xt = xt
        # ABM-1 tail: required outer radius (blanketed nozzle) + skin, flange moved with the engine
        xr, rr = abm_req(); shift = self.xe-pk["abm_flange"]
        tail_req = np.interp(x-shift, xr, rr, left=0, right=rr[-1])+pk["t_skin_tail"]
        tail_req = np.where(x >= self.xe, tail_req, 0)   # beyond the module exit the nozzle outer radius is held to the body end (exit lip)
        # original cone for the aft body (Design.r_min with the engine at the new station)
        cone = d.r_min(baseline=True)
        self.tail_req = tail_req
        if pk["growth"] is not None:
            gx, gv = pk["growth"]; gr = np.interp(x, gx, gv)*1e-3
            w = np.clip((x-(pk["tank_x0"]-0.04))/0.04, 0, 1)*np.clip((self.tank_end()+0.04-x)/0.04, 0, 1)
            floor = np.maximum(floor, (self.r_master0+gr)*(w > 0)*w+floor*(1-w)*(w > 0)+floor*(w == 0))
        floor = np.where(x >= xt, cone, floor)                                   # aft casing taper (Design cone, 6 mm wall)
        floor = np.where(x >= self.xe, np.maximum(cone, tail_req), floor)      # aft of the flange: original cone or the ABM-1 requirement, whichever is larger
        self.floor_raw = floor
        # --- smooth OML that never dips below the floor: smoothed floor + smoothed running-max of the shortfall
        s = _smooth(floor, x, 0.12)
        lift = _smooth(_runmax(np.maximum(floor-s, 0), x, 0.14), x, 0.08)
        oml = s+lift
        # nose cowl x < 0.12: master; x 0.12-0.25: cubic Hermite from the master value/slope to the smoothed OML (bevel and duct-ramp smoothing)
        x0n, x1n = 0.12, 0.25
        i0 = np.argmin(abs(x-x0n)); i1 = np.argmin(abs(x-x1n))
        m0, m0s = self.r_master[i0], np.gradient(self.r_master, x)[i0]
        m1, m1s = oml[i1], np.gradient(oml, x)[i1]
        t = (x[i0:i1+1]-x[i0])/(x[i1]-x[i0]); h = x[i1]-x[i0]
        H = (2*t**3-3*t**2+1)*m0+(t**3-2*t**2+t)*h*m0s+(-2*t**3+3*t**2)*m1+(t**3-t**2)*h*m1s
        oml[:i0] = self.r_master[:i0]; oml[i0:i1+1] = H
        oml = np.maximum(oml, floor)
        self.oml = oml; self.cone = cone
        self.cone_old = self.d0.r_min(baseline=True)

    # ---- derived quantities
    def duct_outer(self):
        return np.where(self.x < self.xf, self.rd, self.r_cas)+self.pk["t_duct"]
    def fuel(self, oml=None, usable=True):
        pk = self.pk; x = self.x; oml = self.oml if oml is None else oml
        ri = self.duct_outer()+pk["t_tank_in"]; ro = oml-pk["t_tank_out"]
        g = np.maximum(ro-ri, 0)
        m = (x >= pk["tank_x0"]) & (x <= self.tank_end())
        A = np.pi*(ro**2-ri**2)*np.where(g > 0, 1, 0)*m
        # cells in the dorsal spine displace fuel (28 mm wide, annulus height), boards bay deduction is the avionics thread's figure
        xc0, xc1 = pk["spine_cells"]; mc = (x >= xc0) & (x <= xc1)
        A_cell = pk["spine_w"]*np.minimum(g, pk["cell_stack"])*mc*m
        Vgeo = float(np.trapezoid(A, x)); Vcell = float(np.trapezoid(A_cell, x))
        # nose-gear pocket (ventral, wheel stowed flat): takes the whole annulus under the wheel
        xn0, xn1 = pk["nose_pocket"]; mn = (x >= xn0) & (x <= xn1)
        Vnose = float(np.trapezoid(pk["nose_pocket_w"]*np.minimum(g, 0.05)*mn*m, x))
        V = Vgeo-Vcell-pk["boards_L"]*1e-3-Vnose
        return dict(geo_L=Vgeo*1e3, cells_L=Vcell*1e3, boards_L=pk["boards_L"], nose_gear_L=Vnose*1e3, net_L=V*1e3, usable_L=V*pk["usable_frac"]*1e3, gap=g)
    def gap_to_master(self):
        return self.r_master0-self.duct_outer()-self.pk["t_tank_out"]-self.pk["t_tank_in"]

def fuel_master(g, r):
    """fuel volume of a given OML r (e.g. master F.2/G.2 OML) with the same inner/outer walls, for comparison"""
    return g.fuel(oml=r)

if __name__ == "__main__":
    g = G2()
    f = g.fuel(); print({k: (round(v, 3) if not hasattr(v, "shape") else None) for k, v in f.items()})
    for nm, r in (("master OML (params tail_gap 0.65)", g.r_master0), ("master OML moved engine", g.r_master)):
        ff = g.fuel(oml=r); print(nm, round(ff["geo_L"], 2), round(ff["usable_L"], 2))
