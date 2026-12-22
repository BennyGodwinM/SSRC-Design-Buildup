"""Fuselage FE reruns at lean gauges (levers 5, 6): aft Ti tube 0.3 mm, Inconel 0.25 mm. Uses fus_fea.main; results copied to structlight/out/, the fuselage thread's files are restored.
FUS_VARIANT=lean2 PYTHONPATH=src python3 -m structlight.fus_trials   (run from repo root)"""
import os, json, sys, shutil, subprocess
os.environ["FUS_VARIANT"] = "lean2"
from ssrc import fus_size as fs, fus_fea
if os.environ.get("SSRC_REV") == "F":
    from structlight import fusF; fusF.apply(fs.DESIGN)
tz5, tz6 = float(sys.argv[1]) if len(sys.argv) > 1 else 0.3, float(sys.argv[2]) if len(sys.argv) > 2 else 0.25
fs.DESIGN["Z5 aft structural tube"]["t_metal"] = tz5*1e-3; fs.DESIGN["Z6 hot tail tube (Inconel)"]["t_metal"] = tz6*1e-3
fus_fea.main(("buckle", "thermal_flight", "thermal_soak"))
from ssrc.fus_core import OUT
jf = os.path.join(OUT, "fea_results_lean2.json"); r = json.load(open(jf))
os.makedirs("structlight/out", exist_ok=True); json.dump({k: r[k] for k in ("buckle", "thermal_flight", "thermal_soak")}, open(f"structlight/out/fus_fea_Z5_{tz5}_Z6_{tz6}.json", "w"), indent=1)
