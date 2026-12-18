# SSRC-1 engine thrust-rig test plan, revision 2 (propulsion workstream, Rev E)

Status: DRAFT for Benny's review. Supersedes the 2026-12-11 draft. Applies to the JetCat P1000-PRO baseline engine; reuse for alternatives. US customary units with SI in parentheses. Sources [S#] are listed in `propulsion/SOURCES.md`; predictions come from `propulsion/p1000_deck.py` (`propulsion/deck/rig_predictions.json`). Full cycle results: `propulsion/P1000_Propulsion_Report.html`.

## 1. Why the rig comes first, and what changed since revision 1

Hobby turbojets publish static sea-level data only [S1, S2, S5]. JetCat's stated operating envelope is 0 to 0.9 Mach and 0 to 32,800 ft (10,000 m), with starts only to 19,700 ft (6,000 m) and 490 ft/s (150 m/s) [S2]. SSRC-1 needs M1.1 at 13,000 to 16,400 ft, outside that envelope. Revision 2 adds:

1. **EGT definition.** The datasheet 750 C is a probe reading. The cycle deck, calibrated to datasheet thrust and SFC, predicts a turbine-exit total temperature of about 862 C (1,584 F), a probe-to-total offset of about 112 K (the old model's "842 C" was this same total temperature). The offset is unmeasured; it decides how much EGT margin exists at M1.1.
2. **Correct acceptance logic.** A plenum rig measures **gross** thrust at elevated face pressure. Gross thrust rises 14 % (B5) to 50 % (B7) above static at flight-equivalent conditions; it is not "thrust ratio at least 0.95". Net flight thrust is gross minus ram drag (air flow times flight speed), then the installation factor. The pass criterion is agreement with the predicted gross thrust, air flow, fuel flow and EGT (Sec. 6), not a ratio to static.
3. **Compressor-map uncertainty** (corrected-flow exponent 1.15 to 1.6) puts M1.1 thrust at 16,400 ft up to 15 % below baseline; the plenum rig measures it directly.
4. **Cost driver identified:** air supply power for the plenum (last column of TBL 4.1), up to about 130 kW at the M1.2 points.

## 2. Questions, in priority order

| # | Question | Model value now | Decision it drives |
|---|---|---|---|
| Q1 | Static thrust, fuel flow, air flow, EGT versus datasheet (1,100 N, SFC 0.136 kg/N/h, 3,200 mL/min, 750 C) | calibration point | Confirms deck calibration; datasheet sets disagree (SFC 0.127 vs 0.136) |
| Q2 | Probe EGT versus true turbine-exit total temperature (offset) | 112 K, unmeasured | How much EGT margin exists in flight; whether ECU trims thrust |
| Q3 | Gross thrust, air flow, fuel flow and EGT at flight-equivalent face pressure and temperature (Sec. 4) | TBL 4.1 | Whether installed thrust supports M1.1 at 13,000 to 16,400 ft |
| Q4 | ECU behaviour at high face temperature (up to 163 F, 346 K): EGT trimming, rpm hold, surge margin | rpm held, EGT pinned at 750 C | Whether thrust is ECU-limited (potential -10 to -15 % below 16,400 ft) |
| Q5 | Inlet distortion and unsteadiness tolerance (normal-shock pitot inlet) | recovery 0.994 x Rev E duct 0.95 | Plain pitot versus ramp inlet |
| Q6 | Tail-pipe and tail-cone effect on thrust (installed aft body) | 6.5 % total installation loss assumed | Aft-body design, vendor drawing |
| Q7 | Start, restart and fuel feed at rail attitude, 8 g lateral, cold-soak | start 35 s typical [S2] | Launch cradle design, no in-flight restart assumption |
| Q8 | Spool-up and spool-down times and surge at throttle snaps | 5 s idle to max [S2] | Dash and SAS design |

## 3. Rig design

### 3.1 Phase A, static stand (no ram). Cost: engine plus stand plus instrumentation.

| Item | Specification |
|---|---|
| Thrust stand | Flexure or linear-bearing frame, two 2 kN (450 lbf) S-beam load cells in parallel, calibrated with dead weights to 1,400 N (315 lbf) before each campaign; stand natural frequency above 100 Hz |
| Engine mounting | JetCat clamp or pylon mount [S2]; thrust line on the stand axis; thermal growth slides |
| Air flow | Calibrated bellmouth with 4-point static ring (discharge coefficient from a reference nozzle) for 1.8 kg/s (4.0 lb/s); uncertainty target 1.5 % |
| Fuel | Coriolis meter 0 to 10 g/s (0.5 % reading) plus ECU report; fuel Jet A-1 with 3 to 5 % oil, fuel inlet 0 to 0.5 bar [S2] |
| EGT | ECU thermocouple, plus **three additional fine-wire type K probes** at the nozzle plane in a traverse (rake at 0, 120, 240 degrees) and one **shielded aspirated probe** to estimate true total temperature; this measures the probe-to-total offset (Q2) |
| Rpm, ECU data | ECU serial/CAN logger at 50 Hz, shaft speed independent pulse pickup if available |
| Other | Tri-axial accelerometer on casing (50 g); thermocouples on casing, fuel line and bay surrogate; ambient p, T, humidity |
| Safety | Concrete pad, 15 m (50 ft) exclusion radius, blast deflector, extinguisher, remote fuel cut-off independent of the ECU (kill path from [S2]), engine manual procedures apply |

### 3.2 Phase B, pressurised plenum (decisive)

A sealed plenum replaces the bellmouth. The engine face sees controlled total pressure and temperature; the exhaust discharges to ambient.

- **Plenum:** cylindrical, 0.5 m (20 in) diameter, flow Mach below 0.1; flow straightener and fine screen, total-pressure rake (4 probes) and 3 total-temperature probes 1 duct diameter upstream of the engine face; convergent bellmouth into the engine inlet.
- **Thrust stand momentum balance:** the air feed connects to the plenum through a flexible bellows or a **pressure-balanced flow-through coupling** so the stand does not read the plenum pressure force (standard practice, [S9] UNVERIFIED; check against Walsh and Fletcher).
- **Air supply:** TBL 4.1 last column. Options, cheapest first: (a) rented blower/compressor package up to 1.5 bar and 2.5 kg/s (5.5 lb/s) for B2 to B5 (about 50 kW at B5); (b) a screw compressor bank plus air heater for B6 and B7 (130 kW class; cost driver); (c) a university or industrial facility with a large compressed-air source (blow-down). If neither (b) nor (c) is available, limit the campaign to B2 to B5 (M1.1 at 16,400 ft or better) and state the residual risk for M1.2.
- **Temperature:** flight Tt2 is 305 to 346 K (89 to 163 F). Compression heating covers most of it; an inline heater trims the remainder.
- **Exhaust:** to ambient at sea level. Rig NPR is lower than flight, but the convergent nozzle is choked in both (second-order effect on gross thrust; predictions use sea-level ambient).

### 3.3 Phase C, inlet and distortion (if a supersonic facility is available)

Real sharp-lip pitot inlet and duct (49 mm capture radius, diffuser to 117 mm) in a blow-down tunnel at M1.0 to 1.2; face total-pressure rake (8 arms by 5 rings) and 2 dynamic transducers at the face; DC60 distortion. If no tunnel is available, defer Q5 to CFD and subsonic flight tests.

### 3.4 Phase D, installed bay

Engine, duct, firewall, tail cone and fuel system in an airframe bay section on a truck or rail cradle at low speed; measure bay temperatures, fuel feed and thrust-line loads, the conical tail-cone effect (Q6), and start/restart at rail attitude (Q7).

## 4. Test matrix

### Phase A (two days)

| Run | Condition | Hold | Records |
|---|---|---|---|
| A1 | Start, idle (19,000 rpm), 3 starts | idle 60 s | start time, EGT peak (limit 900 C for 3 s [S2]), start energy mAh |
| A2 | 30 %, 50 %, 70 %, 85 %, 100 % rpm | 30 s each | thrust, air flow, fuel, EGT (ECU and rake), pressure ratio if tapped |
| A3 | Idle to max and max to idle, 10 snaps | 10 s each | spool times (target 5 s [S2]), EGT overshoot, surge |
| A4 | 100 % hold, three days at different ambient T if possible | 5 min | corrected-parameter check (theta, delta) |
| A5 | Fuel feed at 0.5 bar and 0.0 bar inlet pressure; 8 g lateral tilt on a tilt table if practical | 60 s | flow, pump faults |

### Phase B (flight-equivalent plenum conditions; predictions from the calibrated deck)

Flight-equivalent face total pressure and temperature are computed from M and altitude with the MIL-E-5008B recovery fit [S6, UNVERIFIED] and the Rev E duct recovery (0.954 at 3 km to 0.951 at 5 km, inlet workstream PR #27, assumed; the plenum value includes 0.985 for the bellmouth). Exhaust to sea-level ambient, so predicted gross thrust here is higher than in flight.

| Run | Flight equivalent | Plenum pt | Plenum Tt | Predicted air flow | Predicted gross thrust | Ram drag to subtract | Predicted EGT (probe) | Air supply kW |
|---|---|---|---|---|---|---|---|---|
| B2 | M0.90 at 13100 ft | 1.01 bar (14.6 psia) | 305 K (89 F) | 1.66 kg/s (3.7 lb/s) | 220 lbf (980 N) | 109 lbf (484 N) | 1398 F | 0 |
| B3 | M1.02 at 16400 ft | 1.01 bar (14.6 psia) | 309 K (96 F) | 1.63 kg/s (3.6 lb/s) | 214 lbf (953 N) | 120 lbf (534 N) | 1397 F | 0 |
| B4 | M1.10 at 16400 ft | 1.11 bar (16.0 psia) | 318 K (112 F) | 1.74 kg/s (3.8 lb/s) | 240 lbf (1066 N) | 138 lbf (613 N) | 1389 F | 17 |
| B5 | M1.10 at 13100 ft | 1.27 bar (18.4 psia) | 326 K (126 F) | 1.94 kg/s (4.3 lb/s) | 282 lbf (1255 N) | 156 lbf (692 N) | 1374 F | 49 |
| B6 | M1.20 at 13100 ft | 1.43 bar (20.8 psia) | 338 K (148 F) | 2.10 kg/s (4.6 lb/s) | 319 lbf (1417 N) | 184 lbf (819 N) | 1344 F | 84 |
| B7 | M1.20 at 9800 ft | 1.63 bar (23.7 psia) | 346 K (163 F) | 2.34 kg/s (5.1 lb/s) | 371 lbf (1651 N) | 207 lbf (921 N) | 1319 F | 132 |

Also run B1 (ambient, repeat of Phase A) and:

| Run | Condition | Purpose |
|---|---|---|
| B8 | B5 conditions, throttle 60 % to 100 % snaps, 10 repeats | transient surge margin at face Tt 126 F |
| B9 | B5 conditions with a 5 % total-pressure distortion screen | distortion sensitivity |
| B10 | Face Tt raised 20 K above B5 at fixed pt | EGT trimming behaviour, ECU thrust reduction (Q4) |

Hold time 15 to 20 s each at full rpm; cool down between runs per ECU. **Stop rules (any one, immediate shutdown):** probe EGT above 750 C for more than 3 s [S2], rpm above 105 % of 61,500, fuel pressure fault, two consecutive surge spikes above 8 % of face pressure, vibration above 30 g, thrust-stand beyond calibration range, plenum pressure beyond 1.8 bar.

## 5. Instrumentation (all phases)

| Quantity | Sensor | Range, accuracy | Rate |
|---|---|---|---|
| Thrust | 2 x S-beam 2 kN | 0.1 % FS | 1 kHz |
| Air flow (A) / plenum (B) | calibrated bellmouth, or plenum pt, Tt and engine-face static ring with discharge coefficient from Phase A | 1.5 % | 200 Hz |
| Fuel flow | Coriolis 0 to 10 g/s | 0.5 % | 100 Hz |
| Plenum total pressure | 4 piezoresistive, 0 to 3 bar abs | 0.1 % FS | 1 kHz |
| Face fluctuation | 2 dynamic transducers | 0.5 % FS | 10 kHz |
| Face total temperature | 3 x type K fine wire | 1 K | 100 Hz |
| EGT | ECU probe, 3-point rake, 1 aspirated probe | 2 K | 100 Hz |
| Rpm, ECU status | ECU telemetry; pulse pickup | per ECU | 50 Hz |
| Vibration | tri-axial accelerometer | 50 g | 5 kHz |
| Ambient p, T, humidity | on site | 0.1 % | 1 Hz |

**Data reduction:** reduce to standard day with theta = Tt2/288.15 and delta = pt2/101,325 Pa. Compute net flight thrust as gross minus air flow times flight speed, times the installation factor (0.935 until Phase D). Estimate the probe-to-total EGT offset as aspirated-probe total temperature minus ECU probe at A2 100 %. Refit eta_t, T4 and the corrected-flow exponent (`propulsion/p1000_deck.py`, `P1000(flow_exp=..., eta_c=...)`) to the Phase B data, then regenerate `propulsion/deck/` and rerun the Rev E T/D.

## 6. Acceptance criteria and decisions

| Result | Criterion | If met | If not met |
|---|---|---|---|
| Static thrust (A2, 100 %) | within 5 % of 1,100 N (247 lbf) after theta/delta correction; datasheet sets disagree on SFC (0.127 / 0.136) | calibration holds | recalibrate deck and rerun Rev E T/D |
| EGT offset (Q2) | probe within 150 K below total temperature | EGT at M1.1 inside limit with margin; keep installed factor | if offset below 60 K the ECU will trim thrust at M1.1: apply trimmed thrust from Phase B10, consider altitude 6 km |
| Gross thrust B4/B5 | within 8 % of predicted (TBL 4.1) and air flow within 5 % | map exponent about 1.2: M1.1 at 13,000 ft per model | refit exponent; if net M1.1 thrust at 16,400 ft (B4) times 0.935 is below drag from `analysis/revE_perf.json`, the M1.1 design point moves above 6 km or to a larger engine study |
| Surge margin B5 to B8 | no surge, no sustained EGT above 750 C | proceed | add bleed or variable inlet; reassess |
| Face recovery (Phase C) | at least 0.97, DC60 below 0.15 | plain pitot | add shock ramp |
| Tail-cone effect (Phase D) | loss below 1 % | adopt revised aft body | revisit contour with vendor drawing |
| Vendor statement | written confirmation of ram conditions above Mach 0.9 | proceed | stop: no engine commitment beyond M0.9 |

## 7. Schedule, cost placeholders and decisions for Benny

Budget is a variable. Phase A is 2 days with an engine and a stand (stand cost is small; the engine dominates). Phase B takes about 2 weeks to build the plenum and instrumentation; the air supply is the cost driver (TBL 4.1: about 50 kW at M1.1/13,100 ft, 130 kW at M1.2/9,800 ft). Phase C depends on facility access. Phases A and B can run on the first purchased unit before any airframe commitment.

Decisions for Benny: (1) request the vendor's written statement on operation above Mach 0.9 before purchase; (2) choose between a rented compressor package (B2 to B5) and a facility with 130 kW class air supply (B6, B7); (3) site and range permissions for a static run of a 1,100 N (247 lbf) turbojet.

Sources: [S1] JetCat P1000-PRO datasheet V1.2; [S2] JetCat P1000-PRO basic technical information; [S5] AMT/MDPI; [S6] MIL-E-5008B fit (UNVERIFIED); [S9] standard test practice (UNVERIFIED); full list in `propulsion/SOURCES.md`.
