"""Rev D results (2026-12-13): aft-body redesign + engine study -> analysis/revD_results.json. Rev C is rebuilt from analysis/revC_params_snapshot.json."""
import json, os, numpy as np
from .design import Design, load, ROOT
from .mass import summary
from .stability import Stab
from .performance import Perf
from .aero import Aero
from .atmos import isa
from .revC_results import perf_table
def J(n): return json.load(open(os.path.join(ROOT, "analysis", n)))

def breakdown(d, M=1.1, h=3000.0):
    A = Aero(d, h); Pf = Perf(d, A); m = Pf.m0-0.5*Pf.fuel0
    T_, p_, rho, a, mu = isa(h); q = 0.5*float(rho)*(M*float(a))**2; S = d.Sref
    D, c, q, CL = A.drag(M, m*9.80665, h)
    tab = d.p["cfd_fuselage"]["table"]; Ms = sorted(float(k) for k in tab)
    body = float(np.interp(M, Ms, [tab[str(k) if str(k) in tab else repr(k)]["DoQ"] for k in Ms]))*q
    return dict(total=float(D), friction=float(q*S*c["fric"]), base=float(q*S*c["base"]), wave_total=float(q*S*c["wave"]), body_cfd=body, wing_tail_fin=float(q*S*c["wave"]-body), induced=float(q*S*c["ind"]))

def snap(d):
    S = Stab(d); ms = summary(d)
    st = {}
    for M in (0.3, 0.95, 1.1, 1.2):
        al, de, D = S.trim(M); st[str(M)] = dict(SM_pct=float(D["SM"]*100), Cn_b=float(D["Cn_b"]), delta_deg=float(de), alpha_deg=float(al), Cm_a=float(D["Cm_a"]))
    return dict(mass=ms["mass"], x_cg=ms["x_cg"], fuel=d.p["mass_kg"]["fuel"], L=d.L, r_max=float(d.r.max()), x_eng_face=d.x_eng_face, tail_gap=d.p["engine"]["tail_gap"],
                wing_x_le=d.wing["x_le"], stab=st, bd={str(M): breakdown(d, M) for M in (1.02, 1.1, 1.2)}, perf=perf_table(d, (3000, 4000, 5000, 6000, 7000)),
                profile=dict(x=d.x[::6].tolist(), r=d.r[::6].tolist()))

def build():
    C = snap(Design(load(os.path.join(ROOT, "analysis", "revC_params_snapshot.json")))); D = snap(Design())
    out = dict(revC=C, revD=D, aft=J("aft_study.json"), engines=J("engine_study.json"))
    try: out["mc"] = J("mc_revD.json")
    except Exception: pass
    json.dump(out, open(os.path.join(ROOT, "analysis", "revD_results.json"), "w"), indent=1, default=float); return out

if __name__ == "__main__":
    o = build()
    for k in ("revC", "revD"):
        v = o[k]; print(k, round(v["mass"], 2), {M: {a: round(b) for a, b in x.items()} for M, x in v["bd"].items()}["1.1"], {h: round(p["TD"]["1.1"], 2) for h, p in v["perf"].items()})
