"""Calibrate the supersonic yaw model against the sideslip CFD (fin/results/cfd_beta.json, tag revE_b3): kv scales the fin term, kB the body term.
PYTHONPATH=src python3 -m fin.calibrate -> fin/results/calibration.json"""
import os, json
from ssrc.reve import load_E, RevE
HERE = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(HERE, "results", "cfd_beta.json"))); c = [r for r in rows if r["tag"] == "revE_b3"][0]
P = load_E(); R = RevE(P, 0.0); R.set_fuel(0.0, 0.6); D = R.st.derivs(1.1, 3000.0)
out = dict(cfd=c, model=dict(Cn_b_v=float(D["Cn_b_v"]), Cn_b_B=float(D["Cn_b_B"]), Cn_b=float(D["Cn_b"]), Cy_b=float(D["Cy_b"])), kv=c["fin"]["Cn_b"]/float(D["Cn_b_v"]), kB=c["rest"]["Cn_b"]/float(D["Cn_b_B"]),
           Cn_b_total_cfd=c["total"]["Cn_b"], Cn_b_total_model=float(D["Cn_b"]), note="Euler pressure forces; fin = surface cells above body envelope. kB applied M0.9-1.05 smoothstep and held above (like cfd_pitch_cal).")
json.dump(out, open(os.path.join(HERE, "results", "calibration.json"), "w"), indent=1); print(json.dumps({k: out[k] for k in ("kv", "kB", "Cn_b_total_cfd", "Cn_b_total_model")}))
