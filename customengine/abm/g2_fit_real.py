"""Fit of ABM-1 (127 mm, O6, Cv 0.99 nozzle) to the ACTUAL G.2 long skin table (/mnt/project-files/cadasm/g2/oml_table_G2_long.csv).  Available inner radius = r_oml - 0.4 mm skin.
Required = liner r + 0.5 + 11.2 (hybrid stack + 5 mm gap), nozzle blanketed (+11.7) or bare (+3.5).  -> out/g2_fit_real.json, out/g2_min_skin.csv"""
import csv, json, numpy as np, math
rows = list(csv.DictReader(open("/mnt/project-files/cadasm/g2/oml_table_G2_long.csv"))); X = np.array([float(r["x_m"]) for r in rows]); R = np.array([float(r["r_oml_mm"]) for r in rows])
avail = lambda x: np.interp(x, X, R)-0.4
def prof(xe, Ld, Lb, Ln, D=127.0, r0=52.0, Dt=90.0, n=721):
    x = np.linspace(0, Ld+Lb+Ln, n); r = np.where(x <= Ld, r0+(D/2-r0)*x/Ld, np.where(x <= Ld+Lb, D/2, D/2+(Dt/2-D/2)*(x-Ld-Lb)/Ln)); return xe+x, r
def fit(xe, Ld, Lb, Ln, **kw):
    x, r = prof(xe, Ld, Lb, Ln, **kw); noz = x > xe+Ld+Lb; res = {}
    for nm, add in (("blanketed", np.where(noz, 11.7, 11.7)), ("bare_nozzle", np.where(noz, 3.5, 11.7))):
        m = avail(x)-(r+add); i = int(m.argmin()); res[nm] = dict(worst_margin_mm=float(m.min()), x_worst=float(x[i]), x_end=float(x[-1]))
    return res, x, r
out = {}
for nm, (xe, Ld, Lb, Ln) in {"V1 as booked: diffuser 0.20, burner 0.40, nozzle 0.12 (exit 1.85)": (1.85, 0.20, 0.40, 0.12), "V2 diffuser 0.15, burner 0.40, nozzle 0.17": (1.85, 0.15, 0.40, 0.17),
                              "V3 diffuser 0.12, burner 0.40, nozzle 0.20": (1.85, 0.12, 0.40, 0.20), "V4 diffuser 0.20, burner 0.35, nozzle 0.17 (short burner)": (1.85, 0.20, 0.35, 0.17), "V5 booked, exit plane 1.78": (1.78, 0.20, 0.40, 0.12)}.items():
    out[nm] = fit(xe, Ld, Lb, Ln)[0]; print(nm, {k: {a: round(b, 2) for a, b in v.items()} for k, v in out[nm].items()})
# minimum skin for the untapered booked V1 (blanketed): required r_oml(x) = r+11.7+0.4
x, r = prof(1.85, 0.20, 0.40, 0.12)
with open("out/g2_min_skin.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["x_m", "required_r_oml_blanketed_mm", "required_r_oml_bare_nozzle_mm", "actual_r_oml_mm", "shortfall_blanketed_mm"])
    for i in range(0, len(x), 12):
        rb = r[i]+11.7+0.4; rn = r[i]+(3.5 if x[i] > 1.85+0.6 else 11.7)+0.4; a = float(np.interp(x[i], X, R)); w.writerow([round(x[i], 4), round(rb, 2), round(rn, 2), round(a, 2), round(max(0.0, rb-a), 2)])
sf = [(float(x[i]), float(r[i]+12.1-np.interp(x[i], X, R))) for i in range(len(x))]; mx = max(sf, key=lambda t: t[1]); out["V1 max shortfall (blanketed), x"] = mx
print("V1 max shortfall", mx); json.dump(out, open("out/g2_fit_real.json", "w"), indent=1)
