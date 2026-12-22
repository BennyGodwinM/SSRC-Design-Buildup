"""Builds REPORT_ABM.md and SSRC1_ABM_Module_and_Rig.html from the out/*.json files and figures."""
import json, os, math, shutil, datetime
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); O = lambda n: json.load(open(os.path.join(HERE, "out", n)))
FN, TH, TH2, RG, CC, CA, SW, GEO = O("final.json"), O("thermal.json"), O("thermal2.json"), O("rig.json"), O("chemC.json"), O("chemA.json"), O("sweep.json"), O("geometry.json")
from abm_sweep import mass_mc
import burner as B
b, m5 = FN["base"], FN["M5_as_specified"]; sch = RG["schedule"]; pl = RG["plate"]; ct = RG["containment"]
g, gi, gb, it = mass_mc(0.127, 0.40, 0.5, 0.018, False, False, n=20000); net = g-0.354+0.10-0.08
def kcrit(D, d, B_, Tt=1216.0, phi=0.79):
    fl = B.flow(D, B_, Tt); lo, hi = 0.05, 20.0
    for _ in range(40):
        mid = (lo*hi)**0.5
        if B.phi_lbo_psr(d, fl["u_lip"], Tt, mid)[0] <= phi: hi = mid
        else: lo = mid
    return hi
KC_A, KC_M5 = kcrit(0.127, 0.018, 0.30), kcrit(0.097, 0.006, 0.35)
# thermal isolation: steady shield temperature vs blanket thickness
def shield_T(tb_mm, Tliner=1100.0, Tskin=350.0, k=0.12, eps=0.3):
    from scipy.optimize import brentq
    return brentq(lambda T: k*(Tliner-T)/(tb_mm/1e3)-eps*5.67e-8*(T**4-Tskin**4), 300, Tliner)
iso = {t: shield_T(t) for t in (6, 12, 20)}; area = math.pi*0.14*0.72
# equilibrium: fuel for 2000 K
eq = CA["equilibrium"]; f_for = {}
for eta in ("0.8", "0.9", "1.0"):
    pts = [(float(f), v[eta]["Tt7"]) for f, v in eq.items()]; pts.sort(); f_for[eta] = float(np.interp(2000.0, [p[1] for p in pts], [p[0] for p in pts]))
ign = CA["ign_delay_ms"]; sl = CA["S_L_propane_vitiated"]
top = sorted(SW, key=lambda r: -r["joint_9km"])[:6]
def row(r): return f"| {r['D']*1e3:.0f} | {r['dg']*1e3:.0f} | {r['liner']} | {r['atom']} | {r['t_liner']:.1f} | {r['u_lip']:.0f} | {r['p_stable_rated']:.2f} | {r['eta_A_med']:.2f} | {r['net']:.2f} | {r['mtow']:.2f} | {r['p25']:.2f} | {r['joint_9km']:.2f} |"
tor = FN["tornado"]; tor_rows = "\n".join(f"| {k} | {v[0]:.2f} | {v[1]:.2f} |" for k, v in sorted(tor.items(), key=lambda kv: -abs(kv[1][0]-kv[1][1])))
mass_rows = "\n".join(f"| {k} | {v:.2f} |" for k, v in it.items())
tau = CC["tau_ext_ms"]
md = f"""---
status: DRAFT REV A
date: {datetime.date.today().isoformat()}
---
# SSRC-1 P550 reheat module (ABM-1) and throttled-inlet test rig: detail, verification, procedures

`SECTION 0  SUMMARY`

**Outcome.** I took the predecessor's recommended module (M5: 0.5 m duct, 0.5 mm film-cooled liner, one-shot nozzle, 18 s, 2.36 kg net, MTOW 23.98 kg, P(<= 25 kg) 80 %) to build-ready detail and verified each key number by two methods. Three of its choices do not survive verification, and I redesigned the module (ABM-1).

1. **The 2 % bleed film does not protect the liner.** Two film models (Stollery-type correlation and a turbulent-entrainment model) give film effectiveness below 0.05 beyond about 0.1 m, because the coolant mass flux (2 % of core flow over three slots) is small against the 76 kg/m2s hot-gas mass flux; x/(M s) is about 900 at 0.15 m against a validity range of about 100. Even 12 % or 18 % bleed gives an effectiveness of only 0.07-0.15 at 0.15 m in the same models, so a film is not a route at this size (the NACA louvered liner used 24/20/16/5 % of the flow and lost 10-20 points of efficiency). With film or without, M5's liner peaks at {m5['Twall_p50']:.0f} K (P90 {m5['Twall_p90']:.0f} K) in an 18 s burn, above the 1300 K nominal limit; the wall is protected by heat capacity, not by the film. M5 as specified passes the wall limit in {100*m5['wall_ok']:.0f} % of draws.
2. **The 6 mm gutters at 362-392 m/s lip velocity will probably not hold a flame.** Scaling from the only published afterburner flameholder data I found (NASA TN D-7212, 38 mm gutters at 195 m/s) through a Cantera well-stirred-reactor model, the 97 mm duct with 6 mm gutters holds the flame in only {100*m5['stable']:.0f} % of the wake-factor bracket I sampled. The cure is geometry: a 127 mm duct (lip velocity {B.flow(0.127,0.30,1216.0)['u_lip']:.0f} m/s) and an 18 mm gutter raise it to {100*b['stable']:.0f} %.
3. **Combustion efficiency is not the problem; stability, wall heat and mass are.** Method A (spray evaporation x flame spread) gives a median {b['eta_p50']:.2f} (P10 {b['eta_p10']:.2f}) at 0.40 m, method B (NASA-calibrated) gives 0.98-1.00; both are above the 0.72 Gate A threshold, but both rest on one spray-size assumption (35 um) and scaled data.

**ABM-1** (drawings FIG D1-D4): liner ID 127 mm (5.0 in), burner 0.40 m, diffuser 0.20 m, one-shot nozzle 0.12 m, total 0.72 m (M5 was 0.98 m); one V-gutter ring 18 mm wide (30 % blockage), 6 spray bars with 30 COTS 0.20 mm orifices, **no fuel beyond r = 57 mm so a 15 % unfueled outer layer insulates the wall**, 0.5 mm IN625 heat-sink liner, 15 s burn, no film bleed, spark plug in the gutter wake, two V-band joints, sliding rear mount. Mass bottom-up **{net:.2f} kg net** (P10-P90 of gross {gi:.2f}-{gb:.2f} kg), MTOW **{b['mtow']:.2f} kg P50**, P(<= 25 kg) **{100*b['p25']:.0f} %**, dash at M1.05, 9 km **{100*b['dash9']:.0f} %** if the flame holds, wall peak {b['Twall_p50']:.0f} K (P90 {b['Twall_p90']:.0f} K). **Joint probability of a held flame, a wall below 1400 K, the dash and the mass cap: {100*b['joint']:.0f} %** (M5 as specified: {100*m5['joint']:.0f} %). The stability prior (log-uniform wake factor 0.2-3.6) is my assumption and dominates the number; a rig test replaces it.

**Test rig** (FIG R1): the PR #82 thrust stand with an added 150 mm intake duct, a perforated throttle plate (about {pl['flight state (0.64 bar, rated mdot 0.58)']['open_area_cm2']:.0f} cm2 open for 0.64 bar at 0.58 kg/s) and a containment ring; engine, duct and plate ride together on the load cells so the plate pressure drop is internal and the cells read net thrust. No 130 kW air plant is needed (that was for the P1000 plenum). Instrumentation about **${RG['bom_total_usd']/1e3:.0f}k** including two engines (ESTIMATE). **Programme: ${sch['cost_P50']/1e3:.0f}k P50 (${sch['cost_P10']/1e3:.0f}-{sch['cost_P90']/1e3:.0f}k), {sch['months_P50']:.0f} months P50 ({sch['months_P10']:.0f}-{sch['months_P90']:.0f}) to finish Gates A and B and a flight-weight module for a team of 3 at 20 h/week; Gate A could report about month {sch['gateA_stock_ecu_month_P50']:.0f} on the stock engine controller.** Cost and time here cover this module and rig only, not the airframe campaign in PR #84.

**Unproven (say this plainly):** burner efficiency at this size, flame stability at 18 mm gutters, the effect of the unfueled outer layer on wall temperature, the 6 % rating and wheel burst margin (wheel material unpublished), the Reynolds thrust loss, the P550's altitude relight, and every price except two. No test data on a P550 reheat exist; the 15 s IN625 liner depends on a heat-sink assumption verified only by two analytical methods that share the same convective heat-transfer coefficient.

`SECTION 1  MODULE DESIGN`

**1.1 Duty and interfaces.** Dash at M1.05, 9 km (target Benny chose); engine state at the burner: total temperature {B.G9['Tt5']:.0f} K dry full rpm (about 1216 K with the 6 % rating, ASSUMED +85 K), total pressure {B.G9['pt5_kPa']:.0f} kPa, core flow {B.G9['m5']:.3f} kg/s. Reheat fuel {B.G9['mf_ab']*1e3:.1f} g/s, 15 s, 0.32 kg. Interface to the engine is a V-band flange at the exhaust cone; the real flange diameter, bolt pattern and cone length must be taken from the engine at receipt (vendor drawing not available, no vendor contact). Module stays fixed to the engine and carries no airframe load except a sliding rear support.

**1.2 Geometry (CAD input; mm).**

| Item | Value | Basis |
|---|---|---|
| Liner ID / material | 127 / IN625 sheet, 0.5 mm, rolled, 1 longitudinal TIG seam | sweep, thermal |
| Diffuser | 72.5 to 127 over 200, half-angle 7.8 deg (separation unverified) | cold-flow test |
| Burner length | 400 | efficiency sweep (FIG A3) |
| Gutter | 1 ring, centreline dia 67.2, width 18, depth 14, 3 struts 4 wide | stability, blockage 30 % |
| Spray bars | 6 radial, 3.2 OD x 0.5 wall 316, 5 orifices each, 0.20 mm, to r = 57 | 30 x 0.70 g/s at 7.3 bar |
| Bar plane | 26 mm upstream of the gutter plane (0.26 D, as NASA) | TN D-7212 spacing effect |
| Nozzle | 8 petals, dry throat 72.5, wet throat 91.5, latch pin servo | one-shot |
| Mounts | V-band at engine, sliding pin at rear (thermal growth 10 mm over 0.72 m at 850 K mean) | FIG D4 |

![FIG D1](figs/figD1_ga.png)

![FIG D2](figs/figD2_face.png)

![FIG D3](figs/figD3_nozzle.png)

![FIG D4](figs/figD4_mounts.png)

**1.3 Parts and sourcing.** COTS first; each custom part is makeable in an amateur workshop unless marked OUTSOURCE.

| Part | Source | Workshop route |
|---|---|---|
| Liner, diffuser, nozzle shell | IN625 sheet 0.5 mm (metal supplier stock sizes) | roll, TIG with argon purge; seam practice on offcuts first |
| Gutter ring, struts, petals | IN625 or 310 SS 1.0 mm | OUTSOURCE laser cutting of flat patterns (a few dollars each); fold and weld in the shop |
| Spray bars | 316 SS tube 3.2 mm x 0.5 mm (COTS) | OUTSOURCE the 0.20 mm orifices (laser or EDM drilling) or buy 0.20 mm jewel orifices (COTS misting nozzles) and braze them in |
| Fuel pump, valves, fittings | RC-turbine class brushless gear pump, 316 solenoid valves, AN-4 fittings (COTS) | none |
| Spark plug, CDI | COTS RC-engine type | none |
| V-band clamps (2) | COTS stainless exhaust V-bands | none |
| Blanket, shield | 6 mm ceramic fibre blanket (COTS), 0.2 mm Ti foil | cut and wrap |
| Latch servo | 9 g servo (COTS) | none |
| Controller | own STM32 board (Section 4) | build |

**1.4 Mass bottom-up (kg, mode values; MC over triangular ranges).**

| Item | kg |
|---|---|
{mass_rows}
| **Gross P50 / P10 / P90** | **{g:.2f} / {gi:.2f} / {gb:.2f}** |
| Stock nozzle credit | -0.354 |
| Relight allowance via own controller | +0.10 |
| Film bleed line removed | -0.08 |
| **Net** | **{net:.2f}** |

*TBL 1.1 Item ranges are ASSUMED (triangular, +/- 30-60 %); the liner is computed from geometry (pi D L t rho x 1.05).* MTOW follows the predecessor's linear map from the Rev G.0 freeze (25.77 kg, module 3.7 kg net, factor 1.12, -0.29 kg for the shorter burn's fuel) with sd 1.2 kg for P(<= 25 kg).

**1.5 Thermal isolation and soak.** The liner sits in the engine's exhaust all flight (about 1000-1130 K gas), so isolation is a continuous load, not just a burn load. Steady shield temperature for a 1100 K liner, k 0.12 W/mK (ASSUMED for ceramic fibre at 700 K), shield emissivity 0.3, skin 350 K: {iso[6]:.0f} K with 6 mm blanket, {iso[12]:.0f} K with 12 mm, {iso[20]:.0f} K with 20 mm. Ti skin must stay below about 700 K, so **plan 12 mm of blanket (about +0.25 kg over the 6 mm in the table)** unless the CAD thread's aft heat shield already covers it. After the burn the 0.5 mm liner holds about 190 kJ; it returns to the 1000 K gas temperature within about 20 s.

**1.6 Assembly, reset and ground handling.** (1) Roll and weld liner, check roundness within 0.5 mm. (2) Weld gutter, struts, bars with the jig; leak test bars at 12 bar water. (3) Fit V-bands, blanket. (4) Install on engine, check nozzle petals move freely, set pin. (5) After a burn: inspect gutter and liner for colour and warpage, push petals closed with the conical tool, re-seat the pin (about 2 min), purge bars with 5 bar air. Weigh after every step into the mass log.

`SECTION 2  VERIFICATION`

Each number has two methods. All sources: NASA TN D-7212 (Branstetter and Reck, 1973, read in full; V-gutter afterburner data at 1 atm, 920-1255 K), NACA RM E53H15 (Renas and Jansen, louvered-liner afterburner at altitude pressures, read), Cantera 3.2 with the n-dodecane Reitz mechanism (ideal-gas phase) and GRI-Mech 3.0 (propane stand-in for flame speed, mixture-averaged transport), textbook correlations for the evaporation law, Dittus-Boelter and the film models (recalled, not re-read; constants flagged). No vendor or Boom contact.

**2.1 Combustion efficiency.**

*Method A, physical build-up.* Fuel leaves the orifices into a {B.flow(0.127,0.3,1216.0)['u1']:.0f} m/s stream and breaks up to a Rosin-Rammler spray with Sauter mean diameter d32 (35 um central, lognormal sigma 0.35, ASSUMED for plain 0.20 mm orifices at Weber number about 140). Evaporation follows the d-squared law with lambda = 8k ln(1+B)/(rho_l cp) = 7e-7 m2/s at 1131 K, so the 30 um class evaporates in about 1.3 ms. Flame spread across the half-spacing takes tau_c, scaled from NASA's fit by 0.26 D. Efficiency is evaporated fraction x (1 - exp(-t/tau_c)); transit time t over 0.40 m is {B.eta_A(0.127,0.40,35e-6,1216.0,0.30)[1]['t_ms']:.2f} ms. Result (FIG A3): median {b['eta_p50']:.2f}, P10 {b['eta_p10']:.2f}, P90 {b['eta_p90']:.2f}.

*Method B, NASA-calibrated burnout.* Reading Fig. 11(a) of TN D-7212 (12.7 cm spray-bar spacing, 150 m/s, 1 atm, 0.92 m, 6.1 ms): efficiency 0.88, 0.97, 1.00 at 920, 1090, 1255 K (+/-0.02 from the plot). A first-order burnout fit gives tau_c = 2.9 ms (920/T)^2.6, scaled with duct size. At 1216 K and 0.40 m this gives {B.eta_B(0.127,0.40,1216.0,0.30)[0]:.2f}. It carries NASA's spray quality implicitly, so it is the optimistic bound.

*Cross-checks.* Cantera ignition delay of the premixed vapour in the vitiated gas: {ign['1131_0.0377']:.2f} ms at 1131 K, {CC['tau_ign_ms']['1216']:.2f} ms at 1216 K, {CC['tau_ign_ms']['1050']:.1f} ms at 1050 K. The burner transit time (about 1.3 ms) is comparable, so volumetric autoignition adds to the gutter flame at rated temperature and gives little help at 1050 K (idle-side conditions). The NACA E53H15 louvered liner reached 0.54-0.73 at 54 kPa with 65 % of the turbine flow as coolant, which is the failure mode a film-cooled design would copy.

*Comparison with the predecessor.* The predecessor assumed 0.80 with the go threshold at 0.72. My central values are higher (0.89 / 0.98-1.00) but their P10 reaches {b['eta_p10']:.2f}, so Gate A at 0.72 is retained. Efficiency is not the controlling uncertainty.

![FIG A3](figs/figA3_efficiency.png)

**2.2 Flameholder stability.**

*Method 1, Longwell well-stirred reactor.* A flame holds when the wake residence time exceeds the reactor extinction time. I computed extinction time vs total equivalence ratio (Cantera, vitiated gas from the core exhaust, 1.06 bar):

| Inlet T (K) | phi 0.565 | phi 0.639 | phi 0.791 | phi 0.944 | ignition delay (ms) |
|---|---|---|---|---|---|
| 1050 | {tau['1050']['0.565']:.2f} | {tau['1050']['0.639']:.2f} | {tau['1050']['0.791']:.3f} | {tau['1050']['0.944']:.3f} | {CC['tau_ign_ms']['1050']:.1f} |
| 1131 | {tau['1131']['0.565']:.2f} | {tau['1131']['0.639']:.2f} | {tau['1131']['0.791']:.3f} | {tau['1131']['0.944']:.3f} | {CC['tau_ign_ms']['1131']:.2f} |
| 1216 | {tau['1216']['0.565']:.2f} | {tau['1216']['0.639']:.2f} | {tau['1216']['0.791']:.3f} | {tau['1216']['0.944']:.3f} | {CC['tau_ign_ms']['1216']:.2f} |
| 1300 | {tau['1300']['0.565']:.2f} | {tau['1300']['0.639']:.2f} | {tau['1300']['0.791']:.3f} | {tau['1300']['0.944']:.3f} | {CC['tau_ign_ms']['1300']:.2f} |

*TBL 2.1 PSR extinction time in ms (blow-out below this residence time); phi is total, including the core fuel.* Wake residence time is k d/U_lip. NASA gives k: calibrating on the premixed blow-out prediction (f/a 0.03 at 920 K and 0.027 at 1255 K, from the report's reference 3) gives k = 0.6 and 0.2; on the measured far-spacing blow-out (f/a 0.018, 920 K) k = 3.6; the measured close-spacing blow-out (f/a 0.012, 920 K) cannot be reproduced by an overall-lean PSR at all, so the real flame must sit in locally rich spray pockets. I use the log-uniform bracket 0.2-3.6.

*Method 2, Zukoski-Marble scaling.* Blow-out when (d/U_lip) S_L^2/alpha falls below a constant, calibrated on the same NASA point; S_L from Cantera (propane, vitiated diluent: {sl['1131_0.55']:.1f} m/s at phi 0.55 and {sl['1131_0.9']:.1f} m/s at 0.9 for 1131 K; 1255 K flames did not converge, extrapolated with T^1.9). It agrees with method 1 on the ranking: lean-blow-out phi falls as gutter width grows and lip velocity falls (FIG A4), and with the premixed calibration neither method holds a flame in a small duct.

![FIG A4](figs/figA4_stability.png)

**Reading.** At lip velocity 362 m/s (D 97, 35 % blockage) and 6 mm gutters the wake time is 5 to 10 times shorter than NASA's, so margin vanishes unless k is at the optimistic end. ABM-1 gets lip velocity {B.flow(0.127,0.30,1216.0)['u_lip']:.0f} m/s and 18 mm gutters. The probability of a held flame at phi >= 0.79 under the bracket is {100*b['stable']:.0f} % (D 97, 6 mm: {100*m5['stable']:.0f} %). In other words ABM-1 holds the flame if the true wake factor k is at least {KC_A:.2f}, M5 only if k is at least {KC_M5:.1f}; NASA's own data span 0.2 to 3.6. **This is the first thing the rig must settle**, with a stability map (Section 3).

**2.3 Liner temperature (transient).** Three methods: (1) station-lumped wall with the Stollery-type film model; (2) the same wall with a turbulent-entrainment film model (entrainment 0.07); (3) a global energy balance: wall heat flux {TH['energy']['q_wall_kW_m2']:.0f} kW/m2 over {math.pi*0.0969*0.5:.2f} m2 is {TH['energy']['Q_wall_kW']:.0f} kW, {TH['energy']['E_wall_kJ']:.0f} kJ in 18 s, against a 0.5 mm wall sink of {TH['energy']['sink_0p5mm_kJ']:.0f} kJ and a 2 % bleed film capacity of {TH['energy']['bleed2pct_kW']:.1f} kW ({TH['energy']['bleed2pct_kW']*18:.0f} kJ). Methods 1 and 2 agree within 5 K because film effectiveness is below 0.05 where it matters. The global balance shows the same thing: 18 s of burner flux needs more than the wall sink plus the film.

| Configuration (18 s, D 97 mm unless stated) | Peak wall, nominal (K) | hot case (K) |
|---|---|---|
""" + "\n".join(f"| {k} | {v['m1_nominal']['peak_K']:.0f} | {v['m1_hot']['peak_K']:.0f} |" for k, v in TH["configs"].items()) + f"""

*TBL 2.2 Hot case: combustion efficiency 1.0, h x 1.25, gas emissivity 0.18. Nominal limit 1300 K (IN625, one short burn), solidus 1563 K.* The fuel jacket row (F) is the only one that holds 0.5 mm at D 97; it absorbs 12 kW into the fuel (capacity: {TH['energy']['fuel_sensible_kW']:.1f} kW sensible, {TH['energy']['fuel_vapourise_kW']:.1f} kW if vaporised) but its channels, pressure drop and coking were not designed, so it stays a fallback. ABM-1 reaches the limit differently: larger D lowers G and h (h about 150 W/m2K), the 0.40 m length cuts the area, and the unfueled outer layer (w = 0.7, the wall-side gas sees 70 % of the bulk temperature rise, ASSUMED, needs the rig's wall-gas probe) lowers the driving temperature. Without the layer (w = 1.0) the same liner still passes in the nominal draw but its joint falls to {100*FN['alt']['A2 liner 0.8 mm, no outer-annulus buffer (w 1.0)']['joint']:.0f} % with a 0.8 mm liner (mass).

*Gutters.* NASA TN D-7212 Fig. 13 shows parallel V-gutter metal at about 1300-1400 K with a 1255 K inlet and f/a up to 0.06, undamaged after the series. A 15 s transient stays below that steady value; the gutters are IN625 or 310 SS.

![FIG A2](figs/figA2_thermal.png)

**2.4 Pressure loss and thrust gain.**

*Method 1* (predecessor, reheat_calc): fixed 6 % cold loss. *Method 2* (mine, momentum build-up: gutter drag Cd 1.2 x blockage with half recovery, diffuser zeta 0.10, wall friction 0.005 L/D with a 2x density factor): {100*b['cold']:.1f} % for ABM-1 (D 127, 30 % blockage) and {100*m5['cold']:.1f} % for the 97 mm duct. The larger duct is better by about 4 points of pt7/pt5, worth about 5 % of reheat thrust gain.

*Thrust gain.* Method 1 uses constant cp 1250 and gamma 1.30. Method 2 uses Cantera equilibrium: 21.2 g/s into the burner at efficiency 0.8 gives Tt7 {eq['0.0377']['0.8']['Tt7']:.0f} K (cp {eq['0.0377']['0.8']['cp']:.0f}, gamma {eq['0.0377']['0.8']['gamma']:.3f}), not 2000 K, so the constant-cp model is conservative by about 3 %; for exactly 2000 K the fuel fraction is {f_for['0.8']:.4f} (eta 0.8), {f_for['0.9']:.4f} (0.9), {f_for['1.0']:.4f} (1.0), against 0.0377 in the design (equilibrium limits: this is not a measured burner). The dash probability then uses the predecessor's mapping (reheat gain scale = (ratio-1)/(ratio_ref-1)).

**2.5 Monte-Carlo and sensitivity.** Variables: wake factor (log-uniform 0.2-3.6), d32 (35 um, sigma 0.35), spread factor (0.6-1.4), mixing non-uniformity (0.88-1.0), gutter Cd (0.9-1.5), wall hot-case factors, Reynolds weight (0.5 fixed in the base), the predecessor's dash model uncertainty, and MTOW (sd 1.2 kg). n = 240.

| Result | ABM-1 | M5 as specified |
|---|---|---|
| P(flame held at phi >= 0.79) | {b['stable']:.2f} | {m5['stable']:.2f} |
| P(wall <= 1400 K, hot-case factors sampled) | {b['wall_ok']:.2f} | {m5['wall_ok']:.2f} |
| Wall peak P50 / P90 (K) | {b['Twall_p50']:.0f} / {b['Twall_p90']:.0f} | {m5['Twall_p50']:.0f} / {m5['Twall_p90']:.0f} |
| Efficiency P10 / P50 / P90 | {b['eta_p10']:.2f} / {b['eta_p50']:.2f} / {b['eta_p90']:.2f} | {m5['eta_p10']:.2f} / {m5['eta_p50']:.2f} / {m5['eta_p90']:.2f} |
| Cold loss pt7/pt5 | {100*b['cold']:.1f} % | {100*m5['cold']:.1f} % |
| Dash P, M1.05, 9 km (given flame) | {b['dash9']:.2f} | {m5['dash9']:.2f} |
| Module net / MTOW P50 (kg) | {b['net']:.2f} / {b['mtow']:.2f} | {m5['net']:.2f} / {m5['mtow']:.2f} |
| P(MTOW <= 25 kg) | {b['p25']:.2f} | {m5['p25']:.2f} |
| **Joint** | **{b['joint']:.2f}** | **{m5['joint']:.2f}** |

*TBL 2.3 The mass cap alone gives M5 0.73 here against the predecessor's 0.80; the difference between M5 and ABM-1 is flame stability and wall temperature, not mass.*

| Sensitivity (joint, first / second value) | first | second |
|---|---|---|
{tor_rows}

*TBL 2.4 Baseline {b['joint']:.2f}. Single-factor changes, n = 120 each, so about +/-0.04 noise.* The wake factor dominates: at k = 0.2 nothing holds a flame (0.00), at k = 3.6 the joint is 0.67. Duct length trades mass against efficiency (0.30 m: higher joint, 0.50 m: lower). The 0.8 mm liner costs 0.1 in joint through mass.

![FIG A1](figs/figA1_tornado.png)

**2.6 Design sweep.** 36 designs (L 0.5 m) over D, gutter width, liner concept (sink, sink with outer layer, fuel jacket) and atomiser; best six by joint:

| D | gutter | liner | atomiser | t (mm) | lip m/s | P stable | eta | net kg | MTOW | P25 | joint |
|---|---|---|---|---|---|---|---|---|---|---|---|
""" + "\n".join(row(r) for r in top) + f"""

*TBL 2.5 L = 0.50 m for all rows; the baseline shortens to 0.40 m.*

![FIG A5](figs/figA5_sweep.png)

`SECTION 3  TEST RIG, GATES AND PROCEDURES`

**3.1 Principle.** At M1.1 and 9 km the engine inlet is Tt2 about 285 K and pt2 about 0.64 bar. A sea-level static run with the inlet throttled to 0.64 bar puts the engine at the same corrected state and the burner at flight pressure, temperature, flow and velocity. It does not reproduce the nozzle pressure ratio (about 1.1-1.2 against 3.3 in flight), so the stand measures the burner (efficiency, pressure loss, stability, wall temperature), not the flight thrust; flight thrust is recomputed from the measured burner values. Predicted bench numbers from the predecessor: dry 230 N, wet 279 N, wet/dry 1.21 (flight 1.56).

![FIG R1](figs/figR1_rig.png)

**3.2 Stand design.** Reuse PR #82's linear-guide stand with 2 x Loadstar RAS1-500S in parallel (162 Hz, 0.16 % of 1000 N, 1.8 N; the cells run at {RG['loads']['cell_load_pct']:.0f} % load at 279 N). Intake: bellmouth and silencer in still air, 150 mm duct 1.5 m with a honeycomb and pitot rake, perforated throttle plate, 0.6 m settling length with pressure and temperature rakes, then the engine. Plate open area from the compressible orifice equation (Cd 0.65): 

| Case | mass flow (kg/s) | p2 (kPa) | plate dp (kPa) | open area (cm2) | 6 mm holes |
|---|---|---|---|---|---|
""" + "\n".join(f"| {k} | {v['mdot']:.2f} | {v['p2_kPa']:.0f} | {v['dp_kPa']:.0f} | {v['open_area_cm2']:.1f} | {v['holes_6mm']} |" for k, v in pl.items()) + f"""

*TBL 3.1 Three plates, swapped between runs. Intake duct, plate and engine move together on the cells, so the plate drop is internal; the only external intake force is the momentum of air entering from rest (zero).* The predecessor's closed form (0.37 bar across the plate) is reproduced. Distortion downstream of a plate with 21 % open area is the main uncertainty: the rake must show total-pressure uniformity within 3 % at the compressor face or the engine map shifts; a second plate stage with a 6 mm cell honeycomb is in the design.

**3.3 Instrumentation (rig_bom.csv, ESTIMATE prices).** Burner pt5 and pt7 (4 absolute transducers 0-3 bar), inlet total pressure and temperature rakes, 12 type K thermocouples (10 on the liner skin at 5 axial x 2 azimuth stations, 2 inlet), 3 type B bare-bead on the Tt7 rake (radiation-corrected, +/-40 K), fuel flow for core and reheat (+/-0.5 %), 100 kHz dynamic pressure for screech, a cooled exit-plane camera, 24-bit DAQ at 1 kHz (10 kHz for dynamic), thrust at 1 kHz. Total ${RG['bom_total_usd']/1e3:.1f}k with two engines and three prototype modules. **Only the load cells and DAQ have prices from a published page (PR #82); all other lines are catalogue-class estimates to be checked at order time.**

**3.4 Gate A (burner), pass criteria.** Staged: (0) cold-flow diffuser and plate on a blower, 2 weeks, pass: diffuser pressure recovery >= 0.9 of ideal, no separation tufts; plate uniformity within 3 %. (1) Hot static, unthrottled: sequencing, nozzle release, liner temperatures at 2x flight burner pressure (a thermal worst case), 4 weeks. (2) Hot static at 0.64 and 0.55 bar: light-off 20 of 20; stability map over phi 0.4-0.94 in steps, **no blow-out above phi 0.79**; screech below 3 % of pt7; burner efficiency from the energy balance >= **0.72 go**, 0.64-0.72 amber (+/-0.05 measurement); pt7/pt5 >= 0.87; liner skin <= 1300 K at 15 s; wet/dry thrust at the throttled state within 8 % of 1.21 (>= 1.12); wall-gas probe confirms the unfueled outer layer (wall-side gas rise <= 0.8 of bulk). (3) Duty: 20 reheat runs of 15 s, no gutter or liner damage.

**3.5 Gate B (rating) on the sacrificial engine.** Own controller, engine in the containment ring, stepped +2 %, +4 %, +6 % rpm in 2 % holds of 20 s with vibration, EGT, and compressor-wheel identification before the run (non-destructive: file-check density, magnet and spark test of a similar scrap wheel; the P550 wheel material is unpublished; titanium crude burst margin 1.26, aluminium 1.10 at +6 % per the predecessor's screen). Pass: no vibration growth above 20 % of baseline, EGT at +6 % <= dry EGT + 100 K, 20 cycles of 20 s. Containment: {ct['ring']}. Rotor KE {ct['rotor_KE_kJ']:.1f} kJ, fragment {ct['fragment_energy_kJ']:.1f} kJ with assumed wheel mass 0.07 kg, radius 40 mm, 83,000 rpm (the rpm is the published maximum, JetCat P550 datasheet V1.1; wheel mass and radius ASSUMED). Exclusion zone {ct['exclusion_m']} m, operators {ct['remote_m']} m away behind cover.

**3.6 Reynolds back-to-back.** Corrected dry thrust at 0.64 bar inlet vs ambient inlet at the same corrected speed, same stand; the ratio against 1.0 is the engine's Reynolds-index penalty (predecessor's thrust factor 0.89 at 9 km is the full-loss case; the mid case is about 0.945). Thrust uncertainty 1.8 N + pitot-integrated flow error; detects a 5 % effect against a 1 % error. Repeat three times.

**3.7 Safety.** Remote start from 50 m, dead-man throttle, remote fuel shut-off valve and CO2 discharge, UV/IR flame camera, containment ring, hearing protection (about 120 dB), 30 m exclusion, no run with wind beyond 10 kt toward people, fuel stored 15 m away, fire watch with extinguisher, post-run purge. A local licensed range or club must be used where required; I did not research local rules.

`SECTION 4  ENGINE AND REHEAT CONTROLLER REQUIREMENTS`

Architecture follows /mnt/project-files/avionics_f/G0_AVIONICS.md (own board replacing the engine ECU to unlock the 6 % rating). Requirements, with ASSUMED numbers where the P550 data are unpublished:

| ID | Requirement |
|---|---|
| C1 | Loop 1 kHz rpm and EGT, 100 Hz fuel metering, watchdog 20 ms with fuel-valve fail-closed |
| C2 | Start: stock sequence (starter ramp, glow, fuel ramp, idle hold) reproduced and validated on the stand before the rating; abort on no-light in 10 s, hung start, over-temperature |
| C3 | Limits: rated rpm N100; rating +6 % N100 for <= 60 s per flight; overspeed trip 109 % N100; EGT trip dry limit +120 K; compressor surge detection by rpm drop > 3 % in 100 ms |
| C4 | Reheat preconditions: Mach >= 0.8, N >= 98 %, EGT within limit, altitude above 6 km (configurable), arm switch on, pressure and nozzle-position signals valid |
| C5 | Sequence (FIG C1): rating on; nozzle release; reheat valve open at 15 % fuel with spark; confirm light (pt7 rise > 5 % or Tt7 rise > 200 K within 0.5 s) else abort; ramp to schedule in 2 s; terminate at 15 s, liner skin 1350 K, N or EGT trip; purge air 2 s |
| C6 | Nozzle release interlocked: pin servo only after arm, N >= 98 %, and no abort latch; position feedback (microswitch) is required before reheat fuel |
| C7 | Reheat fuel schedule closed on rpm margin and fuel pressure, with open-loop limits; two valves in series so a stuck valve cannot flow fuel |
| C8 | Logging at 1 kHz to flash; telemetry of state, EGT, liner temperature and reheat time to the avionics bus |
| C9 | Failsafe on power loss: valves close, nozzle stays as-is, engine idles under a hardware-timer backup governor |

![FIG C1](figs/figC1_sequence.png)

**Nozzle timing detail.** Opening the throat before the reheat lowers turbine back pressure and would push rpm up; the controller trims fuel to hold N, and fuel for the reheat starts within 0.4 s of release. If the reheat aborts after release, the aircraft flies home on the wide nozzle (thrust about 28 % lower at M1.1 per the predecessor; adequate for descent and landing, not for a go-around at full weight, a point for the six-DOF thread).

`SECTION 5  FAILURE MODES AND EFFECTS`

| Mode | Cause | Detection | Effect on the aircraft | Mitigation |
|---|---|---|---|---|
| No light | cold bars, fouled orifice, spark fail | no pt7/Tt7 rise in 0.5 s | dash attempt fails, engine fine, nozzle open if already released | abort, purge, 2 retries max (fuel budget), keep the rest of the flight as a normal mission |
| Blow-out in dash | lean mixture, unsteady inlet, pt5 spike | pt7 drop, Tt7 fall | Mach decays; 5 s above Mach 1 may be lost | relight attempt once; log; rig stability map sets the margin |
| Hard light or screech | rich pocket, instability | dynamic pressure, pt5 spike | surge of the core, flame-out of the engine | surge detection cuts reheat fuel in 50 ms; rig screech limit 3 % |
| Burn-through | thin wall, hot spot, missing outer layer | liner skin thermocouple above 1350 K, burn-through wire | hot-gas jet inside the aft bay, possible skin damage and fire | trip at 1350 K, nozzle open, engine idle, bay temperature sensor |
| Nozzle latch fails to release | servo, jam | position microswitch | no reheat fuel (interlock), dash lost | bench cycle test x 50 before each flight |
| Nozzle opens early | servo glitch, EMI | position switch outside the arm window | -28 % dry thrust at M1.1, less at takeoff | arm switch off until altitude, spring-return pin only holds closed in power-off, double-check in software |
| Reheat valve stuck open | debris | fuel pressure with valve command off | fuel flow without light, unburnt fuel dumped hot, fuel starvation of the main engine | two valves in series, flow meter limit, fuel shut-off |
| Pump failure | motor, supply | pump rpm, fuel pressure | no reheat | abort, normal mission |
| Rating overspeed | governor fault | rpm 109 % | wheel burst risk | independent hardware overspeed trip cuts fuel; containment is not on the aircraft |
| EGT excursion | rating, reheat back-pressure | EGT trip | turbine damage | rating off, reheat off |
| Controller reset | brownout | watchdog | engine reverts to the hardware backup governor | fail-closed valves, battery isolation |
| Gutter break-up | thermal fatigue, weld | none direct; efficiency drop, pt7 | debris through the nozzle, thrust loss | inspection after every run, cycle count limit |
| Spray-bar coking | residual fuel at 1100 K | pressure rise on next prime | uneven fuel, local hot spots | air purge after burn, bar flush before flight |
| Skin heating after burn | blanket loss | skin thermocouple | structure heat soak | 12 mm blanket, shield, temperature log |

*TBL 5.1 Severity ranking is mine; the aircraft-level effect of each mode on the Boom attempt needs the six-DOF thread's reheat-abort cases.*

`SECTION 6  COST AND SCHEDULE`

Team of 3 at 20 h/week each (productivity 0.75, so 45 productive h/week). Task hours are triangular (ASSUMED), with a common 25 % lognormal estimate error so tasks run long together; lead time 6-18 weeks for the engines and laser parts.

| Task | P50 hours |
|---|---|
""" + "\n".join(f"| {k} | {v['P50']:.0f} |" for k, v in sch["tasks"].items()) + f"""

*TBL 6.1* **Total {sch['hours_P50']:.0f} h P50 ({sch['hours_P10']:.0f}-{sch['hours_P90']:.0f}); {sch['months_P50']:.1f} months P50 ({sch['months_P10']:.1f}-{sch['months_P90']:.1f}); cost ${sch['cost_P50']/1e3:.0f}k P50 (${sch['cost_P10']/1e3:.0f}-{sch['cost_P90']/1e3:.0f}k), of which two engines are $12k (ESTIMATE). Gate A can report around month {sch['gateA_stock_ecu_month_P50']:.0f} (stock ECU, manual reheat valves); the full chain including the controller and Gate B is month {sch['gateA_decision_month_P50']:.0f} on a strictly serial plan, earlier with overlap.** This excludes the airframe, flight campaign and CAD (PR #84 and others).

![FIG R2](figs/figR2_cost.png)

`SECTION 7  WHAT IS STILL UNPROVEN, AND WHAT I RECOMMEND`

1. **Replace M5 with ABM-1 in Rev G** (0.72 m, 127 mm ID, one 18 mm gutter, 0.5 mm liner, 15 s burn, unfueled outer layer, net {b['net']:.2f} kg, MTOW P50 {b['mtow']:.2f} kg). The predecessor's 80 % rested on a film cooling effect that two models do not support.
2. **The decisive uncertainties are test-measurable:** stability (wake factor), wall gas temperature with the outer layer, burner efficiency, then the rating. Run Gate A first (about ${(sch['cost_P10']*0.5)/1e3:.0f}-{sch['cost_P50']*0.6/1e3:.0f}k of the total).
3. **Cheap levers not yet taken:** a 15 s burn needs the six-DOF to confirm; M1.03 instead of M1.05 raises the dash probability; a fuel jacket with vaporising injection is the mass fallback if the outer-layer lever fails (liner back to 0.5 mm at D 97, +0.4 kg).
4. **Caveats on me:** one-dimensional models; propane stand-in for kerosene flame speed; no data on real P550 exhaust-cone geometry or wheel material; efficiency, stability and film constants are partly recalled correlations; the 1216 K rated burner inlet assumes +85 K for 6 %; the wake-factor prior is a choice; prices are estimates.

`SECTION 8  FILES AND SOURCES`

Code (customengine/abm/): chem_common.py, chemA.py (ignition, equilibrium, flame speed), chemB.py, chemC.py (PSR table), stability.py (NASA calibration), burner.py (efficiency, stability, loss functions), thermal.py and thermal2.py (liner), abm_sweep.py (72-design sweep), final.py (ABM-1 MC, tornado), drawings.py (D1-D4), figs_all.py, rig_cost.py (rig, controller timeline, cost), build_report.py. Data in out/. Sources: Branstetter and Reck, NASA TN D-7212, 1973 (ntrs.nasa.gov/citations/19730010239); Renas and Jansen, NACA RM E53H15 (ntrs.nasa.gov/citations/19930087677); Prince, Velie, Braithwaite, NACA RM E56D10; predecessor reports in /mnt/project-files/customengine/p550/; PR #82 rig; Cantera 3.2 (nDodecane_Reitz, GRI-Mech 3.0).
"""
open(os.path.join(HERE, "REPORT_ABM.md"), "w").write(md); print(len(md))
CSS = """:root{--bg:#fff;--s:#F6F7F9;--b:#E3E5E9;--t:#0B0C0E;--m:#5B6068;--bl:#1F5FD0;--am:#A85F00}body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--t);background:var(--bg);margin:0}main{max-width:900px;margin:0 auto;padding:40px 24px}
h1{font:500 30px/1.2 'IBM Plex Serif',Georgia,serif;margin:.2em 0 .6em}h2,h3,p strong:first-child{font-weight:600}code{font:12px 'IBM Plex Mono',ui-monospace,monospace}
p>code:only-child{display:block;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--bl);border-top:1px solid var(--b);padding-top:18px;margin-top:28px}table{border-collapse:collapse;width:100%;margin:10px 0;font-size:12.5px}th,td{border-bottom:1px solid var(--b);padding:4px 8px;text-align:left;vertical-align:top}th{color:var(--m);font:500 11px 'IBM Plex Mono',monospace;text-transform:uppercase}img{max-width:100%;margin:10px 0}em{color:var(--m)}footer{margin-top:40px;border-top:1px solid var(--b);padding-top:10px;font:11px 'IBM Plex Mono',monospace;color:var(--m)}pre{background:var(--s);padding:8px}"""
import markdown
body = markdown.markdown(md.split("---", 2)[2], extensions=["tables"])
html = f"<!doctype html><html><head><meta charset='utf-8'><title>SSRC-1 ABM-1 reheat module and rig</title><link href='https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap' rel='stylesheet'><style>{CSS}</style></head><body><main>{body}<footer><b style=\"font-family:'Instrument Sans';letter-spacing:-.025em;font-size:13px\">Benny</b> &nbsp; {datetime.date.today().isoformat()} &nbsp; DRAFT REV A</footer></main></body></html>"
import base64, re
def emb(m):
    p = os.path.join(HERE, m.group(1)); return "src='data:image/png;base64,"+base64.b64encode(open(p, "rb").read()).decode()+"'"
html = re.sub(r"src=\"(figs/[^\"]+)\"", lambda m: emb(m), html)
open(os.path.join(HERE, "SSRC1_ABM_Module_and_Rig.html"), "w").write(html); print("html", len(html))
