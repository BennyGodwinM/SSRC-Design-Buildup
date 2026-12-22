"""Engine decks for the six-DOF thread -> /mnt/project-files/customengine/p550/decks/"""
import json, math, os, sys, csv
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/reheat", "customengine", "mission"): sys.path.insert(0, os.path.join(ROOT, p))
import revg
from mission_model_hi import Tables, IDLE_F_SL, IDLE_MF_SL, N_IDLE
from ssrc.atmos import isa
from p1000_deck import P1000, duct_revE
from reheat_calc import wet
OUT = "/mnt/project-files/customengine/p550/decks"; os.makedirs(OUT, exist_ok=True)
tb = Tables(); e = P1000(duct=duct_revE); S = 0.5
Ms = [0, .1, .2, .3, .4, .5, .6, .7, .8, .85, .9, .95, 1.0, 1.05, 1.1, 1.15, 1.2]; Hs = list(range(0, 10001, 1000))
def re_full(h):  # full Reynolds-index loss on thrust: ratio at M1.1 (computed 4-10 km), 1.0 below 4 km
    if h < 4000: return 1.0
    hs = [4000, 5000, 6000, 7000, 8000, 9000, 10000]; vs = [revg.re_ratio(f"1.1_{x}") if x >= 7000 else 1.0 for x in hs]
    return float(np.interp(h, hs, vs))
def rh_ratio(M, h, cache={}):
    k = (M, h)
    if k in cache: return cache[k]
    try: r = wet(e, max(M, 0.3), float(h), 2000.0, 0.8); v = (r["ratio"], r["mf_ab"])
    except Exception: v = (np.nan, np.nan)
    cache[k] = v; return v
rows = []; K = 3.0; KF = 3.2
for M in Ms:
    for h in Hs:
        F1, mf1, md1 = tb.full(M, float(h)); F = S*F1; mf = S*mf1; rf = re_full(h); rr, mab = rh_ratio(M, h); mab = S*mab if np.isfinite(mab) else np.nan
        row = dict(M=M, h_m=h, F_dry_N=F, mf_dry_kg_s=mf, F_dry_fullRe_N=F*rf, re_factor_full=rf)
        for ob in (0.04, 0.06):
            row[f"F_rate{int(ob*100)}_N"] = F*(1+ob)**K; row[f"mf_rate{int(ob*100)}_kg_s"] = mf*(1+ob)**KF
        for ob in (0.0, 0.06):
            g = (1+ob)**K; row[f"F_rh2000_rate{int(ob*100)}_N"] = F*g*rr if np.isfinite(rr) else np.nan
            row[f"mf_total_rh2000_rate{int(ob*100)}_kg_s"] = mf*(1+ob)**KF+mab if np.isfinite(mab) else np.nan
        row["rh_ratio_2000K"] = rr; rows.append(row)
def wcsv(name, rows, cols):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols)
        for r in rows: w.writerow([("" if (isinstance(r[c], float) and not np.isfinite(r[c])) else (round(r[c], 5) if isinstance(r[c], float) else r[c])) for c in cols])
wcsv("p550_thrust_fuel.csv", rows, list(rows[0].keys()))
# P1000 at altitude (with Reynolds columns) and 4 % uprate
rows2 = []
for M in Ms:
    for h in Hs:
        F1, mf1, md1 = tb.full(M, float(h)); rf = re_full(h)
        rows2.append(dict(M=M, h_m=h, F_dry_N=F1, mf_dry_kg_s=mf1, F_dry_fullRe_N=F1*rf, re_factor_full=rf, F_rate4_N=F1*1.04**K, mf_rate4_kg_s=mf1*1.04**KF))
wcsv("p1000_thrust_fuel.csv", rows2, list(rows2[0].keys()))
# idle and windmill
rows3 = []
for M in Ms:
    for h in Hs:
        a = float(isa(float(h))[3]); V = M*a; F1, mf1, md1 = tb.full(M, float(h)); md_i = md1*N_IDLE**1.2; k = md_i/(1.8*N_IDLE**1.2)
        for nm, sc in (("P1000", 1.0), ("P550", S)):
            F_id = sc*(IDLE_F_SL*k*tb.kt) - sc*md_i*V; mf_id = sc*IDLE_MF_SL*max(k, 0.6)
            rho = float(isa(float(h))[2]); q = 0.5*rho*V*V; Ain = (0.234 if nm == "P1000" else 0.1786)**2*math.pi/4*0.9; Dwm = 0.3*q*Ain
            rows3.append(dict(engine=nm, M=M, h_m=h, F_idle_net_N=F_id, mf_idle_kg_s=mf_id, D_windmill_N=Dwm))
wcsv("idle_windmill.csv", rows3, list(rows3[0].keys()))
p = json.load(open(os.path.join(HERE, "out", "p550.json")))
mass = dict(engine_P550_incl_accessories_kg=4.9, installation_kg=round(1.34*(0.1786/0.234)*0.9, 3), reheat_module_gross_kg=round(p["mass"]["gross_p50"], 3), stock_nozzle_credit_kg=round(p["mass"]["stock_nozzle_credit"], 3), reheat_module_net_kg=round(p["mass"]["net_p50"], 3), relight_hardware_kg=0.30, own_controller_metering_kg=0.25,
            module_items_kg=p["mass"]["items"], note="x positions are offsets from the engine front face (inlet) along the axis, ASSUMED from lengths, not CAD", offsets_m=dict(engine_cg=0.17, installation_cg=0.17, reheat_module_cg=0.33+0.35, nozzle_servo_and_plug=0.33+0.70+0.15, fuel_pump_valves=0.20, controller=0.10), reheat_module_geometry=dict(duct_dia_mm=p["geo"]["9000"]["D_duct_mm"], burner_length_m=0.70, nozzle_throat_dry_mm=p["geo"]["9000"]["D8d_mm"], nozzle_throat_wet_mm=p["geo"]["9000"]["D8w_mm"], total_added_length_m=0.18+0.70+0.28))
json.dump(mass, open(os.path.join(OUT, "p550_mass_cg.json"), "w"), indent=1)
trans = dict(reheat_light_off_s=dict(spark_and_prime=0.5, fuel_ramp_to_full=1.5, nozzle_lag=0.3, total_to_full_thrust=2.3, note="design sequence of REPORT_P550_PRELIM section 4.4; ASSUMED, to be measured on the stand"), rating_spool_up_s=3.0, reheat_shutdown_s=1.0, relight_after_flameout_s=dict(engine=15, note="engine air start; JetCat P1000 start limit 6,000 m and 150 m/s, P550 limit not published"), reheat_on_Mach_min=0.8, fuel_density_kg_L=0.8, reheat_fuel_g_s_9km_M1p1=round(p["geo"]["9000"]["mf_ab"]*1000, 1), bleed_thrust_loss_pct=[1, 3], note="reheat columns are NaN where the PR #82 reheat solver fails")
json.dump(trans, open(os.path.join(OUT, "p550_transients.json"), "w"), indent=1)
open(os.path.join(OUT, "README.md"), "w").write("""# P550 and P1000 engine decks for the six-DOF thread (customengine, PR #92)

All values include the installation loss 0.935 already in the deck (mission/mission_model_hi.py tables). Units SI; US customary in the reports. Grid: Mach 0-1.2, altitude 0-10,000 m in 1,000 m steps; interpolate linearly. ISA atmosphere.

- `p550_thrust_fuel.csv`: P550 = 0.5 x calibrated P1000 deck (static 550 N). `F_dry_N`, `mf_dry_kg_s` is the full-rpm deck with no Reynolds-index loss; `F_dry_fullRe_N` applies the full loss (`re_factor_full`, from the PR #82 deck up to 8 km and an assumed exponent 0.40 beyond; the study sampled the loss uniformly between none and full, so use the mean of the two columns for a central case). `F_rate4_N`/`F_rate6_N` and fuel: rpm rating +4 %/+6 % (thrust x(1+n)^3.0, fuel x(1+n)^3.2, exponents ASSUMED; thrust gain k is 2.6-3.5 in the study). `F_rh2000_rate0_N`/`rate6_N`: reheat at 2000 K, ratio from the PR #82 reheat model (x1.51-1.60 at M1.1; study uncertainty +/-15 %), `mf_total_rh2000_*`: core plus reheat fuel (combustion efficiency 0.8). Reheat is meant to be lit from M0.80; values at lower Mach are shown for completeness.
- `p1000_thrust_fuel.csv`: P1000 deck at altitude, with the same Reynolds column and the 4 % uprate.
- `idle_windmill.csv`: net idle thrust (negative: ram drag) and idle fuel flow from the mission model idle rules (P550 = 0.5 x P1000, 3.65 g/s at sea level, ASSUMED); `D_windmill_N` = 0.3 q A_inlet (windmill drag coefficient 0.3 ASSUMED, unverified).
- `p550_mass_cg.json`: installed masses and axial offsets from the engine front face (ASSUMED lengths; the absolute station must come from CAD).
- `p550_transients.json`: reheat light-off, rating spool-up, relight.

Mission fuel notes for the P550 route (study, not flown here): climb to 9 km 62-68 s, 1.1-1.2 kg (energy-height with these decks, 21 kg); dash 30 s x 21 g/s = 0.63 kg; return with engine at idle about 230 s x 3.65 g/s = 0.84 kg; the study tank is 5.0 kg for a 45 s reheat budget (4.5 kg at 20 s) including reserve, pattern and landing. The six-DOF simulation should confirm with a real climb and return.
""")
print(len(rows), len(rows2), len(rows3)); print(rows[100]); print(open(os.path.join(OUT, "p550_thrust_fuel.csv")).readline())
