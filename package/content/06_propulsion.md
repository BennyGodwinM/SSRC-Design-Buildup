---
id: propulsion
num: 6
title: Propulsion: JetCat P550, ABM-1 R-lite reheat, 6 to 8 % rating and the bench-test gates
group: Propulsion
status: draft
basis: G
blurb: Single P550 turbojet theory, reheat thermodynamics at 2000 K, nozzle area scheduling, rating uplift, altitude lapse, Reynolds-index loss, the two bench-test gates, module design and failure cases. The P1000 is kept as the superseded reference.
chapters: [inlet_nozzle]
links: [performance, mass, fuel_thermal, revg]
reqs: [R3, R5, R6]
---
::key Baseline | Rev G.2 rc8 (SSRC_REV=G2H): one COTS JetCat P550 + custom dash afterburner ABM, Mach 1.05 at 8 km (26,250 ft)
::key Engine group booked | 5.00 kg (11.0 lb), datasheet 4.9 kg plus 0.10 kg tolerance
::key ABM module booked (20 s burn limit, light-off Mach 0.90 to 0.95) | {{g2c.module}}
::key Fuel load | {{g2c.tank}} kg (10.8 lb)
::key Dash drag at 8 km booked (CFD basis, jet-on) | {{rc5.drag8}} N (92 lbf), plus 10 N tail growth carried and +{{rc8.gear_drag_book}} N gear fairing booked
::key P(dash), M1.05, 8 km, mid Reynolds, 6 % rating (six-DOF 24/24 at gear drag plus carry 30 N) | {{rc5.dash.a.mid}}
::key Joint P(dash) × P(≤ 25 kg) × rig priors, policy / audited | {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}}
::key Per attempt including fuel (adequacy {{rc7.adeq}}), policy / audited | {{rc7.attempt.pol}} / {{rc7.attempt.aud}}
::key Wet/dry thrust ratio, M1.1, 9 km, 2000 K (deck) | {{j:ceng:customengine/out/p550.json#geo.9000.ratio|x|2}}
::key Reheat fuel flow, 9 km (model) | {{j:ceng:customengine/out/p550.json#fuel.mf_ab_g_s|x|1}} g/s
::status Rev G.2 rc8 propulsion is one COTS JetCat P550 booked at **5.00 kg** (11.0 lb; datasheet 4.9 kg including ECU and pump, +0.10 kg tolerance; the GL variant at 5.305 kg would add 0.305 kg and is not booked) with the custom dash afterburner ABM (booked {{g2c.module}}, 6.5 lb; 6 % rpm rating, 8 % for the dash seconds, 20 s burn limit, light-off at Mach 0.90 to 0.95) for a Mach 1.05 dash at 8 km, fuel {{g2c.tank}} kg. The booked dash drag is {{rc5.drag8}} N (92 lbf) on the CFD basis, plus 10 N (2.2 lbf) for the ABM tail growth the CFD skin lacks and +{{rc8.gear_drag_book}} N (4.5 lbf) for the d3h6 gear fairing (CFD {{rc8.gear_drag_cfd}} N on the true skin, trim drag and band ring added; section 11C). With those inputs the six-DOF holds Mach 1.02 for 5 s and lands in 24 of 24 draws, P(dash) is {{rc5.dash.a.mid}} at the 6 % rating, the joint with mass and rig priors is {{rc5.joint.k10.a.mid.pol}} policy / {{rc5.joint.k10.a.mid.aud}} audited, and the per-attempt figure including fuel is {{rc7.attempt.pol}} / {{rc7.attempt.aud}}. Nothing has run on hardware: three gates (A burner stand, B rating, cold-flow nozzle Cv) decide whether the numbers are real. Flight-code rules for reheat now exist (6.0b): light-off at Mach 0.95, abort at 20 s expiry, abort to idle on reheat flameout (8 of 8 land); a dead core at the dash has no landing pattern yet (0 of 8). **FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune** (these touch landing, not the propulsion booking). Sections 6.1 to 6.7 are theory valid for any revision; the dash and joint tables in 6.8 and 6.9, the M5/M6 module of 6.10 and the Round 1 and 2 ABM-1 text of 6.12 are Rev G.0/G.1/G.2-provisional history and carry their revision in the heading or caption. The P1000 of Rev F.2 is kept in 6.11 as the reference design.

## 6.0a Rev G.2 rc8: engine group, drag basis and headline

Sources: <code>docs/revG/REV_G2_RC8_GEAR.md</code> (16:00Z rebooking, authoritative), <code>docs/revG/REV_G2_RC7.md</code> (G23 engine and module rows, unchanged in rc8), <code>MASS_RECON_RC61.md</code>, JetCat P550 PRO datasheet and the PRO Engines 2024 table (jetcat.de, as quoted in RC7), <code>customengine/abm/</code> (CG_ITEMS.md, REPORT_ABM_R2.md, REPORT_ABM_R3.md), <code>sixdof_g/REPORT_RC8_SIXDOF.md</code> (PR #132). Hand-typed except the facts cited. Bill {{rc5.bill_c01}} incl. C01 ({{g2c.bill}} ex-C01).

The engine and module rows below were set in the rc7 mass recovery (G23) and are unchanged in rc8. Each is checked against a source.

| Row | Booking | Evidence |
|---|---|---|
| P01 engine group | **5.00 kg** (11.0 lb; was 5.40 kg before rc7) | datasheet weight 4,900 g including ECU, fuel pump, two solenoids, post filter, spark and EGT probe; PRO table P550-PRO-GH 4.9 kg, GL 5.305 kg; +0.10 kg (2 %) kept for weighing tolerance; the P04/P05 externals are separate rows; **gate: weigh on receipt** |
| T91 tailpipe sleeve | −0.081 kg | ABM removes the stock 0.5 m tail pipe (credit −0.354 kg inside P08) and carries its own 4 mm fibre, 2 mm aerogel and 0.2 mm shield |
| H01 hot-section increment | −0.106 kg | liner, shield and insulation are in P08; the aft metal skin is sized separately (9.0a) |
| Y94 pod rim caps | −0.12 kg | no belly pod (CAD FUS-401 to FUS-403 are derived from the bill row) |
| S41 fuller aft body | +0.05 kg | the part-set skin lacks the ABM tail growth of +18.4 mm radius for the 127 mm module, about 0.035 m² of 0.30 mm Ti = 0.046 kg |
| Net G23 | −0.707 kg against rc6.1 | not double counts (checked): Y90 with A1 and the down fins (already netted in S40) |

*TBL 6.0a Propulsion-side mass rows (G23, carried into rc8).*

**Headline (rc8, bill {{rc5.bill_c01}} incl. C01; 6 % rating, Mach 1.05, 8 km, flame 0.85, wall 0.99, efficiency 0.92).** MTOW P50 {{g2c.pol.p50}} policy / {{g2c.aud.p50}} audited; P(≤ 25 kg) {{g2c.pol.p_le25}} / {{g2c.aud.p_le25}}; P(dash) {{rc5.dash.a.mid}}; joint ex-fuel {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}}; per attempt including fuel (adequacy {{rc7.adeq}}) {{rc7.attempt.pol}} / {{rc7.attempt.aud}}. If the engine group is the GL variant (0.305 kg heavier) P(≤ 25 kg) falls by about 10 points; this is unbooked. If the whole 0.5 kg engine-group cushion of the earlier booking came back, the joint would fall by roughly 13 points (rc7 sensitivity table, REV_G2_RC7.md; not rerun on rc8). Open mass items that are not in the bill: the MR1 duct skim leak coupon (+0.11 kg if it fails) and the GL engine.

**Drag basis.** The booked dash drag is {{rc5.drag8}} N (92 lbf) at 8 km on the jet-on CFD basis (rc5 run on the CAD skin). Two increments are carried on top: **+10 N** for the ABM tail growth, which the skin in <code>skin_G2_long.json</code> lacks (LEVER_TRACKER GX2) and which stays until the drag-cut CFD runs the grown tail, and **+{{rc8.gear_drag_book}} N** for the main-gear fairing d3h6 (CFD {{rc8.gear_drag_cfd}} N on the true skin + 5.6 N trim drag + 2 N saddle band ring; section 11C.2). The six-DOF calls the sum of the two increments DRAGN, so the booked case is DRAGN 30 N (6.7 lbf). Straight 235 mm fin +2 N (CFD +2.3 N) is noted, not applied. The earlier chain calibration (x1.87) was withdrawn after closed-base suction was found and survives only in the history rows below.

**Dash against extra drag (six-DOF rc8, PR #132; 24 paired draws per point, hold Mach 1.02 for 5 s and land).** DRAGN 25 N: 24 of 24; 40 N: 23; 46 N: 22; 69 N: 19; 85 N: 17; 100 N: 13; 120 N: 7 (95 % intervals are wide, for example 17/24 is 51 to 85 %). Failures above +40 N are the 20 s reheat limit expiring on thrust-limited draws, not fuel volume (5.15 and 5.40 kg change no counts). A 300 m dive and a 9 km dash do not help; earlier light-off does. Full table in 11C.3. The booked 30 N sits inside the flat region.

**ABM in the G.2 tail.** The module is booked at x 2.16 m (G18, centroid; it ends at 2.57 m). The CG-item list is in <code>customengine/abm/CG_ITEMS.md</code> (module net 2.956 kg); the aft metal skin over the module is the Ti-6Al-4V 0.30 mm / IN625 0.25 mm design of 9.0a. In the rc8 CAD part set (draft PR 138) the ABM is an envelope solid only, not a detailed module.

::fig pf:customengine/abm/figG1_g2_tail.png | ABM 127 mm module in the G.2 tail skin (afterburner thread; the CAD skin lacks the +18.4 mm tail growth for the module). | Source: customengine/abm/figG1_g2_tail.png
::fig pf:customengine/abm/figs/figA2_thermal.png | Module thermal screen (afterburner thread, Round 2): liner and skin temperatures. | Source: customengine/abm/figs/figA2_thermal.png

## 6.0b Rev G.2 rc8: reheat flight rules and engine failures

Source: <code>avionics_f/G2_RC8_SAS_REQUIREMENTS.md</code> (PR #134, DRAFT REV B, 2026-12-23) from the six-DOF rc8 report (PR #132, sections 2 to 5). Thresholds marked ASSUMED are starting values for six-DOF and hardware-in-the-loop tuning, not results. The reheat rules are also summarised in 8.0b.

**Light-off schedule.** Command light-off at **Mach 0.95** (accept 0.90 to 0.95), never above 0.95. At +85 N (19 lbf) extra drag, hold-and-land counts were 9/24 at Mach 0.975, 18/24 at 0.95, 17/24 at 0.93 and 17/24 at 0.90. The reason is the dry margin: at Mach 0.975 it is only +56 N (12.6 lbf), and above about +50 N of extra drag the aircraft stalls at Mach 0.96 to 0.97 on dry thrust with the tank emptying and reheat never lit (12 of 15 failures at +85 N in the rc7 sets). The rc7 autopilot value (0.975) is replaced. The flame-hold prior of 0.83 to 0.87 is the Mach 0.90 value of the ABM R3 study (section C); Mach 0.95 is better by interpolation (ASSUMED), so 0.95 is the default and 0.90 the fallback if the Gate A rig shows the flame holds better at lower Mach.

**Burn limit and light-off sequence.** 20 s per dash, enforced in the engine controller as well as the flight computer, counter starting at spark confirm; 25 s only after the petal test. Light-off by spark at about 50 % fuel for 1 s, then full fuel; light is confirmed by nozzle position and a thrust proxy (EGT rise after the aft thermocouple delay, or an acceleration step of at least 0.05 g within 1.0 s, both ASSUMED). No confirmation in 1.5 s: shut reheat and count it as a flameout. If the 20 s limit expires and Mach 1.02 has not been held for 5 s, abort the dash (reheat off, idle or cruise power, return); the six-DOF expects this to save the two lowest-thrust draws (thrust ratio 0.93 reaches only Mach 1.012, 0.98 only Mach 1.041), not yet simulated. Pre-dash go/no-go: at least 4.90 kg (10.8 lb) of fuel at brake release.

**Reheat flameout at the dash.** Without a rule, 1 of 8 draws lands (the tank empties because dry full power is held for 38 s). With abort to idle at detection, **8 of 8 land**, sink 0.5 to 0.8 m/s, 0.6 to 1.4 kg of fuel left; touchdown lateral offset reaches 18 m (59 ft) on 3 of 8 against a 12 m (39 ft) limit, not yet retuned. Reason: dry thrust at Mach 1.02 is 52 N (11.7 lbf) below drag, so the dash is lost but the aircraft is not. Detection (ASSUMED): reheat commanded, nozzle open, fuel on, and EGT falling more than 150 K in 0.5 s or an acceleration step of more than 0.08 g with the core still above idle, within 0.7 s. Reaction: close reheat fuel, nozzle to the dry schedule, idle, no relight above Mach 0.90.

**Dead core at the dash.** **0 of 8 land today**, also at glide speeds of 85 to 95 m/s and orbit banks of 30 to 45 degrees. Glide from 8 km (26,250 ft) takes about 400 s at 75 m/s (146 kt) true airspeed, L/D about 3.5 to 4, about 11 km out, so range is ample (about 30 km); the loss is the final turn at 500 to 1,000 m (1,640 to 3,280 ft), which bleeds speed from 75 to 49 m/s (95 kt) and stalls 2.5 to 6 km short at alpha 11 degrees. Windmill drag is ASSUMED. The requirement document sets a pattern (no turn below 72 m/s (140 kt), bank limited to 25 degrees below 1,000 m, final turn complete above 500 ft and 1.5 km (4,900 ft) from the threshold, an energy gate choosing high or low key, no pull-up below the profile) but **it is not validated**: the six-DOF rerun of the 8 draws, then 24 draws with a 20/24 pass criterion, the failure-time sweep and the hardware-in-the-loop run are all still to do.

**Controller telemetry.** These rules need RPM, EGT, nozzle position and fuel flow from the P550 ECU and the ABM controller over CAN or serial (ASSUMED; if the ECU does not export them an aft EGT thermocouple amplifier, about +0.005 kg, is the fallback). No other sensor, no mass change.

## 6.0 Rev G.2 booking: ABM R-lite module (rc2c derivation, still the booking)

**Baseline.** One COTS P550 with the ABM afterburner module, run at a 6 % rpm rating from light-off and an 8 % rating for the dash seconds only (about 8 to 10 s, Gate B), nozzle discharge coefficient 0.99 assumed (cold-flow test pending), 2000 K reheat, **20 s burn limit, light-off at Mach 0.90 to 0.95** (burn_time study R3.5 in <code>customengine/abm</code>, afterburner thread, 2026-12-22; the rc8 flight rule is 6.0b). Dash Mach 1.05 at 8 km. Booked module mass **{{g2c.module}}** (G16, unconditional; includes 0.10 kg relight and a 0.05 kg engine-controller allowance; 2.80 kg if the rig-gated items clear). Fuel for the 20 s burn is in the {{g2c.tank}} kg tank of section 15.

| Item | Rev G.2 rc8 booking | Earlier value (revision) |
|---|---|---|
| Engine | one P550, 6 % rating, 8 % for the dash seconds (R-lite) | 6 % only (G.0, G.1); P1000, no reheat (F.2) |
| Module mass booked | {{g2c.module}} | 3.32 kg (G.1 M6 plus controller); 3.025 kg (G.2 provisional) |
| Burn limit and light-off | 20 s, Mach 0.90 to 0.95 (rc8 rule: 0.95) | 18 s (G.0 follow-up); 15 s (six-DOF G.0); 13 to 15 s flown; Mach 0.975 (rc7 autopilot) |
| Dash drag at Mach 1.05, 8 km | {{rc5.drag8}} N CFD basis + 10 N tail + {{rc8.gear_drag_book}} N gear fairing (6.0a) | chain basis x1.87 (rc2c, withdrawn) |
| Bill | {{rc5.bill_c01}} incl. C01 ({{g2c.bill}} ex-C01; 0.53 kg C01) | see section 11B for the G.0 and G.1 bills |
| P(MTOW ≤ 25 kg) | {{g2c.pol.p_le25}} policy growth (P50 {{g2c.pol.p50}}); {{g2c.aud.p_le25}} audited growth (P50 {{g2c.aud.p50}}) | 52 to 57 % (G.2 provisional); rc6.1 43 / 70 % |

**What R-lite is worth.** From REPORT_ABM_R3.md (R3.1, 2026-12-22): R-lite = 8 % rating for the dash seconds plus nozzle Cv 0.99 at fixed 2000 K gives +24 N at P50 (P10 +18, P90 +32). The two parts are not equally proven: the 8 % rating contributes about +17 N and can be shown at Gate B; the Cv contribution of about +8 N cannot be shown on the static stand (nozzle pressure ratio about 1.15 against 3.3 to 3.9 in flight) and waits for the cold-flow nozzle test (about $2.2 to 2.8 k, 2 to 3 weeks; buildpack/70). Without Cv the gain is about +17 N, without the 8 % rating about +8 N, without both nothing (REV_G2F_PREP.md, 11:25Z). If Gate B only clears 6 %, the R-lite gain collapses toward the 6 % case. The petals are unproven.

::fig pf:customengine/abm/figL1_levers_8000.png | Thrust levers at Mach 1.05, 8 km: net change in installed thrust (P10 to P90) for each lever against the 492 N P50 baseline. R-lite combines the 8 % rating and the Cv 0.99 nozzle. | Source: customengine/abm/figL1_levers_8000.png (REPORT_ABM_R3.md, PR #92)

**Module as booked for R-lite (R3.2).** Starting from the ABM-1 gross 3.13 kg plus O6 staging and the 26 mm gutter (0.12 kg) and hybrid insulation (0.04 kg), less the removed stock tail pipe and nozzle (0.354 kg), plus 0.10 kg relight, less the 0.08 kg film line, plus the 0.05 kg engine-controller allowance, the net is 3.00 kg. The unconditional trims (diffuser skin, shell as V-band carrier, shared controller board, Cv petal seals +0.03 kg, net of the rest) give **2.96 kg, the booked value**. Items that wait on the rig (second manifold and valve 0.10 kg, nozzle blanket 0.04 kg, second igniter 0.02 kg) would bring it to 2.80 kg; keeping the staging buys flame hold 0.94 instead of 0.82. The controller allowance (0 to 0.10 kg) is an assumption: whether JetCat's own ECU can be re-parameterised for ratings above 83,000 rpm is unpublished.

**Layout in the Rev G.2 tail (R3.3, fit against the actual G.2 long OML table).** Engine exit plane at x 1.85 m, diffuser 0.15 m, burner 0.40 m (Ø127 mm, untapered), convergent nozzle 0.17 m (8 overlapped petals to a Ø90 mm throat), module ends at x 2.57 m. With the earlier 0.20 / 0.40 / 0.12 m split the 127 mm burner is 1.4 mm short of the skin at x 2.45 m; shortening the diffuser to 0.15 m (half-angle 4.4° instead of 3.3°) and lengthening the nozzle to 0.17 m (half-angle 6.2°, Cv unaffected) leaves 0.0 mm slack on the flat (x 2.05 to 2.30 m). The CAD packaging study (section 17) adds 2 mm of skin radius over x 2.05 to 2.45 m as a build tolerance, giving +2.0 mm. Any added insulation, blanket seam or reduced 5 mm gap costs radius directly.

::fig pf:customengine/abm/figG1_g2_tail.png | Rev G.2 tail drawing: ABM-1 127 mm module (diffuser 0.15 m, burner 0.40 m, nozzle 0.17 m) inside the G.2 skin, engine exit plane at x 1.85 m. | Source: customengine/abm/figG1_g2_tail.png (REPORT_ABM_R3.md R3.2/R3.3, PR #92)

::fig pf:customengine/abm/figG2_details.png | Left: flameholder and spray face seen from aft (Ø127 mm bore, 26 mm V-gutter ring, six bars of five orifices, fuel to r ≤ 57 mm). Right: Cv 0.99 one-shot nozzle section (half-angle 6.2°, eight overlapped petals, Ø90 mm wet throat, 170 mm long). Dimensioned CAD input, not CAD. | Source: customengine/abm/figG2_details.png (PR #92)

::fig pf:customengine/abm/figG3_ga.png | General arrangement of the Rev G.2 reheat module and engine in the aft fuselage (FIG G.3). | Source: customengine/abm/figG3_ga.png (PR #92)

**Burn time and light-off (R3.5, burn_time.json).** A 20 s burn at 2000 K costs no liner mass (wall 1,314 K in the hot case against the 1,400 K limit, 0.5 mm Inconel 625 holding 25 s only at the wall limit if the outer layer stays unfuelled, and breaking if the outer-layer factor <i>w</i> exceeds 0.85); the extra fuel is +0.09 kg for 20 s. Light-off at Mach 0.9, 8 km holds with probability 0.83 to 0.87 with the rating on (0.94 at the dash point), needs spark ignition and about 50 % fuel at light-off instead of 15 %, and is marginal at 9 to 10 km. The controller sequence (C5) must be re-run with 50 % light-off fuel and a hard-light check added to Gate A. The rc8 flight rule sets light-off at Mach 0.95 with 0.90 as the fallback (6.0b).

::fig pf:customengine/abm/buildpack/figC1_sequence.png | Reheat controller sequence (buildpack 50_CONTROLLER.md): light-off, staging, rating step and shutdown against time. | Source: customengine/abm/buildpack/figC1_sequence.png (PR #92)

**Gates for Rev G.2 (build pack, DRAFT 2026-12-22).** *Gate A* (throttled-inlet static stand at 0.64 and 0.55 bar, stages 0 to 3, 40 to 60 hot runs plus 20 duty runs of 15 s): go if efficiency ≥ 0.72 (amber 0.64 to 0.72), no blow-out above φ = 0.79, light-off 20 of 20, screech < 3 % of p<sub>t7</sub>, p<sub>t7</sub>/p<sub>t5</sub> ≥ 0.87, liner skin ≤ 1,300 K at 15 s, wet/dry thrust ≥ 1.12, outer-layer wall-side rise ≤ 0.8 of bulk; it also decides whether staging (+0.10 kg) is kept. *Gate B* (sacrificial engine, own controller, containment ring): steps +2, +4, +6 % (88,000 rpm) then 10 s holds at +8 % (89,600 rpm) twice, then a proof of 5 s at +11 % (92,100 rpm) on the second engine only; the screen puts the hot Inconel wheel's burst speed near 92,900 rpm. Burst-speed margins (crude centrifugal-stress screen, wheel material unpublished): at 8 % titanium 1.23, aluminium 1.08, hot Inconel 1.04; at 6 % 1.26, 1.10, 1.06. Retire an engine after 150 s above 83,000 rpm (suggested; low-cycle fatigue and creep not computed). If 8 % fails, fly 6 % (R-lite +8 N from Cv only); if even 6 % fails, 4 % and a loss of about 30 dash points (afterburner thread). The cold-flow Cv test (buildpack/70) is the third gate and the only one that can support the 0.99.

**Cost of the programme.** The rig and module bill of materials (rig_bom.csv, estimates except the load-cell and data-acquisition prices from PR #82) totals $32.55 k, $40.7 k with 25 % contingency (afterburner thread; not yet in the cost model of section 19). The Round 1 programme simulation below (de-risk plus flight module, $43 k P50, 14 months P50) is a different, earlier scope and is shown for the schedule spread.

::fig pf:customengine/abm/figs/figR2_cost.png | Cumulative probability of months to complete Gates A and B (left, P50 about 14 months) and programme cost, de-risk plus flight module (right, P50 about $43 k, P10 to P90 $37 to 52 k). | Source: customengine/abm/figs/figR2_cost.png (Round 1 simulation, PR #92; triangular task hours ASSUMED, prices ESTIMATE)

**Unproven or placeholder at rc8 (carried into the risk list of section 21).** (1) Burner efficiency at 127 mm and flame stability at the 26 mm gutter (flame factor 0.85 is a rig prior, reduced from 0.94 for the Mach 0.90 to 0.95 light-off); (2) the 8 % rating and its burst margin (Gate B); (3) nozzle Cv 0.99 at flight pressure ratio (+8 N, cold-flow test) and the petals; (4) the grown-tail drag (+10 N carried, drag-cut CFD not yet run) and the Reynolds thrust loss exponent (ASSUMED); (5) P550 altitude relight and wheel material (unpublished); (6) the GL engine variant (+0.305 kg) and the MR1 duct leak coupon (+0.11 kg), both unbooked; (7) the dead-core landing pattern (0 of 8 today, 6.0b). Sections 6.1 to 6.7 theory stands for every revision; the probability tables in 6.8 and 6.9 and the module in 6.10 are Rev G.0/G.1 history and are labelled where they appear.

## 6.1 What the engine has to do

The mission needs one burst: the aircraft climbs on dry thrust, lights the reheat near Mach 0.8, accelerates through the transonic drag rise, holds Mach 1.05 for at least five continuous seconds (rule text from the Boom prize page, as quoted in the customengine report [@BoomRules]), and returns at idle. Two consequences set the whole propulsion design. First, the dash is at 8 to 9 km, where static pressure and density are about a third and a quarter of the sea-level values, so drag at fixed Mach falls much faster than thrust (6.7). Second, the dry engine is short of thrust exactly at the transonic pinch: the customengine study finds the dry stock engine and the dry engine with a 6 % rating both stay below drag near Mach 1.0 at 9 km (deficits of 17 and 18 N at 22.5 kg, hand-typed from REPORT_P550_PRELIM.md, TBL 3.1), while reheat at 2000 K from Mach 0.80 reaches Mach 1.02 in 10.4 s without a rating and in 6.3 s with +6 %. Reheat is therefore the thrust source and the rating is the margin on top of it.

::gen p550.burn_time | Reheat on-time (to M1.02, 5 s hold and 3 s margin) and reheat fuel for the 22.5 kg aircraft at 9 km. Without reheat the engine never reaches Mach 1.0. | ceng:customengine/out/p550b.json

| Case (22.5 kg, 9 km, hand-typed from REPORT_P550_PRELIM.md TBL 3.1) | t to M1.02 | min excess thrust | reheat on-time and fuel |
|---|---:|---:|---:|
| Dry stock | not reached | −17 N | none |
| Reheat 2000 K from M0.80, no rating | 10.4 s | 27 N | 18 s, 548 g |
| Reheat from M0.80, +4 % rating | 7.2 s | 79 N | 15 s, 273 g |
| Reheat from M0.80, +6 % rating | 6.3 s | 107 N | 14 s, 223 g |
| Pessimistic (thrust ×0.93, reheat gain ×0.85, drag +10 %), +6 % | 12.4 s | 8 N | 20 s, 1049 g |

## 6.2 Theory: the single-spool turbojet as a Brayton cycle

A small turbojet is a single-spool machine with a centrifugal compressor, annular combustor and axial turbine. Using the station numbering of [@Mattingly]: 0 free stream, 2 compressor face, 3 compressor exit, 4 turbine inlet, 5 turbine exit, 7 reheat exit, 9 nozzle exit. In flight the free stream is stagnated in the inlet with a total-pressure recovery η<sub>r</sub>:

$$ T_{t0} = T_0\left(1+\tfrac{\gamma-1}{2}M_0^2\right), \qquad p_{t2} = \eta_r\, p_0\left(1+\tfrac{\gamma-1}{2}M_0^2\right)^{\gamma/(\gamma-1)} $$

The ideal Brayton cycle has thermal efficiency η<sub>th</sub> = 1 − π<sub>c</sub><sup>−(γ−1)/γ</sup>, set only by the compressor pressure ratio π<sub>c</sub>. A real compressor of adiabatic efficiency η<sub>c</sub> delivers

$$ T_{t3} = T_{t2}\left[1+\frac{\pi_c^{(\gamma_c-1)/\gamma_c}-1}{\eta_c}\right] $$

The combustor adds heat at nearly constant pressure (loss π<sub>b</sub> of about 0.95 to 0.97). With burner efficiency η<sub>b</sub>, fuel heating value h<sub>f</sub> and fuel-air ratio f,

$$ f = \frac{c_{p,h}T_{t4}-c_{p,c}T_{t3}}{\eta_b h_f - c_{p,h}T_{t4}} $$

The turbine drives the compressor, which fixes its exit temperature:

$$ T_{t5} = T_{t4} - \frac{c_{p,c}(T_{t3}-T_{t2})}{\eta_m (1+f)\,c_{p,h}} $$

and the net thrust and thrust-specific fuel consumption of the whole engine are

$$ F = \dot m_a\left[(1+f)V_9 - V_0\right] + (p_9-p_0)A_9, \qquad \mathrm{TSFC} = \frac{f\,\dot m_a}{F} $$

[@Mattingly; @HillPeterson; @Saravanamuttoo; @Kerrebrock]. The first term is gross thrust and the V<sub>0</sub> term is ram drag. At fixed corrected speed the corrected mass flow ṁ<sub>a</sub>√θ<sub>t2</sub>/δ<sub>t2</sub> is constant, so air flow, and with it thrust, scales with inlet total pressure δ<sub>t2</sub> and falls with inlet total temperature through the corrected speed. This is the origin of both the altitude lapse (6.7) and the Reynolds-index penalty (6.3).

**How the P550 numbers were obtained.** The vendor operating envelope and start limits of the P550 are not in the published documents the customengine thread reviewed (REPORT_P550_G0.md section 4). The P550 deck used by the package is therefore a scaling: the customengine thread takes 0.5 × the calibrated P1000 deck, giving a static thrust of 550 N, with an installation factor of 0.935 already included (<code>customengine/decks/README.md</code>). This is a model, not P550 data, and it is the first thing a bench test replaces. The engine plus accessories are {{j:ceng:customengine/decks/p550_mass_cg.json#engine_P550_incl_accessories_kg|kg|2}} and the installation {{j:ceng:customengine/decks/p550_mass_cg.json#installation_kg|kg|2}} in the customengine mass file; the G.1 bill engine group, which includes the reheat module, is {{mass.engine}} (F.2 with the P1000: {{f2.mass.engine}}). The core air flow at the 9 km dash point is {{j:ceng:customengine/out/p550.json#geo.9000.md|x|2}} kg/s and the turbine-exit total temperature {{j:ceng:customengine/out/p550.json#geo.9000.Tt5|x|0}} K.

::gen prop.brayton | T-s diagram of the calibrated P1000-PRO cycle at the static point (the deck that the P550 deck scales by 0.5). Dashed: isentropic compression and expansion. | propulsion/deck/p1000_summary.json, rig.json (PR #82)

## 6.3 Inlet, ram recovery and the Reynolds-index penalty

Pitot-inlet recovery at Mach 1.05 is the normal-shock value; the customengine study finds it is about 0.9998 at Mach 1.05, so a better inlet buys nothing at this speed and the only inlet lever is the subsonic duct loss (REPORT_P550_G0.md section 2). The military-specification fit η<sub>r</sub> = 1 − 0.075 (M<sub>0</sub> − 1)<sup>1.35</sup> [@MIL5008B] applies above Mach 1 and is a small term here.

The larger effect at altitude is the loss of Reynolds index. Define

$$ \mathrm{RNI} = \frac{p_{t2}/101.3\ \mathrm{kPa}}{\mu_{rel}\sqrt{\theta_{t2}}} $$

(invention thread, hand-typed from REPORT_P550_CLOSEOUT.md section 1). It is 0.69 at 8 km, 0.62 at 9 km and 0.55 at 10 km for Mach 1.05, against 1.06 at 4 km. Compressor and turbine efficiency fall once RNI drops below a critical value that rises as the engine gets smaller, because component Reynolds number scales with size. The close-out model takes the critical RNI as 0.5 D<sub>ref</sub>/D with D<sub>ref</sub> of 0.25 to 0.35 m (ASSUMED) and a loss d_eta = 1 − (RNI·D/(0.5 D<sub>ref</sub>))<sup>n</sup> with n of 0.1 to 0.3 (ASSUMED), applied to compressor and turbine efficiency with air flow reduced by the same factor. The result is that the loss is size-driven.

| Mach 1.05 (hand-typed from the close-out report) | RNI | P550 thrust loss, n = 0.1 / 0.2 / 0.3 | P1000, n = 0.2 |
|---|---:|---|---:|
| 6 km | 0.86 | 0 / 0 / 0 % | 0 % |
| 8 km | 0.69 | 3.8 / 7.6 / 11.4 % | 0 % |
| 9 km | 0.62 | 5.7 / 11.4 / 17.2 % | 1.1 % |
| 10 km | 0.55 | 7.6 / 15.3 / 23.0 % | 5.1 % |

::gen p550.reynolds | Thrust loss from Reynolds index against altitude for the P550 (three exponents) and the larger P1000, Mach 1.05. | invention/p550/REPORT_P550_CLOSEOUT.md section 1 (hand-typed)

What published data support this is thin. A turbocharger compressor test cited in a Nanyang thesis (read second-hand by the customengine author) shows a 6.9 % efficiency loss for a 3.3-fold fall in Reynolds number, and NASA altitude tests of the XT38-A-2 turboprop show at most 4 points of compressor efficiency lost as Reynolds index fell from 0.86 to 0.3 with no effect at rated speed [@NASA_RME54E04]; the exponent of 0.2 is consistent with both. The NASA axial-turbojet data of Dengler and Macioce (RNI 0.35 to 1.0) show corrected flow and efficiency collapsing onto one curve for RNI ≥ 0.5 [@NASA_TMX3463]. Neither gives a small-turbojet thrust loss; the customengine report states that no published small-turbojet altitude thrust table was found. The deck's full-loss column therefore comes from degrading the calibrated deck, not from data (REPORT_P550_G0.md section 3). The package carries three weights, none, mid (0.5) and full, as the dash probability bounds, and the throttled-inlet bench run (6.9) measures the penalty directly.

## 6.4 Reheat thermodynamics at 2000 K

Heat added downstream of the turbine raises the total temperature from T<sub>t5</sub> to T<sub>t7</sub>. For the burner efficiency η<sub>b</sub> the extra fuel-air ratio follows the same energy balance as the main combustor,

$$ f_{ab} = \frac{c_{p,h}\,(T_{t7}-T_{t5})}{\eta_b\,h_f - c_{p,h}\,T_{t7}}\,(1+f) $$

(station properties are those of the hot gas), and if the nozzle throat is opened so that the turbine sees the same back pressure, the exhaust velocity scales with the square root of total temperature, so that the gross thrust ratio is

$$ \frac{F_{ab}}{F_{dry}} \approx \sqrt{\frac{T_{t7}}{T_{t5}}}\ \frac{p_{t7}}{p_{t5}} \qquad\text{(nozzle opened to hold turbine back pressure)} $$

[@Mattingly; @WalshFletcher]. For T<sub>t5</sub> = {{j:ceng:customengine/out/p550.json#geo.9000.Tt5|x|0}} K and T<sub>t7</sub> = 2000 K the square root is 1.33, and the deck's wet/dry net ratio at Mach 1.1 and 9 km is {{j:ceng:customengine/out/p550.json#geo.9000.ratio|x|2}}, higher than the ideal trend because the same nozzle pressure ratio now works on a lower-density, hotter jet while ram drag stays constant. Ram drag is why reheat pays most in the dash: net thrust is the difference of two large terms, so a given rise in exhaust velocity is a larger fraction of it at Mach 1.05 than at the static point, where the deck ratio is lower.

Heat addition in the constant-area duct follows Rayleigh flow, which sets the total-pressure penalty of burning at the flameholder Mach number M:

$$ \frac{T_t}{T_t^*} = \frac{(\gamma+1)M^2\left[2+(\gamma-1)M^2\right]}{(1+\gamma M^2)^2}, \qquad \frac{p_t}{p_t^*} = \frac{\gamma+1}{1+\gamma M^2}\left[\frac{2}{\gamma+1}\left(1+\frac{\gamma-1}{2}M^2\right)\right]^{\gamma/(\gamma-1)} $$

[@Shapiro; @AndersonCF]. The sizing at 9 km has the flame holder at Mach {{j:ceng:customengine/out/p550.json#geo.9000.M1|x|2}} and the burner exit at {{j:ceng:customengine/out/p550.json#geo.9000.M2|x|2}}; burner entry total pressure p<sub>t5</sub> is {{j:ceng:customengine/out/p550.json#geo.9000.pt5_kPa|x|0}} kPa and exit p<sub>t7</sub> {{j:ceng:customengine/out/p550.json#geo.9000.pt7_kPa|x|0}} kPa (the burner pressure is about sea-level, 1.0 to 1.3 bar; the customengine report corrects its own earlier 0.85 bar estimate). The point of the Rayleigh curve is that the pressure loss is small as long as the duct Mach number is held near 0.35 and grows steeply as the flow approaches thermal choking.

::gen p550.reheat_theory | Left: ideal gross-thrust trend √(T_t7/T_t5) against reheat temperature with the P550 deck's wet/dry ratios; right: Rayleigh heat addition with the flameholder and burner-exit Mach numbers of the 9 km design. | ceng:customengine/out/p550.json (geo), p550b.json

| P550 reheat cycle point, M1.1, 2000 K (customengine sizing) | 8 km | 9 km | 10 km |
|---|---:|---:|---:|
| Core air flow, kg/s | {{j:ceng:customengine/out/p550.json#geo.8000.md|x|2}} | {{j:ceng:customengine/out/p550.json#geo.9000.md|x|2}} | {{j:ceng:customengine/out/p550.json#geo.10000.md|x|2}} |
| T<sub>t5</sub>, K | {{j:ceng:customengine/out/p550.json#geo.8000.Tt5|x|0}} | {{j:ceng:customengine/out/p550.json#geo.9000.Tt5|x|0}} | {{j:ceng:customengine/out/p550.json#geo.10000.Tt5|x|0}} |
| p<sub>t5</sub>, kPa | {{j:ceng:customengine/out/p550.json#geo.8000.pt5_kPa|x|0}} | {{j:ceng:customengine/out/p550.json#geo.9000.pt5_kPa|x|0}} | {{j:ceng:customengine/out/p550.json#geo.10000.pt5_kPa|x|0}} |
| Nozzle pressure ratio | {{j:ceng:customengine/out/p550.json#geo.8000.NPR|x|2}} | {{j:ceng:customengine/out/p550.json#geo.9000.NPR|x|2}} | {{j:ceng:customengine/out/p550.json#geo.10000.NPR|x|2}} |
| Wet/dry thrust ratio | {{j:ceng:customengine/out/p550.json#geo.8000.ratio|x|2}} | {{j:ceng:customengine/out/p550.json#geo.9000.ratio|x|2}} | {{j:ceng:customengine/out/p550.json#geo.10000.ratio|x|2}} |
| Reheat fuel flow, kg/s | {{j:ceng:customengine/out/p550.json#geo.8000.mf_ab|x|4}} | {{j:ceng:customengine/out/p550.json#geo.9000.mf_ab|x|4}} | {{j:ceng:customengine/out/p550.json#geo.10000.mf_ab|x|4}} |
| Reheat SFC, kg/N/h | {{j:ceng:customengine/out/p550.json#geo.8000.sfc_wet|x|3}} | {{j:ceng:customengine/out/p550.json#geo.9000.sfc_wet|x|3}} | {{j:ceng:customengine/out/p550.json#geo.10000.sfc_wet|x|3}} |

**Burner sizing.** The mean duct speed is {{j:ceng:customengine/out/p550.json#burner.u_mean|x|0}} m/s, so a 0.70 m burner gives a residence time of about 2.0 ms and the assumed burner efficiency of 0.80 is for that short stay; 3.5 ms would need 1.24 m (hand-typed from REPORT_P550_PRELIM.md section 4.2). The equivalence ratio is 0.89 at 2000 K, 0.77 at 1800 K and 0.62 at 1550 K, so lean blow-out margin falls as the burner runs cooler, one reason the design point stays at 2000 K (same source, section 0). The gutter blockage is {{j:ceng:customengine/out/p550.json#flameholder.blockage|pct|0}}; the reheat fuel is {{j:ceng:customengine/out/p550.json#fuel.flow_L_min|x|1}} L/min from its own pump (the engine's pump and controller are not rated for it).

**What the gain depends on.** The model's wet/dry gain is checked two ways in the customengine report. A closed-form fully expanded jet with the same flow and burner pressure loss gives 1.50 against 1.56 from the deck, which confirms the order but shares the 0.8 efficiency assumption; and published gains are above the model, J85-GE-5 1.44 measured against 1.22 to 1.45 modelled and the M-DOT TJ-90 dump afterburner 1.57 measured (that test also injected water-methanol) [@TJ90Reheat] (hand-typed from REPORT_P550_PRELIM.md section 3.2). The Monte-Carlo of section 12 samples a realisation factor (triangular 0.75, 0.92, 1.08) on the cycle gain because none of this is validated for this module.

## 6.5 Nozzle area scheduling

The nozzle is choked when the pressure ratio exceeds the critical value ((γ+1)/2)<sup>γ/(γ−1)</sup>, about 1.85 for hot gas. The mass flow through the throat is then

$$ \dot m = \frac{p_{t}A_8}{\sqrt{T_{t}}}\sqrt{\frac{\gamma}{R}}\left(\frac{2}{\gamma+1}\right)^{\frac{\gamma+1}{2(\gamma-1)}} $$

so with the turbine back pressure to be unchanged when the exhaust total temperature rises from T<sub>t5</sub> to T<sub>t7</sub>, the throat must open in proportion to the corrected flow:

$$ \frac{A_8^{wet}}{A_8^{dry}} \approx \frac{\dot m_{wet}}{\dot m_{dry}}\sqrt{\frac{T_{t7}}{T_{t5}}}\,\frac{p_{t5}}{p_{t7}} $$

At the 9 km design point the model sizes the throat at {{j:ceng:customengine/out/p550.json#geo.9000.A8_dry_cm2|x|1}} cm² dry (diameter {{j:ceng:customengine/out/p550.json#geo.9000.D8d_mm|x|1}} mm) and {{j:ceng:customengine/out/p550.json#geo.9000.A8_wet_cm2|x|1}} cm² wet ({{j:ceng:customengine/out/p550.json#geo.9000.D8w_mm|x|1}} mm), an area ratio of {{j:ceng:customengine/out/p550.json#geo.9000.area_ratio|x|2}}. The nozzle pressure ratio is {{j:ceng:customengine/out/p550.json#geo.9000.NPR|x|2}}, well above critical, so the nozzle stays choked in both states.

::gen p550.nozzle | Dry and wet throat area (left) and nozzle pressure ratio with wet/dry thrust (right) at the 8, 9 and 10 km design points. | ceng:customengine/out/p550.json

**Schedule options.** A throat sized for reheat but left fixed loses {{j:ceng:customengine/out/p550g.json#fixed_nozzle_dry_loss_M1p1_9km.loss|pct|0}} of dry net thrust at Mach 1.1 and 9 km, so the climb is slower and costs fuel; a two-position nozzle on a servo works but is heavy; the Rev G choice is a one-shot nozzle, a spring-loaded petal ring released by a servo latch before reheat and reset on the ground, which saves about 0.15 kg against the servo (REPORT_P550_G0.md section 1) and costs nothing in flight. The schedule is open before reheat and closes the chain of events in the controller: engine at dash rpm, igniter on, fuel valve to 25 %, light-off confirmed by duct pressure rise and a T<sub>t7</sub> thermocouple, ramp to full in 1.5 s, the nozzle following the fuel flow with 0.3 s of lag to avoid a surge. The total sequence to full thrust is {{j:ceng:customengine/decks/p550_transients.json#reheat_light_off_s.total_to_full_thrust|x|1}} s and the rpm spool-up for the rating is {{j:ceng:customengine/decks/p550_transients.json#rating_spool_up_s|x|1}} s (design values, ASSUMED, to be measured on the stand). A convergent-divergent nozzle was rejected: the ideal expansion from the choked state at NPR 3.28 (exit Mach {{j:ceng:customengine/out/p550g.json#cd_nozzle.Me|x|2}}) gains only {{j:ceng:customengine/out/p550g.json#cd_nozzle.gross_gain_pct|x|1}} % gross and {{j:ceng:customengine/out/p550g.json#cd_nozzle.net_gain_pct|x|1}} % net and needs length and mass.

## 6.6 Rating uplift: the 6 % rpm rating

A turbine engine's thrust rises with rotor speed roughly as F ∝ N<sup>k</sup>. The customengine study uses k of 2.6 to 3.5 (the deck: thrust × (1+n)<sup>3.0</sup>, fuel × (1+n)<sup>3.2</sup>, exponents ASSUMED), so a 6 % rating is worth about 1.17 to 1.22 in static thrust, and the Rev G chain uses a conservative ×1.12 (REV_G0.md). Rotor stress rises as N², and the turbine inlet temperature must rise to hold the cycle, so the price is burst margin and blade life.

$$ \sigma_{hub} \propto \rho\,U_{tip}^2 \;\Rightarrow\; \frac{\sigma(N(1+n))}{\sigma(N)} = (1+n)^2, \qquad P = T\,(C+\log_{10} t) \ \text{(Larson-Miller)} $$

[@LarsonMiller1952]. The assumed hub stress (0.4 ρU<sub>tip</sub>², tip speed 521 m/s from the first report's compressor sizing, 0.9 × UTS as the burst criterion) is a screening guess and the wheel material of the P550 is not in the published documents. The crude margins on speed at +6 % (hand-typed from REPORT_P550_DERISK.md TBL 3.1, the same values as <code>p550d.json</code>) are 1.26 for a titanium wheel, 1.10 for 2618 aluminium and 1.06 for an Inconel hot wheel, against 1.20 on speed for certified engines.

::gen p550.rating | Left: thrust ratio against rating for the study's exponent range, with the deck's +6 % point and the Rev G chain value. Right: crude burst margin on speed against rating for three wheel materials. | ceng:customengine/out/p550d.json (burst), decks/p550_thrust_fuel.csv

Life: with a 100 h blade life at 1200 K as the Larson-Miller reference (C = 20, ASSUMED) the +6 % rating with +85 K EGT gives about 3.5 h of blade life, about 630 dashes of 20 s, so the turbine is a consumable with a count limit (about 40 dashes plus an inspection) and burst margin, not creep, is the limiting evidence; +8 % would cost 115 K and about 1.2 h (hand-typed from REPORT_P550_PRELIM.md section 3.4 and REPORT_P550_DERISK.md section 3). If the wheel is aluminium the rating is capped at 4 % and the dash falls (6.8).

**Own controller.** The stock controller is locked and may not be queried, so the rating needs an own controller of commercial parts: an engine board (rpm, EGT, pump, start sequence, limits) and a reheat board (fuel valve, spark, nozzle servo, bleed valve, burn-through sensor), sharing a watchdog and a hard overspeed trip wired outside the software (a comparator on the rpm pulse chain cuts the fuel valve). The rating schedule raises the rpm limit by 6 % and the EGT limit by 85 K only when reheat is armed above Mach 0.80 and for at most 45 s, then ramps back (REPORT_P550_DERISK.md section 3). The open risk is whether the P550's sensors, start sequence and pump can be driven by an aftermarket controller at all; a bench spin-up on the first sacrificial engine decides it.

## 6.7 Altitude lapse: why 8 to 9 km

At fixed Mach, dynamic pressure is q = ½ γ p M², so drag is proportional to static pressure p. Turbine thrust follows density to a power below one, F ∝ (ρ/ρ₀)<sup>n</sup> with n of 0.7 to 0.8 [@Mattingly; @WalshFletcher], and the reheat gain grows slightly with altitude because the burner entry state shifts. Because p falls faster with height than ρ<sup>0.75</sup> in the troposphere (the standard atmosphere is from [@USStdAtm1976]), T/D rises with altitude until the engine runs short of air or loses Reynolds index. The deck at Mach 1.05 shows the effect of that loss: the dry thrust falls with altitude along the full-loss column faster than along the no-loss one.

::gen p550.alt_lapse | Thrust at Mach 1.05 relative to sea level against altitude (deck columns) with the textbook ρ^0.75 lapse and the static-pressure fall that drag follows. | ceng:customengine/decks/p550_thrust_fuel.csv, ISA

::gen p550.lapse | P550 installed thrust against Mach at 8 and 9 km for the deck columns (dry, dry with full Reynolds loss, 6 % rating, reheat 2000 K without and with rating), with the Rev G.1 deterministic drag at Mach 1.02, 1.05 and 1.10. | ceng:customengine/decks/p550_thrust_fuel.csv; engine_survey/out/revG_mc.json

| Rev G.1 deterministic point (engine_survey/out/revG_mc.json) | Thrust | Drag | T/D |
|---|---:|---:|---:|
| M1.05, 8 km | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_8000.T_det|N|0}} | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_8000.D_det|N|0}} | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_8000.td_p50|x|2}} (sampled median) |
| M1.05, 9 km | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_9000.T_det|N|0}} | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_9000.D_det|N|0}} | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_9000.td_p50|x|2}} |
| M1.05, 10 km | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_10000.T_det|N|0}} | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_10000.D_det|N|0}} | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_10000.td_p50|x|2}} |

The close-out report's reading is that, with the physical Reynolds loss, T/D is flat from 7 to 10 km (1.18 to 1.20 at n = 0.2) and the altitude has almost no dash benefit above 8 km, which is why it recommends flying 7 to 8 km; the Rev G.1 dash probability at 10 km ({{g.pdash.1p05.h10}}) is indeed no better than at 8 km ({{g.pdash.1p05.h8}}) at Mach 1.05 (section 12).

## 6.8 Dash probability against temperature, rating and gain (Rev G.0/G.1 tables)

The customengine preliminary study maps P(dash) against reheat temperature and rating at Mach 1.1 (the earlier target) and 9 km. It is a Monte-Carlo with 400 engine draws; the points are 1300, 1400, 1550, 1800 and 2000 K.

::gen p550.dash_vs_T | P(T/D ≥ 1) at Mach 1.1 and 9 km against reheat temperature for four ratings; 90 % dashed. | ceng:customengine/out/p550.json (grid)

| Rating | 1550 K | 1800 K | 2000 K |
|---|---:|---:|---:|
| none | {{j:ceng:customengine/out/p550.json#grid.1550_0.0.p.9000|pct|0}} | {{j:ceng:customengine/out/p550.json#grid.1800_0.0.p.9000|pct|0}} | {{j:ceng:customengine/out/p550.json#grid.2000_0.0.p.9000|pct|0}} |
| +4 % | {{j:ceng:customengine/out/p550.json#grid.1550_0.04.p.9000|pct|0}} | {{j:ceng:customengine/out/p550.json#grid.1800_0.04.p.9000|pct|0}} | {{j:ceng:customengine/out/p550.json#grid.2000_0.04.p.9000|pct|0}} |
| +6 % | {{j:ceng:customengine/out/p550.json#grid.1550_0.06.p.9000|pct|0}} | {{j:ceng:customengine/out/p550.json#grid.1800_0.06.p.9000|pct|0}} | {{j:ceng:customengine/out/p550.json#grid.2000_0.06.p.9000|pct|0}} |
| +8 % | {{j:ceng:customengine/out/p550.json#grid.1550_0.08.p.9000|pct|0}} | {{j:ceng:customengine/out/p550.json#grid.1800_0.08.p.9000|pct|0}} | {{j:ceng:customengine/out/p550.json#grid.2000_0.08.p.9000|pct|0}} |

Reading: a cooler design point does not pay for a single P550; the range that matters is 1800 to 2000 K, and at 2000 K the answer is set by the rating. With a 6 % rating the coolest temperature that clears 90 % at 9 km is about 1950 K (interpolated), and with 8 % about 1800 K; the design stays at 2000 K, throttled back in flight, because 1950 K has no margin. The study's Mach 1.1 target was then replaced by Mach 1.05 (project-owner choice, supported by the measurement margin below).

**Thrust margin options without vendor involvement.** The follow-up report (REPORT_P550_G0.md, 0.7 m hardware, Reynolds weights none/mid/full) compares an 8 % rating, a 2100 K reheat (gain × 1.10 with a 5 % efficiency loss, ASSUMED), a convergent-divergent nozzle (+3 % net, ASSUMED half the ideal; +1 % realistic) and a lower 4 % rating.

::gen p550.options | P(T/D ≥ 1) at Mach 1.05 for each thrust-margin option at 8 and 9 km: bar from the full to the no Reynolds-loss weight, dot at mid. | ceng:customengine/out/p550g.json (thrust_options)

| Option, M1.05 | 8 km none / mid / full | 9 km none / mid / full |
|---|---|---|
| 6 % rating, 2000 K (design) | {{j:ceng:customengine/out/p550g.json#thrust_options.6 % rating, 2000 K (G.0 design).0.0.8000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.6 % rating, 2000 K (G.0 design).0.5.8000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.6 % rating, 2000 K (G.0 design).1.0.8000|pct|0}} | {{j:ceng:customengine/out/p550g.json#thrust_options.6 % rating, 2000 K (G.0 design).0.0.9000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.6 % rating, 2000 K (G.0 design).0.5.9000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.6 % rating, 2000 K (G.0 design).1.0.9000|pct|0}} |
| 8 % rating, 2000 K | {{j:ceng:customengine/out/p550g.json#thrust_options.8 % rating, 2000 K.0.0.8000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.8 % rating, 2000 K.0.5.8000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.8 % rating, 2000 K.1.0.8000|pct|0}} | {{j:ceng:customengine/out/p550g.json#thrust_options.8 % rating, 2000 K.0.0.9000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.8 % rating, 2000 K.0.5.9000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.8 % rating, 2000 K.1.0.9000|pct|0}} |
| 4 % rating, 2000 K | {{j:ceng:customengine/out/p550g.json#thrust_options.4 %, 2000 K.0.0.8000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.4 %, 2000 K.0.5.8000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.4 %, 2000 K.1.0.8000|pct|0}} | {{j:ceng:customengine/out/p550g.json#thrust_options.4 %, 2000 K.0.0.9000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.4 %, 2000 K.0.5.9000|pct|0}} / {{j:ceng:customengine/out/p550g.json#thrust_options.4 %, 2000 K.1.0.9000|pct|0}} |

The customengine "mid" figure of 96 to 98 % for the design row is not the package number: it uses the customengine drag and mass model. The Rev G.1 Monte-Carlo, with its own bill and drag, gives {{g.pdash.1p05.h8}} at 8 km and {{g.pdash.1p05.h9}} at 9 km averaged over the Reynolds weight (section 12). Both are reported, and the difference is listed as a conflict in 6.12.

**Measurement margin.** The Boom rule requires Mach above 1.0 net of measurement uncertainty. The customengine target study (REPORT_P550_TARGETS.md section 3, all ASSUMED) budgets 1σ errors of 0.015 for the pitot-static system, 0.007 for air temperature, 0.030 for a single GNSS run against an 8 m/s wind forecast error, 0.007 for the mean of two reciprocal runs and 0.002 for GNSS speed. The combined 1σ values are {{j:ceng:customengine/out/p550c.json#meas.rss_pitot_run|x|3}} (pitot run), {{j:ceng:customengine/out/p550c.json#meas.rss_gnss_single|x|3}} (GNSS single run) and {{j:ceng:customengine/out/p550c.json#meas.rss_gnss_recip|x|3}} (GNSS mean of reciprocal runs), so a 2σ margin above 1.0 needs about 0.033, 0.061 and 0.021. A Mach 1.05 target clears every method; Mach 1.03 only the reciprocal-mean and pitot methods, and a five-second hold needs the whole window above the margin, so the engine must produce the target for 5 s, not 1 s. The report names a separate M&V protocol requiring indicated Mach of at least 1.02 as reported but not retrieved, so it is unverified.

::gen p550.meas | Left: 1σ Mach error budget (assumed). Right: 2σ margin each measurement method needs above Mach 1.0, with the Mach 1.03 and 1.05 targets. | ceng:customengine/out/p550c.json

## 6.9 De-risk plan: the two bench-test gates (customengine study; G.2 gate criteria in 6.0)

Everything rests on two numbers that are modelled and not measured: the reheat gain (burner efficiency and total-pressure loss at 1.0 to 1.3 bar) and the 6 % rating. The customengine de-risk study (REPORT_P550_DERISK.md) puts a value on each.

::gen p550.derisk_map | Joint probability of dash and MTOW ≤ 25 kg at Mach 1.05 and 9 km against reheat-gain scale (burner efficiency / 0.80) and the rating actually realised, with the go and stop thresholds. | ceng:customengine/out/p550d.json (joint_M105_9km)

| Gain scale | no rating | +2 % | +4 % | +6 % |
|---|---:|---:|---:|---:|
| 0.8 | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.8.0.0|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.8.0.02|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.8.0.04|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.8.0.06|pct|0}} |
| 0.9 | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.9.0.0|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.9.0.02|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.9.0.04|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.9.0.06|pct|0}} |
| 1.0 (model) | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.0.0.0|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.0.0.02|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.0.0.04|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.0.0.06|pct|0}} |
| 1.2 | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.2.0.0|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.2.0.02|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.2.0.04|pct|0}} | {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.2.0.06|pct|0}} |

The study's mass distribution is fixed at its own value (P(≤ 25 kg) {{j:ceng:customengine/out/p550d.json#p25_30s|pct|0}} with a 30 s reheat hardware budget), so only the shape of the table, not its absolute level, carries over to the Rev G.1 bill.

**Thresholds** (hand-typed from REPORT_P550_DERISK.md section 1): go if gain scale ≥ 0.9 (burner efficiency ≥ 0.72) with +6 % realised; amber for 0.8 to 0.9 (efficiency 0.64 to 0.72), where every rating point is needed; stop below 0.8. A realised 4 % rating needs gain scale 1.0 to hold about 79 %; no rating needs a gain scale of 1.3, which no data in hand supports.

**Gate A: burner test on a throttled-inlet static stand.** At 9 km and Mach 1.1 the engine inlet total temperature is about 285 K, close to a 288 K ground day, and burner pressure is 1.0 to 1.3 bar, about ambient. A sea-level static test with a throttled inlet (bellmouth and butterfly throttle, inlet total pressure about 0.64 bar, 0.45 bar for the Mach 0.8 light-off case) therefore puts the engine at the same corrected state and the burner at flight pressure, temperature, mass flow and velocity. It does not copy the nozzle pressure ratio (about 1.1 to 1.2 on the stand against 3.3 in flight), so it measures the burner, not flight thrust; the flight gain is recomputed from the measured efficiency and pressure loss. The predicted number to compare against is the model on the stand: dry {{j:ceng:customengine/out/p550d.json#ground_ratio.F_dry|N|0}}, wet {{j:ceng:customengine/out/p550d.json#ground_ratio.F_wet|N|0}}, a wet/dry ratio of {{j:ceng:customengine/out/p550d.json#ground_ratio.ratio|x|2}} against {{j:ceng:customengine/out/p550d.json#ground_ratio.flight_ratio_deck|x|2}} in flight (closed form, valid only to its assumptions). An unthrottled sea-level run has about twice the flight burner pressure and mass flow (the same wet throat is choked at sea level) and is a worse case for thermal load and a different case for blow-out.

| Measurement (hand-typed from REPORT_P550_DERISK.md section 2) | Device | Range / accuracy |
|---|---|---|
| Thrust | load cell on flexure stand | 1,000 N, ±0.25 % |
| Inlet total pressure | 4-probe rake | 0 to 150 kPa, ±0.25 % |
| Burner p<sub>t5</sub>, p<sub>t7</sub> | wall taps and Kiel probes | 0 to 400 kPa, ±0.25 % |
| T<sub>t5</sub> | 4 type-K thermocouples | to 1,250 K |
| T<sub>t7</sub> | 4-point type B or S rake, radiation corrected | to 2,100 K, ±40 K |
| Fuel flow, core and reheat | two turbine meters | ±1 % |
| Wall temperatures | 12 thermocouples | to 1,400 K |
| Dynamic pressure at flameholder | 5 kHz piezo | screech and rumble |
| rpm, EGT, vibration | pick-up, 2 accelerometers, 150 kHz | blade-pass line |

With T<sub>t7</sub> uncertain by ±40 K on a rise of about 870 K and fuel flow ±1 %, burner efficiency is good to about ±0.05, smaller than the go/amber band (0.72 against 0.64).

| Test (REPORT_P550_DERISK.md section 2) | Points | Pass |
|---|---|---|
| Light-off | 20 lights at 0.45, 0.55, 0.65, 0.75 bar | 20 of 20, lit within 1 s |
| Stability map | equivalence ratio 0.3 to 0.9, 0.55 and 0.64 bar | no blow-out above 0.45; screech < 3 % of p<sub>t7</sub> |
| Gain | full reheat at 0.64 bar, 3 repeats | burner efficiency ≥ 0.72 (go), 0.64 to 0.72 (amber); p<sub>t7</sub>/p<sub>t5</sub> ≥ 0.87; wet/dry within 8 % of 1.21 |
| Thermal | 3 runs of 45 s | liner < 1,250 K, no hot spot > 1,350 K, shell < 700 K |
| Nozzle | 20 cycles under load | stays on schedule |
| Duty | 20 reheat runs of 30 to 45 s | fade < 5 % |

The same data re-fit the model's burner efficiency and pressure loss and are fed back into the dash probability. The result is available in about 3 to 4 months at roughly 15 to 20 thousand dollars of a 93 thousand dollar programme (the author's estimate, not a work-breakdown line), so it is the first gate. A back-to-back run at inlet pressure 0.64 bar against the unthrottled value at the same corrected speed measures the Reynolds-index penalty of 6.3 for this engine, and was added to gate A by the follow-up report. The same stand also tests relight at 0.64 bar, because the P550 relight envelope is not published (the P1000 start limit is 6,000 m and 150 m/s).

**Gate B: stepped rating test.** On a sacrificial P550 behind a burst shield: 20 s dwells at +2, +4, +6 % and then 20 dwells at +6 %, stopping if casing vibration at the blade-pass line rises by more than 10 % or a new line appears, EGT exceeds the limit by more than 10 K, rpm overshoot exceeds 1 %, or the spool-down time changes; borescope after the first, fifth and twentieth dwells. Evidence needed before flight: the wheel material (weigh and measure the wheel, density 4.4 against 2.8 g/cm³), and ideally a spin test to 1.2 × rated speed in a containment pit, not available to a small team without a service.

**Order of work** (hand-typed): month 0 to 3 buy one P550 for the stand plus one sacrificial, build the burner and throttled-inlet rig; month 3 to 5 burner gain test, gate A; month 4 to 9 own controller on the stand with stock sensors, wheel material, stepped rating test, gate B; month 9 to 15 duty cycle, flight hardware, integration. If gate A shows a gain scale below 0.8 the route is no longer the best; if the rating is capped at 4 % the options are M1.05 at about 65 % joint or M1.03; with no rating nothing in the commercial engine class closes (DERISK sections 4 and 5).

::gen p550.variants | Rev G.1 dash and joint probability at Mach 1.05 and 8 km for the booked bill and the variants (down fins and hatches, the unproven short module M5, smaller tanks), for no, mid and full Reynolds weights. | engine_survey/out/revG_mc.json (variants)

## 6.10 The reheat module M5/M6: design, mass and failure cases (Rev G.1 history; ABM-1 R-lite in 6.0 and 6.12)

**Layout.** The module sits in the aft fuselage inside the engine mount tube: a transition diffuser, a film-cooled Inconel 625 liner 97 mm inside diameter (flow area {{j:ceng:customengine/out/p550.json#geo.9000.A_duct_cm2|x|0}} cm²), two V-gutter rings of diameters {{j:ceng:customengine/out/p550.json#flameholder.ring_dias_mm.0|x|0}} mm and 78 mm, four radial spray bars of eight 0.45 mm holes (the injection pressure drop of {{j:ceng:customengine/out/p550.json#fuel.inj_dp_bar|x|2}} bar is low; the report advises 0.30 mm holes or a stepped pump pressure), a surface-discharge igniter with a pilot jet at the first gutter, and a one-shot nozzle.

**Mass.** The customengine bottom-up module (M0, 0.7 m, 0.8 mm liner, two-position nozzle, relight 0.30 kg) is {{j:ceng:customengine/out/p550g.json#module.M0 preliminary design (L 0.70, 0.8 mm, film, 2-position, relight 0.30).gross_p50|kg|2}} gross and {{j:ceng:customengine/out/p550g.json#module.M0 preliminary design (L 0.70, 0.8 mm, film, 2-position, relight 0.30).net_p50|kg|2}} net of the stock nozzle credit (0.35 kg) and with the relight allowance. The follow-up study explores lighter modules for an 18 s burn:

::gen p550.modules | Left: net module mass for options M0 to M7. Right: P(MTOW ≤ 25 kg) in the customengine model. The booked G.1 module is M6; the short-duct M5 is unproven. | ceng:customengine/out/p550g.json (module)

| Option (REPORT_P550_G0.md TBL 1.1) | Duct, liner, nozzle | Net mass | MTOW P50 | P(≤ 25 kg) |
|---|---|---:|---:|---:|
| M1 heat-sink liner, 20 s, two-position | 0.7 m, 2.0 mm, servo | {{j:ceng:customengine/out/p550g.json#module.M1 heat-sink liner, 20 s duty, 2-position nozzle (relight 0.10).net_p50|kg|2}} | {{j:ceng:customengine/out/p550g.json#module.M1 heat-sink liner, 20 s duty, 2-position nozzle (relight 0.10).p50_MTOW|kg|2}} | {{j:ceng:customengine/out/p550g.json#module.M1 heat-sink liner, 20 s duty, 2-position nozzle (relight 0.10).p25|pct|0}} |
| M5 short film-cooled | 0.5 m, 0.5 mm, one-shot | {{j:ceng:customengine/out/p550g.json#module.M5 L0.5 0.5mm film one-shot relight0.1.net_p50|kg|2}} | {{j:ceng:customengine/out/p550g.json#module.M5 L0.5 0.5mm film one-shot relight0.1.p50_MTOW|kg|2}} | {{j:ceng:customengine/out/p550g.json#module.M5 L0.5 0.5mm film one-shot relight0.1.p25|pct|0}} |
| M6 film-cooled (booked in G.1) | 0.7 m, 0.5 mm, one-shot | {{j:ceng:customengine/out/p550g.json#module.M6 L0.7 0.5mm film one-shot.net_p50|kg|2}} | {{j:ceng:customengine/out/p550g.json#module.M6 L0.7 0.5mm film one-shot.p50_MTOW|kg|2}} | {{j:ceng:customengine/out/p550g.json#module.M6 L0.7 0.5mm film one-shot.p25|pct|0}} |
| M7 film-cooled, thicker | 0.7 m, 0.8 mm, one-shot | {{j:ceng:customengine/out/p550g.json#module.M7 L0.7 0.8mm film one-shot.net_p50|kg|2}} | {{j:ceng:customengine/out/p550g.json#module.M7 L0.7 0.8mm film one-shot.p50_MTOW|kg|2}} | {{j:ceng:customengine/out/p550g.json#module.M7 L0.7 0.8mm film one-shot.p25|pct|0}} |

The booked Rev G.1 module is M6 at 3.02 kg gross plus 0.30 kg relight and controller, 3.32 kg, against 3.70 kg for the Rev G.0 module (hand-typed from REV_G1.md). The customengine "net" figures subtract the stock nozzle credit and carry a 0.10 kg relight increment, which is why they differ from the bill. The shorter M5 duct saves 0.60 kg and is acceptable only if the bench gain test shows burner efficiency of at least 0.72, since residence time falls to 1.4 ms; at efficiency × 0.9 its dash at mid weight falls from 97 % to about 91 % at 9 km, and at × 0.8 to about 78 % (REPORT_P550_G0.md TBL 1.2).

**Liner and cooling.** A bare heat-sink liner does not survive 2000 K gas: a lumped-wall model (h = 213 W/m²K, gas emissivity 0.2, all ASSUMED) puts a 0.3 mm liner at {{j:ceng:customengine/out/p550.json#liner.0.3 mm no film.T20|x|0}} K after 20 s, far above the Inconel 625 limit of 1250 K continuous (1300 K for a single burn accepted in the follow-up). Film cooling from compressor bleed (about 4 % of core flow at roughly 650 K, since the external ram pressure of about 66 kPa at 9 km is below the burner pressure) brings a 0.5 mm liner to {{j:ceng:customengine/out/p550.json#liner.0.5 mm + film.T20|x|0}} K and a 0.8 mm liner to {{j:ceng:customengine/out/p550.json#liner.0.8 mm + film.T20|x|0}} K at 20 s. The bleed costs 1 to 3 % of thrust (a 3 % loss keeps the earlier 9 km dash at 91 % against 94 %). At 2000 K a heat-sink liner for 20 s would need 2.0 mm of Inconel 625 for 1300 K, 3.6 kg, which breaks even with film cooling only near an 8 s burn; insulating fibre liners and ablative liners were rejected for lack of data.

::gen p550.liner | Left: heat-sink liner wall temperature after the burn against thickness for 8 to 15 s burns with the Inconel 625 limits. Right: liner wall temperature against time with and without film cooling. | ceng:customengine/out/p550g.json (liner_short), p550.json (liner)

**Failure cases** (hand-typed, condensed from REPORT_P550_PRELIM.md section 5):

| Failure | Consequence | Mitigation |
|---|---|---|
| Reheat no-light | no dash, no hazard | double igniter, ground light-off count, abort if no gain in 2 s |
| Blow-out in dash | thrust falls to dry, Mach decays | reduce fuel, one relight attempt, stability margin from bench |
| Liner burn-through | hot gas on aft fuselage, possible fire and loss of aircraft | burn-through thermocouple, titanium heat shield, fuel shutoff and engine stop, liner life count |
| Nozzle stuck closed in wet | pressure rise, EGT rise, surge, engine damage | pressure-limit abort, spring-open default |
| Surge from pressure spike | core flame-out | ramp rate, nozzle follows fuel, relight |
| Overspeed or hot-section failure from the rating | rotor burst, loss of aircraft | containment ring (0.5 kg, not booked), overspeed limit in own controller, limited run time |

## 6.11 Superseded reference: JetCat P1000-PRO (Rev F.2 reference design)

Rev F.2 flew a dry JetCat P1000-PRO of 1,100 N static thrust and 11 kg including accessories, calibrated in the propulsion deck [@JetCatDS; @JetCatTech2023; @JetCat2024] with an installation factor of {{j:prop:propulsion/deck/p1000_summary.json#calib.inst|x|3}}. Its F.2 thrust at Mach 1.1 and 4 km was {{f2.T.h4.m1p1}} against a drag of {{f2.D.h4.m1p1}} (T/D {{f2.td.h4.m1p1}}), the pre-rig Monte-Carlo put P(T/D ≥ 1) there at {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.P_TD_ge_1|pct|0}}, and the F.2 engine group was {{f2.mass.engine}} for an airframe of {{f2.mass.total}}, above the 55 lb rule. The closure study and engine survey (section 11B and 25) found no commercial engine that closes 25 kg with a good dry dash probability at 4 km, which is why Rev G changed engine, altitude and thrust augmentation together. The P1000 deck, its EGT-cap analysis (each kelvin of cap worth {{j:prop:propulsion/rig/out/rig.json#egt_sens_N_per_K_4km|x|1}} N at Mach 1.1 and 4 km), the compressor-flow-exponent uncertainty and the thrust-rig plan are the template for the P550 bench tests; the P550 reheat design replaces the P1000 dash-only option (a Rev F.2 study with 1550 K reheat that gave P(T/D ≥ 1) of {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_P_TD_ge_1|pct|0}} against {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_P_TD_ge_1|pct|0}} dry for a {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_penalty_kg|kg|1}} penalty). The two Rev F.2 figures below are labelled comparison.

::gen prop.lapse | [Rev F.2 reference, P1000] Left: bare net thrust against Mach at four altitudes. Right: inlet recovery and ram pressure ratio against Mach. | propulsion/deck (PR #82)
::gen prop.mc | [Rev F.2 reference, P1000] Median T/D with P10 to P90 bars against altitude and P(T/D ≥ 1) from the wide pre-rig thrust prior. | propulsion/weight/out/weight.json (PR #82)

## 6.12 The ABM-1 afterburner module: Rounds 1 and 2 (Rev G.2 provisional; R-lite booking in 6.0)

PROVISIONAL. Numbers in this subsection are hand-typed from the afterburner thread's reports (<code>customengine/abm/REPORT_ABM.md</code> and <code>REPORT_ABM_R2.md</code>, PR #92, DRAFT REV A, 2026-12-22) and labelled as such; nothing here is a measurement. They replace the M6 design of 6.10 for Rev G.2. The M5/M6 modules of 6.10 are kept as the Rev G.1 history.

**What the verification found.** The thread took the predecessor's recommended short module (M5: 0.5 m duct, 0.5 mm film-cooled liner, one-shot nozzle, 18 s, 2.36 kg net) and checked each key number by two methods. (1) <b>Film cooling fails at this size.</b> A 2 % bleed film gives effectiveness below 0.05 beyond about 0.1 m in both a Stollery-type correlation and a turbulent-entrainment model, because the coolant mass flux is small against the 76 kg/m²s hot-gas flux (<i>x/(Ms)</i> is about 900 at 0.15 m against a validity range of about 100). The liner is protected by heat capacity, not by the film, and M5 peaks at 1383 K in an 18 s burn (63 % of draws pass the 1300 K limit). (2) <b>Flame stability, not efficiency, is the controlling risk.</b> M5's 6 mm gutters at 362 to 392 m/s lip velocity hold a flame only if the NASA-derived wake factor <i>k</i> is at least 2.9 (the data span 0.2 to 3.6). (3) <b>Efficiency is not limiting</b>: method A (spray evaporation × flame spread) gives a median 0.89 (P10 0.75), method B (NASA-calibrated) 0.98 to 1.00, both above the 0.72 Gate A threshold, but both rest on an assumed 35 µm spray.

::fig pf:customengine/abm/figs/figA4_stability.png | Flameholder stability map: lean blow-out equivalence ratio against gutter width and lip velocity (two methods). Wider gutters and lower lip velocity hold the flame. | Source: customengine/abm/figs/figA4_stability.png (PR #92, afterburner thread)

**Theory in brief.** *Gutter stability.* A V-gutter holds a flame when the residence time of the recirculating wake exceeds the chemical extinction time of the mixture: <i>τ<sub>wake</sub> = k d / U<sub>lip</sub> > τ<sub>ext</sub>(φ, T)</i>, with <i>d</i> the gutter width, <i>U<sub>lip</sub></i> the gas velocity past the gutter lip and <i>k</i> an empirical wake factor. The extinction time comes from a Cantera well-stirred reactor (Longwell): at 1216 K it falls from 0.14 ms at φ = 0.565 to 0.03 ms at φ = 0.944 (hand-typed, TBL 2.1 of the report). The second method is Zukoski–Marble scaling, calibrated on NASA TN D-7212, and both rank the options the same way. The held-flame probability is the share of the log-uniform <i>k</i> bracket 0.2 to 3.6 that exceeds the requirement; it is an assumed prior until the rig measures <i>k</i>. *Efficiency.* <i>η = (evaporated fraction) × (1 − exp(−t/τ<sub>c</sub>))</i>, with a transit time of 2.0 ms over 0.40 m. *Wall temperature.* A lumped wall with a sink: the 0.5 mm IN625 liner stores heat, <i>m c<sub>p</sub> dT/dt = q″ A − (radiation)</i>, with the gas-side coefficient from Dittus–Boelter (about 150 W/m²K at 127 mm); a larger duct lowers both the mass flux and <i>h</i>, which is why the 127 mm liner passes where the 97 mm one does not. *Pressure loss.* Gutter drag (<i>C<sub>d</sub> ≈ 1.2 × blockage</i>, half recovered), diffuser loss ζ = 0.10 and wall friction give 1.4 % cold total-pressure loss for the 127 mm duct against 5.5 % for 97 mm.

**ABM-1 geometry** (hand-typed, REPORT_ABM.md TBL 1.2; mm): liner ID 127, 0.5 mm IN625, diffuser 0.20 m (72.5 to 127 mm), burner 0.40 m, one-shot nozzle 0.12 m, total 0.72 m (M5 was 0.98 m); gutter ring 18 mm wide in the baseline and 26 mm in the Rev G.2 choice O6; 6 spray bars with 30 COTS 0.20 mm orifices, fuel only to r = 57 mm so a 15 % unfueled outer layer insulates the wall; spark plug in the gutter wake; two V-band joints and a sliding rear mount; nozzle with 8 petals (dry throat 72.5, wet throat 91.5 mm) and a latch-pin servo.

::fig pf:customengine/abm/figs/figD2_face.png | ABM-1 face view: gutter ring, struts and spray-bar pattern (fuel confined to r ≤ 57 mm). | Source: customengine/abm/figs/figD2_face.png (PR #92)

::fig pf:customengine/abm/figs/figD3_nozzle.png | ABM-1 one-shot petal nozzle (dry throat 72.5 mm, wet throat 91.5 mm). | Source: customengine/abm/figs/figD3_nozzle.png (PR #92)

**Round 2: held flame by design** (hand-typed, REPORT_ABM_R2.md TBL 2.1). Required wake factor and held-flame probability for each option (<i>k</i> bracket 0.2 to 3.6):

| Option | k required | P hold | Mass | Note |
|---|---:|---:|---:|---|
| O0 baseline: 1 gutter 18 mm, 127 mm | 0.49 | 0.69 | +0.00 kg | ABM-1 |
| O1 wide gutter 26 mm | 0.34 | 0.82 | +0.02 kg | fills the centre |
| O2 blockage 0.40 | 0.57 | 0.64 | +0.03 kg | worse |
| O3 diffusing bulge | 0.35 | 0.81 | +0.15 kg | same gain as O1 for more mass |
| O4 staged fuel (60 % to the gutter zone) | 0.34 | 0.82 | +0.10 kg | second manifold and valve |
| <b>O6 = O1 + O4 (26 mm gutter, staged fuel): Rev G.2</b> | <b>0.24</b> | <b>0.94</b> | <b>+0.12 kg</b> | chosen |
| O7 = O3 + O1 + O4 | 0.17 | 1.00 | +0.27 kg | not worth it |
| O5 can pilot | 0.08 (pilot only) | 1.00 (pilot) | +0.12 kg | rig option, main flame spread unproven |

*TBL 6.12 Held-flame options. Staged fuel makes the outer zone leaner and costs some efficiency; the rig map decides.*

**Wall, insulation and mass.** With fuel confined to r ≤ 57 mm the unfueled outer layer lowers the wall-side gas temperature rise; a second method (radial turbulent diffusion of enthalpy) gives an effective layer factor <i>w</i> of 0.40, 0.63 or 0.84 and wall peaks of 1059 to 1315 K, all under 1400 K, so the earlier <i>w</i> = 0.7 (1157 K) is inside the range; thrust cost at most −0.15 % gross (hand-typed). The structure thread's 2 mm aerogel blanket alone fails (1100 K at its hot face against a rating of about 920 K); the round-2 decision is 4 mm fibre inside plus 2 mm aerogel outside (outer 705 K, +0.04 kg over the booked 6 mm fibre). The net mass 2.79 kg (gross P50 3.13 kg) already includes 0.10 kg relight and 0.10 kg controller; the Rev G.2 module is {{g2.module}} (hand-typed: 2.79 + engine-ECU delta 0.075 + O6 0.12 + insulation 0.04).

::fig pf:customengine/abm/figs/figA2_thermal.png | Liner wall temperature against time for the candidate liner configurations; the 0.5 mm heat-sink liner at 127 mm passes the 1300 K nominal limit. | Source: customengine/abm/figs/figA2_thermal.png (PR #92)

::fig pf:customengine/abm/figs/figA3_efficiency.png | Burner efficiency against burner length for the two methods (spray evaporation × flame spread, and NASA-calibrated burnout). | Source: customengine/abm/figs/figA3_efficiency.png (PR #92)

**Envelope in the Rev G.2 tail (CAD finding, hand-typed).** The 127 mm module does not fit the G.0 tail as booked: worst margin −28 mm with a 15 mm gap, −18.4 mm with the hybrid insulation; the owner chose a fuller tail (and the engine 0.07 m forward) for it, which is the +10 N and +0.05 kg placeholder of 11B.12. The smaller variant ABM-1b (liner 110 mm tapering to 95 mm, 0.57 m) fits by +0.2 mm with a bare nozzle section, −4.4 mm blanketed, with an efficiency P10 of 0.60, below the 0.72 gate; so the 127 mm module with the fuller tail is the Rev G.2 choice.

::fig pf:customengine/abm/figs/figE1_envelope.png | Required skin radius against axial station for the module variants, against the Rev G tail skin radius from CAD. | Source: customengine/abm/figs/figE1_envelope.png (PR #92)

**Gate A and the rig** (hand-typed from REPORT_ABM.md Section 3). The static bench runs the P550 with its inlet throttled to 0.64 bar (a perforated plate of about 38 cm² open area) so the engine is at the corrected state of Mach 1.1 at 9 km and the burner is at flight pressure, temperature and velocity; nozzle pressure ratio is not reproduced, so the stand measures the burner and flight thrust is recomputed. Gate A pass: light-off 20 of 20, no blow-out above φ = 0.79, efficiency ≥ 0.72 (go; 0.64 to 0.72 amber), pt7/pt5 ≥ 0.87, liner skin ≤ 1300 K at 15 s, wet/dry thrust within 8 % of 1.21, and the wall-gas probe confirming the unfueled outer layer. Programme: $43k P50 ($37 to 52k) and 14 months P50 (10 to 19); Gate A about month 9 on the stock engine controller.

::fig pf:customengine/abm/figs/figR1_rig.png | Throttled-inlet thrust-stand layout (PR #82 stand with a 150 mm intake, perforated throttle plate and containment ring). | Source: customengine/abm/figs/figR1_rig.png (PR #92)

**Joint probabilities.** The afterburner thread's own joint for the 127 mm ABM-1 (held flame × wall below 1400 K × dash × mass cap) was 48 % with MTOW 24.46 kg P50 and P(≤ 25 kg) 67 % (its mass chain, not the package's). The package number for Rev G.2 is the basis F joint of 11B.10: {{g2.gj.mid}} (mid Reynolds loss) with flame {{g2.factor.flame}}, wall {{g2.factor.wall}} and efficiency {{g2.factor.eff}}. <b>Unproven (say this plainly):</b> burner efficiency at this size, flame stability at 18 or 26 mm gutters, the effect of the unfueled outer layer on the wall, the 6 % rating, the Reynolds thrust loss, and the P550's altitude relight. No P550 reheat test data exist.

## 6.13 Open items and source conflicts

::open Awaiting hardware. No P550 or reheat module has run. The P550 deck is a 0.5 scaling of the P1000 deck (customengine/decks/README.md), not vendor data; the P550 high-altitude envelope, relight limit and wheel material are not published (REPORT_P550_G0.md, REPORT_P550_DERISK.md). Gates A (burner efficiency ≥ 0.72, pt7/pt5 ≥ 0.87) and B (+6 % without vibration or EGT change) are the first two tests of the programme.
::open Conflict, module mass: booked Rev G.2 rc8 {{g2c.module}} (R-lite, G16; 2.80 kg with rig-gated items, 3.00 kg before the unconditional trims); older values 3.025 kg (G.2 provisional), 3.32 kg (M6 plus controller, G.1), 3.70 kg (G.0), 2.79 kg net (ABM-1 Round 1, includes 0.10 relight and 0.10 controller), 2.48 kg (ABM-1b, does not fit), 2.36 kg for the withdrawn short module M5. The bill is the booked value; the others are history or options.
::open Conflict, reheat duration: Rev G.2 books a 20 s burn limit (+0.09 kg fuel; 25 s is at the wall limit); earlier figures were 30 s (targets and de-risk studies), 18 s (G.0 follow-up), 15 s (afterburner Round 1 and six-DOF G.0) and 13 to 15 s flown. The booked tank is {{g2c.tank}}; two reciprocal runs need two bursts (REV_G0.md disputes).
::open Dash chance, rc8: the booked P(dash) of {{rc5.dash.a.mid}} (six-DOF 24/24 at DRAGN 30 N) depends on the drag basis ({{rc5.drag8}} N + 10 N tail + {{rc8.gear_drag_book}} N gear). The six-DOF count falls to 17/24 at +85 N and 7/24 at +120 N, so a drag growth of about 55 N (12 lbf) over the booking would cost a quarter of the draws. The 0.83 chance of the G.2 provisional set and the 0.99 of the burner-only study are history (REV_G2_SOURCE_CONFLICTS.md). The grown-tail CFD is not run.
::open Source check, R-lite thrust baseline: the afterburner thread quotes 446 N P50 at 9 km (437 N after the owner's rating fix) against the chain's 493 N and the owner's earlier Monte-Carlo 397 N; the largest term is the rating exponent (rating uplift 4 % against 6 % on the deck law), which Gate B measures (REPORT_ABM_R3.md R3.1 section C).
::open Conflict, dash probability: 96 to 98 % mid weight in the customengine report against {{gd.bill.mid}} (8 km, mid) in the Rev G.1 Monte-Carlo and 77 % in the Rev G.0 close-out; the differences are the Reynolds weight, drag (customengine model against the Rev G chain with 6 % sigma) and the sampled gain realisation (see section 12). The customengine joint figure of 85 % also uses its own mass distribution (P(≤ 25 kg) 88 %), not the reconciled basis F.
::open Conflict, target Mach: the customengine preliminary design sized at Mach 1.1; the project owner chose Mach 1.05 (REPORT_P550_TARGETS.md, REV_G0.md). Several tables above are still at Mach 1.1 and are labelled.
::open Conflict, relight: 0.30 kg (G.0 freeze), 0.10 kg (follow-up, through the own controller), rejected in the invention thread's round 3 (no shutdown in the mission); the bill carries 0.30 kg within M6 plus controller.
::open CFD of the P550 body, the reheat nozzle plume and the Rev G drag are not run (CFD still running on Rev G); the chain drag credit for the smaller casing is chain-only (REV_G0.md). Inlet and duct loss on the Rev G fuselage is awaiting that CFD; the Rev E inlet and nozzle chapter attached below is flagged stale.
::open CAD of the reheat module, engine removal path and hot-section clearances is still running on Rev G; the reheat bay thermal analysis (section 15) is a lumped-wall model, not a CAD-based run.

::open FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune. The d3h6 fairing lowers lift at low speed (interim: alpha 6 degrees dCL -0.0305, dCm +0.0145; alpha 10 degrees -0.0363 / +0.0223, at 126 kt (65 m/s)). The interim six-DOF landing count falls from 17/24 to 14/24 and P90 sink rises from 1.06 to 2.78 m/s. This does not change the propulsion booking but it changes the landing odds (sections 11C.4 and 9). At Mach 1.05 the increments are dCL -0.031 and dCm +0.0062 and the dash stays 24 of 24.
::open Dead-core landing pattern: 0 of 8 land at present; the pattern of G2_RC8_SAS_REQUIREMENTS.md R3 is not validated (6.0b).
::open Reheat flight rules: abort at expiry of the 20 s limit is not simulated; flameout lateral offset (18 m against 12 m limit) is not retuned; ECU and ABM controller telemetry export is ASSUMED (6.0b).
::open Mass items outside the bill: GL engine +0.305 kg, MR1 duct leak coupon +0.11 kg if it fails, servo back-drive test, grown tail CFD, ABM is an envelope solid only in the CAD part set (draft PR 138; the CAD bill 23.209 kg still carries rc6 inputs).
