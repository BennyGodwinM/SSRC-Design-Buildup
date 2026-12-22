
<span class="tag">REV A · DRAFT · 2026-12-22</span>

# SSRC-1 Rev E thrust rig and engine installation

**Abstract.** The dash depends on thrust the cycle model predicts at a probe EGT of 750 C when the model's turbine-exit total temperature is 862 C (1,584 F), a 112 K offset nobody has measured, and at M1.1, outside JetCat's stated envelope of M0.9. This package takes the rig and the installation to build-ready detail. **The stand** is a linear-guide carriage reacting through two 500 lbf (2.2 kN) S-beam cells in parallel: 162 Hz natural frequency, 0.16 % thrust uncertainty (1.8 N, 0.4 lbf), 0.06 % friction, utilisation 25 % static and 37 % at the highest plenum point. **The decisive thresholds**: at M1.1 and 13,100 ft (4 km), the engine can fall 7.9 % short of the deck's bare net thrust before T/D reaches 1.00, and a probe-EGT limit as low as 695 C does the same, because each 10 K of EGT cap costs 14 N (3 lbf). **The installation**: the Rev E aft tube is not the tail pipe. The jet needs only a 0.5 m, 0.3 mm IN625 *shroud* (ID 4.92 in, 125 mm) sized to the fully expanded plume (4.39 in, 111 mm), not a pressure pipe; with outer skin, 4 mm blanket and foil the hot section is about 1.5 kg.

*Open: vendor casing drawing, written Mach > 0.9 statement, air supply for plenum points above M1.1 at 13,000 ft. Parts priced from a vendor page: 2 of 35; the rest are estimates that need quotes.*

## 1. What the rig must settle

Priority questions (from the rev 2 plan, `docs/thrust_rig_test_plan.md`): Q1 static calibration, Q2 EGT probe-to-total offset, Q3 gross thrust at flight-equivalent face conditions, Q4 ECU behaviour at high face temperature, Q5 inlet distortion, Q6 tail-pipe effect, Q7 start and feed at rail attitude, Q8 transients. This package adds three things the rev 2 plan lacked: a sized stand with an error budget, an installation that the rig can test as built (shroud, mounts, fuel line), and numeric decision triggers.

## 2. Thrust stand design (Phase A and B)


![FIG 1.1  Stand elevation. Engine clamped to a carriage on two HIWIN size-20 rails; thrust reacts through two cells to a post.](figs/fig1_stand_elevation.png)

*FIG 1.1  Stand elevation. Engine clamped to a carriage on two HIWIN size-20 rails; thrust reacts through two cells to a post.*


**Load train.** Carriage on 4 flanged blocks (HGH20CA) on 2 rails. Two Loadstar RAS1-500S-S-C cells (500 lbf, 0.02 %) in parallel with self-aligning rod ends. A mechanical stop limits travel to 120 % of range (600 lbf). Both channels are logged; their ratio is a health check (drift above 0.5 % aborts the run).

| Quantity | Value | Basis |
|---|---|---|
| Thrust, static (datasheet) | 247 lbf (1100 N) | S1 |
| Highest plenum prediction (B7) | 371 lbf (1651 N) | deck |
| Cell capacity, 2 in parallel | 1,000 lbf (4.45 kN) | RAS1-500S x 2 |
| Utilisation, static / B7 | 25 % / 37 % of paired range | calc |
| Moving mass | 37 lb (17 kg) | engine 11 kg + cradle 6 kg (est.) |
| Load-train frequency | 162 Hz | cell deflection 0.01 in at 500 lbf (ASSUMED) |
| Guide friction | 0.15 lbf (0.67 N), 0.06 % of thrust | mu 0.004 (catalogue, confirm) |
| Block load from 6 in thrust-line offset | 93 lbf (413 N) vs 3,980 lbf (17.7 kN) | 2 % use |

**Thrust uncertainty budget** (static, RSS of 1 sigma terms):

| Term | N |
|---|---|
| cell | 0.44 |
| friction | 0.70 |
| cal | 1.10 |
| tare umbilicals | 1.00 |
| thermal zero | 0.56 |
| daq | 0.20 |
| **RSS** | **1.80 (0.16 % of 1,100 N)** |

Plenum runs add the pressure-force residual of the flow-through coupling; target 0.5 % of reading, to be measured by a zero-flow pressurisation (step B0).

**Calibration.** In place, before and after every campaign: 5-point dead-weight pull at 50, 150, 250, 350, 450 lbf through a low-friction pulley (or traceable reference cell), loading and unloading; acceptance: linearity and hysteresis each under 0.15 % of reading.

**Site and safety.** Jet speed is 611 m/s (2,005 ft/s); centreline decays to 15 m/s at 62 ft (19 m) and 50 m/s at 19 ft (6 m). Blast zone 100 ft (30 m) aft, no persons within 50 ft (15 m) of the stand, control cabin 70 ft (21 m) forward behind a barrier, blast deflector 4 x 4 ft 1/2 in steel at 98 ft.


![FIG 1.2  Site plan.](figs/fig2_plan_zones.png)

*FIG 1.2  Site plan.*


Independent kill: a hard-wired E-STOP removes power from a normally-closed fuel solenoid and drives the ECU kill input; no PC, DAQ or Ethernet link is in that path. Hazards: turbine burst (shield: 1/2 in plate in the rotor plane, 20 ft clear lateral zone), fuel fire (20 lb extinguisher on a cart, second person on fire watch), hot exhaust (wall thermocouples, cool-down per ECU), noise (hearing protection beyond 200 ft).

## 3. Instrumentation and data acquisition


![FIG 1.3  Instrument and safety schematic.](figs/fig3_daq_schematic.png)

*FIG 1.3  Instrument and safety schematic.*


Channels (Phase A, 14 of 14 T7-Pro inputs): thrust cells 2, fuel tank scale 1, type K 7 (3 nozzle rake, 1 aspirated total-temperature, 3 casing), ambient pressure 1, accelerometer 3. ECU telemetry (rpm, EGT, pump voltage, state) by serial at 50 Hz. Phase B adds a second T7 for plenum total pressure (4), dynamic transducers (2, on a separate fast recorder), face temperatures (3), supply flow and pressure. Thrust is streamed at 1 kS/s per channel with a 100 Hz low-pass in post-processing (stand frequency 161 Hz). Fuel flow comes from the ECU and, independently, from the tank scale slope (target 0.5 %).

## 4. Parts list
`SSRC1_RevE_Rig_Workbook.xlsx`, sheet "Parts list" (35 lines, with part numbers, vendors, quantities, formulas). Only the load cell (Jameco #2481343, $499) and the T7-Pro ($850) are priced from a vendor page read on 2026-12-21; the Omega LC103B-500 (CAD 526.16, DigiKey) is the alternate. All other prices are estimates and need quotes.

| Item | Cost |
|---|---|
| Phase A (stand + instruments + safety), excluding engine | $9,281 |
| + 25 % contingency | $2,320 |
| Engine (assumed in project BOM, quote needed) | $13,500 |
| Phase B plenum, flow meter, coupling, extra DAQ, rental air to B5 | $15,100 |
| Phase B upgrade, 130 kW air for B6/B7 (assumed) | $32,000 |

## 5. Engine installation (Rev E aft end)


![FIG 2.1  Installation section. Engine face x = 1.75 m, exit x = 2.30 m, tail gap 0.5 m.](figs/fig4_install_section.png)

*FIG 2.1  Installation section. Engine face x = 1.75 m, exit x = 2.30 m, tail gap 0.5 m.*


**Interface dimensions** (all repo values unless flagged): casing radius 4.61 in (117 mm, S1: 234-235 mm); firewall at engine face x = 68.9 in (1.75 m); engine casing length 21.7 in (0.55 m) in the Rev E CAD against 444 mm in JetCat's 2024 table (S3), so **confirm length, tail-cone and mount pads from the vendor drawing (the drawing pages are not text-readable here)**; OML radius at engine exit 3.18 in (81 mm); radial wall 6.0 mm aft, layers use 5.9 mm.

**Hot section: the aft tube is not the tail pipe.** Choked throat from the deck state (pt5 186 kPa, Tt5 1135 K, mdot 1.81 kg/s): diameter 4.04 in (103 mm), static NPR 1.84. In flight the jet expands as an overexpanded-to-underexpanded free plume; the shroud only has to clear it.
| Condition | NPR (pt5/p0) | Ideal exit Mach | Plume dia in (mm) |
|---|---|---|---|
| M0.0, 0 ft | 1.84 | 0.99 | 4.04 (103) |
| M0.6, 0 ft | 2.11 | 1.11 | 4.06 (103) |
| M0.9, 9,843 ft | 2.75 | 1.31 | 4.19 (106) |
| M1.1, 9,843 ft | 3.20 | 1.42 | 4.30 (109) |
| M1.1, 13,123 ft | 3.29 | 1.44 | 4.32 (110) |
| M1.1, 16,404 ft | 3.37 | 1.46 | 4.34 (110) |
| M1.2, 13,123 ft | 3.54 | 1.49 | 4.39 (111) |



![FIG 2.2  Plume vs shroud ID.](figs/fig5_plume_vs_shroud.png)

*FIG 2.2  Plume vs shroud ID.*


The friction of a constant-area pipe at the throat would choke the engine nozzle, so the shroud ID is set from the plume with 12 % margin, not from pipe loss. **Shroud**: IN625, 0.012 in (0.3 mm), ID 4.92 in (125 mm), 19.7 in (0.5 m): 1.10 lb (0.50 kg); a Ti shroud (0.35 kg) is not allowed, the near-wall gas runs near 630 C. A plume that touches the wall costs thrust and heats the skin: rig step D2 checks this with wall thermocouples.

**Mounts.** Two split Ti-6Al-4V clamp rings on the casing (width 0.8 in, 20 mm; 0.08 in, 2 mm wall; ring mass 0.13 kg each), four radial tabs to the engine-bay frames at x = 73 in and 90 in. Design loads at 1.5 factor: axial 3236 N (20 g, S2) 728 lbf; lateral 1294 N (8 g); thrust 1650 N. Friction clamp (mu 0.2): total normal force 16.2 kN, band tension 1288 N per ring, casing pressure 550 kPa; M5 A286 bolts (2 per split) need 644 N and can take 4409 N preload (margin 585 %). The casing wall thickness and any vendor-defined mounting pads are unknown, so this clamp is a **hypothesis to confirm against the vendor drawing**; rig step A0 lets the same rings carry the stand test.
**Firewall and insulation.** Ti-6Al-4V 0.016 in (0.4 mm) annular firewall at the engine face (0.1 kg, with stiffener); 4 mm aerogel blanket over the casing and shroud; 0.1 mm Ti foil shield; ground cooling fan or scoop is mandatory because the still-air skin reaches 621 F with 4 mm (inlet/nozzle thermal study).

**Fuel feed.** JetCat: Jet A-1 with 3-5 % oil, inlet 0 to 0.5 bar (7.3 psi), no filter on suction, felt clunk or air trap, bleed in PTFE for the first 20 cm, relief valve at 0.4 bar before the tank (S2). Maximum flow 3.2 L/min.
| Line | Velocity ft/s (m/s) at 3.2 L/min | Pressure drop psi (kPa), 5 ft line + 6 fittings | Verdict (limit 7.3 psi / 50 kPa) |
|---|---|---|---|
| 1/4 in (6.4 mm ID) | 5.5 (1.68) | 2.32 (16.0) | marginal |
| AN-6 (9.5 mm ID) | 2.5 (0.75) | 0.38 (2.6) | use |

Use AN-6 PTFE braided hose, one solenoid, one air trap; the collapsible bag and collector are the fuel/thermal thread's design.

**Mass (this thread's items, estimates):** clamp rings and tabs 0.34 kg, firewall 0.10 kg, shroud 0.50 kg, blanket 0.30 kg (CAD, 4 mm), foil 0.05 kg, fuel line and fittings 0.20 kg: **about 1.5 kg**. Outer skin (Ti 0.4 mm plus IN625 last 6 in: about 0.62 kg) belongs to the fuselage thread. The bill carries a 0.3 kg firewall/tail-pipe/nozzle row plus 1.0 kg/m of extra gap and a 0.09 kg blanket row, so the Rev F mass thread should expect +0.6 to +0.9 kg in this area.

## 6. Test procedures
Each run uses the data sheets in the workbook. Stop rules apply to every run: probe EGT above 750 C for more than 3 s, rpm above 105 % (64,600), fuel pressure fault, two surge spikes above 8 % of face pressure, vibration above 30 g, thrust beyond 450 lbf per cell pair, plenum above 26 psia (1.8 bar), any person in the keep-out zone, cell channel ratio drift above 0.5 %.

### A0 Receiving inspection (day 0)
1. Photograph and weigh the engine and accessories on a bench scale; record against 11 kg (S1).
2. Measure casing diameter at both clamp stations, overall length, exit nozzle diameter and tail-cone profile with calipers and a pin gauge; enter them in the data sheet. Compare with 4.61 in radius, 21.7 in length, 4.04 in choked throat.
3. Fit the clamp rings at the planned stations, torque the bolts in two steps, and push-test axially with a hand load cell to 150 lbf with no slip.
4. Record the vendor's written confirmation of operation above M0.9 (blocking).

### A1 Calibration and tare (day 1)
1. Zero the cells with the engine installed, hoses connected and slack set as run.
2. Apply 5-point loads, load and unload twice; log all 3 sensors at 1 kS/s.
3. Pull the fuel and electrical umbilicals through their motion range and record tare shift; accept below 0.5 lbf.
4. Verify the E-STOP kills the fuel solenoid and the ECU with the engine off (continuity) and on the first idle (live test at idle).

### A2 Start, idle, throttle ramp (day 1)
1. Check weather: crosswind under 15 kt, no precipitation, ambient p, T and RH logged.
2. Clear the area, announce, sound the horn, start the cameras, start the logger.
3. Start per the JetCat procedure; record start time, peak EGT (limit 900 C for 3 s), start current.
4. Hold idle (19,000 rpm) 60 s; record fuel pressure, rpm, EGT.
5. Step to 30, 50, 70, 85 and 100 % rpm, 30 s each; record the data-sheet A rows.
6. Cool down at idle per the ECU; shut down; wait for the all-clear.
7. Repeat the full cycle three times.

### A3 Transients (day 1)
1. Idle to full and back, ten times, 10 s hold; record spool-up and spool-down times (target 5 s), EGT overshoot, any surge.
2. Record peak thrust overshoot and the cell channel ratio.

### A4 Repeatability and EGT offset (day 2)
1. Three 5-minute holds at full rpm on three different ambient temperatures if possible.
2. Record the aspirated total-temperature probe and the rake. Offset = aspirated minus ECU probe; the deck assumes 112 K.
3. Correct to standard day with theta = Tt2 / 288.15 and delta = pt2 / 101,325 Pa.

### A5 Fuel feed and attitude (day 2)
1. Run 60 s at full rpm with fuel inlet pressure 0.5 bar and again at 0.0 bar; log flow and pump faults.
2. If a tilt table is available, repeat at 8 g lateral equivalent tilt in idle only.

### B0 Plenum commissioning
1. Pressure-test the plenum to 1.5 x working pressure (40 psig) with the coupling installed.
2. Pressurise with no engine flow and record the cell reading versus plenum pressure; the residual must be under 0.5 % of the B5 thrust (6 lbf). If larger, fit a pressure-balance bellows.

### B1 to B10 Plenum runs
1. Set plenum pt and Tt to the table values; hold at least 30 s to reach thermal equilibrium; verify engine face static ring versus plenum pt.
2. Start, ramp to full rpm per the data sheet B; hold 15 to 20 s; record gross thrust, air flow (supply nozzle), fuel flow, EGT (ECU and rake), surge events.
3. Compare with the prediction in the table; mark each result PASS (within 8 % thrust, 5 % flow), AMBER (8 to 12 %) or RED (above 12 % or ECU trimming).
4. B8: ten throttle snaps at B5 conditions. B9: add a 5 % distortion screen at B5. B10: raise face Tt by 20 K at B5 pt to expose EGT trimming.
| Run | Flight equivalent | Plenum pt psia (kPa) | Tt F (K) | Predicted gross lbf (N) | Predicted airflow lb/s (kg/s) | Predicted probe EGT F (C) |
|---|---|---|---|---|---|---|
| B2 | M0.9 at 13,123 ft | 14.8 (102) | 89 (305) | 220 (980) | 3.65 (1.66) | 1398 (759) |
| B3 | M1.02 at 16,404 ft | 14.8 (102) | 96 (309) | 214 (953) | 3.60 (1.63) | 1397 (758) |
| B4 | M1.1 at 16,404 ft | 16.3 (112) | 112 (318) | 240 (1066) | 3.84 (1.74) | 1389 (754) |
| B5 | M1.1 at 13,123 ft | 18.6 (128) | 126 (326) | 282 (1255) | 4.27 (1.94) | 1374 (746) |
| B6 | M1.2 at 13,123 ft | 21.0 (145) | 148 (338) | 319 (1417) | 4.64 (2.10) | 1344 (729) |
| B7 | M1.2 at 9,843 ft | 24.0 (165) | 163 (346) | 371 (1651) | 5.15 (2.34) | 1319 (715) |

### C and D Inlet and installed tests
C (blow-down tunnel at M1.0-1.2, if available): real sharp-lip pitot and duct, 8-arm 5-ring rake, DC60 below 0.15, recovery above 0.97. D (installed bay on a cradle): fit the shroud, blanket and firewall; D1 thrust-line loads and clamp slip; D2 shroud wall and skin temperature at full rpm (limit 600 F for Ti, 1,000 F for IN625); D3 fuel feed and start at rail attitude; D4 thrust change versus a bare-nozzle run (loss above 1 % triggers a shroud redesign).

## 7. What results force a design change


![FIG 3.1  Predicted T/D at M1.1.](figs/fig6_TD_thresholds.png)

*FIG 3.1  Predicted T/D at M1.1.*


Net thrust is the bare-engine flight value from the deck times the 0.935 installation factor; drag is the Rev E CFD set (`analysis/revE_perf.json`). The deck here uses the Rev E duct recovery, so its T/D differs slightly from other threads' tables.
| Altitude ft (m) | Drag (CFD) lbf (N) | Predicted net thrust, bare lbf (N) | T/D predicted | Net-thrust shortfall that gives T/D 1.00 | ... that gives T/D 1.05 | Probe EGT cap that gives T/D 1.00 | ... T/D 1.05 |
|---|---|---|---|---|---|---|---|
| 9,843 (3,000) | 196 (873) | 216 (963) | 1.03 | 3.0 % | -1.9 % | 715 C (1319 F) | 750 C |
| 13,123 (4,000) | 174 (774) | 202 (899) | 1.09 | 7.9 % | 3.3 % | 695 C (1283 F) | 725 C |
| 16,404 (5,000) | 154 (684) | 186 (829) | 1.13 | 11.8 % | 7.4 % | 675 C (1247 F) | 705 C |
| 19,685 (6,000) | 135 (602) | 170 (757) | 1.18 | 14.9 % | 10.7 % | 655 C (1211 F) | 685 C |

| Result | Trigger | Action |
|---|---|---|
| Static thrust | below 1,045 N (235 lbf), 5 % under datasheet | recalibrate deck; rerun Rev E T/D |
| Gross thrust at B4 or B5 | shortfall beyond the table above at the design altitude | raise test altitude or study a larger engine (not within the 24.9 kg cap) |
| Probe EGT at M1.1 | ECU trims rpm; limit effectively under 695 C at 13,100 ft | move M1.1 point above 16,400 ft or reduce drag |
| EGT offset below 60 K | ECU limit binds earlier than modelled | apply trimmed thrust from B10 |
| Surge at B5 to B8 | any | add bleed or ramp inlet; review duct throat |
| Nozzle exit differs from 4.04 in by over 5 % | A0 measurement | redo plume and shroud sizing |
| Shroud wall above 1,000 F or thrust loss above 1 % | D2/D4 | enlarge shroud ID or shorten it |
| No written statement for M above 0.9 | before purchase | do not commit to the engine beyond M0.9 |

## 8. Open items and sources
Vendor casing drawing (length, mount pads, tail cone), actual air supply, EGT probe geometry, ECU thrust trim logic, load-cell deflection and guide friction (catalogue values assumed). All prices except the two marked are estimates.

Sources: JetCat P1000-PRO datasheet V1.2 and basic technical information (hepf.com mirrors, `propulsion/SOURCES.md` S1, S2, S3); Loadstar RAS1-500S-S-C, Jameco #2481343 (jameco.com); Omega LC103B-500 (DigiKey); LabJack T7-Pro (labjack.com/products/labjack-t7-pro); inlet/nozzle thermal report `inlet_nozzle/REPORT.md`; fuel/thermal `fuel_thermal/HANDOFF.md`; deck `propulsion/p1000_deck.py`; drag `analysis/revE_perf.json`. Round-jet decay 6.2 d/x and the isentropic area-ratio relation are standard textbook results not re-fetched here (UNVERIFIED primary).
