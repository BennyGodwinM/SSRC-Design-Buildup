"""Chute-assisted brake resize, overrun case, retract-rating check. SSRC_REV=F PYTHONPATH=src python3 gear_f/src/chute_f.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src")); sys.path.insert(0, os.path.dirname(__file__))
from ssrc.gear import loads
from ssrc.atmos import G0
OUT = os.path.join(os.path.dirname(__file__), "..", "out"); KT = 0.514444; FT = 3.28084; RHO = 1.225
M = 22.9; S = 0.25

def roll(Vkt, mu=0.35, t_delay=0.5, chute=0.4, t_ch=1.0, E_cap=None, mu_fade=0.10, m=M, dt=0.005, idle=30.0):
    V = Vkt*KT; x = t = E = 0.0; W = m*G0
    while V > 0.5:
        q = 0.5*RHO*V*V; N = max(W-q*S*0.05, 0); faded = E_cap is not None and E >= E_cap
        Fb = (mu_fade if faded else mu)*N if t >= t_delay else 0.015*N
        Dch = q*chute*min(1.0, max(0.0, t-t_ch)) if chute else 0.0
        dec = (q*S*0.026+idle+Fb+Dch)/m; E += Fb*V*dt; V -= dec*dt; x += V*dt; t += dt
    return x*FT, E/1e3, t

res = {}
cases = [(mu, td) for mu in (0.35, 0.25) for td in (0.5, 1.5)]
chute_rows = [dict(mu=mu, delay=td, roll_ft=r[0], E_kJ=r[1]) for mu, td in cases for r in [roll(112.0, mu, td, 0.4)]]
nochute_rows = [dict(mu=mu, delay=td, roll_ft=r[0], E_kJ=r[1]) for mu, td in cases for r in [roll(112.0, mu, td, 0.0)]]
res["chute_cases"] = chute_rows; res["nochute_cases"] = nochute_rows
E_chute = max(r["E_kJ"] for r in chute_rows); E_no = max(r["E_kJ"] for r in nochute_rows)
c, dT = 500.0, 500.0
rot = lambda E_kJ, margin=1.25: E_kJ*1e3*margin/(c*dT)*1.2
res["rotor_no_chute_kg"] = rot(E_no, 1.0); res["rotor_chute_kg"] = rot(E_chute); res["rotor_saving_kg"] = res["rotor_no_chute_kg"]-res["rotor_chute_kg"]
# overrun (chute fails): rotor thermal capacity to 850 C-class limit then fade
m_eff = res["rotor_chute_kg"]/1.2; E_cap = m_eff*c*(850-20)
res["E_cap_kJ"] = E_cap/1e3
res["overrun"] = [dict(mu=mu, delay=td, roll_ft=r[0], E_kJ=r[1]) for mu, td in cases for r in [roll(112.0, mu, td, 0.0, E_cap=E_cap)]]
res["overrun_runway_ft_p100"] = max(r["roll_ft"] for r in res["overrun"])
# chute load
q_dep = 0.5*RHO*(105*KT)**2; Fss = q_dep*0.4; res["chute_load_N"] = dict(q_Pa=q_dep, F_steady=Fss, F_limit=Fss*1.7, F_ult=Fss*1.7*1.5)
# chute mass bottom-up
res["chute_mass"] = [("Canopy + pilot chute + deployment bag (Fruity Chutes fixed-wing kit class, canopy ~0.4 m2 CdA)", 0.07, 0.10, 0.16), ("Riser + harness, >=2.2 kN ultimate (1,000 lb Spectra; the 400 lb kit riser is too weak)", 0.03, 0.04, 0.06),
                     ("Canister tube + spring door (3D printed PA-CF)", 0.04, 0.06, 0.09), ("Release servo 12-16 g class + lead", 0.015, 0.02, 0.03), ("Aft hardpoint to tail frame (CFRP doubler, aluminum eye)", 0.02, 0.03, 0.05)]
res["chute_total"] = [sum(r[i] for r in res["chute_mass"]) for i in (1, 2, 3)]
# retract rating: loads at landing mass 22.9 kg, 2.13 m/s sink
ratio = M/20.0; res["rating"] = dict(landing_mass=M, rated_kg=20.0, load_ratio_vs_rating=ratio)
res["stroke_m"] = {f"n{n}": loads.energy_stroke(M, 2.13, n) for n in (3, 4, 5, 6)}
res["rating"]["stroke_avail_m"] = 0.040
res["rating"]["er200_unit_g"] = 234; res["rating"]["er150_unit_g"] = 144; res["rating"]["fallback_mass_add_kg"] = 3*(0.234-0.144)
ml = json.load(open(os.path.join(OUT, "mass_f.json")))["concepts"]["H"]; res["H_nom"] = ml["nom"]; res["H_p50"] = ml["mc"]["p50"]
res["net_er150"] = dict(nom=ml["nom"]-res["rotor_saving_kg"]+res["chute_total"][1], p50=ml["mc"]["p50"]-res["rotor_saving_kg"]+res["chute_total"][1])
res["net_er200"] = {k: v+res["rating"]["fallback_mass_add_kg"] for k, v in res["net_er150"].items()}
json.dump(res, open(os.path.join(OUT, "chute_f.json"), "w"), indent=1, default=float)
print(json.dumps({k: res[k] for k in ("chute_cases", "nochute_cases", "rotor_no_chute_kg", "rotor_chute_kg", "rotor_saving_kg", "E_cap_kJ", "overrun", "chute_load_N", "chute_total", "stroke_m", "rating", "net_er150", "net_er200")}, indent=1, default=float))
