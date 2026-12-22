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
        self.cn = self.surf["canard"]
    # ----- radius profiles (outer mold line, duct/envelope)
    def r_oml(self, x): return float(np.interp(x, self.st[:, 0], self.st[:, 1]))
    def r_env(self, x): return float(np.interp(x, self.duct[:, 0], self.duct[:, 1]))
    def wing_c(self, y): return self.w["cr"]-self.w["tanL"]*y
    def wing_xle(self, y): return self.w["x0"]+self.w["tanL"]*y
    def zones(self):
        """Fuselage zone x-limits. Rev E.6 engine moved forward; zone rules from the fuselage thread (face-0.2, exit, exit+0.148, L) applied to the current engine."""
        xf, xe, L = self.x_face, self.x_exit, self.L
        z = [("Z1", 0.0, 0.35), ("Z2", 0.35, 1.0), ("Z3", 1.0, xf-0.2), ("Z4", xf-0.2, xe), ("Z5", xe, xe+0.148), ("Z6", xe+0.148, L)]
        return z
