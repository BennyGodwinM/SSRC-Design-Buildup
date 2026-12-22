"""Reduce cfd/converge/results/runs_lowspeed.jsonl to tables + figures. python3 reduce.py <tag> <nominal_canard_area_m2>
Outputs cfd/lowspeed/<tag>_table.json, <tag>_table.csv, figs/<tag>_*.png.  Cm: nose-up positive, about x_cg 2.0066 m, S 0.25 m2, cbar 0.4835 m."""
import json, sys, os, collections
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); tag, anom = sys.argv[1], float(sys.argv[2])
rows = [json.loads(l) for l in open(os.path.join(HERE, "..", "converge", "results", "runs_lowspeed.jsonl"))]
rows = [r for r in rows if r["tag"] == tag]
def key(r): return ("off" if r.get("canard_off") else r.get("canard_area") or anom, r["level"], r["canard"], r["alpha"])
D = {key(r): r for r in rows}                       # later runs replace earlier ones
areas = sorted({k[0] for k in D if k[0] != "off"})
os.makedirs(os.path.join(HERE, "figs"), exist_ok=True)
out = [dict(area=k[0], level=k[1], canard_deg=k[2], alpha_deg=k[3], CL=r["CL"], CD_pressure=r["CD"], Cm=r["Cm"], CL_iter_spread=r["CL_spread"], Cm_iter_spread=r["Cm_spread"], cells=r["cells"]) for k, r in sorted(D.items(), key=lambda kv: str(kv[0]))]
json.dump(out, open(os.path.join(HERE, f"{tag}_table.json"), "w"), indent=1)
open(os.path.join(HERE, f"{tag}_table.csv"), "w").write("area,level,canard_deg,alpha_deg,CL,CD_pressure,Cm\n" + "\n".join(f"{o['area']},{o['level']},{o['canard_deg']},{o['alpha_deg']},{o['CL']:.5f},{o['CD_pressure']:.5f},{o['Cm']:.5f}" for o in out))
# canard derivatives at alpha 4 (medium) and by alpha (coarse)
der = {}
for a in areas:
    for lv in ("medium", "coarse"):
        for al in (0, 4, 8, 12, 14):
            c = {k[2]: r for k, r in D.items() if k[0] == a and k[1] == lv and k[3] == al}
            if 0 in c and 10 in c: der[f"{a}|{lv}|a{al}|0-10"] = dict(dCm=(c[10]["Cm"] - c[0]["Cm"]) / 10, dCL=(c[10]["CL"] - c[0]["CL"]) / 10)
            if 10 in c and 20 in c: der[f"{a}|{lv}|a{al}|10-20"] = dict(dCm=(c[20]["Cm"] - c[10]["Cm"]) / 10, dCL=(c[20]["CL"] - c[10]["CL"]) / 10)
json.dump(der, open(os.path.join(HERE, f"{tag}_canard_derivs.json"), "w"), indent=1)
# GCI at alpha 4, canard 0 (Roache, r = 1.4, Fs 1.25)
for a in areas:
    g = [D.get((a, l, 0, 4)) for l in ("coarse", "medium", "fine")]
    if all(g):
        res = {}
        for q in ("CL", "Cm"):
            f3, f2, f1 = (x[q] for x in g); r = 1.4
            e32, e21 = f3 - f2, f2 - f1
            p = np.log(abs(e32 / e21)) / np.log(r) if e32 * e21 > 0 and e21 != 0 else None
            gci = 1.25 * abs(e21 / f1) / (r ** p - 1) if p else None
            res[q] = dict(coarse=f3, medium=f2, fine=f1, p=p, GCI_fine=gci, monotone=bool(e32 * e21 > 0))
        json.dump(res, open(os.path.join(HERE, f"{tag}_gci_{a}.json"), "w"), indent=1)
# figures
fig, ax = plt.subplots(1, 2, figsize=(10, 4)); cols = {0: "#4a9eff", 10: "#f5a623", 20: "#e0556a"}
for a, ls in zip(areas, ("-", "--")):
    for c in (0, 10, 20):
        pts = sorted((k[3], r) for k, r in D.items() if k[0] == a and k[1] == "coarse" and k[2] == c)
        if pts: ax[0].plot([p[0] for p in pts], [p[1]["CL"] for p in pts], ls, marker="o", color=cols[c], label=f"{a} m2, {c} deg"); ax[1].plot([p[0] for p in pts], [p[1]["Cm"] for p in pts], ls, marker="o", color=cols[c])
ax[0].set(xlabel="alpha (deg)", ylabel="CL"); ax[1].set(xlabel="alpha (deg)", ylabel="Cm (nose-up +)"); ax[0].legend(fontsize=7); [x.grid(alpha=.3) for x in ax]
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", f"{tag}_sweep.png"), dpi=130)
print(len(rows), "runs;", len(out), "table rows"); print(json.dumps(der, indent=0)[:1500])
