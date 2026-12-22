---
id: avionics
num: 14
title: Avionics, servos, power and FPV
group: Systems
status: draft
basis: F2
blurb: Hinge moments and servo sizing, power and pack energy, FPV link budget, wiring, packaging and bench tests, with honest margins.
chapters: [avionics]
links: [sas, mass, fuel_thermal]
reqs: [R5]
---
::key Avionics group in bill | {{j:base:analysis/revF2_budget.json#groups.5.kg|kg|2}}
::key Net avionics change vs Rev E.6 rows (with harness) | {{j:avi:avionics_f/out/levers.json#net_with_harness|kg|2}}
::key Average electrical load | {{j:avi:avionics_f/out/levers.json#energy.P_avg|x|0}} W
::key Pack energy margin (usable / need) | {{j:avi:avionics_f/out/levers.json#packs.(3, 1).Wh_use|x|1}} Wh / {{j:avi:avionics_f/out/levers.json#E_need|x|1}} Wh
::status Net avionics mass fell against the Rev E.6 rows after COTS substitutions and the added FPV chain and harness. Three things are not yet shown to work: the 9imod HV70 servos have no published backlash or stiffness (bench tests BT-01 to BT-05); the Volz DA 15-N outboard servo is under-torqued at the worst case (margin below 1.0, section 14.2); and the FPV link margin at 11 km slant is negative with the 10 dB derate, while the bench test BT-10 asks for 10 dB there (section 14.4). Mass savings that depend on these parts are gated on the tests.

## 14.1 Architecture

A ventral pod carries the flight controller (CubePilot Cube Orange+ Mini class, three IMUs), two GNSS receivers, an air-data node with two pressure sensors, three ELRS receivers, two 3S1P Molicel P42A packs and a power-distribution board with ideal-diode OR-ing [@CubeOrange; @MolicelP42A]. Servos sit at the canard (one per panel in side pods, because one shaft cannot cross the 82 mm duct) and at the elevons (inboard 9imod HV70, outboard Volz DA 15-N). A dorsal fairing holds the DJI O4 Air Unit Pro, with ArduPilot DisplayPort OSD for the instruments [@DJIO4; @ArduPilotOSD]. All of this comes from `avionics_f/` (PARTS, WIRING, PACKAGING and BENCH_TESTS markdown, and `out/*.json`) on PR #78.

The control chain is: pilot or autopilot command, flight controller (SAS loop, section 8), PWM at 333 Hz, servo electronics, horn linkage, surface. The servo is the weakest dynamic element, so its torque, stiffness, rate and backlash set both the load capacity and the flutter and loop margins.

## 14.2 Control-surface hinge moments and servo torque

Theory. A surface of area <i>S<sub>c</sub></i> and mean chord <i>c̄<sub>c</sub></i> in dynamic pressure <i>q = ½ρV²</i> carries a hinge moment

$$ H = q\,S_c\,\bar c_c\,C_h, \qquad C_h = C_{h\alpha}\,\alpha + C_{h\delta}\,\delta $$

where <i>C<sub>hα</sub></i> and <i>C<sub>hδ</sub></i> are the hinge-moment derivatives [@Nelson2; @EtkinReid]. For a trailing-edge flap on a thin, low-aspect-ratio supersonic surface <i>C<sub>hδ</sub></i> is negative (restoring) and larger than at subsonic speed, and the centre of pressure moves aft toward mid-chord, so the moment is carried by the servo at the full dash dynamic pressure. The load is linear in both <i>q</i> and <i>δ</i> to first order, which is how the avionics model scales it: the wing-structures workstream gives 7.3 N·m per side at 5° and 52.2 kPa (1.09 psi), a share of 0.8455 on the inboard panel and 0.1545 on the outboard (hand-typed from `avionics_f/src/model.py`, PANELS) so that

$$ T_{req} = F_s\, k\, q\, \delta\, s_{panel}, \qquad k = \frac{7.3}{5\times 52.2}\ \mathrm{N\,m/(deg\,kPa)} $$

with a safety factor <i>F<sub>s</sub></i> = 1.25. The canard is sized from its CFD hinge moment with centre-of-pressure uncertainty of ±0.07 MAC and a CFD factor of 1.3 (canard report, PR #35): 2.0 N·m at the 6° limit. The required torques with the 1.25 factor are {{j:avi:avionics_f/out/levers.json#req.canard|x|2}} N·m (canard), {{j:avi:avionics_f/out/levers.json#req.elevon_in|x|2}} N·m (inboard elevon at 3°, 50 kPa) and {{j:avi:avionics_f/out/levers.json#req.elevon_out|x|2}} N·m (outboard elevon). Servo capability from the datasheets and listing (hand-typed, `avionics_f/PARTS.md`): 9imod BLS-HV70KG, 65 kg·cm = 6.4 N·m at 12 V (retailer listing, not independently verified); Volz DA 15-N, 0.6 N·m peak (datasheet); Volz DA 26, 5.0 N·m peak (datasheet) [@VolzDA15; @VolzDA26].

::gen avi.servo | Left: required hinge torque of the inboard and outboard elevon against dynamic pressure, with servo peak torque lines. Right: required (with 1.25 factor) against peak torque for each surface, and the margin. | avionics_f/out/levers.json (PR #78) and PARTS.md

The inboard and canard servos have margin ({{j:avi:avionics_f/out/levers.json#req.canard|x|1}} and {{j:avi:avionics_f/out/levers.json#req.elevon_in|x|1}} N·m required against 6.4 N·m). **The outboard DA 15-N does not**: the requirement of {{j:avi:avionics_f/out/levers.json#req.elevon_out|x|2}} N·m exceeds its 0.60 N·m peak, a ratio of about 0.74. The avionics handoff states the consequence plainly: it holds only about 2.2° at 50 kPa in the worst case, against 3° needed. Fallbacks are the DA 26 (5.0 N·m, 0.27 kg, 12 to 32 V) or reducing the outboard deflection requirement to what the flight-control design really uses; note that 50 kPa is not a gust bound: at M1.1 and 4 km the standard-atmosphere dynamic pressure is 52 kPa and at M1.2 it is 62 kPa (derived here from ISA), so the dash itself is the worst case and a stretch run to M1.2 raises every torque by about 19 %. At 3 km and M1.2 the dynamic pressure is 71 kPa. The deflection history at the dash is not an input to this section, so a loop-level check of it (section 8, six-DOF) comes before a part swap.

**Rate and bandwidth.** A surface deflection of amplitude <i>δ<sub>a</sub></i> at frequency <i>ω</i> needs a rate of <i>ω δ<sub>a</sub></i>. For a 2° command at 10 Hz this is 2π × 10 × 2 = 126°/s, which is why the bench pass criterion is at least 150°/s (BT-04). Modelling the servo as a first-order lag <i>1/(τs+1)</i> with <i>τ = 1/ω<sub>b</sub></i> [@FranklinPowell], the phase lag at 10 Hz is <i>arctan(ω/ω<sub>b</sub>)</i>. At the pass limit <i>ω<sub>b</sub></i> = 60 rad/s the lag is 46°, just over the 45° limit set in the same test, and at the 150 rad/s target it is 23°. The two BT-03 criteria are therefore not independent: the 60 rad/s bandwidth limit is in practice a 62 rad/s limit if the phase criterion is binding (derived here; the bench result is a measured second-order response).

## 14.3 Power and energy budget

The electrical load is a sum of steady loads and servo current. For a brushless servo the current is linear in torque from idle (0.40 A at 10 V per the listing for the HV70) to stall (5.5 A), so the average draw with torque at 20 % of design is {{j:avi:avionics_f/out/levers.json#energy.servo_hv70_W|x|1}} W for four HV70 servos, {{j:avi:avionics_f/out/levers.json#energy.servo_da15_W|x|1}} W for the two DA 15-N and {{j:avi:avionics_f/out/levers.json#energy.logic_W|x|1}} W for the flight controller, GNSS, air-data, receivers, telemetry, FTS and FPV at 0.88 BEC efficiency (assumed). The average is {{j:avi:avionics_f/out/levers.json#energy.P_avg|x|0}} W and the stall-weighted peak {{j:avi:avionics_f/out/levers.json#energy.P_pk|x|0}} W. The HV70 idle spec (0.4 A each, about 19 W for the four) is what dominates; the servo duty is secondary.

Pack sizing: energy needed per pack, since one pack must carry everything after a failure, is <i>E<sub>need</sub> = P<sub>avg</sub> t<sub>flight</sub> × 1.5</i>, with a 25 min flight (5 min taxi and launch plus 20 min) and a 1.5 reserve (assumed): {{j:avi:avionics_f/out/levers.json#E_need|x|1}} Wh. A 3S1P Molicel P42A (4.0 Ah minimum, 70 g, 45 A, nominal 15.1 Wh per cell) has {{j:avi:avionics_f/out/levers.json#packs.(3, 1).Wh_use|x|1}} Wh usable to 3.4 V/cell at 90 % of rated capacity (assumed), a margin of {{j:avi:avionics_f/out/levers.json#packs.(3, 1).Wh_use|x|1}}/{{j:avi:avionics_f/out/levers.json#E_need|x|1}}, about 1.07; 18650 options fail the check (hand-typed from the avionics handoff: Samsung 35E 33.0 Wh, P28A 27.2 Wh). Peak sag of a 3S pack at 12 A with 25 mΩ per cell (assumed) is <i>S R I</i> = {{j:avi:avionics_f/out/levers.json#sag_V|x|2}} V, against a bench limit of 1.2 V.

::gen avi.power | Left: power budget stack (average) and stall-weighted peak. Right: usable energy per pack against the need. | avionics_f/out/levers.json (PR #78)

::open BT-06 (pack energy) in BENCH_TESTS.md discharges at 43 W average and passes at 33 Wh, while the levers model uses {{j:avi:avionics_f/out/levers.json#energy.P_avg|x|0}} W and a need of {{j:avi:avionics_f/out/levers.json#E_need|x|1}} Wh once FPV is included. The test file predates the FPV update and would pass a pack that fails the budget. The bench criterion must be raised to at least {{j:avi:avionics_f/out/levers.json#E_need|x|1}} Wh and the load profile set to the model.

## 14.4 FPV, link budget and camera geometry

The video link is DJI O4 Air Unit Pro at 5.8 GHz. Free-space path loss is the Friis result, in the engineering form

$$ \mathrm{FSPL} = 32.44 + 20\log_{10} d_{km} + 20\log_{10} f_{MHz} \quad [\mathrm{dB}] $$

[@Friis]. The vendor's claim of 15 km is a clear-line-of-sight FCC figure at rest. The workstream takes that as the zero-margin reference and derates it by 10 dB (assumed) for the fuselage, polarisation, Doppler and ground clutter, so margin <i>M(d) = 20 log(15 km / d) − 10</i>. Doppler shift at 360 m/s closing speed on a 5.8 GHz carrier is {{j:avi:avionics_f/out/fpv.json#doppler_Hz|x|0}} Hz. The margins are:

| Case | Slant range | Free-space loss | Margin with 10 dB derate |
|---|---|---|---|
| Boom track and turn | {{j:avi:avionics_f/out/fpv.json#link.0.d_km|x|1}} km | {{j:avi:avionics_f/out/fpv.json#link.0.fspl_dB|x|1}} dB | {{j:avi:avionics_f/out/fpv.json#link.0.margin_dB|x|1}} dB |
| Overhead at 5 km AGL, 10 km ground range | {{j:avi:avionics_f/out/fpv.json#link.1.d_km|x|1}} km | {{j:avi:avionics_f/out/fpv.json#link.1.fspl_dB|x|1}} dB | {{j:avi:avionics_f/out/fpv.json#link.1.margin_dB|x|1}} dB |
| Return leg | {{j:avi:avionics_f/out/fpv.json#link.2.d_km|x|1}} km | {{j:avi:avionics_f/out/fpv.json#link.2.fspl_dB|x|1}} dB | {{j:avi:avionics_f/out/fpv.json#link.2.margin_dB|x|1}} dB |
| Climb-out, worst case | {{j:avi:avionics_f/out/fpv.json#link.3.d_km|x|1}} km | {{j:avi:avionics_f/out/fpv.json#link.3.fspl_dB|x|1}} dB | {{j:avi:avionics_f/out/fpv.json#link.3.margin_dB|x|1}} dB |

The margin reaches zero at about 4.7 km (20 log(15/4.7) = 10 dB). FPV is a pilot aid, not a control path: control uses ELRS 900 MHz (primary) and 2.4 GHz with a telemetry link, and the frequency plan keeps video in 5.725 to 5.850 GHz, GNSS L1 at least 0.35 m from the video antennas and the 900 MHz antennas in the dielectric tail and fin cap [@ExpressLRS].

::gen avi.link | FPV link margin against slant range for the 10 dB derate, with the four mission cases and the BT-10 requirement. | avionics_f/out/fpv.json (PR #78)

Camera geometry. The O4 camera has a 155° diagonal field of view in ultra-wide mode [@DJIO4]. Treated as an equidistant fisheye on a 16:9 sensor it is {{j:avi:avionics_f/out/fpv.json#fov.H|x|0}}° wide and {{j:avi:avionics_f/out/fpv.json#fov.V|x|0}}° high. The canard trailing edge is in view only if the camera is at or aft of x = 1.10 m in ultra-wide mode (hand-typed from the workstream result: at x = 0.95 m the canard sits about 52° below the boresight against 38° of half field), so the dorsal fairing is placed at 1.10 m or aft, with an optional 6° down tilt.

## 14.5 COTS audit, mass levers and the pod

Every custom part was replaced by a catalogue part wherever one met the need; the air-data node (two MS5803-14BA sensors and a MEMS gyro on a DroneCAN board) is the one item without a match. The mass levers against the Rev E.6 avionics rows ({{j:avi:avionics_f/out/levers.json#base_total|kg|2}}) are a gross {{j:avi:avionics_f/out/levers.json#gross|kg|2}} (servos to 9imod HV70 and canard split by panel, packs from 7S P28A to 3S1P P42A, GNSS from F9P to SAM-M10Q, removal of a hardware double count, lead and a smaller flight-computer carrier, plus the FPV +0.06 kg), and a harness of {{j:avi:avionics_f/out/levers.json#harness.total_kg|kg|2}} not previously in the bill, for a net of {{j:avi:avionics_f/out/levers.json#net_with_harness|kg|2}}. The F.2 bill carries the avionics group at {{j:base:analysis/revF2_budget.json#groups.5.kg|kg|2}} (the mass sensitivity run uses a broader 2.255 kg avionics, servos and power group; the difference is the group boundary, not a mass conflict).

Packaging. The skin-to-duct gap is 12 mm (10 mm net). The items total {{j:avi:avionics_f/out/packaging.json#V_items|x|0}} cm³, installed (1.5×) {{j:avi:avionics_f/out/packaging.json#V_install|x|0}} cm³, which equals {{j:avi:avionics_f/out/packaging.json#fuel_kg_equiv|kg|2}} of fuel if taken out of the annulus. The recommended pod is ventral, x = {{j:avi:avionics_f/out/packaging.json#pod.x0|m|2}} to {{j:avi:avionics_f/out/packaging.json#pod.x1|m|2}}, {{j:avi:avionics_f/out/packaging.json#pod.width_mm|x|0}} mm wide, with the flight controller stack {{j:avi:avionics_f/out/packaging.json#pod.h_fc_mm|x|0}} mm proud and the packs {{j:avi:avionics_f/out/packaging.json#pod.h_pack_mm|x|0}} mm proud. Pod drag is {{j:avi:avionics_f/out/packaging.json#drag_N.0|N|0}} to {{j:avi:avionics_f/out/packaging.json#drag_N.1|N|0}} with assumed coefficients; CFD is needed, and section 12 carries 25 N for pod plus dorsal fairing. The wing is {{j:avi:avionics_f/out/packaging.json#wing_tmax_mm.0.15|x|1}} mm thick at the inboard elevon (y = 0.15 m), so a 20 mm HV70 needs a 3.5 mm lower-surface blister.

::fig avi:avionics_f/figs/fig1_levers.png | Avionics mass levers against the Rev E.6 rows. | avionics_f (PR #78)
::fig avi:avionics_f/figs/fig2_servos.png | Servo candidates against required torque and speed. | avionics_f (PR #78)
::fig avi:avionics_f/figs/fig3_instruments_demo.png | Ground instruments view demonstration. | avionics_f/ground/instruments.py (PR #78)
::fig base:avionics/out/fig1_architecture.png | [Rev E] System architecture. | avionics/out (stale: Rev E.6)

## 14.6 Wiring and harness

The harness is built bottom-up from 23 runs (H01 to H23) with ETFE M22759/32 wire, mass taken from NASA NEPP finished diameters plus 20 % for splices and sleeving [@NEPPWire]. Wire is {{j:avi:avionics_f/out/levers.json#harness.wire_kg|kg|3}}, coax {{j:avi:avionics_f/out/levers.json#harness.coax_kg|kg|3}}, connectors {{j:avi:avionics_f/out/levers.json#harness.conn_kg|kg|3}} and sleeving {{j:avi:avionics_f/out/levers.json#harness.sleeve_kg|kg|3}}. The two longest runs are the 12 V servo trunks along the fuselage (1.95 m each, 18 AWG, about 12 A peak) and the parachute pyro lines (2.2 m, 20 AWG, two redundant fire and return pairs, hand-typed from `avionics_f/WIRING.md`). Connectors are JST-GH for signals, Molex Micro-Fit for power, XT30 on the packs, and a locking 15-position micro-D at each wing root so the wings separate. The pin list (connectors J1 to J50) is in WIRING.md.

::gen avi.harness | Harness mass by run (g), bottom-up. | avionics_f/out/levers.json (PR #78)

## 14.7 Bench tests (gates for the mass levers)

Procedures and criteria are quoted from `avionics_f/BENCH_TESTS.md`:

| Test | What | Pass criterion |
|---|---|---|
| BT-01 | Servo backlash, ±0.5 N·m cycles at 0, 20, 50 °C | ≤ 0.5° at the surface; else fit DA 26 |
| BT-02 | Servo stiffness | ≥ 35 N·m/rad per elevon panel (DLM F3), ≥ 100 canard goal |
| BT-03 | Bandwidth, 0.5 to 30 Hz chirp | −3 dB ≥ 60 rad/s, lag < 45° at 10 Hz |
| BT-04 | Rate limit, 3° step under 50 % load | ≥ 150°/s |
| BT-05 | Current and thermal at 20, 50, 100 % torque | idle ≤ 0.45 A at 12 V; case ≤ 70 °C |
| BT-06 | Pack energy and sag | ≥ 33 Wh, sag < 1.2 V at 12 A (see open item above) |
| BT-07 | Failover, pull pack A then B | bus never below 9.5 V, no FC reset |
| BT-08 | GNSS and loop latency | ≤ 8 ms IMU to PWM |
| BT-09 | FPV power and thermal in the closed fairing at 25 °C and 50 °C | ≤ 0.9 A, case ≤ 40 °C, no shutdown at 50 °C for 20 min |
| BT-10 | FPV latency, range, GNSS interference | ≤ 40 ms, margin ≥ 10 dB at 11 km, C/N0 drop ≤ 3 dB-Hz |

::open The DJI unit is rated 40 °C. The adiabatic-wall estimate in section 15 gives about 53 °C at M1.1 and 3 km, so the dorsal fairing needs the 10 mm foam insulation of BT-09 or a heat path; the unit is in the boundary layer on top of the fuselage.
::open The outboard DA 15-N servo has a torque ratio of about 0.74 at the worst case (section 14.2); either re-run the load with the flight-control deflection history or move those positions to the DA 26.
::open BT-10 asks for 10 dB at 11 km; the budget gives a negative margin there. The criterion or the antenna (a higher-gain ground patch or helical, tracking) must change, or the requirement drops to the 3 km mission range, which has a margin of about 4 dB.
::open Pod drag (10 to 22 N) is assumed and absent from the CFD table; the L5 elevon lead removal needs a DLM re-run and a ground vibration test (flutter F4 requires zero static unbalance).
