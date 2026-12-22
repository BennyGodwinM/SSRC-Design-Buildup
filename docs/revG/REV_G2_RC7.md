# Rev G.2 rc7: mass recovery pass (2026-12-22, SSRC_REV=G2G, lever G23)
Bill **23.357 kg (51.49 lb)** incl. contingency, down from rc6.1 24.137 kg (53.21 lb): **-0.78 kg (-1.72 lb)**, of which -0.757 kg booked in G23 and -0.023 kg contingency C01 (3 % of dry). Basis: rc6.1 reproduced exactly (24.137 kg) before changing anything. Headline (rc5.py, k 1.0, 6 % rating, M1.05, 8 km, flame 0.85 / wall 0.99 / efficiency 0.92; policy / audited):

| Case | MTOW P50 kg (lb) | P(<=25 kg) | Joint ex-fuel | Per attempt incl. fuel (x0.80) |
|---|---|---|---|---|
| rc6.1 | 25.18 / 24.57 (55.5 / 54.2) | 43 / 70 % | 33 / 54 % | 27 / 43 % |
| **rc7** | 24.38 / 23.76 (53.7 / 52.4) | 71 / 91 % | 55 / 71 % | 44 / 57 % |
| rc7 if engine group is 0.305 kg heavier (GL weight 5.305 kg) | | 61 / 86 % | 47 / 66 % | 38 / 53 % |
| rc7 if the whole 0.5 kg P01 cushion comes back | | 54 / 81 % | 42 / 63 % | 34 / 50 % |

## Booked (G23, each checked against a source)
| Row | kg | Evidence |
|---|---|---|
| P01 5.40 -> 5.00 | -0.40 | JetCat P550 PRO datasheet: weight 4,900 g incl. ECU, fuel pump, 2 solenoids, post filter, spark, EGT probe; PRO Engines 2024 table: P550-PRO-GH 4.9 kg, GL 5.305 kg (jetcat.de). Revf.py G2 booked 4.90 + 0.5 "ASSUMED". Kept +0.10 (2 %) for weighing tolerance; the P04/P05 externals are separate rows. Gate: weigh on receipt (GL would be +0.305). |
| T91 tailpipe sleeve | -0.081 | ABM-1 removes the stock 0.5 m tail pipe (credit -0.354 inside P08) and carries its own 4 mm fibre + 2 mm aerogel + 0.2 mm shield (customengine/abm CG_ITEMS.md, REPORT_ABM_R2.md). |
| H01 hot-section increment | -0.106 | Row is the P1000-era "gas pipe + Ti/IN625 skin + 4 mm blanket" re-estimate (revf.py H1/N1); module liner, shield, insulation are in P08 and the aft metal skin is now sized in the aft-skin item below. |
| Y94 pod rim caps | -0.12 | Row came from the F.2 belly pod (N3); layout L has no pod (REPORT_G2_PACKAGING.md section 5, avionics boards in the annulus, cells in the dorsal spine, +0.066 in Y96). CAD parts FUS-401..403 are DERIVED from the bill row, not drawn from geometry. |

## The +0.61 kg "shell under-booking" is the aft metal skin, and it is a design choice
CAD Z5 (Ti 0.40 mm, x 1.85-2.00 m) + Z6 (IN625 0.40 mm, x 2.00-2.57 m) weigh 1.024 kg (area 0.339 m2) against a bill that carries 0.354 kg of metal (lean2: Ti 0.4 mm x 0.148 m + IN625 0.4 mm x 0.152 m). The sizing thread's FE-proven gauges were Ti 0.30 / IN625 0.25 mm (structlight LEVERS.md), not 0.40. Screening checks (hand calculations, not FE):
- Skin temperature in flight: shield outer face 705 K (ABM R2), 5 mm gap (air 8 W/m2K + radiation about 8), external h about 430 W/m2K at M1.05, 8 km (Stanton 0.0025): skin about 300 K. Bare petals at 1,500 K, 3 mm from the skin: about 590 K quasi-steady. Ti-6Al-4V is fine to about 750 K, so IN625 is needed only for post-burn ground soak at the nozzle.
- External pressure: cylinder r 65 mm, t 0.30 mm Ti, ring spacing 0.15 m (frames at 2.15/2.30/2.45 m): p_cr about 52 kPa against 28 kPa cap x 1.5 = 42 kPa, and the real differential is far smaller because the cavity is vented.
- Thermal buckling needs a free end: the skin is fixed at x 2.00 m and free at the tail (ABM sliding rear mount), so no axial constraint.
Design: **Ti-6Al-4V 0.30 mm over x 1.85-2.45 m, IN625 0.25 mm over the last 0.12 m**: 0.395 + 0.089 = **0.484 kg (1.07 lb) against 1.024 kg drawn (-0.54 kg, -1.19 lb)**. With that, the CAD shell group is 1.11 kg after also deleting the pod rim parts (FUS-401..403, 0.153 kg) against bill shell rows 1.196 + S44 0.065 (+ S41 now 0) = 1.26 kg, so the bill is not under-booked in shells once CAD follows the gauge. **If CAD keeps 0.40 mm IN625, the bill is +0.54 kg low.** Action for the CAD thread: re-gauge Z5/Z6, delete FUS-401..403.

## Other candidates from MASS_RECON_RC61.md
| # | Result |
|---|---|
| R1 fuel calibrated | stays (flight data) |
| R2 elevon lead balance 0.088 | NOT verified: needs DLM flutter with actuator stiffness (X10 stiffness unpublished, BT-02) |
| R6 battery -15 % | rejected: pack A is P42A at 3S (37.2 Wh usable vs 29.7 Wh need), next smaller cell choice is P28A 26.0 Wh which fails |
| R7 harness | stays (BT-06 weigh) |
| R8 single hybrid thermal layer -0.15 | stays (Gate A thermocouples) |
| R9 gear d3 all-in 1.81 vs booked 1.897 | NOT booked: gear thread's d3 review added +0.018 (saddle hats, cover) and the doubler is not coupon-proven; -0.05 to -0.085 possible after the 3-coupon test |
| inlet CAD +0.24 | lip ring: CAD drew a solid 4 mm wall (0.168 kg) where T08 is a 1.0-1.2 mm CNC shell (0.040): CAD to thin it, bill stays. Duct: CAD 0.24 against bill 0.132 because MR1 (duct and tank as one shell, -0.25 kg) is not yet drawn: risk +0.11 kg stays open |
| gear CAD +0.29 | parts drawn are lower bound; bill 1.897 vs gear thread 1.81: no change |
Checked and found NOT to be double counts: Y90 + A1 (engine pack, A1 is the F.2 row correction, avionics thread bills 0.224 + 0.486), down fins (already netted in S40 via G10).

## Authoritative outer skin: the CAD part-set skin (skin_G2_long.json)
Reasons: ABM-1 fits it by construction (zero margin at x 2.05-2.30 m), the gear pivot, tank volume (6.87 L), interference checks and fuel CG were all done on it; the CFD OML (study2 long) is +7 mm thinner at x 1.5-1.8 m and 11-23 mm fatter at x 2.2-2.4 m, i.e. the CFD tail is not buildable around the module as drawn (it is bigger, so its drag is more likely conservative aft, less so at the engine bay).
Must be rerun on the CAD skin: (1) jet-on dash drag at M1.05, 8 km (booked 409-510 N, rc5 basis) including gear_d3b; (2) low-speed neutral point (core 1.544 m, d3 1.556 m) because the engine bay is 7 mm larger forward; (3) nothing for the tank or gear (already on the CAD skin); (4) CAD re-gauges the aft skin. Until (1) lands the dash numbers carry the old CFD basis.

## Still open (not mine to close here)
CG window W1/W2 waits for six-DOF landing runs at CG 1.573/1.581/1.594 m; gear_d3/d3b dash drag; wheel-well coupon result. Joint figures above exclude them.

## Update 23:15Z (supersedes the headline table and the skin section above where they differ)
1. **Correction, S41 restored (+0.05 kg).** CAD (PR #96 d1eaf5b) found that skin_G2_long.json equals the study2 long OML the CFD used (the mismatch was a stale G.0 read), so no baseline drag or neutral-point rerun is needed, but that skin does NOT contain the ABM-1 tail growth (+18.4 mm radius for the 127 mm module). My S41 deletion assumed it did. Mass: the growth is about 0.035 m2 of 0.30 mm Ti = 0.046 kg, so the 0.05 placeholder stands; G23 now books -0.707 kg (not -0.757). Drag: the CFD basis (rc4 205-213 N pressure on this skin, rc5 409 N booked) has no tail growth, and rc4 listed "tail +3 to +10 N" as outside the CFD; carry +10 N (LEVER_TRACKER GX2, about -8 dash points at the old margin) until the drag-cut CFD runs the grown tail. rc7 headline uses k 1.025 (409 + 10 N).
2. **CG window: baseline, no W1/W2.** Six-DOF (l8rgy8 6e69058): landing 22/24 inside limits at CG 1.573, 1.581 and 1.594 m alike; takeoff works at 1.40 m with canard +15 deg and nose leg +60 mm. The wing-aft 0.06 m move (W2) buys nothing measured, so wing x_le stays 1.6745 m. Landing CG still sits 0.03-0.05 m aft of the neutral point (1.544-1.556 m): SAS critical, gate on bench BT-03 bandwidth. The 0.45 kg reserve must remain after approach (8-10/24 pass without it).
3. **Fuel load 5.15 -> 4.90 kg (-0.25 kg).** Six-DOF MC, 60 runs: 59/60 hold M1.02 for 5 s; burn P50/P90/P99 3.98/4.70/5.15 kg (all air), 3.95/4.31/4.55 kg excluding moderate turbulence (a flight limit already in the landing concept). Load = light-air P90 4.31 + 0.45 reserve = 4.76 kg usable, +3 % unusable = 4.90 kg. Tank volume stays sized for 5.4 kg. Per-attempt fuel adequacy prior 0.80 -> 0.90 (it is P90 by construction in light air; 0.95 at the old 5.15 kg load).
4. **Headline (bill 23.133 kg = 51.00 lb; policy / audited):** MTOW P50 24.15 / 23.55 kg (53.2 / 51.9 lb), P(<=25 kg) 77 / 94 %, joint ex-fuel 60 / 72 %, per attempt incl. fuel at adequacy 0.90: **54 / 65 %** (0.80 old prior: 48 / 58 %). Engine-GL sensitivity (+0.305 kg) lowers P(<=25) by about 10 points. Files: revG2/out/rc7_headline.json.
5. Open from CAD: outboard elevon servo does not fit the outboard panel (y 0.185, 1.9 mm bulge, rod through the fin slot, unproven); inlet duct MR1 not drawn (+0.11 kg risk); wheel-well doubler booked 0.075 (structure result 0.049 kg conditional on the 3-coupon test, rib move y 0.12 -> 0.15 m) leaves 0.026 kg slack, unbooked.

## Update 23:30Z: tail growth resized (supersedes item 1 above)
CAD's grown-tail OML (/mnt/project-files/cadasm/g2/oml3d/gear_d3b_cadskin_tail/): with the 127 mm ABM-1 requirement (63.5 + 0.5 + 15 gap + 0.4 skin = 79.4 mm, exit plane x 1.85 m, taper after x 2.45 m) the peak growth over skin_G2_long.json is **5.3 mm** (body 56.02 vs 55.10 L). The +18.4 mm in REPORT_ABM_R2 was measured against the G.0 boat-tail, so CAD's reading is right; ABM R3 with the 11.2 mm insulation stack (5 mm gap) needs only 1.4 mm at x 2.45 m, so 5.3 mm is a conservative bound. Booked: S41 0.05 -> **0.015 kg** (5.3 mm over about 0.3 m is 0.010 m2 of 0.30 mm Ti, 0.013 kg); tail drag +10 N -> **+3 N** (scaled by 5.3/18.4), headline k 1.003. G23 is -0.742 kg. Headline: bill **23.097 kg (50.92 lb)**; MTOW P50 24.11 / 23.50 kg (53.2 / 51.8 lb); P(<=25 kg) 78 / 94 %; joint ex-fuel 61 / 73 %; per attempt incl. fuel at adequacy 0.90: 55 / 66 %. CAD does not need to regenerate the skin for mass; the grown-tail OML is what the drag-cut CFD should use.

## Update 23:45Z: gear pivot structure booked (lever G24, PR #117 FIN_PIVOT_REPORT)
Structure thread: saddle Ti 1.5 mm feathered (about 0.045 kg per side), pedestal hat, band 1.2 x 25 mm (0.084 kg, +0.039 over the CAD 0.8 x 20), lug plates: **+0.16 kg per airframe** booked as S52; the well doubler 12-ply + rim is 0.049 kg, so S48 falls from the 0.075 planning midpoint to 0.049 (-0.026). Net **+0.134 kg**. The optional 18-ply doubler (+0.039) is NOT booked (needs the servo back-drive holding-torque bench test). Lighter pivot options I could not verify analytically (a bonded CFRP saddle would save about 0.03 kg but the saddle corner FI 0.8-1.1 is not converged), so none taken. Headline: bill **23.235 kg (51.22 lb)**; MTOW P50 24.25 / 23.66 kg (53.5 / 52.2 lb); P(<=25 kg) 75 / 93 %; joint ex-fuel 58 / 72 %; per attempt incl. fuel (adequacy 0.90) 52 / 64 %. SAS sideslip limit about 4 deg at 28 kPa, feathered saddle edge, 15 mm corner radii and the 3-coupon test remain mandatory.

## Open risk (23:55Z): gear_d3 fairing drag
Drag-cut CFD on gear_d3 at M1.05, 8 km: airframe pressure drag 290.8 N vs 215.7 N baseline, i.e. +75 N against the 0 N booked (rc7 books tail +3 N only). d3c (5:1 or longer ramps) is being made; baseline NOT rebooked until it lands. Sensitivity (6 % rating, mid Reynolds, policy / audited joint ex-fuel): +0 N 100 % dash, 58/72 %; +20 N 100 %, 58/71 %; +40 N 98 %, 57/70 %; +75 N 89 %, 51/63 % (full Reynolds 81 %, 47/58 %); R-lite 8 % at +75 N 98 %, 58/71 %. Fuel burn at higher drag is not modelled (six-DOF to run). Target d3c <= +40 N; reopen variant c only if d3c stays above about +75 N.

## Update 00:05Z: rudders deleted, canard servo count kept (lever G25)
Six-DOF (rc6_yaw.json, rc6_canfail.json): 235 mm straight fin, CG 1.55 m, open-loop dutch-roll damping 0.077 at dash, 0.045 on approach, 0.051 at M0.65; elevon-differential yaw damper 0.10 at dash and 0.05-0.06 on approach/climb; rudders (30 % chord) would give 0.63 / 0.5. The 22/24 landing with 10 m/s crosswind already used the elevon-only damper. Decision (provisional, mine): **delete the two rudder servos and the fin-root blister** (-0.080 kg; avoids the +20-26 N screening blister drag that was never booked), keep fixed fins. Risk: approach damping is only 0.05-0.06, so the yaw damper gain and elevon yaw authority become a gate (BT-03 bandwidth, first flights at crosswind <= 5 m/s as already set for the gear). Rudders return only if flight test shows damping below the SAS threshold. **One X10 per canard panel stays** (R3 dual servo +0.060 not booked): elevon-only pitch lands 22/24 after a canard jam if nz feedback is cut to about 30 %, which requires jam detection and reconfiguration in the flight code (new software requirement). Headline: bill **23.153 kg (51.04 lb)**; MTOW P50 24.16 / 23.56 kg (53.3 / 51.9 lb); P(<=25 kg) 77 / 93 %; joint ex-fuel 60 / 72 %; per attempt incl. fuel (adequacy 0.90) 54 / 65 %. Gear fairing drag remains an open risk (previous section).
