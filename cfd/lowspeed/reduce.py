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
# figures (benny-brand, light mode)
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#E3E5E9", "axes.labelcolor": "#5B6068", "xtick.color": "#5B6068", "ytick.color": "#5B6068", "axes.grid": True, "grid.color": "#E3E5E9", "grid.linewidth": .6, "axes.spines.top": False, "axes.spines.right": False})
cols = {0: BL, 10: AM, 20: CO}; SC = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0   # SC rescales CL, Cm to the actual wing area (0.25/S_wing)
def sweep(q):
    return lambda a, c: sorted((k[3], r[q] * (SC if q in ("CL", "CD") else SC)) for k, r in D.items() if k[0] == a and k[1] == "coarse" and k[2] == c)
fig, ax = plt.subplots(1, 3, figsize=(13, 4))
for a, ls in zip(areas, ("-", "--")):
    for c in (0, 10, 20):
        for j, q in enumerate(("CL", "Cm")):
            pts = sweep(q)(a, c)
            if pts: ax[j].plot([p[0] for p in pts], [p[1] for p in pts], ls, marker="o", ms=4, color=cols[c], label=f"canard {a} m$^2$ ({a/0.0929:.2f} ft$^2$), {c} deg")
        pts = sorted((k[3], r["CL"]) for k, r in D.items() if k[0] == a and k[1] == "coarse" and k[2] == c)
        pc = sorted((k[3], r["Cm"]) for k, r in D.items() if k[0] == a and k[1] == "coarse" and k[2] == c)
        if pts: ax[2].plot([p[1] for p in pts], [p[1] for p in pc], ls, marker="o", ms=4, color=cols[c])
ax[0].set(xlabel="alpha (deg)", ylabel="CL"); ax[1].set(xlabel="alpha (deg)", ylabel="Cm, nose-up +"); ax[2].set(xlabel="CL", ylabel="Cm")
ax[0].legend(fontsize=6, frameon=False); fig.text(.01, .01, f"Rev {tag}: simpleFoam k-omega SST, coarse mesh (~99k cells), 126 kt, pressure forces. Reference S 0.25 m2, cbar 0.4835 m, CG 2.0066 m.", fontsize=7, color="#5B6068")
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(os.path.join(HERE, "figs", f"{tag}_sweep.png"), dpi=130)
fig, ax = plt.subplots(figsize=(6.5, 4))
for a, mk, col in zip(areas, ("o", "s"), (BL, AM)):
    xs = [0, 4, 8, 12, 14]; y1 = [der.get(f"{a}|coarse|a{x}|0-10", {}).get("dCm") for x in xs]; y2 = [der.get(f"{a}|coarse|a{x}|10-20", {}).get("dCm") for x in xs]
    y1[1] = der.get(f"{a}|medium|a4|0-10", {}).get("dCm"); y2[1] = der.get(f"{a}|medium|a4|10-20", {}).get("dCm")
    ax.plot(xs, y1, "-", marker=mk, color=col, label=f"{a} m$^2$, 0-10 deg"); ax.plot(xs, y2, "--", marker=mk, color=col, label=f"{a} m$^2$, 10-20 deg")
ax.set(xlabel="alpha (deg)", ylabel="dCm / d(canard deg), per deg"); ax.legend(fontsize=7, frameon=False); fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", f"{tag}_canard_eff.png"), dpi=130)
print(len(rows), "runs;", len(out), "table rows")
