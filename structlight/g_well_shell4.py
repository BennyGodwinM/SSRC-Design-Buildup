"""Gear d2 wheel-well bulge, shell FE with the bulge on the LOWER surface only (mid-plane shifted by -b/2; earlier symmetric th bulge was wrong), fin: 235 mm (arm x0.80), swept yaw moment, up fin only, 28 kPa, aft-only patch (16 plies, xi0 0.34, y0 0.15), caps 8.
Bulge: plateau x 1.96-2.04, y 0.0875-0.1425, height b, forward ramp RF:1, aft ramp RA:1, lateral ramp 6.5 mm. Optional well cut-out 56 mm (lower skin removed).
SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.g_well_shell"""
import json, math, numpy as np, sys
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static, run_modal
K0 = 28/59; th0 = WingGeom.th
import os
CAPN = int(os.environ.get("CAPN", 8))
LAT = float(os.environ.get("LAT", 0.0065))
def prof(x, y, b, RF, RA):
    sy = np.clip(min((y-(0.0875-LAT))/LAT, ((0.1425+LAT)-y)/LAT), 0, 1)
    sx = np.clip(min((x-(1.96-b*RF))/(b*RF), ((2.04+b*RA)-x)/(b*RA)), 0, 1) if b > 0 else 0
    return b*sy*sx
def run(b, RF=10, RA=22, cut=False, plies=16, name=""):
    g0 = WingGeom()
    WingGeom.th = lambda self, y, xi: th0(self, y, xi)+prof(self.xle(y)+xi*self.chord(y), y, b, RF, RA)
    WingGeom.zoff = lambda self, y, xi: -prof(self.xle(y)+xi*self.chord(y), y, b, RF, RA)/2
    g = WingGeom(); ws = g.ws; ws["layup"]["patch_extra"] = [0]*plies; ws["layup"]["skin_cap_extra"] = [0]*CAPN
    ws["structure"]["tipfin"]["patch"]["xi0"] = 0.34; ws["structure"]["tipfin"]["patch"]["y0"] = 0.15
    tf = ws["structure"]["tipfin"]; tf["up"]["F"] = [x*K0 for x in tf["up"]["F"]]; tf["up"]["M"] = [x*K0*0.80 for x in tf["up"]["M"]]; tf["up"]["M"][2] += 0.055*tf["up"]["F"][1]*0.80
    tf["down"].update(F=[0, 0, 0], M=[0, 0, 0], mass_kg=0.0)
    g = WingGeom(ws=ws); fem = WingFEM(g)
    if cut:
        n = 0
        for k in ("skin_l", "patch_l", "cap_l"):
            keep = []
            for (eid, nodes) in fem.el[k]:
                c = np.mean([fem.xyz[q] for q in nodes], axis=0)
                if 1.967 <= c[0] <= 2.023 and 0.0875 <= c[1] <= 0.1425: n += 1
                else: keep.append((eid, nodes))
            fem.el[k] = keep
    run_static.WingGeom = lambda g=g: g
    r = run_static.run(fem=fem, tag="well", verbose=False); ms = {k: v["MS_min"] for k, v in r["results"].items()}
    top = [(k, v["fi_by_kind"]) for k, v in r["results"].items() if k.startswith("FIN")][:1]  # kinds
    top0 = sorted(((v, fem.eid_info[e]["kind"], [round(float(q), 3) for q in np.mean([fem.xyz[n] for n in dict(fem.el_nodes)[e]], axis=0)]) for e, v in fem.last_fi.items()), key=lambda t: -t[0])[:3] if hasattr(fem, "last_fi") else None
    print(" top FI:", top, flush=True)
    o = dict(name=name, b=b, RF=RF, RA=RA, cut=cut, plies=plies, MS_fin=min(v for k, v in ms.items() if k.startswith("FIN")), MS_non=min(v for k, v in ms.items() if not k.startswith("FIN") and "LC6" not in k), kg_half=sum(r["mass"].values()))
    WingGeom.th = th0; del WingGeom.zoff
    s = 0.209; o["P_fin"] = float(0.5*math.erfc(math.log(1+o["MS_fin"])/s/math.sqrt(2))) if o["MS_fin"] > -0.99 else 1.0
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items()}, flush=True); return o
if __name__ == "__main__":
    out = [run(float(os.environ.get("B", 0.013)), name=f"b={os.environ.get('B')} cap={CAPN} lat={LAT}", cut=True)]
    json.dump(out, open("structlight/out/g_well_shell4.json", "w"), indent=1)
