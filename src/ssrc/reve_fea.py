"""Rev E CalculiX FEA (homogeneous-equivalent solid panels, same method and loads as export_fea.py): delta wing, canard, fin, engine-mount frame.
python3 -m ssrc.reve_fea -> fea/revE/*.inp, analysis/revE_fea.json"""
import os, json, numpy as np
from .design import Design, ROOT
from .reve import load_E, RevE, canard_surface
from . import export_fea as xf
from .atmos import G0

def run():
    P = load_E(); R = RevE(P, 1.0); d = R.d; can = canard_surface(P); case = os.path.join(ROOT, "fea", "revE"); os.makedirs(case, exist_ok=True)
    mm = P["mass_model"]; W = R.ms["mass"]*G0; n_lim, ult, qmax, cla = 6.0, 1.5, 1.2e5, 2.5
    red = sum(r["kg"] for r in P["mass_reductions"] if r["row"] == "Wing")
    m_canard = 6.0*can["area"]*(P["layout"]["canard"]["ar"]/1.8)**0.5
    jobs = [("wing_panel", d.wing, mm["wing_kg_m2_planform"]*d.wing["area"]-red, 0.5*0.7*n_lim*ult*W*(1-0.15), False, P["wing_structure"]["ts_mm"]*1e-3),
            ("canard_panel", can, m_canard, ult*qmax*(can["area"]/2)*cla*np.radians(5.0), False, None),
            ("fin", d.vtail, P["fin_structure"] and 0.756, ult*qmax*d.vtail["area"]*cla*np.radians(4.0), True, None)]
    res = {}
    for name, s, m, load, vert, ts in jobs:
        path, info = xf.solid_surface_deck(name, s, m, load, vertical=vert, case_dir=case, ts=ts)
        r = xf.run_ccx(path); r.update(info); r["load_N"] = round(float(load), 1); res[name] = r; print(name, {k: v for k, v in r.items() if k != "rho"})
    p, info = xf.frame_deck("engine_mount_frame", d, case); r = xf.run_ccx(p); r.update(info); res["engine_mount_frame"] = r; print("frame", r)
    res["_note"] = "Wing load = 0.5*0.7*6 g*1.5*W with 15 % relief from the canard carrying trim lift (ASSUMED); homogeneous-equivalent solid, not a shell/sandwich model; the engine cut-out through the wing root is NOT modelled (open item)."
    json.dump(res, open(os.path.join(ROOT, "analysis", "revE_fea.json"), "w"), indent=1, default=float); return res
if __name__ == "__main__": run()
