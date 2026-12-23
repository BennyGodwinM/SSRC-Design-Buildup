import json, collections
R = collections.defaultdict(dict)
for l in open("results/runs_lowspeed_g.jsonl"):
    r = json.loads(l); R[(r["level"], r["alpha"])][r["cfg"]] = r
Q = 0.5 * 1.225 * (126 * 0.514444) ** 2; S = 0.25; CBAR = 0.4834887
print("level alpha  dCL  dCD(press)  dCm   dwet(m2)  cells(b/f)  ΔL@126kt(N)  ΔM(N·m)")
for (lv, a), d in sorted(R.items()):
    if "base" in d and "fair" in d:
        b, f = d["base"], d["fair"]; dCL = f["CL"] - b["CL"]; dCD = f["CD"] - b["CD"]; dCm = f["Cm"] - b["Cm"]
        print(f"{lv:7s} {a:4g} {dCL:+.4f} {dCD:+.4f} {dCm:+.4f} {f['wet']-b['wet']:.4f} {b['cells']}/{f['cells']} {dCL*Q*S:+.1f} {dCm*Q*S*CBAR:+.2f}  spreads {b['CL_spread']:.4f}/{f['CL_spread']:.4f}")
