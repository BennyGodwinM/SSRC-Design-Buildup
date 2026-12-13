"""Collects Rev C results (fin scan, 3-D CFD, performance, mass, S&C) into analysis/revC_results.json; `rows` feeds the workbook CFD_RevC sheet.
python3 -m ssrc.revC_results"""
import json, os, numpy as np
from .design import Design, load, ROOT
from .performance import Perf
from .mass import summary
from .stability import Stab
from .atmos import isa
N2LBF, KG2LB, M2FT = 0.2248089, 2.2046226, 3.2808399

def J(n): return json.load(open(os.path.join(ROOT, "analysis", n)))

def perf_table(d, alts=(3000, 4000, 5000, 6000)):
    Pf = Perf(d); m = Pf.m0-0.5*Pf.fuel0; out = {}
    for h in alts:
        out[str(h)] = dict(TD={str(M): Pf.thrust(M, h)[0]/Pf.drag(M, h, m) for M in (1.02, 1.1, 1.2)}, maxM=Pf.max_level_mach(h), maxM_m15=Pf.max_level_mach(h, margin=1.15),
                           T_N={str(M): Pf.thrust(M, h)[0] for M in (1.02, 1.1, 1.2)}, D_N={str(M): Pf.drag(M, h, m) for M in (1.02, 1.1, 1.2)})
    return out

def build():
    d = Design(); P = d.p; ms = summary(d); S = Stab(d)
    out = dict(mass=ms["mass"], cap=P["mission"]["mtow_kg"], fuel=P["mass_kg"]["fuel"])
    v = d.vtail; out["fin"] = {k: float(v[k]) for k in ("area", "ar", "taper", "tc", "semi", "cr", "ct", "mac", "x_le")}
    out["fin"]["sweep_le_deg"] = float(np.degrees(v["sweep_le"])); out["fin"]["sweep_mid_deg"] = float(np.degrees(v["sweep_mid"]))
    out["cn_beta"] = {str(M): float(S.derivs(M)["Cn_b"]) for M in (0.3, 0.6, 0.9, 1.02, 1.1, 1.2, 1.3)}
    out["performance"] = perf_table(d)
    rows = []
    def add(name, val, us, k, si, note=""): rows.append([name, round(val*k, 3), us, round(val, 3), si, note])
    fs = J("fin_scan.json")
    for r in fs: add(f"Fin-on-cylinder {r['name']} M{r.get('M', 1.1)} {r.get('level', 'L3')}: fin pressure drag", r["fin_N"], "lbf", N2LBF, "N", f"area {r['area']:.3f} m2, t/c {r['tc']}")
    out["rows"] = rows
    return out

if __name__ == "__main__":
    o = build(); json.dump(o, open(os.path.join(ROOT, "analysis", "revC_results.json"), "w"), indent=1, default=float); print(json.dumps({k: o[k] for k in ("mass", "fin", "cn_beta")}, indent=1))
