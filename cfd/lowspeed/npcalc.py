"""Neutral point and re-referenced moments from runs_lowspeed.jsonl / runs_ground.jsonl (tag g0). python3 npcalc.py
Cm about x_new = Cm_ref + (x_new - 2.0066)/0.4835 * CN, CN = CL cos a + CD sin a. NP: x_np = 2.0066 - 0.4835 dCm_ref/dCN between alphas (canard fixed)."""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); XR, CB = 2.0066, 0.4835
R = []
for f, env in (("runs_lowspeed.jsonl", "air"), ("runs_ground.jsonl", "gnd")):
    p = os.path.join(HERE, "..", "converge", "results", f)
    if os.path.exists(p): R += [dict(json.loads(l), env=env) for l in open(p) if json.loads(l)["tag"] == "g0"]
def key(r): return (r["env"], r["level"], r.get("canard_area") or 0.068, r["canard"], r.get("elevon") or 0, bool(r.get("canard_off")))
G = {}
for r in R:
    a = math.radians(r["alpha"]); r["CN"] = r["CL"] * math.cos(a) + r["CD"] * math.sin(a); G.setdefault(key(r), {})[r["alpha"]] = r
out = {"np": [], "cm_at": []}
for k, d in sorted(G.items(), key=str):
    al = sorted(d)
    for a0, a1 in zip(al, al[1:]):
        r0, r1 = d[a0], d[a1]
        if r1["CN"] != r0["CN"]: out["np"].append(dict(env=k[0], level=k[1], area=k[2], canard=k[3], elevon=k[4], a0=a0, a1=a1, x_np=XR - CB * (r1["Cm"] - r0["Cm"]) / (r1["CN"] - r0["CN"])))
    for a in al:
        r = d[a]; out["cm_at"].append(dict(env=k[0], level=k[1], area=k[2], canard=k[3], elevon=k[4], alpha=a, CL=r["CL"], CD=r["CD"], **{f"Cm_x{x}": r["Cm"] + (x - XR) / CB * r["CN"] for x in (1.4625, 1.50, 1.65)}))
json.dump(out, open(os.path.join(HERE, "g0_np_moments.json"), "w"), indent=1)
for n in out["np"]:
    if n["canard"] == 0 and n["elevon"] == 0 and n["area"] == 0.068: print(n["env"], n["level"], n["a0"], "-", n["a1"], "x_np %.3f" % n["x_np"])
