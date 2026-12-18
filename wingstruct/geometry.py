"""Wing planform / section / structural-layout geometry, driven by params/ssrc1_revE.json (aero geometry) and wingstruct/params_ws.json (structure).
Coordinates: x aft from nose [m], y span (right half-wing, + outboard), z up. Section: parabolic biconvex, t(xi)=4*tc*c*xi*(1-xi) (same as export_fea / CAD)."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

def load_ws():
    return json.load(open(os.path.join(HERE, "params_ws.json")))

def load_wing():
    from ssrc.reve import load_E, RevE
    P = load_E(); R = RevE(P, 1.0); w = R.d.wing
    out = {k: float(w[k]) for k in ("area", "ar", "taper", "tc", "span", "semi", "cr", "ct", "sweep_le", "sweep_mid", "mac", "x_le")}
    out["W_N"] = float(R.ms["mass"])*9.80665; out["mass_kg"] = float(R.ms["mass"])
    out["wing_mass_budget_kg"] = float([r for r in R.ms["rows"] if r[0].startswith("Wing (CFRP")][0][1])
    out["elevon_sys_budget_kg"] = float([r for r in R.ms["rows"] if r[0].startswith("Wing elevons")][0][1])
    out["x_cg"] = float(R.ms["x_cg"]); out["rows"] = [[r[0], float(r[1]), float(r[2])] for r in R.ms["rows"]]
    out["fus_r_at_root"] = float(np.interp(w["x_le"]+0.2, R.d.x, R.d.r))
    return out

class WingGeom:
    def __init__(self, w=None, ws=None):
        self.w = w or load_wing(); self.ws = ws or load_ws(); w = self.w; s = self.ws["structure"]
        self.semi, self.cr, self.ct, self.x0, self.tc = w["semi"], w["cr"], w["ct"], w["x_le"], w["tc"]
        self.tanL = (self.cr-self.ct)/self.semi          # TE is straight (unswept): x_le+c = const
        self.y_b = s["y_body"]; self.xi_f = s["spar_front_xi"]; self.xi_r = s["spar_rear_xi"]
        e = s["elevon"]; self.ev = e; self.y_e1 = self.y_b+e["y_in_gap_m"]; self.y_e2 = e["eta_out"]*self.semi
        self.xi_s = 1.0-e["chord_frac"]; self.xi_h = s["pivot_xi"]   # slot front (panel nose) 62 % c = rear box spar; pivot line 75 % c
        assert abs(self.xi_s-self.xi_r) < 1e-9
        n = e["n_hinges"]; self.slot = tuple(e.get("slot_m", ())) or None
        segs = [(self.y_e1, self.y_e2)] if not self.slot else [(self.y_e1, self.slot[0]), (self.slot[1], self.y_e2)]
        self.panels = segs; self.y_hinge = [float(v) for a, b in segs for v in np.linspace(a+0.012, b-0.012, n)]
    def chord(self, y): return self.cr-self.tanL*y
    def xle(self, y): return self.x0+self.tanL*y
    def th(self, y, xi): return 4*self.tc*self.chord(y)*xi*(1-xi)
    def pt(self, y, xi): return (self.xle(y)+xi*self.chord(y), y)
    def area_exposed(self): 
        y = self.y_b; return 0.5*(self.chord(y)+self.ct)*(self.semi-y)
    def span_stations(self):
        s = self.ws["structure"]; ys = {self.y_b, self.semi, self.y_e1, self.y_e2}; ys.update(self.y_hinge); ys.update(self.slot or ())
        for k in np.linspace(self.y_b, self.semi, 10): ys.add(round(float(k), 4))
        ys = sorted(ys); out = [ys[0]]
        for v in ys[1:]:
            if v-out[-1] > 0.006: out.append(v)
        out[-1] = self.semi
        # ensure hinge/elevon stations present exactly
        for v in [self.y_e1, self.y_e2]+self.y_hinge+list(self.slot or ()):
            if not any(abs(v-o) < 1e-9 for o in out): out.append(v)
        out = sorted(set(out)); 
        # drop near-duplicates but protect required
        req = {self.y_b, self.semi, self.y_e1, self.y_e2, *self.y_hinge, *(self.slot or ())}
        res = [out[0]]
        for v in out[1:]:
            if v-res[-1] < 0.006 and v not in req: continue
            if v-res[-1] < 0.006 and res[-1] not in req: res[-1] = v; continue
            res.append(v)
        return res
    def xi_stations(self):
        return [0, 0.06, 0.12, 0.18, 0.24, 0.30, 0.375, 0.45, 0.535, 0.62, 0.685, 0.75, 0.8125, 0.875, 0.9375, 1.0]
    def rib_stations(self):
        s = self.ws["structure"]; ys = [self.y_b]+list(self.y_hinge)+list(self.slot or ())+[self.semi]
        return sorted(set(ys))
    def panel_span(self): return sum(b-a for a, b in self.panels)
    def elevon_area(self):
        tot = 0.0
        for a, b in self.panels:
            ys = np.linspace(a, b, 200); tot += float(np.trapezoid([self.ev["chord_frac"]*self.chord(y) for y in ys], ys))
        return tot
if __name__ == "__main__":
    g = WingGeom(); print(g.w["area"], g.semi, g.cr, g.ct, g.span_stations(), g.rib_stations(), g.elevon_area(), g.area_exposed())
    print(g.w["wing_mass_budget_kg"], g.w["elevon_sys_budget_kg"], g.w["W_N"], g.w["fus_r_at_root"])
