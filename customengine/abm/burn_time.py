"""Burn duration 15/20/25 s at 2000 K: heat-sink liner gauge by station (outer layer unfuelled w 0.7, no late fuelling), mass, fuel; lighting envelope at M0.9.  -> out/burn_time.json"""
import io, contextlib, json, math, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import light21 as L, burner as B
x = L.x; out = {}
for burn in (15., 20., 25.):
    pk = {t: L.peaks(2000., t, 99., burn=burn) for t in (0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.5)}
    for lim in (1400., 1450.):
        tx = [next((t for t in sorted(pk) if pk[t][i] <= lim), 2.0) for i in range(len(x))]
        segs = []; cur = tx[0]; s0 = x[0]
        for xi, ti in zip(x, tx):
            if ti != cur: segs.append((round(float(s0), 2), round(float(xi), 2), cur)); cur = ti; s0 = xi
        segs.append((round(float(s0), 2), 0.40, cur))
        out[f"{int(burn)}|{int(lim)}"] = dict(mass_kg=L.liner_mass(tx), segs=segs, peak_0p5=float(pk[0.5].max()), peak_0p8=float(pk[0.8].max()), peak_1p0=float(pk[1.0].max()), uniform_mass={t: L.liner_mass([t]*len(x)) for t in (0.5, 0.8, 1.0)})
    fuel = 0.0174*burn; out[f"{int(burn)}|fuel_kg"] = fuel
    print(int(burn), "s: fuel", round(fuel, 3), "kg;", {k: (round(v["mass_kg"], 2), v["segs"], round(v["peak_0p5"]), round(v["peak_1p0"])) for k, v in out.items() if k.startswith(str(int(burn))+"|1")}, flush=True)

json.dump(out, open("out/burn_time.json", "w"), indent=1, default=float)
