"""Trimmed CL against alpha for G.0 landing. Reads runs_lowspeed.jsonl (free air, tag g0, medium) and runs_ground.jsonl.
Moments re-referenced from x 2.0066 m to the G.0 CG: Cm_cg = Cm - (2.0066 - x_cg)/cbar * CN, CN = CL cos a + CD sin a (CD pressure only).
Canard effect is linear between the 0 and 10 deg medium runs; trim deflection = -Cm_cg(0) / dCm/ddelta. python3 trim.py [x_cg_m=1.4625]"""
import json, os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); XC = float(sys.argv[1]) if len(sys.argv) > 1 else 1.4625
XR, CB, S = 2.0066, 0.4835, 0.25
def load(f, key):
    p = os.path.join(HERE, "..", "converge", "results", f)
    return {key(r): r for r in map(json.loads, open(p)) if r["tag"] == "g0"} if os.path.exists(p) else {}
air = load("runs_lowspeed.jsonl", lambda r: ("air", r["level"], r["alpha"], r["canard"], r.get("elevon", 0) or 0, bool(r.get("canard_off"))))
gnd = load("runs_ground.jsonl", lambda r: ("gnd", r["level"], r["alpha"], r["canard"], r.get("elevon", 0) or 0, False))
D = {**air, **gnd}
def cmcg(r): a = math.radians(r["alpha"]); cn = r["CL"] * math.cos(a) + r["CD"] * math.sin(a); return r["Cm"] - (XR - XC) / CB * cn
out = []
for env in ("air", "gnd"):
    for e in (0, 5, 10):
        for al in (8, 12, 14, 16):
            r0 = D.get((env, "medium", al, 0, e, False)); r1 = D.get((env, "medium", al, 10, e, False)) or D.get((env, "medium", al, 10, 0, False)) if e == 0 else D.get((env, "medium", al, 10, e, False))
            if not r0: continue
            row = dict(env=env, elevon=e, alpha=al, CL0=r0["CL"], CD0=r0["CD"], Cm_cg0=cmcg(r0))
            if r1 and r1 is not r0:
                dcm = (cmcg(r1) - cmcg(r0)) / 10; dcl = (r1["CL"] - r0["CL"]) / 10
                dt = -cmcg(r0) / dcm; row.update(dCm_ddelta=dcm, dCL_ddelta=dcl, delta_trim=dt, CL_trim=r0["CL"] + dcl * dt, CD_trim_nofric=r0["CD"], delta_margin_to_10=10 - dt)
            out.append(row)
json.dump(out, open(os.path.join(HERE, "g0_landing_trim.json"), "w"), indent=1)
q = lambda kt: 0.5 * 1.225 * (kt * 0.514444) ** 2
print("env elev alpha  CL0   Cm_cg0  d_trim  CL_trim  | lift N at 120/145 kt (S 0.25)")
for r in out: print(r["env"], r["elevon"], r["alpha"], "%.3f %+.3f" % (r["CL0"], r["Cm_cg0"]), ("%.1f %.3f | %.0f %.0f" % (r["delta_trim"], r["CL_trim"], r["CL_trim"] * S * q(120), r["CL_trim"] * S * q(145))) if "delta_trim" in r else "")
