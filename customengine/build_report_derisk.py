import json, os, datetime, markdown
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(HERE, "out", "p550d.json"))); C = json.load(open(os.path.join(HERE, "out", "p550c.json"))); pc = lambda x: f"{x*100:.0f}"
J = D["joint_M105_9km"]; gr = D["ground_ratio"]; b = D["burst"]; tw = D["twin"]; lim = D["limited"]
jt = "\n".join(f"| {rs} | " + " | ".join(pc(J[rs][o]) for o in ("0.0", "0.02", "0.04", "0.06")) + " |" for rs in ("0.6", "0.7", "0.8", "0.9", "1.0", "1.1", "1.2", "1.3"))
bt = "\n".join(f"| {m} | " + " | ".join(f"{b[f'{m}|{o}']['burst_speed_margin']:.2f}" for o in ("0.0", "0.04", "0.06", "0.08")) + " |" for m in ("Ti-6Al-4V", "2618 aluminium", "Inconel 718 (hot wheel)"))
r45 = {k: [r for r in C["rows"] if r["ob"] == o and r["T"] == 2000 and abs(r["M"]-1.05) < 1e-6][0] for k, o in (("0", 0.0), ("4", 0.04), ("6", 0.06))}
MD = f"""---
status: DRAFT REV A
date: {datetime.date.today().isoformat()}
---
# SSRC-1 P550 reheat: de-risking the reheat gain and the 6 % rating (M1.05 dash)

`SECTION 0  BASIS`

Design carried forward on Benny's choice of **M1.05**: JetCat P550, 2000 K reheat from M0.80, 6 % rpm rating, 30 s reheat budget, 9 km. Joint probability of mass and dash {pc(r45['6']['j9000'])} % at 9 km (MTOW {r45['6']['mtow']:.2f} kg P50, P(<= 25 kg) {pc(r45['6']['p25'])} %). Everything rests on two numbers: the reheat gain (burner efficiency and pressure loss at 1.0-1.3 bar) and the 6 % rating. Both are modelled, not measured.

`SECTION 1  WHAT EACH NUMBER IS WORTH (go / no-go thresholds)`

Joint probability (%) at M1.05, 9 km, hardware built for 30 s and a 6 % rating (MTOW distribution fixed), against reheat gain scale (1.0 = model; assumed proportional to burner efficiency, design 0.80) and the rating actually realised:

| Reheat gain scale | no rating | +2 % | +4 % | +6 % |
|---|---|---|---|---|
{jt}

*TBL 1.1 Source: customengine/p550_derisk.py. A realised 4 % rating with a 30 s budget assumes the fuel budget is not extended; with 45 s the 4 % mass cost is in section 4.*

Thresholds that follow (gain scale = burner efficiency / 0.80): **go** if gain scale >= 0.9 (burner efficiency >= 0.72) with 6 % realised (joint >= 81 %); **amber** 0.8-0.9 (efficiency 0.64-0.72, joint 76-81 % with the full rating, so every rating point is needed); **stop** below 0.8 (joint under 76 % even with the full rating and falling about 14 points per 0.1). Rating: 4 % realised needs gain scale >= 1.0 to stay at about 79 %; no rating needs a gain scale of 1.3 (74 %), which no data in hand supports.

`SECTION 2  BENCH TEST OF THE REHEAT GAIN`

**Predicted number to compare against.** On the throttled-inlet static stand the nozzle is not choked, so the thrust ratio is much lower than in flight. Closed form with the same flow and temperatures as the 9 km, M1.1 point and the designed throats exit at 101 kPa: dry {gr['F_dry']:.0f} N, wet {gr['F_wet']:.0f} N, **wet/dry {gr['ratio']:.2f}** (flight: {gr['flight_ratio_deck']:.2f}); burner exit total pressure {gr['pt5_dry_kPa']:.0f} (dry) and {gr['pt5_wet_kPa']:.0f} kPa (wet). This is a **model prediction at the bench state**, valid only to the stated assumptions; the bench test measures the burner, and the flight gain is then recomputed from the measured burner efficiency and total-pressure ratio.

**Rig.** Engine on a thrust stand, bellmouth with a butterfly throttle (inlet total pressure 0.64 bar at design, 0.45 bar for the M0.8 light-off case), burner and nozzle at design geometry, reheat fuel from its own pump and flow meter. Pressure drop across the throttle about 37 kPa at 0.55 kg/s.

**Instrumentation.**

| Measurement | Device | Range / accuracy | Why |
|---|---|---|---|
| Thrust | load cell on a flexure stand | 1,000 N, +/- 0.25 % | wet/dry ratio |
| Engine inlet total pressure | 4-probe rake, absolute transducers | 0-150 kPa, +/- 0.25 % | sets the corrected state |
| Burner inlet pt5 and exit pt7 | wall taps plus Kiel probes | 0-400 kPa, +/- 0.25 % | pressure-loss ratio, flameholder state |
| Tt5 | 4 type-K thermocouples | to 1,250 K | burner inlet |
| Tt7 | 4-point rake, type B or S thermocouples (type K tops out near 1,520 K) with radiation correction | to 2,100 K, +/- 40 K after correction | burner efficiency |
| Fuel flow, core and reheat | two turbine meters | +/- 1 % | efficiency, SFC |
| Wall temperatures | 12 thermocouples on liner and shell | to 1,400 K | cooling check |
| Dynamic pressure | 5 kHz piezo at the flameholder | screech and rumble | stability |
| rpm, EGT, vibration | engine pick-up, 2 accelerometers on the casing | 150 kHz sample for the blade-pass line | rating test |
| IR camera and video | through a window or on the nozzle | | flame position, hot spots |

Burner efficiency from the energy balance: with Tt7 uncertain by +/- 40 K on a burner rise of about 870 K and fuel flow +/- 1 %, the estimate is good to about +/- 0.05, which is smaller than the go/amber band (0.72 vs 0.64).

**Test matrix and pass criteria.**

| Test | Points | Pass |
|---|---|---|
| Light-off | 20 lights at inlet 0.45, 0.55, 0.65, 0.75 bar | 20 of 20, lit within 1 s of fuel |
| Stability map | equivalence ratio 0.3 to 0.9 in steps, inlet 0.55 and 0.64 bar | no blow-out above 0.45; screech amplitude below 3 % of pt7 |
| Gain | full reheat at 0.64 bar, 3 repeats | burner efficiency >= 0.72 (go), 0.64-0.72 (amber); pt7/pt5 >= 0.87; wet/dry thrust within 8 % of {gr['ratio']:.2f}, i.e. >= {gr['ratio']*0.92:.2f} |
| Thermal | 3 runs of 45 s | liner below 1,250 K, no hot spot above 1,350 K, shell below 700 K |
| Nozzle | 20 cycles under load | stays on schedule, no bind |
| Duty | 20 reheat runs of 30-45 s | no performance fade above 5 % |

The same data re-fit the model (burner efficiency and pressure loss) and are fed back into the dash probability above. The bench result is available in about 3-4 months (stage 2 of the test plan, section 6 of the preliminary design) and costs roughly $15-20k of the $93k (my estimate, not a WBS line), so it is the first gate: it retires the reheat gain before any money goes on the rating.

`SECTION 3  THE 6 % RATING`

**Own-controller architecture** (all COTS, because the stock controller is locked and may not be queried):
- Two boards: engine control (rpm, EGT, pump, start sequence, limits) and reheat sequencing (fuel valve, spark, nozzle servo, bleed valve, burn-through sensor). They share a watchdog and a hard overspeed trip wired outside the software (a comparator on the rpm pulse chain cuts the fuel valve).
- Inputs: engine rpm pick-up, two EGT thermocouples, duct pressure, fuel pressure, pump speed, pilot throttle (PWM) and mode switch. Outputs: brushless pump drive, main and start fuel valves, spark unit, nozzle servo, bleed valve.
- Control law: closed loop on rpm (acceleration and deceleration schedules by compressor-inlet temperature), EGT override, rating schedule that raises the rpm limit to +6 % and the EGT limit to +85 K only when reheat is armed above M0.80 and for at most 45 s, then ramps back.
- Logging at 1 kHz; every dash is stored and counted against turbine life.
- **Open risk:** whether the P550 sensors, start sequence and pump can be driven by an aftermarket controller is unverified; a controller bench spin-up on the first sacrificial engine decides it (month 6-9).

**Stepped rating test** on a sacrificial P550 behind a burst shield: dwell 20 s each at +2, +4, +6 %, then 20 dwells at +6 %. Stop criteria: casing vibration rises more than 10 % at the blade-pass line or any new line appears, EGT above limit by more than 10 K, rpm overshoot above 1 %, any change in the spool-down time. Borescope after the first, 5th and 20th dwells.

**Burst margin (ASSUMED: hub stress = 0.4 rho U2^2, tip speed 521 m/s from the first report's compressor sizing, 0.9 x UTS as the burst criterion).** Margin on speed:

| Wheel material | rated | +4 % | +6 % | +8 % |
|---|---|---|---|---|
{bt}

*TBL 3.1 Typical certified engines require 1.20 on speed; this crude screen would pass a titanium wheel at +6 % (about 1.26) and fail an aluminium one (about 1.10). The P550 wheel material and the margin it was designed with are not in the published documents I reviewed; the hub-stress factor is a guess.* Evidence needed before the rating is flown: wheel material (weigh and measure the wheel on the sacrificial engine, density 4.4 vs 2.8 g/cm3), a spin test of the sacrificial wheel to 1.2 x the rated speed in a containment pit (not available to a small team without a service), or the stepped rating test above as a proxy. **If the wheel is aluminium, cap the rating at 4 % and use the fallback.**

**Turbine life** (Larson-Miller, 100 h at 1,200 K blade, C = 20, ASSUMED): +6 % rating, +85 K gives about 3.5 h of blade life, equal to about 630 dashes of 20 s, which is plenty, so the turbine is a consumable with a count limit of 40 dashes plus an inspection, not a risk to the campaign. Burst margin, not creep, is the limiting evidence.

`SECTION 4  FALLBACKS`

| Case | Hardware | MTOW kg P50 (P(<= 25 kg)) | P(dash) M1.05, 8 / 9 / 10 km | Joint at 9 km |
|---|---|---|---|---|
| Baseline | 6 % rating, 30 s | {r45['6']['mtow']:.2f} ({pc(r45['6']['p25'])} %) | {pc(lim['0.06|1.05']['dash']['8000'])} / {pc(lim['0.06|1.05']['dash']['9000'])} / {pc(lim['0.06|1.05']['dash']['10000'])} % | {pc(r45['6']['j9000'])} % |
| Rating limited to 4 % | 45 s budget (pessimistic case does not reach M1.05) | {r45['4']['mtow']:.2f} ({pc(r45['4']['p25'])} %) | {pc(lim['0.04|1.05']['dash']['8000'])} / {pc(lim['0.04|1.05']['dash']['9000'])} / {pc(lim['0.04|1.05']['dash']['10000'])} % | {pc(r45['4']['j9000'])} % |
| No rating | 45 s | {r45['0']['mtow']:.2f} ({pc(r45['0']['p25'])} %) | {pc(lim['0.0|1.05']['dash']['8000'])} / {pc(lim['0.0|1.05']['dash']['9000'])} / {pc(lim['0.0|1.05']['dash']['10000'])} % | {pc(r45['0']['j9000'])} % |
| Twin PBS TJ40 + 1400 K reheat | no rating, 30 s | {tw['mtow']:.2f} ({pc(tw['p25'])} %) | {pc(tw['dash']['8000'])} / {pc(tw['dash']['9000'])} / {pc(tw['dash']['10000'])} % | {pc(tw['joint']['9000'])} % |

*TBL 4.1 The twin TJ40 mass is 24.9 kg here because it now carries the 0.30 kg relight allowance and a 30 s budget; the earlier ranking figure (24.4 kg) used 20 s and no relight, and TJ40 availability and its M0.8 / 9,000 m envelope are unverified.*

Decision tree: after the burner bench test, if the gain scale is below 0.8, the route is no longer the best; if the gain is fine but the rating is capped at 4 %, accept M1.05 at joint {pc(r45['4']['j9000'])} % or drop the target to M1.03 (joint {pc([r for r in C['rows'] if r['ob']==0.04 and r['T']==2000 and abs(r['M']-1.03)<1e-6][0]['j9000'])} %) with GNSS cross-checked winds; if the rating is capped at 0 %, nothing in the COTS family closes and the remaining options are the custom 0.85-scale core (23.6 kg, $294k, 64 months) or a waiver conversation Benny has ruled out.

`SECTION 5  ORDER OF WORK`

1. Month 0-3: buy one P550 for the stand (plus one sacrificial); build the burner and throttled-inlet rig; first light-offs unthrottled.
2. Month 3-5: burner gain test (Section 2). **Gate A: gain scale >= 0.9.**
3. Month 4-9: own controller on the stand with the stock sensors; identify the wheel material; stepped rating test. **Gate B: +6 % without vibration or EGT change.**
4. Month 9-15: duty cycle, flight hardware, integration; then the six-DOF and flight tests.

Open items: the wheel material and its design margin, the aftermarket controller compatibility, the Tt7 measurement at 2,000 K on a small team's budget, and the fact that none of this has run on hardware yet.
"""
open(os.path.join(HERE, "REPORT_P550_DERISK.md"), "w").write(MD)
head = open(os.path.join(HERE, "SSRC1_RevG_Engine_Ranking.html")).read().split("<body>")[0].replace("SSRC-1 Rev G engine ranking", "SSRC-1 P550 reheat de-risking")
open(os.path.join(HERE, "SSRC1_P550_Derisk_Plan.html"), "w").write(head+"<body>"+markdown.markdown(MD.split("---\n", 2)[2], extensions=["tables"])+"</body></html>"); print("ok")
