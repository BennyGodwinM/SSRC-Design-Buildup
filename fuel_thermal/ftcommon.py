"""Shared inputs for the fuel/thermal workstream. Geometry comes from params/ssrc1_revE.json through ssrc.design.Design
(the same source as geom/ssrc_master.json). Every ASSUMED value is flagged in A with a source note."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
from ssrc.design import Design
from ssrc.atmos import isa

import copy
P = json.load(open(os.path.join(ROOT, "params", "ssrc1_revE.json")))
CFG = os.environ.get("FT_CFG", "e2")          # e2 = params as committed; e3 = Rev E.3 layout (engine 0.2 m forward, aft taper 45 %, throat 0.05 m at 2.4 deg, no diffuser change)
TAG = "" if CFG == "e2" else "_" + CFG
class _D3(Design):
    X0_THROAT = 0.05
    def duct_radius(self, baseline=False):
        rc = np.sqrt(self.inlet_capture_area(self.p["mission"]["altitude_test_m"])/np.pi); x1 = self.x_eng_face-0.15; x0 = self.X0_THROAT
        rd = np.where(self.x < x0, rc, np.where(self.x < x1, rc+(self.r_eng_casing-rc)*(self.x-x0)/(x1-x0), self.r_eng_casing))
        xt = self.x_eng_face+self.p["engine"].get("aft_taper_frac", 0.45)*self.engine.length; xi = np.clip((self.x-xt)/(self.L-xt), 0, 1)
        return np.where(self.x > xt, self.r_jet+(self.r_eng_casing-self.r_jet)*(1-xi), rd)
if CFG == "e3":
    P = copy.deepcopy(P); P["engine"]["tail_gap"] = 0.5; P["engine"]["aft_taper_frac"] = 0.45; P["inlet"].pop("diffuser_half_angle_deg", None)
    D = _D3(P)
else: D = Design(P)
L = D.L
G0 = 9.80665
# ---- assumptions (value, note). "ASSUMED" = engineering judgement to be replaced by test/vendor data
A = dict(
 rho_fuel=(800.0, "Jet A-1 0.775-0.840 kg/L at 15 C (ASTM D1655; CRC Report 530); JetCat adds 3-5 % oil -> 800 used"),
 beta_fuel=(9.9e-4, "volumetric thermal expansion 1/K, kerosene (CRC 530), typical"),
 cp_fuel=(2000.0, "J/kg/K kerosene, typical"),
 k_fuel=(0.12, "W/m/K kerosene, typical"),
 sigma_fuel=(0.027, "N/m surface tension, kerosene, typical"),
 nu_fuel_cold=(8.0e-6, "m2/s max kinematic viscosity at -20 C (ASTM D1655 limit 8.0 cSt)"),
 nu_fuel=(1.5e-6, "m2/s at 20 C"),
 ostwald=(0.24, "air solubility, volume air per volume fuel at 1 atm, 15 C (CRC 530 order of magnitude; ASSUMED)"),
 unusable_frac=(0.04, "trapped fuel + bladder wrinkle, ASSUMED"),
 ullage_frac=(0.03, "bladder is zero-ullage; 3 % on thermal expansion only"),
 t_skin=(1.0e-3, "m structural skin over tank, ASSUMED (mass_model 0.65 kg/m2 is average)"),
 t_duct=(0.6e-3, "m CFRP duct wall, ASSUMED"),
 clear=(0.5e-3, "m clearance each side for bag, ASSUMED"),
 pack=(0.88, "volume factor for compartment bulkheads, fittings, wrinkles, ASSUMED"),
 engine_max_flow=(0.0406, "kg/s = 2900 ml/min x 0.84 (JetCat PRO table, P1000-PRO max fuel use)"),
)
def a(k): return A[k][0]
def grid(n=1401):
    x = np.linspace(0.02, L-0.02, n)
    return x, np.interp(x, D.x, D.r), np.interp(x, D.x, D.duct_radius())
