"""Assemble the scheduled gain table (JSON + CSV) from analysis/sas/robust_pitch.json (pitch nodes) and analysis/sas/lat_design.json (roll/yaw, nearest Mach point).
python3 -m ssrc.sas.gain_table -> analysis/sas/gain_schedule.json, sim/sas/gain_schedule.csv"""
import json, os, numpy as np
from .plant import envelope
from .robust import NODES
from ..design import ROOT
LAT_MAP = {0.25: "takeoff", 0.40: "climb_0.4", 0.60: "climb_0.6", 0.80: "accel_0.8", 0.90: "trans_0.9", 0.95: "trans_0.95", 1.00: "trans_1.0", 1.05: "dash_1.05_60", 1.10: "dash_1.1_60", 1.20: "dash_1.2_60", 1.30: "placard_1.3_4km_30"}
def build(table="A", path_p=None, path_l=None):
    d = os.path.join(ROOT, "analysis", "sas"); J = json.load(open(path_p or os.path.join(d, "robust_pitch.json"))); R = dict(J["nodes"]); R.update(J["nodesB"] if table == "B" else {}); Lt = json.load(open(path_l or os.path.join(d, "lat_design.json"))); env = envelope()
    from .robust import build as bp
    T = dict(M=[], qp=[], ql=[], pitch=[], lat=[], node=[])
    for n in NODES:
        r = R[n[0]]; ln = LAT_MAP[round(n[1], 2)]; l = Lt[ln]["150.0"]
        T["M"].append(n[1]); T["qp"].append(float(bp(n[0], n[1], n[2], 0.0, n[3]).q)); T["ql"].append(float(env[ln].q)); T["pitch"].append(r["g"]); T["lat"].append(l["g"]); T["node"].append(n[0])
    return T
if __name__ == "__main__":
    d = os.path.join(ROOT, "analysis", "sas")
    for tb in ("B",): json.dump(build(tb), open(os.path.join(d, "gain_schedule_B.json"), "w"), indent=1)
    T = build("A"); json.dump(T, open(os.path.join(d, "gain_schedule.json"), "w"), indent=1)
    os.makedirs(os.path.join(ROOT, "sim", "sas"), exist_ok=True)
    with open(os.path.join(ROOT, "sim", "sas", "gain_schedule.csv"), "w") as f:
        f.write("node,M,q_pitch_Pa,Kq_rad_per_radps,Kn_rad_per_g,Ki_rad_per_g_s,q_lat_Pa,Kp_rad_per_radps,Kip_rad_per_rad,Kr_rad_per_radps,Kay_rad_per_g\n")
        for i in range(len(T["M"])): f.write(",".join([T["node"][i], "%.2f" % T["M"][i], "%.0f" % T["qp"][i]]+["%.5g" % x for x in T["pitch"][i]]+["%.0f" % T["ql"][i]]+["%.5g" % x for x in T["lat"][i]])+"\n")
    print(open(os.path.join(ROOT, "sim", "sas", "gain_schedule.csv")).read())
