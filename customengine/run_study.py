"""Concept table, sensitivity (tornado), cost/schedule Monte-Carlo, figures.  python3 customengine/run_study.py -> out/results.json, figs/*.png"""
import json, os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from concepts import evaluate, core_mass, DEFAULT
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; INK, MUT, HAIR = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": HAIR, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "axes.grid": True, "grid.color": HAIR, "grid.linewidth": .6, "axes.axisbelow": True, "figure.dpi": 130})
LEAD = dict(name="A  Custom 0.62-scale core + 2000 K dash reheat + 5 % dash rating", s=0.62, tt7=2000, ob=0.05)
C = [dict(name="0  P1000 dry (baseline F.2)", s=1.0),
     dict(name="1  P1000 lite (strip, integrate case)", s=1.0, lite=0.5),
     dict(name="2  P1000 + dash uprate (rpm +4 %, EGT +55 K)", s=1.0, ob=0.04),
     dict(name="3  P1000 + reheat 1550 K (PR #82)", s=1.0, tt7=1550),
     dict(name="4  P1000 + water injection 30 K", s=1.0, water_K=30),
     dict(name="5  P1000 + C-D / ejector nozzle", s=1.0, extra_mass=0.3, extra_note="C-D nozzle", P=dict(thrust_scale=1.004)),
     dict(name="6  P1000 + electric shaft assist 30 kW x 30 s", s=1.0, ob=0.026, extra_mass=2.3, extra_note="motor, controller, 1.25 kg pack"),
     dict(name="7  COTS P550 + reheat 2000 K", s=0.5, tt7=2000),
     dict(name="8  COTS P550 + ramjet bypass burner (0.004 m2)", s=0.5, ram_Ac=0.004),
     dict(name="8b COTS P550 + ramjet bypass burner (0.005 m2)", s=0.5, ram_Ac=0.005),
     dict(name="9  COTS P550 + ramjet + 5 % dash rating", s=0.5, ram_Ac=0.004, ob=0.05),
     dict(name="10 Custom 0.70-scale core + 1800 K reheat (no uprate)", s=0.70, tt7=1800),
     LEAD,
     dict(name="B  Custom 0.62 core + 2000 K reheat + 3 % rating", s=0.62, tt7=2000, ob=0.03),
     dict(name="10b AMT Nike (784 N, 8.77 kg) + 2000 K reheat + 5 % rating", s=784/1100, tt7=2000, ob=0.05, P=dict(core_mass_scale=9.57/(11*(784/1100)**1.10), fuel_cruise_scale=0.145/(0.1265*(1+0.276*(1-784/1100))))),
     dict(name="11 Turbocharger-based core 700 N (T/W 65 N/kg) + reheat", s=0.64, tt7=2000, ob=0.03, P=dict(core_mass_scale=(11*0.64**1.10)**-1*(704/65.0))),
     ]
res = []
for c in C:
    r = evaluate(c, P=c.get("P")); r["name"] = c["name"]; res.append(r)
    print("%-58s grp %5.2f fuel %4.2f MTOW %5.2f [P50 %.2f P80 %.2f] P(mass<=25) %.2f | P(dash) 3/4/5 km %.2f/%.2f/%.2f M1.02 %.2f joint(4km) %.2f" % (c["name"], r["engine_group"], r["fuel"], r["mtow"], r["mtow_p"][1], r["mtow_p"][2], r["p_mass25"], r["p"]["1.1_3000"], r["p"]["1.1_4000"], r["p"]["1.1_5000"], r["p"]["1.02_4000"], r["p_joint"]))
# ---- tornado on the lead concept (and on concept 9 for the ramjet) ----
TOR = [("Reheat thrust gain scale 0.7 / 1.2 (x(ratio-1))", dict(rh_scale=0.7), dict(rh_scale=1.2)),
       ("Rating thrust slope k: 2.0 / 4.5 (nominal 2.6-3.5)", dict(k_slope=(2.0, 2.0, 2.0)), dict(k_slope=(4.5, 4.5, 4.5))),
       ("Rating gain realised 50 % / 100 %", dict(ob_thrust_scale=0.5), dict(ob_thrust_scale=1.0)),
       ("Small-core lapse factor 0.93 / 1.00", dict(lapse=0.93), dict(lapse=1.0)),
       ("Installation factor -0.03 / +0.03", dict(inst_shift=-0.03), dict(inst_shift=0.03)),
       ("Core mass +15 % / -10 %", dict(core_mass_scale=1.15), dict(core_mass_scale=0.90)),
       ("Reheat module mass x1.5 / x0.7", dict(rh_mass_scale=1.5), dict(rh_mass_scale=0.7)),
       ("Dash duration 40 s / 12 s (nominal 20 s)", dict(td=40.0), dict(td=12.0)),
       ("Reheat efficiency 0.65 / 0.90 (fuel only)", dict(eta_ab=0.65), dict(eta_ab=0.9)),
       ("Cruise fuel +15 % / -10 %", dict(fuel_cruise_scale=1.15), dict(fuel_cruise_scale=0.9)),
       ("Mass spiral 1.25 / 1.05", dict(spiral=1.25), dict(spiral=1.05)),
       ("Drag sigma 0.10 / 0.03", dict(drag_sigma=0.10), dict(drag_sigma=0.03)),
       ("Reserve fuel +0.5 kg / -0.3 kg", dict(reserve_shift=0.5), dict(reserve_shift=-0.3))]
base = evaluate(LEAD)
tor = []
for nm, lo, hi in TOR:
    a = evaluate(LEAD, P=lo); b = evaluate(LEAD, P=hi)
    tor.append(dict(name=nm, mtow_lo=a["mtow"]-base["mtow"], mtow_hi=b["mtow"]-base["mtow"], p_lo=a["p"]["1.1_4000"]-base["p"]["1.1_4000"], p_hi=b["p"]["1.1_4000"]-base["p"]["1.1_4000"]))
tor.sort(key=lambda t: -(abs(t["mtow_lo"])+abs(t["mtow_hi"])+2*(abs(t["p_lo"])+abs(t["p_hi"]))))
RAM = C[8]; baser = evaluate(RAM); torr = []
for nm, lo, hi in [("Ramjet module mass x1.5 / x0.6", dict(ram_mass_scale=1.5), dict(ram_mass_scale=0.6)), ("Ramjet combustion efficiency 0.6 / 0.92", dict(ram_eta=(0.55, 0.6, 0.65)), dict(ram_eta=(0.88, 0.92, 0.95))),
                   ("Bypass inlet recovery 0.90 / 0.97", dict(ram_rec=(0.88, 0.90, 0.92)), dict(ram_rec=(0.95, 0.97, 0.98))), ("Module drag +50 N / 0", dict(ram_dD=(40, 60, 80)), dict(ram_dD=(0, 0, 1))),
                   ("Dash duration 40 s / 12 s", dict(td=40.0), dict(td=12.0)), ("Mass spiral 1.25 / 1.05", dict(spiral=1.25), dict(spiral=1.05))]:
    a = evaluate(RAM, P=lo); b = evaluate(RAM, P=hi); torr.append(dict(name=nm, mtow_lo=a["mtow"]-baser["mtow"], mtow_hi=b["mtow"]-baser["mtow"], p_lo=a["p"]["1.1_4000"]-baser["p"]["1.1_4000"], p_hi=b["p"]["1.1_4000"]-baser["p"]["1.1_4000"]))
# ---- design-point sweep of the lead family: s vs rating ----
fam = []
for s in np.arange(0.5, 0.86, 0.02):
    for ob in (0.0, 0.03, 0.05):
        r = evaluate(dict(name="f", s=float(s), tt7=2000, ob=ob)); fam.append(dict(s=float(s), ob=ob, mtow=r["mtow"], p50=r["mtow_p"][1], P3=r["p"]["1.1_3000"], P4=r["p"]["1.1_4000"], P5=r["p"]["1.1_5000"], P102=r["p"]["1.02_4000"], pm25=r["p_mass25"]))
# ---- cost / schedule Monte-Carlo (team of 3 x 20 h/week, 75 % productive) ----
rng = np.random.default_rng(21); NS = 5000; PROD = 3*20*0.75
def T(lo, m, hi): return rng.triangular(lo, m, hi, NS)
WBS = {   # task: (hours lo/mode/hi, USD lo/mode/hi, concept ids)
 "lite_core": ((100, 200, 450), (2e3, 5e3, 9e3)),
 "own_ecu_rating_software": ((350, 700, 1400), (6e3, 12e3, 25e3)),
 "reheat_module_design_build_rig": ((500, 850, 1500), (14e3, 24e3, 45e3)),
 "ramjet_module_design_build": ((700, 1200, 2200), (12e3, 22e3, 45e3)),
 "ramjet_m1p1_flow_test_facility": ((250, 450, 900), (15e3, 40e3, 90e3)),
 "custom_core_aero_design_cfd": ((700, 1100, 2000), (3e3, 8e3, 20e3)),
 "custom_core_rotor_bearing_mech": ((500, 800, 1500), (8e3, 15e3, 35e3)),
 "custom_core_combustor_dev": ((450, 800, 1700), (6e3, 12e3, 28e3)),
 "custom_core_wheels_outsourced_machining": ((150, 300, 600), (18e3, 35e3, 70e3)),
 "custom_core_build_and_test_cell": ((900, 1500, 2800), (15e3, 30e3, 60e3)),
 "custom_core_second_third_iteration": ((600, 1200, 2800), (12e3, 28e3, 70e3)),
 "containment_and_safety": ((150, 300, 600), (4e3, 9e3, 18e3)),
 "bought_P1000_or_P550_engines": ((40, 60, 100), (7e3, 12e3, 20e3)),
 "water_system": ((120, 250, 500), (1e3, 3e3, 6e3)),
 "ejector_nozzle": ((100, 220, 500), (1e3, 3e3, 7e3)),
 "e_assist_motor_pack": ((350, 700, 1500), (6e3, 11e3, 22e3)),
 "turbo_core_build": ((900, 1600, 3200), (8e3, 16e3, 35e3)),
}
PLAN = {"1 P1000 lite": ["lite_core", "bought_P1000_or_P550_engines"], "2 P1000 dash uprate": ["own_ecu_rating_software", "containment_and_safety", "bought_P1000_or_P550_engines"],
        "3 P1000 + reheat 1550": ["reheat_module_design_build_rig", "bought_P1000_or_P550_engines"], "4 water injection": ["water_system", "bought_P1000_or_P550_engines"], "5 C-D nozzle": ["ejector_nozzle", "bought_P1000_or_P550_engines"],
        "6 electric assist": ["e_assist_motor_pack", "own_ecu_rating_software", "bought_P1000_or_P550_engines"], "7 P550 + reheat 2000 K": ["reheat_module_design_build_rig", "bought_P1000_or_P550_engines"],
        "8 P550 + ramjet bypass": ["ramjet_module_design_build", "ramjet_m1p1_flow_test_facility", "bought_P1000_or_P550_engines"],
        "9 P550 + ramjet + rating": ["ramjet_module_design_build", "ramjet_m1p1_flow_test_facility", "own_ecu_rating_software", "containment_and_safety", "bought_P1000_or_P550_engines"],
        "A custom core + reheat + rating": ["custom_core_aero_design_cfd", "custom_core_rotor_bearing_mech", "custom_core_combustor_dev", "custom_core_wheels_outsourced_machining", "custom_core_build_and_test_cell", "custom_core_second_third_iteration", "containment_and_safety", "reheat_module_design_build_rig", "own_ecu_rating_software"],
        "11 turbocharger-based core + reheat": ["turbo_core_build", "custom_core_combustor_dev", "containment_and_safety", "reheat_module_design_build_rig", "own_ecu_rating_software"]}
cost = {}
for k, tasks in PLAN.items():
    h = sum(T(*WBS[t][0]) for t in tasks); usd = sum(T(*WBS[t][1]) for t in tasks)
    rework = rng.lognormal(0.0, 0.25, NS)*(1.0 if not k.startswith(("A", "11")) else 1.0+rng.exponential(0.15, NS))   # rework factor; engine development tails are fatter
    h = h*rework; usd = usd*rework**0.8; wk = h/PROD; lead = 10 if k.startswith(("A", "11", "8", "9")) else 6     # weeks of unavoidable lead time (outsourced parts, test slots), ASSUMED
    tm = (wk+lead)/4.345
    rate = {str(hpw): float((((h/(3*hpw*0.75))+lead)/4.345 <= 48).mean()) for hpw in (20, 30, 40, 60)}; mo_rate = {str(hpw): float(np.percentile(((h/(3*hpw*0.75))+lead)/4.345, 50)) for hpw in (20, 30, 40, 60)}
    cost[k] = dict(p_by_2030=float((tm <= 48).mean()), p_by_2030_vs_hours=rate, months_p50_vs_hours=mo_rate, hours=[float(np.percentile(h, q)) for q in (10, 50, 90)], usd=[float(np.percentile(usd, q)) for q in (10, 50, 90)], months=[float(np.percentile((wk+lead)/4.345, q)) for q in (10, 50, 90)])
    print("%-38s h P50 %6.0f | $ P50 %7.0f (P10-P90 %6.0f-%6.0f) | months P50 %5.1f P90 %5.1f  P(done by Dec 2030, 48 mo) %.2f" % (k, cost[k]["hours"][1], cost[k]["usd"][1], cost[k]["usd"][0], cost[k]["usd"][2], cost[k]["months"][1], cost[k]["months"][2], cost[k]["p_by_2030"]))
json.dump(dict(concepts=[{k: v for k, v in r.items() if k not in ("F", "F_ram", "mf_ram")} for r in res], tornado=tor, tornado_ram=torr, family=fam, cost=cost, lead=LEAD, base=dict(mtow=base["mtow"], p=base["p"], items=base["items"], fuel=base["fuel"], mtow_p=base["mtow_p"], td=base["td"], p_mass25=base["p_mass25"])), open(os.path.join(HERE, "out", "results.json"), "w"), indent=1, default=float)
print("tornado lead:"); [print("  %-55s dM %+.2f/%+.2f  dP4 %+.2f/%+.2f" % (t["name"], t["mtow_lo"], t["mtow_hi"], t["p_lo"], t["p_hi"])) for t in tor]
print("tornado ramjet:"); [print("  %-45s dM %+.2f/%+.2f  dP4 %+.2f/%+.2f" % (t["name"], t["mtow_lo"], t["mtow_hi"], t["p_lo"], t["p_hi"])) for t in torr]
