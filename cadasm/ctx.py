"""Single read-point for geometry. Everything downstream reads Ctx only; Ctx reads geom/ssrc_master.json (+ params/ssrc1_revE.json for tip fins and layout,
wingstruct/params_ws.json for wing layups, geom/external/* snapshots for gear/fuel/fuselage-structure). SI internally (m, kg); drawings show inches (mm)."""
import os, sys, json
import numpy as np
os.environ.setdefault("SSRC_REV", "F2")   # Rev F.2 baseline; SSRC_REV=F (F.1) or E also work
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

def _j(p): return json.load(open(os.path.join(ROOT, p)))

class Ctx:
    def __init__(self, refresh_master=True):
        from ssrc.master import interface
        if refresh_master:
            interface.write()                      # master is always regenerated from the params: never stale
        self.m = _j("geom/ssrc_master.json")
        self.rev = os.environ["SSRC_REV"]; self.P = _j("params/ssrc1_rev%s.json" % self.rev)
        self.ws = _j("wingstruct/params_ws.json")
        self.fus = _j("fuselage/data/sizing_lean2.json")
        self.ext = {k: _j("geom/external/%s.json" % k)["data"] for k in ("gear", "gear_summary", "inlet_doors", "wing_struct", "fuel")}
        m = self.m
        self.L = m["fuselage"]["length_m"]
        self.st = np.array(m["fuselage"]["stations"]); self.duct = np.array(m["inlet"]["duct"]["stations"])
        self.eng = m["engine"]; self.x_face = self.eng["x_face_m"]; self.x_exit = self.eng["x_exit_m"]; self.r_cas = self.eng["diameter_m"]/2
        self.isG = self.rev.startswith("G"); self.isG2 = self.rev.startswith("G2")
        self.swell = None
        if self.isG:
            # G0 package B-prime (avionics_f/G0_package_dims.json via coordinator 08:05Z): axisymmetric swell +30 mm, plateau 0.45-0.80, ramps from 0.15 to 1.15 m; no pod
            self.swell = _j("cadasm/inputs/g0_swell.json"); sw = self.swell; self.st = self.st.copy()
            if self.isG2: sw["dr_peak"] = 0.0; sw["door"] = dict(x0=0.445, x1=0.765, w=0.056)   # G.2: skin comes from SSRC_SKIN (no swell); door = nose pocket to x 0.765 (nose leg +60 mm)
            xs = np.linspace(0.0, self.L, 126)
            self.st = np.array([[x, self._r0(x)+self.swell_dr(x)] for x in xs])
        self.opt = os.environ.get("G0_OPT", "")
        if self.isG and os.environ.get("G0_SWELL_DR"): self.swell["dr_peak"] = float(os.environ["G0_SWELL_DR"]); self.st = np.array([[x, self._r0(x)+self.swell_dr(x)] for x in np.linspace(0.0, self.L, 126)])
        if self.isG and self.opt == "fwd":
            # option F: engine + module 0.07 m forward (coordinator 08:42Z); fuller tail so ABM-1 clears the skin. Inlet duct diffuser is NOT re-cut (flag)
            self.eng = dict(self.eng); self.x_face -= 0.07; self.x_exit -= 0.07
            g = _j("cadasm/inputs/abm1_geometry.json"); R = g["D"]/2e3+g["t_liner"]*1e-3+g["gap_to_skin"]*1e-3+0.0004; x0 = self.x_exit; x1 = x0+0.2; x2 = x1+0.4; x3 = x2+0.12
            def need(x):
                rj = g["D_eng"]/2e3+0.0165
                if x < x0: return 0.0
                if x < x1: return rj+(R-rj)*(x-x0)/0.2
                if x < x2: return R
                return R-(R-0.0526)*min(1, (x-x2)/0.12)
            xs = np.linspace(0.0, self.L, 126); self.st = np.array([[x, max(self.r_oml(x), need(x)+0.0005)] for x in xs])
        self.surf = {s["name"]: s for s in m["surfaces"]}
        self.params_hash = m["params_hash"]
        # wing in the wing thread's own terms (stations, spars, hinges) but driven by the master wing
        w = self.surf["wing"]
        self.w = dict(semi=w["semi_m"], cr=w["root_chord_m"], ct=w["tip_chord_m"], x0=w["x_le_root_m"], tc=w["tc"], area=w["area_m2"])
        self.w["tanL"] = (self.w["cr"]-self.w["ct"])/self.w["semi"]
        s = self.ws["structure"]; e = s["elevon"]; semi = self.w["semi"]
        y_e1 = s["y_body"]+e.get("y_in_gap_m", 0.0); y_e2 = e["eta_out"]*semi; slot = tuple(e.get("slot_m", ())) or None
        panels = [(y_e1, y_e2)] if not slot else [(y_e1, slot[0]), (slot[1], y_e2)]
        hinges = [float(v) for a, b in panels for v in np.linspace(a+0.012, b-0.012, e["n_hinges"])]
        self.w.update(y_b=s["y_body"], xi_f=s["spar_front_xi"], xi_r=s["spar_rear_xi"], xi_piv=s["pivot_xi"], y_e1=y_e1, y_e2=y_e2, slot=slot, panels=panels, y_hinge=hinges,
                      ev_cf=e["chord_frac"], pin_d=e["hinge_pin_d_mm"]*1e-3, ribs=sorted(set([s["y_body"]]+hinges+list(slot or ())+[semi])))
        self.tipfins = self.P.get("tipfins", {}).get("fins", [])
        if self.isG2:   # rc6: down fins deleted, 235 mm straight (zero LE sweep) up fins with rudders, area kept
            import copy
            fs = [copy.deepcopy(f) for f in self.tipfins if f["role"] == "up"]
            for f in fs:
                f["height_m"] = 0.235; f["sweep_le_deg"] = 0.0; f["root_chord_m"] = 2*f["area_m2"]/(0.235*(1+f["taper"])); f["tip_chord_m"] = f["root_chord_m"]*f["taper"]
            self.tipfins = fs
        self.cn = self.surf["canard"]
    # ----- radius profiles (outer mold line, duct/envelope)
    def swell_dr(self, x):
        sw = self.swell
        if not sw: return 0.0
        a, b, c_, d = sw["x_start"], sw["plateau_start"], sw["plateau_end"], sw["x_end"]
        if x <= a or x >= d: return 0.0
        if x < b: u = (x-a)/(b-a); return sw["dr_peak"]*(3*u*u-2*u**3)
        if x <= c_: return sw["dr_peak"]
        u = (d-x)/(d-c_); return sw["dr_peak"]*(3*u*u-2*u**3)
    def _r0(self, x):
        if not hasattr(self, "_st0"): self._st0 = np.array(self.m["fuselage"]["stations"])
        return float(np.interp(x, self._st0[:, 0], self._st0[:, 1]))
    def r_oml(self, x): return float(np.interp(x, self.st[:, 0], self.st[:, 1]))
    def r_env(self, x): return float(np.interp(x, self.duct[:, 0], self.duct[:, 1]))
    def wing_c(self, y): return self.w["cr"]-self.w["tanL"]*y
    def wing_xle(self, y): return self.w["x0"]+self.w["tanL"]*y
    def zones(self):
        """Fuselage zone x-limits. Rev E.6 engine moved forward; zone rules from the fuselage thread (face-0.2, exit, exit+0.148, L) applied to the current engine."""
        xf, xe, L = self.x_face, self.x_exit, self.L
        z = [("Z1", 0.0, 0.35), ("Z2", 0.35, 1.0), ("Z3", 1.0, xf-0.2), ("Z4", xf-0.2, xe), ("Z5", xe, xe+0.148), ("Z6", xe+0.148, L)]
        return z
