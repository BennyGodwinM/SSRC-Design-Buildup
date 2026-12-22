# 20 · Test rig build (throttled-inlet static stand) · DRAFT
![FIG R1](figR1_rig.png)
## 1. Principle and limits
Sea-level static run with the inlet throttled to about 0.64 bar total reproduces the burner state at M1.05-1.1, 9 km (pressure, temperature, flow, velocity). **It does not reproduce the nozzle pressure ratio:** burner pt5 about 1.16 bar against 1.013 bar ambient gives NPR about 1.15 (flight 3.3-3.9), so the nozzle is unchoked. Consequences: the stand measures burner efficiency, cold loss, stability, wall temperature and exit Tt7 profile; it **cannot** show the C-D benefit or the flight nozzle Cv. Cv is inferred only from the unchoked discharge coefficient and must be treated as unproven at flight NPR. (Correction to the earlier lever table, which said NPR 3.9 was reachable: it is not.)
## 2. Layout
Linear-guide stand from PR #82 with 2 x Loadstar RAS1-500S load cells in parallel (published page). On the moving carriage: bellmouth and 2 m silencer, 150 mm duct 1.5 m with honeycomb and pitot rake, perforated throttle plate, 0.6 m settling section with total-pressure and temperature rakes, engine, module. The plate drop is internal so the cells see engine plus module thrust only.
| Case | mass flow kg/s | p2 kPa | open area cm2 | 6 mm holes |
|---|---|---|---|---|
| flight state, 6 % rating | 0.58 | 64 | 37.9 | 134 |
| 8 % rating | 0.60 | 64 | 39.2 | 139 |
| dry corrected 0.64 bar | 0.55 | 64 | 35.9 | 127 |
| M0.8 light-off 0.45 bar | 0.42 | 45 | 27.2 | 96 |
Three plates, laser-cut 304 stainless 2 mm, swapped between runs; a second stage with 6 mm honeycomb if the face rake shows more than 3 % total-pressure non-uniformity.
## 3. Channels (1 kHz unless noted; LabJack T7-Pro + 2 expansion boards, published page)
Thrust (2 cells); pt rakes x4 (0-3 bar); pt5, pt7, p exit static; Tt5 x2 (type K), Tt7 x3 (type B rake, radiation corrected); liner skin TC x10 (5 axial x 2 azimuth: x_rel 250, 350, 450, 520, 545); shield TC x2; fuel flow core and reheat; fuel pressure x2; rpm; EGT probe; vibration x2 (accelerometers on the case); dynamic pressure 100 kHz (screech); nozzle position switch; valve states; exit-plane camera. Hardware overspeed trip and remote fuel shut-off independent of the DAQ.
## 4. Calibration and acceptance
Load cells: dead-weight 0, 100, 200, 300 N, hysteresis under 0.3 %. Pressure transducers vs a reference gauge at 3 points. Flow meters by timed collection at 1, 2, 3 L/min. TCs ice and boiling point. Pitot rake integrated flow vs engine datasheet mass flow within 5 %. Plate pressure drop at the three flow states within 5 % of the table. Cold-flow diffuser test on a blower before any hot run (stage 0): pressure recovery >= 0.9 of ideal, tufts attached.
## 5. Site, safety, running
Remote start 50 m, dead-man throttle, remote fuel valve and CO2, flame camera, containment ring (10 mm A36, 300 mm ID, 60 mm wide, over the compressor plane), hearing protection (about 120 dB), 30 m exclusion, fuel 15 m away, fire watch, post-run purge. Local range or club rules not researched.
## 6. Unproven
Distortion behind the plate; load-cell zero drift with hot module radiation; Tt7 rake survival at 2000 K (type B bare bead, 3 off, one spare); wall-gas probe for the unfuelled outer layer (to be designed).
