"""Rev D engine-thrust study: what engine options close T/D at M1.1-1.2 within the 24.9 kg cap?  python3 -m ssrc.engine_study
Drag is held at the Rev D P1000 body (CFD table) for every option, except a body-area scaling for larger-diameter engines (flagged)."""
import json, os, copy
import numpy as np
from .design import Design, load, ROOT
from .performance import Perf
from .mass import summary
from .engine import ENGINES

OPTS = [("P1000", "Baseline JetCat P1000 (dry)"), ("P1000AB", "P1000 + reheat module (1450 K)"), ("P550AB", "P550 + reheat module"),
        ("TJ100", "PBS TJ100 (1.2 kN)"), ("TJ150", "PBS TJ150 (1.5 kN)")]

def run():
    out = {}
    for key, label in OPTS:
        P = load(); P["engine"]["model"] = key
        d = Design(P); e = d.engine; pf = Perf(d)
        # fuel closure for this engine (reheat burns more fuel in the climb/accel/dash)
        for _ in range(3):
            _, tot, req = pf.mission(); closes = float(req) < 8.0
            P["mass_kg"]["fuel"] = round(float(req), 2) if closes else 3.7; d = Design(P); pf = Perf(d)
        ms = summary(d); m_mid = ms["mass"]-0.5*P["mass_kg"]["fuel"]
        rscale = (float(d.r.max())/float(Design(load()).r.max()))**2
        row = dict(mission_closes=bool(closes), label=label, thrust_sl=e.thrust_sl, mass_engine=e.mass, length=e.length, diameter=e.diameter, mass_total=ms["mass"], cap=P["mission"]["mtow_kg"], margin=P["mission"]["mtow_kg"]-ms["mass"],
                   fuel_kg=P["mass_kg"]["fuel"], body_area_scale=rscale, TD={}, T={}, D={})
        for h in (3000, 4000, 5000):
            for M in (1.02, 1.1, 1.2):
                T = pf.thrust(M, h)[0]; D = pf.drag(M, h, m_mid)
                # body pressure drag (applies to larger AND smaller engines) of the CFD fuselage scales ~ (area)^1 (first-order); apply only to the CFD fuselage part (about 55 % of total at M1.1)
                D2 = D*(1+0.55*(rscale-1))
                row["TD"][f"{h}_{M}"] = float(T/D2); row["T"][f"{h}_{M}"] = float(T); row["D"][f"{h}_{M}"] = float(D2)
        out[key] = row
    # sensitivities on the baseline engine (3 km)
    P = load(); d = Design(P); pf = Perf(d); m_mid = summary(d)["mass"]-0.5*P["mass_kg"]["fuel"]; e = d.engine; sens = {}
    for name, dT, inst in (("T4 -50 K", -50, None), ("T4 +50 K (EGT over limit)", 50, None), ("installation 0.90", 0, 0.90), ("installation 0.97", 0, 0.97)):
        r = {}
        for M in (1.02, 1.1, 1.2):
            F, mf, md = e._cycle(e.t4+dT, M, 3000.0); F *= (inst or P["engine"]["install_loss"]); r[str(M)] = float(F/pf.drag(M, 3000.0, m_mid))
        sens[name] = r
    out["_sens_3km"] = sens
    out["_egt_static_C"] = float(e._last_Tt5-273.15)
    json.dump(out, open(os.path.join(ROOT, "analysis", "engine_study.json"), "w"), indent=1)
    return out

if __name__ == "__main__":
    o = run()
    for k, v in o.items():
        if k.startswith("_"): print(k, v); continue
        print(f"{k:8s} m={v['mass_total']:.2f} (margin {v['margin']:+.2f}) fuel {v['fuel_kg']:.2f}  TD3km: "+" ".join(f"{M}:{v['TD'][f'3000_{M}']:.2f}" for M in (1.02, 1.1, 1.2))+"  TD5km: "+" ".join(f"{M}:{v['TD'][f'5000_{M}']:.2f}" for M in (1.02, 1.1, 1.2)))
