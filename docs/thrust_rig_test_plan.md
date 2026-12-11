# SSRC-1 engine thrust-rig test plan (before engine purchase decision is final)

Status: draft for Benny's review, 2026-12-11. Owner: chief engineer. Applies to the JetCat P1000-class baseline engine; reuse for any alternative.

## 1. Why this test comes first

Every performance number in the SSRC-1 report rests on the engine cycle model in `src/ssrc/engine.py`. Hobby turbojets publish static sea-level data only (thrust, mass flow, fuel flow, EGT) [R2, R4]. Nobody publishes installed thrust at Mach 1.1 to 1.2 with ram pressure on the compressor. After the CFD correction (Revision B) the margin at M1.1 and 3 km is a thin 1.8 % (T/D 1.018) and M1.2 needs about 4.7 km. A 5 % error in installed thrust therefore decides the whole programme, so it is cheaper to measure it than to design around it.

Questions the rig must answer, in priority order:

| # | Question | Model value now | Decision it drives |
|---|---|---|---|
| Q1 | Static thrust, fuel flow and mass flow of the actual unit versus data sheet | 1,100 N, 0.0073 kg/s idle, 2.41 kg/s design flow at M1.2 | Confirms the calibration point of the cycle model |
| Q2 | Thrust and surge margin with the compressor face at elevated total pressure (ram recovery 1.0 to 2.4 times ambient) and elevated total temperature | Thrust rises mildly with Mach: 1,015 N installed at M1.2, 3 km | Whether the engine produces the thrust the performance model assumes at M1.1 to 1.2 |
| Q3 | Inlet distortion and unsteady total-pressure fluctuation tolerance (normal-shock inlet, sharp-lip pitot) | recovery 0.993 assumed (MIL-E-5008B fit, unverified) | Whether a plain pitot inlet is acceptable or a ramp is needed |
| Q4 | Thrust and temperature effect of the tail-pipe/nozzle shape that the revised aft body needs (conical tail cone, exit 0.112 m) | 6 % installation loss assumed | Whether the aft-body fix is compatible with the engine |
| Q5 | Spool-up time, throttle response, EGT limits at 15 % overspeed corrected speed | not modelled | Dash and SAS design |
| Q6 | Fuel system and start at the rail launch attitude and acceleration | not modelled | Launch-cradle legality and design |

## 2. Test articles and rig

1. **Phase A, static bench (no inlet).** Engine on a calibrated thrust stand (two 2 kN load cells in line, one redundant), engine exhaust and ECU data logged. Fuel by mass-flow meter, inlet mass flow by a calibrated bellmouth (static pressure ring, 4 Pa resolution), EGT and shaft rpm from the ECU. Confirms Q1 and Q5.
2. **Phase B, pressurised inlet (ram simulation).** The engine bellmouth is replaced by a sealed plenum fed by a compressed-air source or a second, larger engine's bleed. A plenum total pressure up to 1.7 bar (= ram total pressure of M1.2 at 3 km after a normal shock, 1.69 bar) and plenum temperature near 346 K (heated or ram-compressed supply) represent the M1.2, 3 km compressor-face state well enough for thrust and surge margin. This is the cheapest way to answer Q2 and is the rig most worth building. A pressure-controlled exhaust pressure is not needed because subsonic-exhaust back-pressure effects are second order for a choked convergent nozzle.
3. **Phase C, inlet and distortion.** Replace the plenum with the real duct (sharp-lip pitot, 49 mm capture radius, diffuser to 117 mm) in a blow-down tunnel or behind a supersonic nozzle if a facility is available (a university supersonic tunnel at M1.2 with 0.1 m diameter capture is within the size of many blow-down tunnels). Total-pressure rakes at the engine face (8 arms by 5 rings) give recovery and distortion (DC60). If no tunnel is available, defer Q3 to CFD and to flight tests under 0.95 Mach, and state the residual risk.
4. **Phase D, installed bay.** Engine, duct, firewall and tail cone in the airframe bay on a truck or rail cradle at low speed; measure bay temperatures, fuel feed and thrust line loads, and the conical tail-cone effect on thrust (Q4).

## 3. Measurements and instrumentation

| Quantity | Sensor | Range, accuracy | Rate |
|---|---|---|---|
| Thrust | 2 x S-beam load cell, 2 kN | 0.1 % FS | 1 kHz |
| Engine mass flow | calibrated bellmouth or venturi | 1 % | 200 Hz |
| Fuel flow | Coriolis, 0 to 10 g/s | 0.5 % | 100 Hz |
| Plenum / face total pressure | 4 piezoresistive, 0 to 3 bar abs | 0.1 % FS | 1 kHz |
| Face total-pressure fluctuation | 2 dynamic transducers, 1 kHz bandwidth | 0.5 % FS | 10 kHz |
| Face total temperature | 3 x type K, fine wire | 1 K | 100 Hz |
| EGT, rpm, ECU status | ECU telemetry | per ECU | 50 Hz |
| Vibration | tri-axial accelerometer on casing | 50 g | 5 kHz |
| Ambient p, T, humidity | on site | 0.1 % | 1 Hz |

Corrections: reduce thrust and fuel flow to standard-day with the usual theta and delta corrections so the results compare with the cycle model at any weather.

## 4. Test matrix (Phase B, the decisive phase)

| Run | Plenum total pressure [bar] | Plenum total temp [K] | Throttle | Hold | Records |
|---|---|---|---|---|---|
| B1 | 1.013 (ambient) | ambient | idle, 50 %, 80 %, 100 % | 30 s each | baseline repeat of Phase A |
| B2 | 1.2 | ambient + 20 | 100 % | 20 s | thrust ratio, EGT, surge margin |
| B3 | 1.4 | ambient + 40 | 100 % | 20 s | same |
| B4 | 1.6 | 320 | 100 % | 15 s | same |
| B5 | 1.7 | 346 | 100 % | 15 s | design point, M1.2 at 3 km |
| B6 | 1.7 | 346 | 60 to 100 % snap | 10 snaps | transient and surge |
| B7 | 1.7 with imposed 5 % total-pressure distortion (screen) | 346 | 100 % | 15 s | distortion sensitivity |

Stop rules (any one, immediate shutdown): EGT above the manufacturer limit minus 20 K, rpm above 105 % of rated, fuel pressure fault, surge indication on the dynamic transducers (two consecutive spikes above 8 % of face total pressure), vibration above 30 g, thrust-stand deflection beyond calibration range. Test area: concrete pad with a blast deflector, 15 m exclusion radius, fire extinguisher and a remote fuel cut-off. Engine operation follows the manufacturer manual; this plan does not replace it.

## 5. Acceptance criteria and what they change

| Result | Criterion | If met | If not met |
|---|---|---|---|
| Static thrust | within 5 % of 1,100 N after correction | calibration holds | recalibrate cycle model, re-run performance |
| Thrust ratio F(B5)/F(B1) | at least 0.95 (model: about 1.0 to 1.05 gross) | proceed with P1000 | M1.1 is lost at 3 km: choose altitude 5 km or a larger engine |
| Surge margin at B5 | no surge, compressor operating line stays inside manufacturer map | proceed | add variable inlet or bleed; reassess |
| Face recovery (Phase C) | at least 0.97 and DC60 below 0.15 | plain pitot inlet | add shock ramp or bleed slot |
| Tail-cone thrust effect (Phase D) | loss below 1 % | adopt revised aft body | revisit aft contour with vendor drawing |

## 6. Schedule and cost placeholders (budget is a variable; Benny to confirm)

Phase A: 2 days, engine and stand only. Phase B: about 2 weeks to build the plenum and instrument; the major cost is the air supply. Phase C: depends on facility access. Costs are not estimated here because the budget has not been set; the engine purchase itself is the dominant item, and Phase A and B can be run on the first purchased unit before any airframe commitment.

## 7. Open questions for the chief engineer

1. Is an engine already on hand or on order? If yes, Phases A and B can begin now.
2. Is a blow-down tunnel or supersonic facility reachable for Phase C?
3. Where and under what range permissions can a static run of a 1.1 kN turbojet be held?

Sources: JetCat P1000-PRO data sheet [R4]; JetCat PRO engine table [R2]; MIL-E-5008B recovery fit (flagged unverified in `docs/research`); SSRC-1 Technical Report Revision B, Sec. 5 and 12.
