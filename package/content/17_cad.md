---
id: cad
num: 17
title: CAD assembly and drawing set
group: Program
status: draft
basis: mixed
blurb: Parametric CAD generated from the master geometry file; 96-sheet drawing set, STEP exports, mass reconciliation and interference check. What is modelled, what is not.
links: [config, manufacturing, mass]
---
::key Rev G.2 rc8 part set (CAD thread, draft PR 138, 2026-12-23) | gear switched to d3h6; 202 parts in the interference pass, 895 pairs tested, 213 interfering pairs (REPORT_RC8_PART_SET.md section 7); gear sheets D-RC8-GEAR-01, D-RC8-SHELL-01 and -02
::key CAD bill, rc8 part set against booked bill | 23.209 kg (51.17 lb, CAD rod stack) against {{rc5.bill_c01}} booked; the CAD bill table still carries rc6 inputs
::key Drawing sheets, rc6 part set (G2E, base for the non-gear groups) | 141 sheets, 170 parts (cadasm/g2/part_set/drawing_index.json, model.json)
::key CAD-modelled mass, rc6 G.2 part set | {{j:pf:cadasm/g2/part_set/model.json#mass.cad_modelled_kg|kg|2}} against {{j:pf:cadasm/g2/part_set/model.json#mass.bom_modelled_kg|kg|2}} in the bill for the same groups
::key CAD plus undrawn bill rows, rc6 G.2 part set | {{j:pf:cadasm/g2/part_set/model.json#mass.cad_plus_unmod_kg|kg|2}} at x {{j:pf:cadasm/g2/part_set/model.json#mass.cad_plus_unmod_x|m|3}} against bill dry {{j:pf:cadasm/g2/part_set/model.json#mass.bom_dry_kg|kg|2}} (rc6, before G22/G23)
::key Drawing sheets, Rev F.1 baseline (history) | 96 (D-000 to D-2xx, workstream index)
::key CAD-modelled mass, Rev F.1 (history) | {{j:cad:cadasm/out/model.json#mass.cad_modelled_kg|kg|2}}
::key CAD plus unmodelled rows, Rev F.1 (history) | {{j:cad:cadasm/out/model.json#mass.cad_plus_unmod_kg|kg|2}} against bill dry {{j:cad:cadasm/out/model.json#mass.bom_dry_kg|kg|2}}
::status Revision map of the CAD (Rev G.2 rc8 baseline). The rc8 CAD thread (draft PR 138) switched the G.2 part set to the d3h6 wing-root gear: hardware as solids, a 1.4 mm sandwich fairing shell, a full interference pass over 202 parts (213 of 895 pairs interfere, 83 involve the gear) and three new gear sheets, and it corrected four defects of the rc6 set (17.0b). The rest of the part set is still the rc6 build (G2E, 170 parts, 141 sheets, built on the CAD skin <code>skin_G2_long.json</code>, 17.0a) and keeps its open revisions (aft skin gauge, pod parts FUS-401 to FUS-403 to delete, elevon servo bay, chute hatch, ABM-1 as an envelope only). CAD masses are lower bounds and are not the bill: the booked bill is {{rc5.bill_c01}} incl. C01 ({{g2c.bill}} ex-C01); the CAD bill of 23.209 kg still carries rc6-era inputs and is not reconciled. The low-speed CFD is final and the landing is recovered by flight code (elevon reflex R5), so the fairing shape is not forced to change; the wheel-down shape and the hardware clearances can still change it. The Rev G.0 set (111 sheets, 139 parts), the Rev G.2 rc2c packaging study (17.0) and the 96-sheet, 123-part Rev F.1 model (17.2 onward, commit a8513e1) are kept as labelled history. Nobody has visually reviewed every sheet or opened the STEP files in a second CAD system; treat the drawings as a geometry and mass-consistency tool, not as a release package.

## 17.0b Rev G.2 rc8: the d3h6 gear part set

Source: <code>cadasm/g2/part_set_rc8/REPORT_RC8_PART_SET.md</code> (draft PR 138, branch on the PR 133 gear-fit work, 2026-12-23), with the structure ruling of PR #124 and the booking of <code>docs/revG/REV_G2_RC8_GEAR.md</code>; hand-typed, no new model. Rebuild is a 35 min run of <code>cadasm.build</code> plus the rc8 shell step (report section 8). The CAD uses the d3h6 outer surface (CFD +{{rc8.gear_drag_cfd}} on the true skin, booked +{{rc8.gear_drag_book}}, section 11C.2); switching to the h6b shape is one environment variable and a rebuild. The h6 STL was not watertight (knife-edge end at x 2.310 m) and was repaired in the CAD tool with no volume change.

**What the rc8 set contains.**

| Item | Rev G.2 rc8 part set |
|---|---|
| Fairing | d3h6 teardrop as a 1.4 mm sandwich shell (0.51 kg/m², 591 cm² per side), wheel door 66 × 66 mm and leg-slot door cut from it, 5 ribs per side at x 1.50, 1.70, 1.90, 2.10 and 2.24 m (0.5 mm, cut around the stowed hardware), 8 mm bonded flange; parts GER-511/512, 521 to 525, 531/532, 541/542 |
| Gear hardware as solids | tube MG-101 16 × 1.5 mm (13 mm bore), 10 mm Ti-6Al-4V rod MG-102, gland insert MG-111, strut MG-106 8 × 1 mm hollow, pedestal MG-119 (1 mm Ti U-channel, R3 lug bosses 3 mm) with saddle MG-110, 4 mm pin MG-118, fork-slotted knuckle MG-103, housing MG-105, doublers MG-114 to MG-117 |
| Pivot axis | 7 mm over the skin (structure ruling; d3h6 was drawn at 7 mm and structure had used 8 mm) |
| Checks run | fit of the real solids to the shell (17.0c), swing sweep (minimum swept clearance to the body 16.2 mm, rc6 at 8 mm: 16.9 mm), interference pass, mass against booking, drawings, COTS register |
| Retired | MG-108 and MG-109 (replaced by the shell parts) |

*TBL 17.0d Rev G.2 rc8 gear part set.*

**Errors in the rc6 set found and fixed.** (1) The left-hand moving gear parts were never stowed: the mirrored step files were rotated about the right-hand axis, so GER-101L to 113L sat 0.21 to 0.47 m below the airframe; the left side is now a y-mirror of the posed right part. (2) The hub knuckle fold (19.3°) was not applied, so the stowed wheel was tilted; the axle is now vertical as the fit check assumes. (3) The doubler MG-114 lay inside the FUS-104 skin sandwich (10 cm³ overlap) and was moved inboard of the 1.48 mm skin. (4) The wheel pocket in the wing foam stopped 4 mm below the wheel top; it is now 8 mm deep. Any drawing set made before rc8 carries these errors on the gear.

## 17.0c Rev G.2 rc8: gear fit, mass and interference

**Fit of the stowed hardware to the shell inner surface** (target at least 1.0 mm; the 1.4 mm sandwich takes part of the 2.4 mm margin to the outer surface): tube 1.06, bushings 1.55, hub, pawl, stop, rod and gland at least 3.3, wheel 0.89, strut 0.93, pedestal 0.58 (before the R3 lug fix the lugs were 0.4 mm into the wall), housing 0.35 mm. Four items are under the 1.0 mm rule (wheel, strut, pedestal, housing): they are inside the shell, so this is a build-tolerance risk, not a drag number. The saddle MG-110 and band MG-115 lie outside the teardrop (saddle up to 31 mm beyond, 0.3 to 1.5 mm proud) and no CFD has seen them; the band ring is booked at +2 N. The tube is 0.03 mm above the OML at its closest point (x 1.752 m), so it needs no skin slot but has no margin; the strut MG-106 is 0.46 mm below the OML at its pivot end (x 1.744 m) and needs 0.5 mm relief, and the guide bushing MG-116 is 0.8 mm above.

::open LESSON recorded by the project: get a gear fit check on the real solids before a fairing drag number is reported as a solution. The earlier gear_c and d3g shapes did not enclose the hardware and their drag figures were lower bounds; net-body CFD also overstates gear deltas against the true skin.

**Ruling conditions carried to drawing D-RC8-GEAR-01** (structure PR #124 section 9; notes, not modelled solids): R3 lugs on a 4 mm pin with 3 mm ears, hole position and radius held to ±0.1 mm, a 1.0 kN lug pull proof, a bonded 0.2 mm PTFE or Kapton wear strip 20 mm wide along the stowed path (+0.003 kg, not in the CAD sum), uplock preload and a hard-anodised 7075 tube.

**Mass against the booking** (kg, per REPORT_RC8_PART_SET.md section 6 and REV_G2_RC8_GEAR.md). Fairing shell package for the pair: shell 0.0603, doors 0.0110, ribs 0.0035, flange 0.0178 = 0.0927, plus clips 0.010 = 0.103 against 0.108 booked (−0.005). Tube 0.0509 against 0.051 booked. Rod: the CAD stack is 158 mm and 0.0548 against 0.026 booked, +0.029 per leg; the gear thread booked +0.029 and the rc8 bill moved to {{rc5.bill_c01}}. A hollow rod (−0.034 kg) stays unbooked upside. The strut tube alone is 0.013 against 0.040 booked, because clevis ends are not modelled; the bill is unchanged. If the CAD rod length were taken at face value without the booking the CAD bill is 23.209 kg. CAD cannot reproduce the booked bill: its bill table is the rc6 input (<code>params/ssrc1_revG2E.json</code>, 23.987 kg total), and the rc7 and rc8 levers are booked outside the CAD. On the CAD basis the gear group (58 GER parts, including chute, nose gear and fairing shells) is 1.530 kg against 1.161 kg in the rc6 bill gear lines, the CAD-modelled total is 12.508 kg, and CAD plus unmodelled bill items is 15.774 kg dry. The rc8 bill of {{rc5.bill_c01}} (revf.py, SSRC_REV=G2H) stays authoritative.

**Interference pass.** 213 interfering pairs of 895 tested (rc6 set: 236 of 920); 83 involve gear (106 before, many from the unstowed left side). New: the doubler MG-114 against the engine blanket PRP-111, 5.65 cm³ per side, because the doubler now sits inboard of the skin and leaves 0.4 mm of the 1.9 mm blanket gap; 6 plies are 0.84 mm, so a local 1 mm aerogel relief under the 100 × 80 mm doubler is needed (hot zone, to be checked). Inherited or by design: the clip MG-112 against MG-102/116 (6.5 cm³, placeholder envelopes), the bushing MG-116 against MG-101/111 (solid envelope cylinders), wheel against ribs WNG-131/231 (1.0 cm³ each, rib notch at y 0.12 m needs checking against the flat wheel), GER-117 against RHT-141 (0.9 cm³), chute pack against the inlet duct (0.5 cm³) and band against skin (1.6 cm³, bonded).

**Open in the rc8 part set** (REPORT_RC8_PART_SET.md section 5). The shell STEP is a sewn faceted mesh (12k faces), not a lofted surface; a lofted STEP of the final shape is owed, and the shape is not final until the wheel-down check and the clearance items are done. Hatch panels FUS-202/203 (x 1.50 to 1.78 m, y 79 to 98 mm) sit on the pivot saddle and doubler region and must move or be notched. The clip-on 3:1 leg fairing MG-112 (54 × 18 mm) cannot ride on the tube inside the shell and is a placeholder. Strut line of action, body anchor and fold, the pedestal wall shape, and the wheel-door and slot-door hinge and release are ASSUMED. Drawing text still carries Rev E strings in places (flagged on D-001), and IBM Plex is not installed.

## 17.0a Rev G.2 rc6 part set (carried into rc7 and rc8): what it shows and what is still being revised

**What exists.** The CAD thread built the Rev G.2 rc6 part set on 2026-12-22 (<code>SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json python3 -m cadasm.build</code>, about 14 min including interference; <code>python3 -m cadasm.redraw</code> rebuilds the sheets only; inputs <code>params/ssrc1_revG2E.json</code>, the 2.57 m body, the study2 growth skin and the gear_d3 parts). Source: <code>cadasm/g2/REPORT_G2_PART_SET.md</code> (PR #96 branch), copied with the STEP files, <code>model.json</code>, <code>cots_register.csv</code> and the bookmarked PDF to <code>/mnt/project-files/cadasm/g2/part_set/</code>. Counts from <code>model.json</code> and <code>drawing_index.json</code>: **170 parts** (FUS 15, WNG 48, CAN 6, FIN 8, INL 6, PRP 14, FUL 9, GER 42, AVN 22; 88 DEFINED, 50 DERIVED, 32 ENVELOPE), **141 sheets**, {{j:pf:cadasm/g2/part_set/model.json#pairs_tested|x|0}} pairs tested. The report says the PDF file name is unchanged from the F.2 tooling (<code>SSRC1_RevE_Drawing_Set.pdf</code>, content G.2; the copy in the project files is named <code>SSRC1_RevG2_Drawing_Set.pdf</code>), and the sheet fonts are DejaVu, not IBM Plex.

::fig pf:cadasm/g2/part_set/SSRC1_RevG2_Drawing_Set.pdf | Rev G.2 drawing set (141 sheets), index sheet D-000. The set is the rc6 CAD build and is being revised; it replaces the G.0 set as the CAD reference. | Source: cadasm/g2/part_set/SSRC1_RevG2_Drawing_Set.pdf (REPORT_G2_PART_SET.md, PR #96)
::fig pf:cadasm/g2/part_set/drawings/D-001.pdf | Rev G.2 sheet D-001, general arrangement. | Source: cadasm/g2/part_set/drawings/D-001.pdf (PR #96)
::fig pf:cadasm/g2/part_set/drawings/D-003.pdf | Rev G.2 sheet D-003, inboard profile (layout L: boards in the annulus, ten cells in the dorsal spine, tank, engine, ABM-1 module). | Source: cadasm/g2/part_set/drawings/D-003.pdf (PR #96)
::fig pf:cadasm/g2/part_set/drawings/D-130.pdf | Rev G.2 sheet D-130, propulsion installation and hot section. | Source: cadasm/g2/part_set/drawings/D-130.pdf (PR #96)
::fig pf:cadasm/g2/part_set/drawings/D-180.pdf | Rev G.2 sheet D-180, landing gear assembly. | Source: cadasm/g2/part_set/drawings/D-180.pdf (PR #96)

**What changed against G.0 (CAD report, rc6 list).**

| Item | Rev G.2 part set | Rev G.0 set |
|---|---|---|
| Main gear | rc6: wing-root gear_d3, 17 mechanism parts per side, 12.3 mm root bulge and leg cover (GER-511/512); **replaced in rc8 by d3h6 (17.0b)** | side fairings, F.2-class legs |
| Nose gear | leg +60 mm, nose pocket and door to x 0.765 m (door 320 × 56 mm) | G.0 pocket |
| Fins | 235 mm straight up fins (zero LE sweep, same 0.0327 m² area), down fins deleted, rudders split off (FIN-x03/x04, aft 32 %), aft-only 16-ply patch under each root from y 0.15 m (WNG-511/521) | four tip fins |
| Elevon servos | KST X10 Pro (30 × 10 × 33.5 mm) at x 2.20 m behind the 62 % spar, foil heat shield, foam pockets | HV70 class |
| Avionics | layout L: six flat boards in the annulus x 0.26 to 0.43 m (at least 14.8 mm to the skin), ten 21700 cells end to end in a 28 mm dorsal spine, spine fairing, FPV blister, VTX | pod options |
| Chute | option A: 70 × 18 × 220 mm flat pack at x 1.04 to 1.26 m, 9.8 mm proud blister, Ti tail hardpoint | canister at x 2.05 to 2.30 m (does not fit) |
| Fuel bags | re-cut for the G.2 tank (x 0.08 m to face minus 0.08 m, 2.0 mm outer wall): geometric 8.39 L, 7.89 L after board, cell, pocket and nose-bay cuts; **full-bag centroid x 0.669 m** (job-c model 0.69 m) | 6.9 L needed, swell |
| Reheat module | ABM-1 (RHT-101 to RHT-142) from the G.0 builder placed from the engine exit plane (tail gap 0.72 m), P550 envelope | same builder |

*TBL 17.0a Rev G.2 part set against the G.0 set (hand-typed from REPORT_G2_PART_SET.md).*

::fig pf:cadasm/g2/oml3d/gear_d3/gear_d3_fig1.png | Gear d3 wing-root main gear: pivot, leg, skew axis and stowed wheel in the wing root (gear CAD sheet, cadasm/g2/oml3d/gear_d3). | Source: cadasm/g2/oml3d/gear_d3/gear_d3_fig1.png (REPORT_GEAR_D3.md, PR #96)

**Gear d3 (rc6 set, history for the gear; the rc8 gear in 17.0b to 17.0c supersedes its leg, pivot standoff and fairing, while the kinematics and well geometry carry over).** (1) *Geometry* (REPORT_GEAR_D3.md): pivot (1.740, 0.082, −0.036) m, leg 0.348 m raked forward 0.07 m, axle x 1.67 m, track 0.47 m, stowed wheel 50 × 20 mm flat at (2.085, 0.115) m, swept clearance to the body 11.3 mm, exposed frontal of the two fairings 19.8 cm² (d2 13.9 cm²); mechanism 0.409 kg per side excluding the 0.045 kg belt band, parametric parts only. (2) *Pivot against the engine casing* (REPORT_PIVOT.md, round 2): at x 1.74 m only 1.9 mm separated the pivot from the blanket outer radius (87.6 mm) and 10.6 cm³ of strut, saddle, doubler and drive housing overlapped the casing; the chosen pivot x 1.74 m with an 8 mm standoff (P = 1.7400, 0.0893, −0.0390 m) gives 0.00 cm³ overlap, hub fold 19.3° and swept clearance 16.9 mm, at about +0.008 kg per pair for the saddle hats and about +0.01 kg for the cover; the model gear_d3b (leg cover 17.7 mm) was the CFD handoff then. The rc6 build had not yet taken this pivot; the rc8 set uses a 7 mm axis over the skin (17.0b). (3) *Rib 1 and the wheel well* (REPORT_RIB_WELL.md): the 56 mm round well at x 2.085 m, y ±0.115 m straddles the wing/body junction; the CAD notches the root rib WNG-131/231 and the hinge rib WNG-132/232 and cuts a round hole in the lower skin WNG-111/211 and a pocket in the foam WNG-141/241 (a square hole clips the 30 % spar web by 0.147 cm³; the round one clears it by 2.3 mm). The structure thread's well FE (section 9.0a) recommends moving rib 1 to y 0.15 m or notching it; the CAD thread says the root rib is the wing end closure and cannot move, so the notch stays the default: **not agreed**.

**Interference status (228 overlaps; 34 at or above 1 cm³ outside the gear mechanism, the rest intended nesting).** Open real conflicts (REPORT_G2_PART_SET.md): (1) gear pivot ring against the hot engine (rc8 set: pivot standoff taken, doubler against blanket remains, 17.0c); (2) stowed wheel MG-104 and knuckle MG-103 against wing foam and rib 1 (5.9, 1.3, 1.4 cm³, addressed by the notch and pocket in the later CAD run); (3) FPV blister moved from x 1.10 to 0.99 m to clear the chute pack and VTX to x 0.955 m, so the harness lengths and camera view change (avionics thread to accept, 14.0a); (4) chute pack pierces shell Z3/Z4 (20.6 and 2.8 cm³) and needs a hatch cut-out not yet drawn; (5) nose-gear retract unit against the belly door 3.2 cm³ and strut against wheel 2.0 cm³ (ER-150 size assumed); (6) the outboard elevon servo does not fit the outboard panel (y 0.185 m, 1.9 mm bulge, rod through the fin slot, unproven; REV_G2_RC7.md item 5) and needs a fixed servo bay and panel cut-out. Intended nesting includes cells protruding into the spine, boards overlapping the 0.4 mm skin shells by under 7 cm³, and the chute pack sinking 85 cm³ into the tank (the 0.13 to 0.17 L study value).

**Mass: CAD against bill, and the rc7 consequences (rc6 set; the rc8 gear mass is in 17.0c)** (MASS_RECON_RC61.md, REV_G2_RC7.md; hand-typed except the model.json totals above). CAD solids exclude adhesive, bonding, potting, cut-outs, paint and fittings, so each CAD part is a lower bound (typically +10 to +25 % for bonded CFRP assemblies). The 1.77 kg gap (CAD 13.25 kg against bill 15.02 kg for the same groups) is mostly 1.4 kg of real undrawn module items and allowances; the groups that read **bill under-booked** are fuselage shells (CAD 1.804 against bill 1.196 kg, +0.608), inlet lip, liner and stiffeners (0.408 against 0.172, +0.236) and gear (1.450 against 1.161, +0.289).

| rc7 CAD action | Effect |
|---|---|
| Re-gauge aft metal skin Z5/Z6: Ti-6Al-4V 0.30 mm over x 1.85 to 2.45 m plus IN625 0.25 mm over the last 0.12 m (drawn Ti 0.40 mm at x 1.85 to 2.00 m and IN625 0.40 mm at x 2.00 to 2.57 m, 1.024 kg, area 0.339 m²) | 0.484 kg designed against 1.024 kg drawn (−0.54 kg); **if CAD keeps 0.40 mm IN625 the bill is 0.54 kg low** |
| Delete the pod rim parts FUS-401 to FUS-403 (0.153 kg, derived from bill row Y94, not geometry; layout L has no pod) | CAD shell group falls to 1.11 kg against bill shell rows 1.196 + S44 0.065 (+ S41 0.05) |
| Thin the inlet lip ring (CAD solid 4 mm wall 0.168 kg against the T08 1.0 to 1.2 mm CNC shell 0.040 kg) | bill stays; CAD to follow |
| Draw MR1 (duct and tank as one shell, −0.25 kg): duct CAD 0.24 kg against bill 0.132 kg | not drawn; risk +0.11 kg stays open |
| Gear (rc6 set): CAD 1.450 kg is a lower bound; bill 1.897 kg (the 1.90 kg gear and chute booking, {{g2c.gear_chute}}, rc7 d3 basis) | rc8 gear group in CAD is 1.530 kg (17.0c); the rc8 lever G26 adds +0.025 kg to the bill; −0.05 to −0.085 kg possible after the 3-coupon test |

*TBL 17.0b CAD actions behind the rc7 mass recovery.*

**Authoritative outer skin.** rc7 adopts the CAD part-set skin <code>skin_G2_long.json</code>: ABM-1 fits it by construction (zero margin at x 2.05 to 2.30 m), and the gear pivot, tank volume (6.87 L usable in the packaging study), interference checks and fuel CG were all done on it. CAD found (PR #96 d1eaf5b) that it equals the study2 long OML the CFD used; the earlier "7 to 23 mm mismatch" was a stale G.0 read and is withdrawn. What it lacks is the **ABM-1 tail growth (+18.4 mm radius for the 127 mm module)**: roughly 0.035 m² of 0.30 mm Ti = 0.046 kg (the S41 0.05 kg placeholder stands), and a drag the CFD never saw: the booked dash drag of {{rc5.drag8}} at 8 km (rc5 CFD basis, unchanged in rc8; the d3h6 fairing is booked separately at +{{rc8.gear_drag_book}}, section 11C.2, rc8 doc typed) carries a +10 N tail allowance until the drag-cut CFD runs the grown tail (grown tail CFD still open). Source conflict: the packaging report (2.57 m, skin 75.6 mm over x 2.1 to 2.3 m, ABM-1 blanketed 75.2 mm, margin 0.4 to 1.6 mm) and the later finding that the module needs a larger tail than the skin has are both in the record; the safe reading is that the CAD skin is the build reference and the tail must be regrown.

::fig pf:cadasm/g2/figs/fig2_sections.png | Radial stack at selected stations of the G.2 skin (duct, tank annulus, boards, cells, skin). | Source: cadasm/g2/figs/fig2_sections.png (REPORT_G2_PACKAGING.md, PR #96)
::fig pf:cadasm/g2/figs/fig5_growth.png | Shell growth over the frozen master skin for the long and forward variants. | Source: cadasm/g2/figs/fig5_growth.png (REPORT_G2_PACKAGING.md, PR #96)

**Still being revised (owner: CAD thread, with structure, gear and avionics).** (1) Aft skin gauge and deletion of FUS-401 to FUS-403; (2) ABM-1 tail growth in the skin and a rerun of the jet-on dash drag with it; (3) done in the rc8 gear set (17.0b), not in the other groups; (4) rib notch against the structure thread's rib move; the well doubler MG-117 drawn square 110 × 120 mm with a 56 × 56 mm hole must become a 56 mm round hole with the 24 mm rim; saddle MG-110 and doubler MG-114 footprints to 100 × 80 mm (WELL_FE_REPORT.md); (5) outboard elevon servo bay; (6) chute hatch part; (7) canopy not modelled; servo, board and cell sizes ASSUMED; (8) the skin is the study2 axisymmetric growth, not a lofted surface; OpenVSP not regenerated; (9) sheets not reviewed visually beyond a spot check; gear sheets D-G2-GEAR-01/02/03 are a separate set (cadasm/g2/oml3d/gear_d3).

## 17.0 Rev G.2 rc2c: what exists in CAD and what does not (history; the part set of 17.0a supersedes its drawing-set statements)

**State at rc2c, kept as history (the rc6 part set in 17.0a has since been built).** The complete drawing set at that time was **Rev G.0** (<code>SSRC1_RevG0_Drawing_Set.pdf</code>, 111 sheets, 2026-12-22, build <code>SSRC_REV=G python3 -m cadasm.build</code>, 139 parts, params hash 227f3bd6bd211145; the index sheet D-000 still prints "params file params/ssrc1_revE.json", a labelling error to fix). **No Rev G.2 drawing set existed then.** Rev G.2 geometry existed only as a **packaging and fit study** (<code>cadasm/g2/REPORT_G2_PACKAGING.md</code>, draft PR #96, 2026-12-22): an axisymmetric parametric outer mould line, OCC solids for interference, and a Ward/Hayes area-rule screen. Its one partial full-model run (<code>SSRC_REV=G2 SSRC_SKIN=cadasm/g2/skin_G2_long.json python3 -m cadasm.build</code>, 133 parts, 73 s) is a skin swap only: the engine part is still the P1000 (11.35 kg), avionics are F.2 pod items, gear is F.2 ER-200, there is no ABM-1, no layout L and no G.2 nose pocket; its outputs were not committed. A real G.2 part set needs a P550 plus ABM-1 engine part, layout L avionics, the G.0 gear fairings and the nose pocket in <code>cadasm/p_sys.py</code>, and OpenVSP has not been regenerated.

| Item | Rev G.2 rc2c fit study (cadasm/g2) | Rev G.0 drawing set (cadasm_g0) | Rev F.1/F.2 (17.1 to 17.6) |
|---|---|---|---|
| Fuselage length | 2.57 m (101.2 in), engine face 1.434 m, flange 1.85 m | 2.5 m, ABM-1 module ends at 2.57 m, 0.07 m past the skin | 2.5 m (8.2 ft) |
| Tail | skin 75.6 mm over x 2.1 to 2.3 m, 59.8 mm at 2.57 m; ABM-1 blanketed 75.2 mm (margin 0.4 to 1.6 mm; with the 2 mm tolerance of section 6.0, +2.0 mm) | liner needs 79 mm outer radius; −18.3 mm worst margin for ABM-1 127 mm | P1000 tail |
| Fuel volume | 6.87 L usable; frozen master skin holds 4.7 L | 6.9 L needed, +30 mm swell fits 11.2 L (swell cancelled) | 6.8 L closure |
| Shell growth | 3 to 15 mm optimised, 8.1 mm uniform equivalent (10.4 mm for engine 0.07 m forward) | no growth in the build | none |
| Max body radius | 98.6 mm (master 107.9 mm; engine bay recut to casing + 8 mm) | master | master |
| Tail-strike angle | 16.7° with mains at 1.67 m (early-rotation 8° cleared by 8.7°) | | |
| Screening wave drag at Mach 1.05, 8 km | 47.7 N (long, shaped), 52.8 N (long, uniform), 52.1 N (forward), 43.4 N (frozen master, no fuel); slender-body screen, use CFD | | |

*TBL 17.0 Rev G.2 packaging against the G.0 drawing set (hand-typed from the two CAD reports).*

**G.2 packaging findings.** (a) *Interference (OCC, 12 solids):* boards, wheels, engine casing, ABM-1 blanket, tank and duct are inside the skin with no overlap; the dorsal cells protrude 36 cm³ and the canard servos 6 cm³ as an intended spine. Layout L as drawn had two conflicts fixed in the study (boards moved to two 75° lateral sectors; cells split 6 + 4 around the canard servo section). The G.0 overlaps of the Z6 shell (19 cm³) and wing-root frame (4 cm³) are cleared because the skin is now at least 0.4 mm outside the blanket; the wing-root frame must stay outside the skin as a flange doubler. (b) *Chute:* the old canister position (x 2.05 to 2.30 m dorsal, 75 mm) does not fit (47 cm³ outside the skin in G.0). No zone gives 45 mm of radial room; the study recommends a flat pack of 70 × 18 × 220 mm sunk into the dorsal annulus at x 1.04 to 1.26 m, 9.8 mm proud, +0.22 N screening drag, costing 0.17 L of fuel (about 0.3 mm of growth), against a 38 mm blister (+1.1 N). The chute thread must confirm the pack volume and canopy path. (c) *Buried elevon servo:* the X10 fits the 10.8 mm wing root only at y 0.14 m, margin 0.8 mm, where the 40 mm clearance to the hot blanket is also met (48 mm); at y 0.12 m the clearance is 28 mm and at 0.16 m the wing is too thin. (d) *Nose gear without a pod:* a 50 × 25 mm wheel stowing at x 0.68 m needs 32 mm radial depth, 17.4 mm is available, so a ventral blister of 14.6 mm, 56 mm wide, 6.9 cm², over x 0.45 to 0.725 m. (e) *Engine-bay recut* removes up to 9 mm of master skin at x 1.45 to 1.65 m; the structure consequence (external saddle doublers) is in 9.0. (f) *CG:* shell growth and tail move the CG 0.7 mm forward; the secondary option (engine 0.07 m forward) moves it 24.8 mm (−5.7 % MAC) forward. The ABM thread's 15 mm gap_to_skin version of the tail would need 79 mm (+3.4 mm, drag unchanged within 1 N, base and boat-tail need CFD).

::fig pf:cadasm/g2/figs/fig1_profile.png | Rev G.2 fit study: fuselage profile (long variant, 2.57 m). A packaging study, not a drawing. | Source: cadasm/g2/figs/fig1_profile.png (REPORT_G2_PACKAGING.md, draft PR #96)
::fig pf:cadasm/g2/figs/fig3_area.png | Rev G.2 cross-sectional area curve by component (body net, wing, canard, spine, fins, gear blisters) for the area-rule screen. | Source: cadasm/g2/figs/fig3_area.png (REPORT_G2_PACKAGING.md, draft PR #96)
::fig pf:cadasm/g2/figs/fig4_trade.png | Rev G.2 trade of shell growth, fuel volume and screening drag. | Source: cadasm/g2/figs/fig4_trade.png (REPORT_G2_PACKAGING.md, draft PR #96)
::fig pf:customengine/abm/figG1_g2_tail.png | ABM-1 127 mm module inside the Rev G.2 tail skin (afterburner thread drawing against the G.2 long OML table). | Source: customengine/abm/figG1_g2_tail.png (PR #92)

**The Rev G.0 drawing set (17.1 to 17.6 below are F.1).** The G.0 build has {{j:pf:cadasm_g0/model.json#mass.cad_modelled_kg|kg|1}} of modelled parts ({{j:pf:cadasm_g0/model.json#mass.cad_plus_unmod_kg|kg|1}} with unmodelled rows) against the dry bill of {{j:pf:cadasm_g0/model.json#mass.bom_dry_kg|kg|1}} and a total bill of {{j:pf:cadasm_g0/model.json#mass.bom_total_kg|kg|2}} at G.0; {{j:pf:cadasm_g0/model.json#pairs_tested|x|0}} pairs were tested for interference (66 DEFINED, 43 DERIVED and 30 ENVELOPE parts, tallied from the model file). The reheat module is drawn at 1.83 kg against a 4.08 kg bill group (pump, controller, relight and mounts not drawn). The G.0 fit report finds the ABM-1 127 mm tail does not fit the G.0 skin (worst −18.3 mm at x 2.35 m) and lays out an engine 0.07 m forward option (tail held at 75.7 mm radius over x 2.00 to 2.28 m); the G.2 study resolved this by lengthening the body to 2.57 m. A workshop cannot make: Inconel 625 0.5 mm liner, diffuser and nozzle petals (job-shop laser-welded blanks), 310 SS gutter flat patterns, 0.20 mm spray-bar orifices, Ti mount rings, 0.25 to 0.4 mm aft tubes (COTS register column "process").

::fig pf:cadasm_g0/SSRC1_RevG0_Drawing_Set.pdf | Rev G.0 drawing set, sheet D-000: index and drawing tree (111 sheets; the whole set is G.0, not G.2). | Source: cadasm_g0/SSRC1_RevG0_Drawing_Set.pdf (PR #77)

**Pending for a G.2 CAD release (rc2c list, history; see 17.0a for what is still open).** (1) The G.2 part set and drawing set (done at rc6, see 17.0a); (2) ABM-1 R-lite fit: the module layout of section 6.0 (diffuser 0.15 m, burner 0.40 m, nozzle 0.17 m) is placed in the part set as RHT-101 to RHT-142 (from the G.0 builder); (3) chute pack and buried-servo kinematics; (4) 3-D OML bodies for CFD exist (<code>cadasm/g2/oml3d/long/</code>: STEP and STL for body, wing, canard, up-fins, spine, gear pocket and fairings, chute blister option A); the inlet is not cut in the body OML; fin geometry is re-seated and ASSUMED; (5) the firewall P06 outline and loads, requested by the afterburner thread.

## 17.1 Theory: how the model is built (revision-independent)

### Parametric, script-driven modelling
A parametric model stores geometry as a dependency graph of parameters, sketches and operations rather than as fixed surfaces. Changing a parameter (wing area, engine position) re-evaluates the graph and regenerates every dependent solid. This project takes the idea to its limit: the model is a Python program that reads a single JSON master file (<code>geom/ssrc_master.json</code>), which itself is generated from the params file (<code>params/ssrc1_revF.json</code>) that the aerodynamics, mass and structure workstreams share. A change to params therefore flows to every part, the assembly, the STEP files and the drawing sheets, which is the property that keeps CAD, mass bill and aero model from drifting apart. Solids are boundary-representation (B-rep) bodies built with <b>CadQuery</b> on the OpenCASCADE kernel [@CadQuery].

### Mass properties and the CG check
For a rigid assembly of <i>n</i> parts with mass <i>m<sub>i</sub></i> = ρ<sub>i</sub>V<sub>i</sub> and centroid <b>r</b><sub>i</sub>, the centre of gravity and inertia tensor about it follow from the parallel-axis theorem:

$$ \mathbf{r}_{cg} = \frac{\sum_i m_i\,\mathbf{r}_i}{\sum_i m_i}, \qquad \mathbf{I} = \sum_i\left[\mathbf{I}_i + m_i\left(\lVert\mathbf{d}_i\rVert^2\,\mathbf{E} - \mathbf{d}_i\mathbf{d}_i^T\right)\right], \quad \mathbf{d}_i = \mathbf{r}_i - \mathbf{r}_{cg} $$

The CAD computes these from solid volumes and material densities and compares each part group with the mass bill (<code>bom.py</code>); the difference <i>Δm = m<sub>CAD</sub> − m<sub>bill</sub></i> per group is the check, since a part whose solid is heavier or lighter than its bill row signals either a modelling error or an out-of-date bill. The six-DOF simulation uses the same tensor ({{j:sixdof:sixdof/vehicle_db_F.json#mass.6.Iyy|x|2}} kg m² in pitch at full fuel), so a CAD-derived inertia is the long-term source for it.

### Interference and clearance
Two solids interfere when their boolean intersection has non-zero volume, <i>V<sub>ij</sub> = vol(S<sub>i</sub> ∩ S<sub>j</sub>) > 0</i>. The check tests {{j:cad:cadasm/out/model.json#pairs_tested|int|0}} pairs. The largest single overlap is about 4×10⁻⁵ m³ (40 cm³ or 2.4 in³) and the 112 reported pairs are mostly skin-to-frame contacts and the avionics and gear envelopes; the list needs triage into designed contact versus real clash.

### Drawings
Sheets use third-angle projection [@ASMEY143]. The renderer builds hidden-line-removed views from the B-rep by projecting OpenCASCADE edges (<code>hlr.py</code>), then lays out views, title block, mass table and revision column in <code>drawings.py</code>. The STEP exports use the ISO 10303-21 clear-text format [@ISO10303].

## 17.2 Station layout and parameters (Rev F.1 baseline)

The stations that no workstream had frozen for Rev F.1 live in <code>cadasm/stations.json</code> so they can be edited without touching code: the main gear is placed at the master dash CG plus <i>x<sub>m</sub> − x<sub>cg</sub></i> = {{j:cad:cadasm/stations.json#xm_offset_from_cg|m|3}} (the gear E.6 choice of 2.08 m with CG at 1.766 m) unless an override is given, and the canard pivot sits at {{j:cad:cadasm/stations.json#canard_pivot_frac_root_chord|pct|1}} of the canard root chord. The gear station is still moving: the gear thread reports that the Rev F.2 stations differ (see section 13, mains at 1.91 to 1.93 m with a tail bumper or a 1.4× canard).

The Rev F.2 geometry that this section must follow is: wing {{f2.geom.wing_area}}, span {{f2.geom.span}}, canard {{f2.geom.canard}}, fin {{f2.geom.fin}} and CG at {{f2.geom.xcg}} (from <code>analysis/revF2_eval.json</code>).

## 17.3 What the F.1 model contains

| Group | Parts | Content |
|---|---|---|
| FUS | 13 | Fuselage shell zones, hatches, frames |
| INL | 6 | Inlet lip ring, duct liner, blow-in doors |
| PRP | 7 | Engine, hot-section tube, blankets, firewall, nozzle |
| FUL | 9 | Fuel bladders and bulkheads |
| WNG | 46 | Wing box, pivoting panels, ribs, hinge pins, elevons |
| CAN | 6 | Canard and shaft |
| FIN | 8 | Four tip fins |
| GER | 12 | Landing gear legs, wheels, ring, bays |
| AVN | 16 | Avionics, servo, power envelopes |

The counts (123 parts in total: 54 DEFINED, 42 DERIVED, 27 ENVELOPE) are tallied from <code>cadasm/out/model.json</code>. DEFINED parts have real geometry from a workstream, DERIVED parts are sized by the CAD script, and ENVELOPE parts are boxes that hold space for a COTS item (flight controller, battery, servo). The workstream hand-off still quotes 129 parts for the Rev E.6 run; the model file is the later one.

::gen prog.cad_sheets | Drawing-set census by series. | cadasm/out/drawing_index.json (PR #77)

## 17.4 Drawing set (Rev F.1 build; the G.0 set is in 17.0)

The set has a general series (D-000 index, D-001 general arrangement, D-002 three-view, D-003 inboard profile, D-004 and D-005 station cuts, D-006 mass reconciliation, D-007 gaps and interference), nine assembly sheets (D-110 fuselage structure, D-120 inlet and duct, D-130 propulsion installation, D-140 fuel, D-150 wing, D-160 canard, D-170 tip fins, D-180 landing gear, D-190 avionics) and one sheet per part from D-200 upward. Left-hand parts have no sheet (mirror of right).

::fig cad:cadasm/out/drawings/D-000.pdf | Drawing D-000 (index, first sheet of the set). | cadasm/ (PR #77)
::fig cad:cadasm/out/drawings/D-001.pdf | Drawing D-001 (general arrangement). | cadasm/ (PR #77)
::fig cad:cadasm/out/drawings/D-110.pdf | Drawing D-110 (fuselage structure assembly). | cadasm/ (PR #77)

## 17.5 Mass reconciliation (Rev F.1 build)

| Group | CAD | Bill | Difference |
|---|---|---|---|
| Fuselage shells, hatches, frames | {{j:cad:cadasm/out/model.json#mass.rows.0.cad_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.0.bom_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.0.delta_kg|kg|2}} |
| Inlet lip, liner, stiffeners | {{j:cad:cadasm/out/model.json#mass.rows.1.cad_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.1.bom_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.1.delta_kg|kg|2}} |
| Engine | {{j:cad:cadasm/out/model.json#mass.rows.3.cad_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.3.bom_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.3.delta_kg|kg|2}} |
| Hot section | {{j:cad:cadasm/out/model.json#mass.rows.5.cad_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.5.bom_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.5.delta_kg|kg|2}} |
| Wing panels, ribs, spars | {{j:cad:cadasm/out/model.json#mass.rows.7.cad_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.7.bom_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.7.delta_kg|kg|2}} |
| Tip fins | {{j:cad:cadasm/out/model.json#mass.rows.10.cad_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.10.bom_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.10.delta_kg|kg|2}} |
| Landing gear | {{j:cad:cadasm/out/model.json#mass.rows.11.cad_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.11.bom_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.11.delta_kg|kg|2}} |
| Avionics, servos, power | {{j:cad:cadasm/out/model.json#mass.rows.12.cad_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.12.bom_kg|kg|2}} | {{j:cad:cadasm/out/model.json#mass.rows.12.delta_kg|kg|2}} |

The 13 modelled groups sum to {{j:cad:cadasm/out/model.json#mass.cad_modelled_kg|kg|2}} against {{j:cad:cadasm/out/model.json#mass.bom_modelled_kg|kg|2}} in the bill for the same rows. A further {{j:cad:cadasm/out/model.json#mass.unmodelled_kg|kg|2}} of bill rows (longerons, joints, shock units, retract actuators, fasteners, hatch patches, fuel feed and hopper) have no geometry, giving {{j:cad:cadasm/out/model.json#mass.cad_plus_unmod_kg|kg|2}} against the dry bill of {{j:cad:cadasm/out/model.json#mass.bom_dry_kg|kg|2}} in that file. Two groups are worth reading: the CAD canard and tip fins are far lighter than their bill rows probably because the model carries only skin and core while the bill includes fittings and shafts (not checked), and the avionics envelopes are boxes, not hardware. This CAD file's bill totals {{j:cad:cadasm/out/model.json#mass.bom_total_kg|kg|2}} at takeoff, which is not the Rev F.2 bill of {{f2.mass.total}}: the CAD was run before the Rev F.2 mass freeze.

## 17.6 What is unverified (F.1 build)

::open CAD baseline is Rev F.1; Rev F.2 changes (canard toward 0.068 m², 0.4 m² chute, tank, gear stations at 1.91 to 1.93 m) are not in the geometry. Re-run `python3 -m cadasm.build` after the params freeze (about 6 min).
::open Visual review of the 96 sheets is incomplete: layout and label overlap on D-001, D-003, D-004 and D-005 and the part-sheet scale on D-2xx are unchecked, and the fonts are DejaVu, not IBM Plex.
::open Interference list (112 pairs of tiny volume) is not triaged into designed contacts versus real clashes; the largest are avionics and gear envelopes.
::open No geometry for wing root bolts and lugs, joints, hatch hardware, longerons, fuel hopper and feed line, shock units and retract actuators (2.33 kg of the bill, unmodelled list above).
::open FreeCAD and OpenVSP files are not verified: no OpenVSP binary was available to regenerate the VSP model from the master, and STEP files have not been opened in an independent CAD system.
::open Gear positions follow the gear thread's E.6 choice plus a fixed offset; they are not re-derived for F.2.
