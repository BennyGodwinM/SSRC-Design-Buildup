"""Parametric geometry from params/ssrc1.json. All downstream models import Design."""
import json, os, numpy as np
from dataclasses import dataclass, field
from .engine import ENGINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PARAMS = os.path.join(ROOT, "params", "ssrc1.json")

def load(path=PARAMS):
    with open(path) as f: return json.load(f)

def _surface(area, ar, taper, tc, x_le_root, vertical=False, count=1, sweep_le_deg=None):
    # area is the TOTAL exposed-to-reference area of one wing pair (or one fin)
    span = np.sqrt(ar*area) if not vertical else np.sqrt(ar*area)  # fin: span = height (semi-span form)
    if not vertical:
        cr = 2*area/(span*(1+taper)); ct = taper*cr; semi = span/2
    else:
        cr = 2*area/(span*(1+taper)); ct = taper*cr; semi = span
    sweep_le = np.arctan((cr-ct)/semi) if sweep_le_deg is None else np.radians(sweep_le_deg)   # optional free leading-edge sweep (tip shifts aft)
    sweep_mid = np.arctan(np.tan(sweep_le)-(cr-ct)/(2*semi))   # mid-chord sweep: what sets wave drag of the thickness
    mac = (2/3)*cr*(1+taper+taper**2)/(1+taper)
    return dict(area=area, ar=ar, taper=taper, tc=tc, span=span, semi=semi, cr=cr, ct=ct, sweep_le=sweep_le, sweep_mid=sweep_mid, mac=mac, x_le=x_le_root)

class Design:
    def __init__(self, p=None):
        self.p = p or load()
        P = self.p
        self.L = P["fuselage"]["length"]
        self.engine = ENGINES[P["engine"]["model"]]
        self.n_eng = P["engine"]["count"]
        fx = np.array(P["fuselage"]["nose_x"]); fr = np.array(P["fuselage"]["nose_r"])
        self.x = np.linspace(0, self.L, 600)
        self._r_knots = np.interp(self.x/self.L, fx, fr)
        self.r = self._r_knots   # replaced below once engine/duct geometry exists
        self.wing = _surface(P["wing"]["area"], P["wing"]["aspect_ratio"], P["wing"]["taper"], P["wing"]["tc"], P["wing"]["x_le_root_frac"]*self.L)
        self.htail = _surface(P["htail"]["area"], P["htail"]["aspect_ratio"], P["htail"]["taper"], P["htail"]["tc"], P["htail"]["x_le_root_frac"]*self.L)
        self.vtail = _surface(P["vtail"]["area"], P["vtail"]["aspect_ratio"], P["vtail"]["taper"], P["vtail"]["tc"], P["vtail"]["x_le_root_frac"]*self.L, vertical=True, sweep_le_deg=P["vtail"].get("sweep_le_deg"))
        self.x_cg = P["cg_frac_L"]*self.L
        # engine envelope
        self.x_eng_face = self.L - P["engine"].get("tail_gap", 0.10) - self.engine.length
        self.r_eng_casing = self.engine.diameter/2
        self.r_jet = 0.24*self.engine.diameter        # nozzle exit radius ~0.48 D (ASSUMED from P-series photos)
        self.A_jet = np.pi*self.r_jet**2

        self.x_eng_face = self.L - P["engine"].get("tail_gap", 0.10) - self.engine.length
        self.r = np.maximum(self._r_knots, self.r_min(baseline=True))   # OML is always defined by the baseline duct, so a diffuser change (inlet.diffuser_half_angle_deg) never moves the outer mold line
        _b = self.p["fuselage"].get("shell_bump_dr_m", 0.0)   # shell radius growth for fuel volume, added after the max (fuel thread PR #25 / master PR #32): ramps in over 0.25-0.30 m, ends at the 0.15 m stop ahead of the engine face
        if _b: self.r = self.r + _b*np.clip((self.x-0.25)/0.05, 0, 1)*np.clip((self.x_eng_face-0.15-self.x)/0.05+1, 0, 1)*(self.x <= self.x_eng_face-0.10)

    # ---- geometry helpers
    @property
    def Sref(self): return self.wing["area"]
    def fus_area(self): return np.pi*self.r**2
    def fus_volume(self): return float(np.trapezoid(self.fus_area(), self.x))
    def fus_wetted(self):
        dr = np.gradient(self.r, self.x)
        return float(np.trapezoid(2*np.pi*self.r*np.sqrt(1+dr**2), self.x))
    def wing_wetted(self): return 2.0*self.wing["area"]*(1+0.25*self.wing["tc"])
    def planforms(self):
        out = []
        for s, plane in ((self.wing, 'h'), (self.htail, 'h'), (self.vtail, 'v')):
            semi = s["semi"]; cr, ct = s["cr"], s["ct"]; sw = np.tan(s["sweep_le"])
            x0 = s["x_le"]
            out.append(dict(x_le=(lambda y, x0=x0, sw=sw: x0 + sw*np.abs(y)),
                            chord=(lambda y, cr=cr, ct=ct, semi=semi: cr + (ct-cr)*np.abs(y)/semi),
                            tc=s["tc"], y0=0.0, y1=semi, plane=plane))
        # note: for 'h' planforms the Mach-cut routine mirrors y; vertical fin uses sin(phi)
        return out
    def r_min(self, baseline=False):
        rd = self.duct_radius(baseline=baseline); xe = self.x_eng_face
        il = self.p["inlet"]; le = il.get("lip_edge_m", 0.004); bev = max(il.get("lip_bevel_m", 0.0), 1e-6)
        wall = 0.004 + self.p['engine'].get('wall_extra_m', 0.010)*np.clip(self.x/0.25, 0, 1)
        wall = np.where(self.x < bev, le + (0.004 + self.p['engine'].get('wall_extra_m', 0.010)*np.clip(bev/0.25, 0, 1) - le)*self.x/bev + 0.010*(np.clip(self.x/0.25, 0, 1)-np.clip(bev/0.25, 0, 1))*0, wall)   # sharp cowl lip: knife edge le blends linearly to the full wall over the bevel length
        rm = rd + np.where(self.x < xe + self.p["engine"].get("aft_taper_frac", 0.45)*self.engine.length, wall, 0.006)
        return rm
    def duct_radius(self, baseline=False):
        """Inlet duct inner radius profile: throat at capture size, diffuses linearly to engine-face radius.
        Optional params['inlet']['diffuser_half_angle_deg'] (fuel/thermal workstream): shorter, steeper diffuser ending at the same station (x0 later than 0.2 m)
        which frees annular volume for fuel; OML unchanged (baseline=True returns the default profile used to define the OML)."""
        rc = np.sqrt(self.inlet_capture_area(self.p["mission"]["altitude_test_m"])/np.pi)
        x0, x1 = self.p["inlet"].get("throat_len_m", 0.20), self.x_eng_face - 0.15   # constant-area throat length (inlet thread PR #27: 0.05 m, 0.6 % RANS loss)
        th = self.p.get("inlet", {}).get("diffuser_half_angle_deg")
        if th and not baseline: x0 = max(x1-(self.r_eng_casing-rc)/np.tan(np.radians(th)), self.p["inlet"].get("throat_len_m", 0.20))
        rd = np.where(self.x < x0, rc, np.where(self.x < x1, rc + (self.r_eng_casing-rc)*(self.x-x0)/(x1-x0), self.r_eng_casing))
        xt = self.x_eng_face + self.p["engine"].get("aft_taper_frac", 0.45)*self.engine.length      # exhaust cone/tailpipe taper start
        xi = np.clip((self.x-xt)/(self.L-xt), 0, 1); n = self.p['engine'].get('aft_shape_n', 1.0)
        tap = self.r_jet + (self.r_eng_casing-self.r_jet)*(1-xi)**n      # n=1 linear cone; n>1 fast early closure, flat end
        return np.where(self.x > xt, tap, rd)
    def core_area(self):
        return np.pi*self.duct_radius()**2
    def free_volume(self):
        return float(np.trapezoid(np.maximum(self.fus_area()-self.core_area(), 0), self.x))
    def inlet_capture_area(self, h):
        """Capture area sized to engine mass flow at max over M in [1.0,1.3] (A = mdot/(rho V))."""
        from .atmos import isa
        T, p, rho, a, mu = isa(h); best = 0
        for M in np.linspace(1.0, 1.3, 7):
            F, mf, md = self.engine.perf(M, h)
            best = max(best, md/(float(rho)*M*float(a)))
        return best*self.p["inlet"]["capture_margin"]*self.n_eng

if __name__ == "__main__":
    d = Design()
    print("L=%.2f  Vfus=%.4f m3  Swet_fus=%.2f m2" % (d.L, d.fus_volume(), d.fus_wetted()))
    for n in ("wing", "htail", "vtail"):
        s = getattr(d, n); print(n, {k: round(float(v), 3) for k, v in s.items()})
    print("A_cap(1000 m)=%.4f m2" % d.inlet_capture_area(1000.0), " A_jet=%.4f" % d.A_jet)
