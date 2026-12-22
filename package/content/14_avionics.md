---
id: avionics
num: 14
title: Avionics, servos, power and FPV
group: Systems
status: draft
basis: G
blurb: Hinge moments and servo sizing, power and pack energy, FPV link budget, wiring, packaging and bench tests, with honest margins.
chapters: [avionics]
links: [sas, mass, fuel_thermal]
reqs: [R5]
---
::key Avionics group in bill, Rev G.1 | {{j:base:analysis/revG1_budget.json#groups.5.kg|kg|2}}
::key Avionics group, Rev G.0 and F.2 (comparison) | {{j:base:analysis/revG_budget.json#groups.5.kg|kg|2}} and {{j:base:analysis/revF2_budget.json#groups.5.kg|kg|2}}
::key Net avionics and engine-control change vs the G.0 bill | -0.151 kg (hand-typed, avionics_f/G0_AVIONICS.md)
::key Net avionics change vs Rev E.6 rows (with harness) | {{j:avi:avionics_f/out/levers.json#net_with_harness|kg|2}}
::key Average electrical load | {{j:avi:avionics_f/out/levers.json#energy.P_avg|x|0}} W
::key Pack energy margin (usable / need) | {{j:avi:avionics_f/out/levers.json#packs.(3, 1).Wh_use|x|1}} Wh / {{j:avi:avionics_f/out/levers.json#E_need|x|1}} Wh
::status Rev G adds an engine controller, a reheat pump and igniters, a nozzle actuator and a second look at links and packaging. The net avionics and engine-control change against the G.0 bill is −0.151 kg (hand-typed from G0_AVIONICS.md; all masses ASSUMED COTS-class). The avionics group is {{j:base:analysis/revG1_budget.json#groups.5.kg|kg|2}} in G.1 ({{j:base:analysis/revG_budget.json#groups.5.kg|kg|2}} in G.0, {{j:base:analysis/revF2_budget.json#groups.5.kg|kg|2}} in F.2). Three consequences of the altitude and the 28 kPa cap: the links run at a 15 km racetrack with ELRS 900 MHz at +32 dB and the DJI O4 needing a tracking patch; the hinge torque falls with q so the outboard servo margin recovers (14.10); and nothing fits inside the body, so avionics need an external pod or swell that must also host the nose gear (14.9). The detailed servo, power, link and harness blocks of 14.1 to 14.7 are still the F.2 model outputs and are labelled as such.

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

::open Awaiting rerun: sections 14.2 to 14.7 (hinge-moment model, power sum, F.2 FPV link table, harness, bench-test list) still read the F.2 outputs in <code>avionics_f/out/</code>; the Rev G.0 update changes them only by the engine-control and link deltas in 14.8 and 14.11. The avionics model has not been rerun with the 28 kPa cap, the 0.20 m² wing (G0_AVIONICS.md estimates 20 % lower elevon hinge torque, 4.43 to about 3.5 N·m) or the G.1 servo decisions.
::open Source conflict: the F.2 and Rev G documents disagree on the link range: HIGH_ALT_LINKS.md quotes margins at 20 km slant (ELRS 900 +30 dB, O4 stock antenna −3.7 dB, O4 with patch +7 dB before derate), while G0_AVIONICS.md and the G.0 update HTML re-base on a 15 km racetrack (ELRS 900 +32 dB, O4 stock −1 dB, O4 with patch about +5 dB after derate). The package uses the 15 km set as current and the 20 km set as comparison. The older sections above still carry the BT-10 11 km and 10 dB criterion.

## 14.8 Rev G.0 engine control, reheat hardware and the mass delta

The single P550 with dash reheat has no stock-ECU path for a reheat module, so the avionics thread books an own controller (STM32 or Teensy class boards, 1 kHz log). Hand-typed from <code>avionics_f/G0_AVIONICS.md</code> section 1 (every mass ASSUMED, "no engine data exists on the P550 ECU"):

| # | Item | kg | Note |
|---|---|---:|---|
| C1 | Own engine controller: engine, reheat and driver boards, case | +0.100 | |
| C2 | Stock ECU removed | −0.100 | mass UNVERIFIED; stock unit is locked anyway |
| C3 | Reheat fuel pump (about 1.3 L/min, 60 W for 45 s), shut-off and bleed valve | +0.135 | the P08 module row has a spray bar but no pump |
| C4 | Reheat igniter: 2 plugs and exciter | +0.060 | 10 W pulsed |
| C5 | Two-position nozzle actuator: HV70, pushrod, spring to dry | +0.115 | 6.4 N·m at 40 mm arm = 160 N; gas load ASSUMED |
| C6 | Duct and fuel pressure, 2 EGT amps, burn-through, rpm conditioning, overspeed comparator and relay | +0.045 | hard-wired trip outside software |
| C7 | High-temperature wiring, 25 mm standoff from the liner | +0.040 | liner shell up to 700 K |
| | Engine-control subtotal | +0.395 | the bill books 0.30 kg in P08: net +0.095 |
| L1 | 20 km link kit (G5 +0.19) replaced by a 15 km kit in an insulated pack bay | −0.150 | drops the 1.3 GHz VTX |
| E1 | Engine pack 4S1P P28A instead of P42A (0.224 vs 0.320 kg) | −0.096 | need 27.3 Wh, margin 1.27 |
| | Net against the G.0 bill | −0.151 | |

::gen avi.ctrl | Rev G.0 engine-control and savings rows from G0_AVIONICS.md (red: added, green: removed). | avionics_f/G0_AVIONICS.md (hand-typed, ASSUMED masses)
::fig avi:avionics_f/figs/fig9_g0_engine_controller.png | Controller architecture: the overspeed comparator and relay act outside the software. | avionics_f/figs (PR #78)

The controller owns rpm and EGT limits, the +6 % rating schedule, the nozzle, the spark and the valves. The flight computer sends throttle PWM, a reheat-arm discrete (armed only above Mach 0.80, expires after 45 s) and the engine kill; the controller returns rpm, EGT, reheat state and fuel pressure by MAVLink. Connectors J30 (12 pin, sensors), J31 (10 pin, pump, valves, spark) and J32 (3 pin, nozzle servo). Open: whether the P550 stock sensors and pump can be driven by an aftermarket controller is decided by the first bench spin-up. The reheat theory and gates are in section 11B.

## 14.9 Packaging: nothing fits inside the body

The annulus between duct and skin is 6 to 9 mm net over x = 0.5 to 1.4 m (11 mm at x = 0.4 m), the wing root is 17.6 mm thick at y = 0.10 m, and the engine bay leaves an 8 to 10 mm gap with a liner that is hot from x = 1.85 m, so nothing thicker than 6 to 9 mm fits inside and no avionics go aft of x = 1.80 m ({{j:avi:avionics_f/G0_package_dims.json#wing_root.thickness_mm_at_y0.10|x|1}} mm wing-root thickness from the JSON; the others are in its text). The flight-controller stack is 32 mm and the packs 23 mm, so a bump is unavoidable. Two shapes were drawn for CFD to rank against the baseline:

| Option | Geometry (from G0_package_dims.json) | Notes |
|---|---|---|
| A: ventral pod | x {{j:avi:avionics_f/G0_package_dims.json#optionA_ventral_pod.x_start|x|0}} to {{j:avi:avionics_f/G0_package_dims.json#optionA_ventral_pod.x_end|x|0}} mm, {{j:avi:avionics_f/G0_package_dims.json#optionA_ventral_pod.width|x|0}} mm wide, {{j:avi:avionics_f/G0_package_dims.json#optionA_ventral_pod.proud_max|x|0}} mm proud, {{j:avi:avionics_f/G0_package_dims.json#optionA_ventral_pod.fore_ramp_ratio|x|0}}:1 ramps, frontal area {{j:avi:avionics_f/G0_package_dims.json#optionA_ventral_pod.frontal_area_cm2|x|0}} cm² | cannot share the nose-gear bulge |
| B: axisymmetric swell | x {{j:avi:avionics_f/G0_package_dims.json#optionB_axisymmetric_swell.x_start|x|0}} to {{j:avi:avionics_f/G0_package_dims.json#optionB_axisymmetric_swell.x_end|x|0}} mm, +{{j:avi:avionics_f/G0_package_dims.json#optionB_axisymmetric_swell.delta_r_peak|x|0}} mm peak, ramps {{j:avi:avionics_f/G0_package_dims.json#optionB_axisymmetric_swell.fore_ramp_ratio|x|1}}:1 and {{j:avi:avionics_f/G0_package_dims.json#optionB_axisymmetric_swell.aft_ramp_ratio|x|1}}:1, +{{j:avi:avionics_f/G0_package_dims.json#optionB_axisymmetric_swell.added_area_cm2_at_plateau|x|1}} cm² at plateau | adds {{j:avi:avionics_f/G0_package_dims.json#optionB_axisymmetric_swell.added_volume_L|x|1}} L, which also closes the fuel volume gap (6.9 L needed, 5.5 L free); skin +0.05 kg ASSUMED |
| A': pod behind the gear | x {{j:avi:avionics_f/G0_package_dims.json#nose_gear_sharing.optionA_prime_ventral_pod.x_start|x|0}} to {{j:avi:avionics_f/G0_package_dims.json#nose_gear_sharing.optionA_prime_ventral_pod.x_end|x|0}} mm, gear section 70 mm wide and {{j:avi:avionics_f/G0_package_dims.json#nose_gear_sharing.optionA_prime_ventral_pod.gear_section_depth|x|0}} mm deep, avionics section 92 mm wide and {{j:avi:avionics_f/G0_package_dims.json#nose_gear_sharing.optionA_prime_ventral_pod.avionics_section_proud|x|0}} mm proud, frontal area {{j:avi:avionics_f/G0_package_dims.json#nose_gear_sharing.optionA_prime_ventral_pod.frontal_area_cm2|x|0}} cm² | avionics move aft of the nose-gear zone (x 0.705 to 1.02 m) |
| B': swell with the gear sector | peak +{{j:avi:avionics_f/G0_package_dims.json#nose_gear_sharing.optionB_prime_swell.delta_r_peak|x|0}} mm, ramps {{j:avi:avionics_f/G0_package_dims.json#nose_gear_sharing.optionB_prime_swell.fore_ramp_ratio|x|1}}:1 and {{j:avi:avionics_f/G0_package_dims.json#nose_gear_sharing.optionB_prime_swell.aft_ramp_ratio|x|1}}:1 | shares naturally; 55 mm wide sector on the bottom for the gear; skin +0.06 kg ASSUMED |

The FPV camera needs only a {{j:avi:avionics_f/G0_package_dims.json#fpv_camera.window_dia|x|0}} mm blister, {{j:avi:avionics_f/G0_package_dims.json#fpv_camera.proud|x|0}} mm proud, with 5:1 ramps at x = {{j:avi:avionics_f/G0_package_dims.json#fpv_camera.x|x|0}} mm or aft so the canard stays in view; antennas are flush patches under glass at x = 0.3 m. The F.2 pod was x = 0.40 to 0.92 m with a 22 mm proud height; the G.0 casing (178.6 mm) is smaller than the P1000 envelope, so the duct-to-skin gap grows, but not enough to bury the packs. The wing is 0.20 m² and cuts the elevon hinge torque by about 20 % (hand-typed estimate in G0_AVIONICS.md), but the thickness at the servo needs a CAD check.

::fig avi:avionics_f/figs/fig8_g0_package.png | Body radius, duct and the equipment shapes (item sizes ASSUMED; CFD must rank A, B and the baseline). | avionics_f/figs (PR #78)

## 14.10 The 28 kPa cap and the servo margin

The hinge torque of a surface is proportional to dynamic pressure (14.2). The F.2 model took the torque at q = 50 kPa and found the outboard DA 15-N under-torqued (ratio about 0.74). With the Rev G envelope cap of 28 kPa (q at Mach 1.05 and 8 to 9 km is 24 to 27 kPa, REV_G1.md) the linear model gives a torque of {{j:avi:avionics_f/out/levers.json#req.elevon_out|x|2}} N·m × 28/50 at the outboard elevon, about 0.45 N·m against the 0.60 N·m peak. The figure computes it from the same coefficients as the F.2 figure; it is a derived result under the assumption that the load is linear in q and that SAS and flight plan hold the cap in climb and descent, which they must prove (structure section 9.13).

::gen avi.servo28 | Left: hinge torque against dynamic pressure with the F.2 point and the 28 kPa cap. Right: required torque at the F.2 q (grey) and at 28 kPa (red) against the servo peak, with the margin ratio before and after. | avionics_f/out/levers.json (PR #78) and the 28 kPa cap (REV_G1.md); derived here, ASSUMED linear in q

The other consequence is for the canard: the structure thread's ESTIMATE (BUILD_STRUCTURE.md 10.5) is that torque at ×0.475 may let a smaller COTS servo carry each canard panel (about 0.02 to 0.03 kg per panel), which the avionics thread must confirm; the servo bench tests BT-01 to BT-05 remain the gates.

## 14.11 Power, relight and cold at 8 to 9 km

Dedicated engine pack, isolated from the avionics (hand-typed from G0_AVIONICS.md section 2): pump and ECU about 28.5 W (0.55 of the P1000's assumed 51.8 W) for 25 min with a 1.5 factor is 17.8 Wh, the start 2.1 Wh, the reheat pump 0.75 Wh, the nozzle 0.3 Wh, the igniter 0.2 Wh and three relights reserved at 6.2 Wh (25 A at 14.8 V for 20 s each, ASSUMED): 27.3 Wh against 34.7 Wh usable from a 4S1P P28A (margin 1.27). The engine has no generator, so the relight energy is all in this pack. The avionics packs are unchanged at 37.3 Wh against 38.9 Wh (margin 1.04); no heater and no VTX is added. Gliding with the engine off, avionics draw about 60 W.

Cold: the skin recovery temperature at Mach 1.05 and 9 km is about +8 °C, so cold soak at −43 °C ISA happens only in descent and glide. A 10 mm foam or aerogel wrap on each pack (UA about 0.04 W/K, 240 J/K per pack) loses about 9 K in 25 min from 20 °C, so no heater is needed if the packs start at 15 °C. The O4 (minimum −10 °C), the HV70 grease and the P28A below −20 °C each need a freezer or dry-ice bench test. JetCat altitude relight is unproven; HIGH_ALT_LINKS.md notes the same.

## 14.12 Links at 8 to 9 km altitude

At 9 km the aircraft is far above the ground antennas, so the slant range, not the horizon, sets the link. The Rev G racetrack stays within 15 km. Control: ELRS 900 MHz at 1 W, +32 dB, with telemetry on the same link and the 2.4 GHz ELRS as backup; the retune of telemetry from 2.4 GHz to 900 MHz is the main change from F.2. Video: the DJI O4 claims 15 km but the stock ground antenna is −1 dB in free space there, so the plan uses the ArduPilot antenna tracker with a 14 dBi patch (ground-only mass), about +5 dB after the 5 dB derate; the 1.3 GHz analog fallback and its heater and extra cells are dropped (saves 0.15 kg, 14.8). If video is lost, the ground view falls back to a synthetic instruments view from telemetry. GNSS cutoffs (515 m/s and 18 km) are not reached.

::gen avi.hilink | Margin against slant range for the three Rev G links, free-space law anchored to the G0 numbers (hand-typed anchors; the 20 km values in HIGH_ALT_LINKS.md are the comparison). | avionics_f/G0_AVIONICS.md, HIGH_ALT_LINKS.md (hand-typed anchors)

The 20 km comparison (hand-typed from HIGH_ALT_LINKS.md, free space, no derate): ELRS 900 MHz +30 dB, DJI O4 stock antenna −3.7 dB (does not close), O4 with the patch +7 dB (marginal before a 5 to 10 dB derate), 1.3 GHz analog 2 W with a 10 dBi ground antenna about +11 dB. The 1.3 GHz link needs an amateur licence in the US and must stay clear of GNSS L1.

::fig avi:avionics_f/figs/fig4_power_tree.png | Power tree (F.2; the Rev G.0 change is the dedicated 4S1P engine pack). | avionics_f/figs (PR #78)
::fig avi:avionics_f/figs/fig6_layout_side.png | Avionics layout, side view (F.2 pod; Rev G moves it as in 14.9). | avionics_f/figs (PR #78)

## 14.13 Range tests and parts

The Rev F.2 range and system tests RT-01 to RT-06 (<code>avionics_f/RANGE_TESTS.md</code>) stay as the verification set: RT-01 video range walk to 2 km (pass: no drop, trend extrapolates to at least 4.7 km), RT-02 interference (GNSS C/N0 drop at most 3 dB-Hz, ELRS LQ drop at most 5 points), RT-03 flight range at 1, 2, 3, 5 and 8 km slant (within 6 dB of prediction), RT-04 Doppler and attitude at 150 kt or more, RT-05 instruments view check, RT-06 engine battery start sag (ECU supply at least 10.5 V; the P550 start from the 4S1P pack). Their criteria are written for the F.2 4.7 km video reach and must be extended to 15 km for Rev G: RT-03 stops at 8 km and no test reaches the 15 km racetrack range, so the 15 km claim is a calculation only.

Parts and price (hand-typed from <code>avionics_f/PARTS_F2.md</code>): the F.2 list totals about $4,063, of which $1,262 is sourced from a retail page and the rest ASSUMED; the Rev G.0 deltas (own controller, reheat pump and valves, igniters, nozzle HV70, P28A cells, tracker patch) are not yet priced. Cost for the project is in section 19.

::open Reheat pump, igniter, nozzle actuator and the controller masses and prices are ASSUMED; the first bench spin-up decides whether the P550 stock sensors and pump can be driven by an aftermarket controller.
::open The pod or swell decision and the 35 mm nose-gear bulge are one decision shared with the gear thread (13.6); CFD must rank A', B' and the baseline.
::open Link range at 15 km has no range test; extend RT-03 and the criterion of BT-10 to the Rev G racetrack.
