"""Component masses and x centroids (fuselage station, m) of ABM-1 R-lite on G.2 (exit plane 1.85 m, ends 2.57 m), as designed and most-forward.  -> out/cg_items.json, cg_items.csv"""
import json, csv, numpy as np
x = np.linspace(1.85, 2.57, 721); r = np.interp(x-1.85, [0, .15, .55, .72], [52, 63.5, 63.5, 45.0]); cen_area = float(np.sum(x*r)/np.sum(r))
LINE = 0.085; HARN = 0.06 + 0.04 + 0.02       # kg/m: 6 mm 316 fuel line filled; sensor+TC cable; pump power; HV ignition lead
# name, mass kg, x as designed, x most-forward, how far forward and why, harness/line penalty per metre moved (kg/m)
I = [("Flange adapter + V-band", 0.10, 1.855, 1.855, "fixed at the engine flange", 0),
 ("Diffuser", 0.15, 1.93, 1.93, "fixed", 0),
 ("Spray bars (6)", 0.14, 1.974, 1.974, "fixed at x_rel 124 mm", 0),
 ("Fuel manifolds A+B", 0.10, 1.97, 1.97, "fixed at the bar plane", 0),
 ("V-gutter ring + struts", 0.16, 2.015, 2.015, "fixed", 0),
 ("Burner liner (0.5 mm IN625)", 0.71, 2.20, 2.20, "fixed", 0),
 ("Nozzle petals, seals", 0.30, 2.49, 2.49, "fixed", 0),
 ("Nozzle ring, release pin, servo", 0.12, 2.42, 2.42, "fixed (servo could sit 0.1 m forward on a rod: no gain)", 0),
 ("Heat shield (0.2 mm Ti)", 0.22, round(cen_area, 3), round(cen_area, 3), "fixed", 0),
 ("Insulation (4 mm fibre + 2 mm aerogel)", 0.25, round(cen_area, 3), round(cen_area, 3), "fixed", 0),
 ("Brackets, slide mount (2 hardpoints 1.95 and 2.25 m)", 0.20, 2.10, 2.10, "fixed", 0),
 ("Igniter plug in gutter wake", 0.02, 2.02, 2.02, "fixed", 0),
 ("Igniter exciter (CDI)", 0.06, 2.05, 1.75, "0.3 m forward; HV lead stays under 0.4 m", HARN*0.0+0.02),
 ("Reheat pump", 0.18, 2.05, 1.60, "0.45 m forward into the engine bay beside the main pump; supply line + power cable", LINE+0.04),
 ("Reheat valves (2 in series) + purge valve", 0.12, 2.00, 1.95, "keep within 0.1 m of the manifold (dead volume, response)", LINE),
 ("Reheat controller board", 0.06, 2.05, 1.60, "0.45 m forward; sensor cable 1.2 x length", HARN),
 ("Sensors (4 skin TCs, pt7 tap, position switch)", 0.04, 2.20, 2.20, "fixed", 0),
 ("Lines, fittings, harness, fasteners, hot-gas seals (not itemised above)", 0.23, 2.15, 2.15, "fixed; grows 0.085 kg/m of fuel line and 0.12 kg/m of cable per metre an item is moved forward", 0)]
rows = []; 
for n, m, xa, xf, why, pen in I: rows.append(dict(item=n, mass_kg=m, x_designed_m=xa, x_forward_m=xf, moved_m=round(xa-xf, 3), penalty_kg=round(pen*(xa-xf), 3), note=why))
gm = sum(r_["mass_kg"] for r_ in rows); pen = sum(r_["penalty_kg"] for r_ in rows)
# engine-group items that belong to the module booking
extra = [("Stock tail pipe + nozzle removed", -0.354, 1.80, 1.80, "assumed 0.054 m ahead of the exit plane (ASSUMED)"), ("Relight system (starter-side igniter, valve)", 0.10, 1.55, 1.55, "engine bay (ASSUMED)"), ("Engine controller delta (ECU replacement)", 0.05, 1.20, 1.20, "avionics bay (ASSUMED)")]
def cen(items, key): return sum(i["mass_kg"]*i[key] for i in items)/sum(i["mass_kg"] for i in items)
mod = rows; ex = [dict(item=n, mass_kg=m, x_designed_m=a, x_forward_m=f, moved_m=0.0, penalty_kg=0.0, note=w) for n, m, a, f, w in extra]
out = dict(module_items_kg=gm, module_centroid_designed=cen(mod, "x_designed_m"), module_centroid_forward=cen(mod, "x_forward_m"), forward_penalty_kg=pen,
           net_kg_designed=gm+sum(e["mass_kg"] for e in ex), net_kg_forward=gm+pen+sum(e["mass_kg"] for e in ex),
           net_centroid_designed=cen(mod+ex, "x_designed_m"), net_centroid_forward=cen([dict(r_, mass_kg=r_["mass_kg"]) for r_ in mod]+ex, "x_forward_m"),
           moment_designed_kgm=sum(r_["mass_kg"]*r_["x_designed_m"] for r_ in mod), note="net = module items - removed tail + relight + ECU; forward layout adds the line and cable penalty at the forward-moved mass centroid (penalty mass placed halfway)")
# net centroid forward including penalty mass at midpoint of moved items
pm = sum(r_["penalty_kg"] for r_ in mod); xm = np.mean([ (r_["x_designed_m"]+r_["x_forward_m"])/2 for r_ in mod if r_["penalty_kg"] > 0]) if pm else 0
tot_m = sum(r_["mass_kg"] for r_ in mod+ex)+pm; mom = sum(r_["mass_kg"]*r_["x_forward_m"] for r_ in mod+ex)+pm*xm; out["net_centroid_forward"] = mom/tot_m; out["net_kg_forward"] = tot_m
json.dump(dict(out, items=rows+ex), open("out/cg_items.json", "w"), indent=1)
with open("out/cg_items.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows+ex)
for r_ in rows+ex: print(f"{r_['item'][:52]:52s} {r_['mass_kg']:6.3f} kg  x {r_['x_designed_m']:.3f} -> {r_['x_forward_m']:.3f}  +{r_['penalty_kg']:.3f}")
print({k: round(v, 3) for k, v in out.items() if isinstance(v, float)})
