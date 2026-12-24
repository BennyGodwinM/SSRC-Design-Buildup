---
id: structures
num: 9
title: Structures, joints and FEA
group: Structures
status: draft
basis: mixed
blurb: Load cases and V-n, beam, shell and laminate theory, wing, canard, fuselage and tip-fin checks, joints, margins of safety with Monte-Carlo, weight levers.
chapters: [structures_wing, fuselage_structure, joints_fittings, canard, fin, fin_baseline, fin_tips]
links: [mass, aeroelastics, manufacturing]
reqs: [R4, R7]
---
::key Fuselage structure (bill) | {{j:base:analysis/revF2_budget.json#groups.2.kg|kg|2}}
::key Wing, canard, tip fins (bill) | {{j:base:analysis/revF2_budget.json#groups.3.kg|kg|2}}
::key Governing wing margin (tip-fin root, FE) | {{j:struct:structlight/out/wing_trials_F1.json#1.MS_fin_min|x|2}}
::key P(governing MS < 0), design basis | {{j:struct:structlight/out/mc_sens.json#S1_xi034.mc.P_MS_lt_0|pct|0}}
::status Rev G.2 rc8 structure basis is in 9.0a. The main gear stays at the wing root under the d3h6 teardrop fairing (belly stowage is dropped); the leg is a 7075-T6 round tube 16 × 1.5 mm with a 10 mm Ti-6Al-4V rod, the down-lock strut MG-106 carries about 830 N lateral and the pedestal MG-110 is 50 × 50 × 8 mm (structure PR #124). The wing-root wheel well is converged by shell FE (12-ply doubler plus rim, MS +0.18 on the servo-stall case, **conditional on a 3-coupon test**), the up fin is 235 mm straight with an aft-only 16-ply patch, the pivot saddle footprint is at least 100 × 80 mm, and the aft metal skin is Ti-6Al-4V 0.30 mm plus IN625 0.25 mm over the last 0.12 m (0.484 kg against 1.024 kg drawn). Bill {{rc5.bill_c01}} incl. C01. **Landing loads:** the fairing lift loss does not change the structure here, and the elevon reflex adds hinge and servo load at up to 8° symmetric on approach, which is not yet checked (9.2). Open structure proofs: 830 N lateral leg proof, joint stiffness above 40 N/mm, 1.0 kN lug pull, 3-coupon well test. Sections 9.1 to 9.12 are Rev F.1/F.2 theory and results (not rerun on G.2); 9.0 is the rc2c basis kept as history; 9.13 is the Rev G.0 detail. The Rev F.1 wing passes every finite-element load case at ultimate. The governing margin is the tip-fin root patch under fin side load (FIN+LC2) at MS {{j:struct:structlight/out/wing_trials_F1.json#1.MS_fin_min|x|2}} against a knocked-down allowable; with the CFD-derived fin load carrying 20 % scatter the Monte-Carlo gives P(MS<0) = {{j:struct:structlight/out/mc_sens.json#S1_xi034.mc.P_MS_lt_0|pct|0}}, which is a statement about the design basis (knock-down 0.55 and ultimate factor 1.5 already inside the allowable), not a failure probability. The structure mass is real but unproven: finite-element reruns exist for the wing patch, the wheel well and the fuselage hot tube, everything else is a hand check, and the amateur-workshop review adds back about 0.3 kg (0.8 kg worst case). The fuselage finite-element model does not yet mesh the 8.2 ft (2.5 m) Rev F fuselage.

## 9.0a Rev G.2 rc8: structure delta (wing-root gear leg and fairing, wheel-well FE, fin, aft skin)

Sources: <code>structure_rc8/REV_G2_RC8_WINGROOT_STRUCTURE.md</code> (PR #124, structure thread, 2026-12-23; sections 1 to 9, hand checks and the PR #117 pivot FE model re-run), <code>structure_wellfe/WELL_FE_REPORT.md</code> (converged shell sub-model, CalculiX), <code>docs/revG/REV_G2_RC8_GEAR.md</code> (16:00Z rebooking), <code>REV_G2_RC6.md</code> and <code>REV_G2_RC7.md</code>, <code>MASS_RECON_RC61.md</code>, <code>BUILD_STRUCTURE.md</code> 10.14 to 10.17, and the CAD part set (PR 138, section 11C.5). All values in 9.0a are hand-typed from those files (no JSON), except the bill. Bill {{rc5.bill_c01}} incl. C01; MTOW P50 {{mass.mc_p50}} policy / {{g2c.aud.p50}} audited; P(≤ 25 kg) {{mass.p_le25}} / {{g2c.aud.p_le25}}. The structure PR #124 report was written on the d3h4 fairing; where the rc8 booking moved to d3h6 the later ruling (section 9 of that report, and 11C.5) is used.

**What the rc8 book carries in structure.**

| Item | rc8 | History |
|---|---|---|
| Main gear stowage | wing-root gear under the d3h6 teardrop fairing (CAD PR 133); belly stowage is dropped (mechanism and structure risk, hardpoint about 0.25 kg, no mass advantage) | rc7 carried the D3 fairing with an unmeasured drag basis and belly stowage as the fallback |
| Leg tube | 7075-T6 round tube 16 × 1.5 mm, bore 13 mm, 0.265 m, 0.051 kg per leg, MS +0.60 at the side-load case with the strut credited | 18 × 1.5 round (0.058 kg per leg) in rc7; a 24 × 15 mm machined oval bar was tried and dropped (+0.054 kg per leg, no strength use of the strong axis) |
| Rod and seal | 10 mm solid Ti-6Al-4V rod, 0.026 kg per leg, rod seal and PTFE-bronze bushing in a gland insert inside the 13 mm bore, MS +0.77 at the side case; CAD stack 0.055 kg against 0.026 booked (+0.029, lever G26) | 12 mm rod, 0.038 kg; a 12/8 hollow rod needs a 20 mm boss and is not taken |
| Down-lock strut MG-106 | 8 × 1 mm strut, carries about 830 N transverse reaction in the side case (axial about 1.2 kN at 45°, ASSUMED line of action, Pcr 3.76 kN); hard stop MG-113 and latch MG-107 hold the same 0.83 kN; needs 0.5 mm relief in the shell | strut credit was already a condition of the 18 mm baseline |
| Pivot pedestal MG-110 | hat 50 × 50 × 8 mm (fore-aft × tangential), skin FI 0.55 / 0.68 at 3 / 2 mm mesh, band MS +0.35 / +0.46, on a saddle footprint of at least 100 × 80 mm | 40 × 40 × 9.5 mm assumed in CAD fails (skin FI 1.6 to 1.9); 50 × 40 (PR #117) passes at FI 0.94 / 1.17 |
| Pivot axis and lugs | axis 7 mm over the skin; R3 lug bosses on 4 mm steel pins, boss radius 3.0 mm, 3 mm per ear; net-section MS +2.3 at the 696 N ultimate pivot resultant, edge distance only 0.75 D | axis 8 mm (0.13 mm shell clearance, ears 1.4 mm into the wall); R5 lug at 8 mm gave MS +7.2 |
| Wear and chafe | bonded 0.2 mm PTFE or Kapton strip, 20 mm wide, x 1.74 to 2.05 m (+0.003 kg); hard-anodised 7075 tube; uplock preload | none |
| Fairing shell (d3h6) | 1.4 mm sandwich (1 ply + 1 mm Rohacell 71 + 1 ply), 591 cm² per side, 5 ribs per side at a **pitch of 0.2 m (8 in) set by panel flutter** (10.5), bonded flange; 0.090 kg pair on the structure estimate | d3 shells 0.076 kg; 0.7 mm solid CFRP would be 0.19 kg |
| Wheel well | 56 mm round well in the lower skin, 12-ply doubler plus 6-ply rim, booked 0.075 kg against 0.049 kg FE, MS +0.18 (LC5), conditional on the 3-coupon test; fallback is 18 plies | belly stowage no longer a fallback |
| Tip fin | 235 mm straight up fin (same 0.0327 m²), no down fins, aft-only 16-ply patch under the fin root from y 0.15 m; failure probability 0.9 % (BUILD_STRUCTURE.md 10.14); no rudders, yaw damping is by elevon | 24-ply patch +0.104 kg plus 40-ply plug +0.12 kg (G10, G17), removed in rc6 (G21); 3.1 % at 24 plies in 9.0 |
| Pivot at x 1.74 m | Ti hat, 8 mm standoff in the WELL_FE job (7 mm in the rc8 ruling), 360° belt band 7075 (0.8 × 20 mm in WELL_FE, 1.2 × 25 mm in the PR #117 model used by the rc8 report: **source conflict, not resolved**), 10:1 ramp on the band edges (+0.003 kg) | saddle 60 × 50 mm rejected (peel, skin shear) |
| Aft metal skin | Ti-6Al-4V 0.30 mm over x 1.85 to 2.45 m plus IN625 0.25 mm over the last 0.12 m: 0.395 + 0.089 = **0.484 kg** | CAD drew Ti 0.40 mm (x 1.85 to 2.00 m) and IN625 0.40 mm (x 2.00 to 2.57 m): 1.024 kg; the bill carried 0.354 kg of metal |
| Fuselage shells (CAD against bill) | CAD 1.804 against bill 1.196 kg (+0.608) before the re-gauge; 1.11 kg after re-gauge and deleting FUS-401 to FUS-403 against bill shell rows 1.26 kg | |

*TBL 9.0a Rev G.2 rc8 structure basis.*

**Gear mass in the rc8 book.** The structure report's mass-back list (tube 16 × 1.5 and 10 mm rod −0.145 kg pair against the rc8 booking of the oval bars, thin-ply shell −0.019 kg) brings the gear to about −0.01 kg against the rc7 basis. The thin-ply shell (−0.019 kg) and a hollow Ti rod (−0.034 kg) are upside only and are not in the bill. The rc8 bill of {{rc5.bill_c01}} carries lever G26 (+0.025 kg: Ti rod CAD stack +0.029, shell package −0.005, pivot and lug changes +0.001; REV_G2_RC8_GEAR.md), not the structure report's own roll-up.

**Which design moment governs the leg (REV_G2_RC8_WINGROOT_STRUCTURE.md 7.1).** Ultimate ground loads are Fz 578 N, spin-up drag 289 N and side 257 N (side load is the friction limit, 0.44 of vertical, same limit factor), on the d3 geometry (leg 0.348 m, tyre contact 25 mm below the axle). Tube bending at the pivot if the leg were a plain cantilever:

| Case | Bending at pivot, N·m (roll / pitch) | MS 18 × 1.5 | MS 16 × 1.5 |
|---|---|---|---|
| V | 93 (86 / 37) | | |
| V + drag (level landing, spin-up) | 109 (85 / 68) | +0.41 | +0.08 |
| V + side, outboard (one wheel, drifting) | **175** (173 / 29) | −0.12 | −0.33 |
| V + drag + side outboard (bound) | 188 (172 / 76) | −0.18 | −0.37 |

*TBL 9.0b Leg moment cases, plain cantilever, 7075-T6 Ftu 520 MPa (published minimum for drawn tube; margins from the structure report).* Neither tube works as a plain cantilever under a side load, so the down-lock strut credit is a condition of the leg whatever the tube size. With the strut crediting the roll plane (pinned at the pivot about the retract axis, propped at the node 0.4 L from the axle, peak at s 209 mm) the tube moment is 68, 74 and 79 N·m for V+D, V+side and the bound, and the 16 × 1.5 margins are **+0.72, +0.60, +0.49** (18 × 1.5: +1.25, +1.10, +0.95). The assumption that the clevis pins the roll plane at the pivot, the strut line of action and the drag-plus-side combination are not proven. Rod bending (bushing 108 mm from the contact point, extended) is 33 / 53 / 57 N·m, giving 10 mm solid rod margins +1.84 / +0.77 / +0.65 (Ti 950 MPa); rod buckling under 578 N over 0.2 m free length has Pcr 13.8 kN. Gas preload of 155 N needs about 2.0 MPa (290 psi) with the 10 mm rod (127 psi booked); tube hoop stress at 2 MPa is 8.7 MPa; piston and charge valve are for the gear thread.

**Lateral stiffness (7.3 of the report, beam model, E 71 GPa tube and 114 GPa rod, prop at 0.6 L).** Axle stiffness against the service requirement of 32 N/mm:

| Leg | Plain cantilever | Rigid strut | Strut node 3 kN/mm | Strut node 1.5 kN/mm |
|---|---|---|---|---|
| 16 × 1.5 + 10 mm solid rod (rc8) | 9.0 | 52 | 49 | 47 |
| 18 × 1.5 + 12 mm rod (rc7) | 13.4 | 80 | 75 | 70 |

*TBL 9.0c Leg axle stiffness, N/mm.* The calculated 47 to 52 N/mm (strut-supported) is 1.5 to 1.6 times the requirement. The limit is play and compliance in the knuckle, clevis and strut joints (ASSUMED, not in the model): the margin allows about 20 N/mm of equivalent joint softness, so the bench target is **above 40 N/mm** measured at the axle with 100 N lateral on the first leg.

**Fit and clearance (CAD PR 138; 11C.5).** Stowed hardware to the 1.4 mm sandwich inner surface (rule: at least 1.0 mm): tube 1.06, wheel 0.89, strut 0.93, pedestal 0.58, housing 0.35 mm, so four items are under the rule and the range 0.35 to 0.93 mm is a build-tolerance risk. The 16 mm tube is tangent to the OML (0.03 mm above) at its closest point, so it needs no skin slot but has zero margin; if CAD shows the tube dipping below the OML, the answer changes to a skin slot (25 × 40 mm, 2-ply rim, MS above +3) with 1 mm of blanket relief (+0.004 kg) and a hot-zone seal check. Contact load from the stowed leg (0.3 kg × 6 g × 1.5 = 27 N over 0.3 m plus uplock preload) is a crushing pressure of about 0.05 MPa against a core crush of 1 MPa. Skin under the leg is 66 °C in flight and 150 °C on a fan-cooled ground run: aluminium tube and PTFE are inside their limits, and the engine must not be run in still air with the gear stowed.

**Fairing shell and band (structure report 3 and 4).** The fairing is non-structural: the wheel-well FE gives it no strain-sharing credit. Panel flutter (flat-panel Dowell parameter 2 q a³/(β D) below 500, β 0.32, q 28 kPa, Mach 1.05) bounds the unsupported streamwise length of a sandwich panel (D 3.96 N·m) at 0.224 m; with 0.5 knock-down on thin-ply faces the limit is 0.216 m. **Rib pitch is therefore held at 0.2 m (8 in); dropping from 5 ribs to 4 saves 0.004 kg and breaks the limit.** The flat-panel formula does not include the curvature of d3h6, which stiffens the panel, so the limit is conservative. Loads are ASSUMED: ±15 kPa limit (Cp about 0.55 of q), 22.5 kPa ultimate, 36 kPa on forward-facing patches near stagnation; sandwich strength is not the driver (face 27 MPa, core shear 0.45 MPa against 1.3 MPa allowable). The fairing flange is bonded with hot-rated film adhesive; no screws pass through the tank wall (x 1.28 to 1.354 m overlaps the tank end), and the forward segment over the pivot is a removable shell on four M2 nutplates with the widened slot door MG-109 and leg cover MG-112. The 360° band lies mostly outside the teardrop; a forward step of 1.2 mm in the boundary layer is estimated at 2 to 5 N (ASSUMED), which the rc8 booking carries as a 2 N ring allowance, and no CFD has seen it.

**Wheel-well sub-model (WELL_FE_REPORT.md).** The exposed wing box plan form (flank y 0.076 m to tip 0.283 m, leading edge to rear spar) is meshed in gmsh with every feature a conforming boundary: the rounded-rectangle well (56 × 56 mm, R 8 mm, lower skin only), the 12-ply doubler over x 2.03 to 2.14 m and y 0.06 to 0.18 m, the 24 mm rim, cap strips, the aft-only 16-ply fin patch, the fin slot, spar webs, hinge and slot ribs and the tip rib. CalculiX S4/S3 shells are used (quadratic S6/S8 broke equilibrium at knots, linear S3 gave mesh-noise stresses). Loads are rebuilt from the run_static cases: skin pressure (also on the 0.076 to 0.12 m strip, +17 % root load), elevon hinge force applied as spar forces (rear 1.406 F, front −0.406 F), tip-fin ultimate loads at 28 kPa (0.8 arm, swept-fin yaw moment, up fin only) and stowed-gear inertia 0.30 kg × ultimate n on the rim. The clamp is at the body flank y 0.076 m (the global model clamps at 0.12 m, inside the well, a 44 mm shorter arm). The failure index is the ply FI of the laminate with the 0.55 knock-down, judged at 2 mm or more from the well edge (point-stress criterion; the edge value is singular).

| Mesh h near well | 2.5 mm | 1.6 mm | 1.0 mm | 0.7 mm |
|---|---:|---:|---:|---:|
| LC5 ring FI (2 to 10 mm from edge) | 0.705 | 0.801 | 0.852 | 0.842 |
| LC2 ring FI | 0.503 | 0.566 | 0.602 | 0.596 |
| FIN + LC3 ring FI | 0.341 | 0.329 | 0.344 | 0.330 |
| LC5 edge FI (0 to 10 mm) | 0.927 | 1.007 | 1.238 | 1.361 (not converging) |

*TBL 9.0d Mesh convergence of the well ring (WELL_FE_REPORT.md).* The ring converges to 1 to 2 % between 1.0 and 0.7 mm; the baseline without well also converges (LC5 0.89, 0.95, 0.93 at 10, 5, 3.5 mm).

Results for the booked doubler (12 plies plus 6-ply rim), converged: **LC5 (servo stall) FI 0.85, MS +0.18**; LC2 0.60 (+0.67); LC4 0.54; LC8 0.50; LC1 0.17; FIN+LC3 0.33; FIN+LC2 0.25; FIN+LC8 0.17; LC3 0.10; upper skin over the well (plug) 0.26. LC5 is governing and is set by the DA 26 peak torque, not by q, so the 28 kPa cap does not relax it. Failure probability P(FI × scatter > 1), lognormal: LC5 22 % with σ 0.21 (the old MC total), 17 % with 17 % load sigma, 0.1 % if the stall load is deterministic (5 %); LC2 0.8 %; every other case below 0.1 %.

| Doubler variant (LC5 ring FI, h 1.6 mm, × 1.06 for converged) | FI |
|---|---:|
| bare well | 1.28 (1.36 converged: FAILS) |
| 6 plies | 0.94 |
| **12 plies (booked)** | 0.78 |
| 12 plies + rim | 0.80 (rim only lowers the edge FI from 1.18 to 1.01) |
| 18 plies + rim | 0.68 |
| clamp at y 0.060 m (softer root) | 0.87 (+9 %) |
| rib 1 moved to y 0.15 m | 0.79 (no change) |
| rib 1 deleted | 0.815, but FIN+LC3 near the root rises from 0.50 to 0.92 |

*TBL 9.0e Sensitivity of the well (WELL_FE_REPORT.md).* Mass at 0.194 kg/m² per ply (doubler 8.3 × 10³ mm² after clipping at the flank): 6 plies 0.0097 kg per side, 12 plies 0.019, 18 plies 0.029, rim 0.005 per side; 12 plus rim = **0.049 kg both sides**. Going to 18 plies adds 0.039 kg both sides for about +0.2 on the LC5 margin. 6 plies leaves MS near 0 on LC5.

::fig pf:cadasm/g2/oml3d/gear_d3/gear_d3_fig1.png | Gear d3 wing-root main gear and stowed wheel: the well and gear geometry the wheel-well sub-model carries (gear CAD sheet; rc8 adds the d3h6 fairing over this hardware, not drawn here). | Source: cadasm/g2/oml3d/gear_d3/gear_d3_fig1.png (REPORT_GEAR_D3.md; WELL_FE_REPORT.md is text only, no figure supplied)

**Verdict (structure thread): accept the wing-root well for design, conditional.** 12-ply doubler plus rim, rib 1 notched or moved to y 0.15 m. The edge FI (0 to 2 mm) exceeds 1 (1.36 and rising) as a notch value; the 2 mm point-stress length is an assumed characteristic length for T700 laminates, so the **3-coupon bending test (125 N·m plus 600 N shear, MG-117 sheet notes) stays mandatory before release** and must report the strain at 2 mm from the well corner (pass below 0.55 × 7,600 microstrain); a failed coupon falls back to 18 plies (+0.039 kg both sides, about +0.2 on the LC5 margin); belly stowage is no longer a fallback in rc8. Not modelled: foam, the bulge shell and door as structure (conservative), bond-line peel at the doubler drop-off, buckling. The root band y < 0.096 m shows FI 1.15 on LC5, which is clamp-adjacent and not a well result (global shell 0.58 at y 0.12 m); **the flank joint where the skin enters the fuselage ring needs its own check.** Rib 1: the FE says move it to y 0.15 m or notch it with 6-ply flanges and never delete it; the CAD thread's position that the root rib is the wing end closure and the hinge rib at 0.132 m notches by default is in 17.0a (not agreed).

**Fin-zone disagreement (not resolved).** FIN+LC2/LC8: the upper skin at x 2.18 m, y 0.19 m (forward of the aft patch, 8-ply cap strip) gives FI 1.3 to 1.4 in the well sub-model (1.0 mm mesh, noisy, not converged) against 0.62 in the global shell. Rerun finfit_g with the new load set before trusting either; the sub-model uses the ultimate 57.7 N·m (old CFD × 28/59 × 0.8) against the CFD note's 17.1 / 15.9 N·m flight root bending at 3° sideslip, and the design sideslip is not stated.

**Pivot at x 1.74 m (WELL_FE_REPORT.md job 2, hand `pivot_hand.py`).** Saddle 60 × 50 mm: bond shear MS +1.2 but peel MS −0.12 (roll 77 N·m plus 578 N × 8 mm) and skin shear at the saddle edge 59 MPa against 49.5 MPa allowable (MS −0.16, one more 0.45 mm ply needed). Saddle 100 × 80 mm: peel +2.7, skin shear +1.25, bond +8; 120 × 100 mm: +5.9, +2.35, so the footprint must be at least 100 × 80 mm (or a 60 × 50 mm hat on a 100 × 80 mm doubler); the CAD pivot report adopts 100 × 80 mm for MG-110 and MG-114, and the rc8 hat on it is 50 × 50 × 8 mm (see TBL 9.0a). The shell FE (0.4 mm shell R 96.6 mm, 0.8 × 20 mm 7075 band, rigid saddle) is singular at a small rigid patch edge (FI 28 to 135, mesh dependent; band stress 3.1 GPa is a point-load artefact), so it rejects the 60 × 50 mm rigid hat on a bare shell and offers no margin for the 100 × 80 mm one: **needs a deformable hat model and a rerun**. Hat pedestal bending (8 mm, Ti 1 mm wall) and the band as ovalisation stiffener are not yet checked.

**Aft skin design (REV_G2_RC7.md, unchanged in rc8; hand checks, not FE).** Skin temperature in flight about 300 K (shield outer face 705 K, 5 mm gap with air 8 W/m²K plus radiation about 8, external h about 430 W/m²K at Mach 1.05, 8 km); bare petals at 1,500 K, 3 mm from the skin, give about 590 K quasi-steady, so Ti-6Al-4V (good to about 750 K) suffices and IN625 is needed only for the post-burn ground soak at the nozzle. External pressure on the cylinder (r 65 mm, t 0.30 mm Ti, rings at 2.15, 2.30, 2.45 m, spacing 0.15 m): p<sub>cr</sub> about 52 kPa against 28 kPa × 1.5 = 42 kPa, and the real differential is far smaller because the cavity is vented. Thermal buckling needs a free end: the skin is fixed at x 2.00 m and free at the tail (ABM sliding rear mount). The sizing thread's FE-proven gauges were Ti 0.30 mm and IN625 0.25 mm (structlight LEVERS.md), not the 0.40 mm the CAD drew; the 1.07 lb (0.484 kg) design saves 1.19 lb (0.54 kg) against the drawing, and **if CAD keeps 0.40 mm IN625 the bill is 0.54 kg low**.

**Open (structure).** (1) 3-coupon test of the doubler (and the round hole with 24 mm rim, not the square hole drawn); (2) 830 N lateral proof at the axle with the strut (deflection about 9 to 16 mm, no yield), first-article 100 N·m proof of tube plus rod in both planes, and axle stiffness above 40 N/mm; (3) 1.0 kN lug pull proof (R3 lugs, e/D 0.75, hole position and radius held to ±0.1 mm); (4) flank joint check; (5) deformable pivot hat model at 100 × 80 mm (pedestal-height FE sweeps are ill-conditioned, only the 8 mm FE result is credible, so lowered-hat margins are by hand); (6) fin-zone FE disagreement; (7) rib 1 position agreement with CAD; (8) wheel-well doubler booked 0.075 kg against 0.049 kg FE, 0.026 kg slack unbooked; (9) four stowed-hardware clearances under 1.0 mm (0.35 to 0.93 mm) and the 0.5 mm relief at MG-106; (10) outboard elevon servo bay (17.0a) and the heat soak of the X10 servos behind the 62 % spar; (11) aft skin re-gauge in CAD; (12) bonded-flange peel and panel flutter of the d3h6 shell, no model of its curvature; (13) servo and hinge load at 8° symmetric trailing-edge-down elevon on final and flare (reflex R5; peak single surface 12 of 20°), not checked; the landing loads the gear is checked against use the final fairing increments at 126 kt, alpha 6°: dCL {{rc8.dCL_ls}}, dCm +{{rc8.dCm_ls}}.

## 9.0 Rev G.2 rc2c: structure basis (history for the fin patch and fuselage rows; rc8 values are in 9.0a)

Source: structure thread, branch of PR #76, <code>structbuild/BUILD_STRUCTURE.md</code> sections 10.1 to 10.9 (Rev G.0 delta, G.2 geometry checks 2026-12-22), <code>docs/revG/REV_G2_SOURCE_CONFLICTS.md</code>, <code>docs/revG/LEVER_TRACKER.md</code>. The sections 9.1 to 9.12 are the load-case, laminate, shell and joint theory with Rev F.1/F.2 results kept as the reference design (labelled where they appear); 9.13 holds the Rev G.0 delta in detail. What changed for Rev G.2 rc2c:

| Item | Rev G.2 rc2c | History (revision) |
|---|---|---|
| Dynamic-pressure cap | 28 kPa (587 psf), held by SAS and flight plan; dash q is 24 to 27 kPa at Mach 1.05, 8 to 9 km | 59 kPa fin-load point at Mach 1.1, 3 km (F.2) |
| Fin case | up fin only (down fins deleted), scaled by 28/59 = 0.475 | both fins, 8-ply patch, MS −0.55 (F.2 q) |
| Up-fin root patch (rc2c; replaced in rc6 by the aft-only 16-ply patch, 9.0a) | **24 plies, +0.104 kg total** (MS +0.43), SAS sideslip or fin-load limiter required | 8 plies (G.0/G.1 bill); 16 plies (−0.04 kg) is the fallback if the G.0 sideslip CFD load is low |
| Fin-load scatter | 16 to 18 % six-DOF scatter (σ(ln FI) 0.19 at 17 %) now replaces the 25 % CFD-scaled assumption | 25 % (BUILD_STRUCTURE.md 10.6, 10.7) |
| Fuselage | 2.57 m; body radius ≤ 98.6 mm; tail 75.6 mm over x 2.1 to 2.3 m | 2.5 m (G.0/F.2) |
| Aft module shell | module shell as structural aft body conditional (−0.07 kg net: deletes the 0.35 kg Ti tube, adds 0.28 kg) | Ti Z5 tube kept (F.2, G.0) |
| Mass delta G.2 over G.0 structure | **+0.115 kg**: tank skin +0.07 (3-ply), tail length +0.015, doublers +0.03, saddles 0 | |

*TBL 9.0 Structure basis for Rev G.2 rc2c.* The bill carries the tail change (+0.015 kg, REV_G2F_PREP.md item 8); whether the tank-skin and doubler rows (+0.10 kg) are in the rc2c bill is not stated in the sources read for this section and is open.

**Fin attachment on the 17 % scatter (BUILD_STRUCTURE.md 10.9, no FE rerun).** For σ(ln FI) = 0.19 a failure probability under 1 % needs MS ≥ +0.57. Up fin only, 28 kPa:

| Patch plies / spar-cap plies | MS base | P(MS < 0) | Mass vs 8-ply patch, both wings |
|---|---:|---:|---:|
| 24 / 8 (booked patch) | +0.45 | 3.1 % | +0.12 kg |
| 32 / 8 | +0.55 | 1.5 % | +0.17 kg |
| 40 / 8 | +0.67 | 0.5 % | +0.22 kg |
| 40 / 12 | +0.69 | 0.4 % | +0.24 kg |

*TBL 9.0f Patch size against load scatter (the 24-ply row is the booked case; the others are options, not booked).* Geometry limit: the wing is 7.6 mm deep at the fin, so 40 plies plus 6 skin plies (46 × 0.125 mm = 5.75 mm per face) exceed the depth; a patch above about 24 plies is physically a solid cured CFRP root plug between the skins over y 0.10 to 0.25 m (ξ 0.34 to 0.62), which doubles as the spar-backed hard point. The 24-ply booking is already at the depth limit. Swept fins (40 to 45°) add about 29 N·m of yaw moment (margin −0.06) and flutter is not rerun on G: an assumed 3 to 5 % loss of flutter speed, so the DLM and GVT rerun (section 10) must precede any sweep. The wing-load term is not wired into the fin cases in the structure thread's response surface, so these probabilities are lower bounds.

::fig struct:structbuild/figs/fig3_4_finfit.png | Tip-fin root fitting and wing depth at the fin (structure thread; F.2 geometry, the G.2 plug limit is stated in the text). | Source: structbuild/figs/fig3_4_finfit.png (PR #76 branch)

**G.2 geometry checks (hand, no FE rerun; BUILD_STRUCTURE.md 10.8).** (1) Tank wall: skin R ≈ 0.10 m, L 1.27 m, area 0.8 m²; a 4-ply 0.5 mm skin gives MS +2.1 but +0.23 kg; a 3-ply 0.375 mm skin has σ = 29 MPa against σ<sub>cr</sub> 51 MPa (MS +0.7) at +0.07 kg and is recommended; it leaves 0.125 mm of extra wall for the 2 mm tank-wall packaging of section 15 (and carries the handling-dent risk of a solid 0.375 mm skin). (2) Engine bay recut to casing + 8 mm (R 95.5 mm): the stack of casing 87.5 mm, 4 mm fibre, 2 mm aerogel and 0.5 mm skin is 94 mm, leaving 1.5 mm, so no ring frame fits inside the skin; the gear ring (x 1.67 m) and both wing-root frames become external Ti-6Al-4V saddle flange doublers (0.8 mm, about 120° arc, 3 mm local bump faired into the wing root), mass neutral. (3) Dorsal chute pack (x 1.04 to 1.24 m, 1.8 kN ultimate): section stress 7 MPa, bearing 450 N per bolt (MS > +2), pitch moment 180 N·m against the Z3 pull-up 342 N·m; +0.01 kg doubler, and the hot x 1.85 m hardpoint is no longer needed. (4) Buried elevon servo at y 0.14 m (wing 10.8 mm deep): unreinforced Kt ≈ 3 gives MS ≈ +0.1, a 2-ply doubler and radiused corners (Kt ≈ 2) give MS ≈ +0.7 at +0.01 kg per side; FE confirmation open. (5) Tail 75.6 mm (against 65 mm assumed for Z5): bending stress falls about 25 %, and the 0.4 mm Ti shell and 75.2 mm ABM blanket still fit with 0.4 to 1.6 mm margin.

::fig struct:structbuild/figs/fig4_2_zones.png | Fuselage shell zones and layups (structure thread, Rev F.2 zone map; Rev G.2 changes above). | Source: structbuild/figs/fig4_2_zones.png (PR #76 branch)

**What the 28 kPa cap does not release.** Wing skins, spars and fuselage stay set by the +6 g manoeuvre and the thermal rules; the cap releases the fin case, canard and elevon torque (now carried by the KST X10 servos of section 14.0, margins 1.17 to 4.7) and the flutter q margin (×2). Touchdown at 135 kt: tyre and spin-up loads follow sink rate and μN, not speed; the chute pull of 0.64 kN at 135 kt against 1.8 kN design leaves the gear and its ring unchanged (BUILD_STRUCTURE.md 10.9). The rc8 landing is at 140 kt with a minimal flare and chute; the chute pull at 140 kt is not recomputed in this package, and the rc8 gear is checked against the ground loads of 9.0a. Sideslip limiter, 28 kPa cap and the 16 to 18 % scatter are not yet requirements on the SAS (section 8).

## 9.1 What is being designed

The airframe is a small delta wing (area {{f2.geom.wing_area}}, span {{f2.geom.span}}, aspect ratio {{f2.geom.ar}}) with two pivoting elevon panels per side, a canard of {{f2.geom.canard}}, tip fins, a thin-gauge sandwich fuselage around a single turbojet, and a hot aft tube. Design mass is the bill total of {{f2.mass.total}} against the 55 lb (25 kg) boom rule; **the weight rule is not met** and every structural lever below is judged against that gap (section 11). Structure is built in an amateur workshop with commercial off-the-shelf (COTS) parts first: CFRP plate for frames and doublers, bought tube for gear legs, bought bearings, M3 fasteners, bought fuel bladders. Section 18 gives the processes.

Bill masses: fuselage structure {{j:base:analysis/revF2_budget.json#groups.2.kg|kg|2}}; wing, canard and tip fins {{j:base:analysis/revF2_budget.json#groups.3.kg|kg|2}}; landing gear {{j:base:analysis/revF2_budget.json#groups.4.kg|kg|2}}.

::open Source conflict: the structures thread (PR #76) used the Rev F.1 geometry (canard 0.045 m², 6 ply wing skin of 0.75 mm); the Rev F.2 evaluation here has a canard of {{f2.geom.canard}}. The structural checks below carry both, and the canard is rechecked by scaling only (section 9.9).

## 9.2 Load cases and the V-n diagram

Load factor limits are +6 g and −3 g with an ultimate factor of 1.5, as carried by the wing structural thread from the Rev E finite-element set (ASSUMED in the source; the factor follows the 14 CFR 23.303 convention [@FAR]). Maneuver load factor is bounded by aerodynamic lift at the trimmed maximum lift coefficient and by the structural limit,

$$ n_{\max}(V) = \min\!\left(\frac{\rho V^2 S\,C_{L,\max}}{2W},\; n_{lim}\right), \qquad V_{A} = \sqrt{\frac{2\,n_{lim}\,W}{\rho\,S\,C_{L,\max}}} $$

The gust lines use the Pratt formula for the incremental load factor [@Pratt],

$$ \Delta n = \frac{K_g\,\rho\,U_e\,V\,a\,S}{2W}, \qquad K_g = \frac{0.88\,\mu_g}{5.3+\mu_g}, \qquad \mu_g = \frac{2W/S}{\rho\,\bar c\,a\,g} $$

with <i>a</i> the lift-curve slope. For this low-aspect-ratio delta the Helmbold slope is used, <i>a</i> = 2π<i>AR</i> / (2+√(4+<i>AR</i>²)) [@Helmbold]. The trimmed <i>C<sub>L,max</sub></i> is {{f2.land.clmax}} (canard-authority limited, not wing stall), the wing loading is {{j:base:analysis/revF2_eval.json#geom.wing_load_psf|x|1}} lbf/ft², and the dash is M1.1 at 9.8 to 16.4 kft (3 to 5 km).

::gen struct.vn | V-n diagram at sea level from the Rev F.2 bill mass, wing area and trimmed CLmax. Dashed lines: Pratt gust lines (subsonic lift slope, drawn to M0.9). VD is M1.3 at sea level. | analysis/revF2_budget.json, revF2_eval.json
::fig base:wingstruct/figs/fig2_vn.png | [Rev E] V-n diagram from the wing thread, 0.80 of lift on the wing; the +6 g limit is reached above 195 kt and the gust line peaks near 4.6 g close to Mach 1. | wingstruct/ (stale)

The sea-level corner speed is high because the trimmed lift coefficient is only {{f2.land.clmax}}: the airframe reaches +6 g only above about 230 kt, so the corner case (LC1) is flown at high dynamic pressure, which is why a delta wing of this size is stiffness and flutter limited rather than lift limited. The Rev E wing chapter lists the sizing cases below (source: wingstruct chapter TBL 2.1, Rev E.6 mass 61.5 lb; numbers hand-typed from that table, STALE until rerun at the Rev F.2 mass).

| Case | n (g) | Mach | q lbf/ft² (Pa) | Exposed-panel force lbf (N) | Hinge moment lbf-in (N·m) |
|---|---|---|---|---|---|
| LC1 corner, +6 g | 6.0 | 0.29 | 125 (5,965) | 67 (296) | none |
| LC2 pull-up, panel at servo limit | 6.0 | 1.10 | 1,792 (85,822) | 67 (296) | 21 (2.4) |
| LC3 negative maneuver | −3.0 | 0.50 | 370 (17,732) | −33 (−148) | −8 (−0.9) |
| LC4 dive gust, M1.3 SL | 4.59 | 1.30 | 2,506 (120,000) | 51 (227) | 21 (2.4) |
| LC5 servo stall, 1 g | 1.0 | 1.10 | 1,792 (85,822) | 11 (49) | 44 (5.0) |
| LC8 roll ±5° at M1.1, 4 km | 3.0 | 1.10 | 1,090 (52,209) | 33 (148) | 35 (4.0) |

LC6 (landing inertia, 3 g) and LC7 (tip strike, 0.5 W up with 0.125 W aft) are ground cases. The elevon hinge moment is capped by the servo, not by aerodynamics: Ackeret loading, <i>dC<sub>p</sub></i> = 4δ/β, would give about 23 N·m at 8° at sea level M1.1 [@Ackeret], which no RC servo delivers, so the structure is sized to the servo stall torque and the control law schedules deflection.

## 9.3 Beam theory: wing root loads and bending

The exposed wing panel is a cantilever clamped at the fuselage side. With a spanwise line load <i>w</i>(<i>y</i>) (N/m), shear and bending moment follow by integration from the tip,

$$ V(y)=\int_y^{b/2} w(\eta)\,d\eta, \qquad M(y)=\int_y^{b/2} V(\eta)\,d\eta, \qquad \sigma_x = \frac{M\,z}{I_{xx}} $$

and for a thin-walled box the shear flow is <i>q</i> = <i>VQ</i>/<i>I</i> (open section) with the closed-cell correction from torsion, <i>q</i> = <i>T</i>/(2<i>A<sub>m</sub></i>) [@Bruhn; @Megson]. The loading model is the wing thread's: 75 % chord-proportional plus 25 % elliptic (a low-aspect delta loads close to uniform pressure; pure Schrenk would put the tip pressure about three times higher and is a sensitivity, not the design case), 0.80 of the total lift on the wing, and the fuselage burying the inboard 4.7 in (0.12 m). Because the chord is proportional to loading, about 43 % of the half-wing load sits on the exposed panel, matching the 45 % assumed in the finite-element set.

::gen struct.wingload | Spanwise limit load, shear and bending moment on the exposed panel at +6 g and the Rev F.2 mass, from the thread's load model. | analysis/revF2_budget.json, revF2_eval.json (model: wingstruct chapter 8.W.2)

The beam result is the hand check that the finite-element model must reproduce: the root shear of the figure matches the 296 N of the Rev E case table within a few percent, because mass and area are close.

For a thin box (4 % thickness ratio at the root, 0.63 in or 16 mm front-spar web depth, tapering to 0.1 in or 2.4 mm at the tip) the section modulus is small, which is why the wing is flutter- and stiffness-limited, not strength-limited. The cap strips (0° plies beside each spar) carry the bending couple and the skin plies at ±45° carry the shear flow and torsion.

## 9.4 Laminate theory

Each ply is a transversely isotropic lamina. In ply axes the reduced stiffness is

$$ \mathbf{Q}=\begin{bmatrix} \dfrac{E_1}{1-\nu_{12}\nu_{21}} & \dfrac{\nu_{12}E_2}{1-\nu_{12}\nu_{21}} & 0\\ \dfrac{\nu_{12}E_2}{1-\nu_{12}\nu_{21}} & \dfrac{E_2}{1-\nu_{12}\nu_{21}} & 0\\ 0&0&G_{12}\end{bmatrix}, \qquad \bar{\mathbf{Q}}(\theta)=\mathbf{T}^{-1}\mathbf{Q}\,\mathbf{R}\mathbf{T}\mathbf{R}^{-1} $$

and the laminate stiffness is the thickness-weighted sum over plies [@JonesMech; @Gibson]:

$$ \begin{bmatrix}\mathbf N\\ \mathbf M\end{bmatrix}=\begin{bmatrix}\mathbf A&\mathbf B\\ \mathbf B&\mathbf D\end{bmatrix}\begin{bmatrix}\boldsymbol\varepsilon^0\\ \boldsymbol\kappa\end{bmatrix}, \quad A_{ij}=\sum_k \bar Q_{ij}^{(k)}t_k, \quad B_{ij}=\sum_k \bar Q_{ij}^{(k)}t_k \bar z_k, \quad D_{ij}=\sum_k \bar Q_{ij}^{(k)}\!\left(t_k\bar z_k^2+\tfrac{t_k^3}{12}\right) $$

The skin [45, −45, 0, 0, −45, 45] is symmetric, so **B** = 0 and no warping on cure. Equivalent engineering moduli follow from the inverse of **A**: <i>E<sub>x</sub></i> = 1/(<i>a</i><sub>11</sub><i>h</i>). With the T700-class ply (<i>E</i><sub>1</sub> = 134 GPa from the data sheet quoted in the wing chapter, 0.125 mm ply) and typical transverse values <i>E</i><sub>2</sub> = 8 GPa, <i>G</i><sub>12</sub> = 4.5 GPa, ν<sub>12</sub> = 0.3 (ASSUMED here; the source's own values are not stated), this reproduces the wing thread's laminate table.

::gen struct.clt | Classical laminate theory (solid) against the Rev E finite-element laminate table (hatched) for the skin, spar-cap band and tip-fin patch, and the angular dependence of the extensional modulus. | wingstruct chapter TBL 3.1 (hand-typed), computed here

The agreement (within 1 to 2 GPa on Ex, Ey and Gxy) is a consistency check on the method, not a validation against coupons. Failure is first-ply: maximum stress for the fibre direction and a quadratic Hashin-type criterion for matrix and shear [@Hashin], with the margin of safety written in terms of the failure index <i>FI</i>:

$$ MS = \frac{1}{FI}-1, \qquad FI_{fibre}=\left(\frac{\sigma_1}{X}\right), \qquad FI_{matrix}=\left(\frac{\sigma_2}{Y}\right)^2+\left(\frac{\tau_{12}}{S}\right)^2 $$

Every CFRP strength carries a 0.55 knock-down for B-basis statistics, environment and hand-layup quality; the data are lot averages, not allowables, and need coupon tests (CMH-17 practice [@CMH17]) before any flight decision.

## 9.5 Plate buckling and sandwich theory

Skins and webs are checked for buckling with the orthotropic-plate form of the classical result [@Niu; @Bruhn],

$$ \sigma_{cr}=k_c\,\frac{\pi^2E}{12(1-\nu^2)}\left(\frac tb\right)^2, \qquad N_{x,cr}\approx\frac{2\pi^2}{b^2}\left(\sqrt{D_{11}D_{22}}+D_{12}+2D_{66}\right) $$

where the second form is the simply-supported long-plate orthotropic estimate from the laminate **D** matrix. The fuselage and wing skins are sandwiches (CFRP faces over Rohacell foam), so face wrinkling and core shear govern as often as global buckling [@Zenkert]:

$$ \sigma_{wr}\approx 0.5\,\sqrt[3]{E_fE_cG_c}, \qquad D_{sandwich}\approx\frac{E_f\,t_f\,h^2}{2} $$

where <i>E<sub>f</sub></i> is the face modulus, <i>E<sub>c</sub></i> and <i>G<sub>c</sub></i> the core moduli, <i>t<sub>f</sub></i> the face thickness and <i>h</i> the distance between face mid-planes.

For Rohacell 71 (data in the wing chapter: density 4.7 lb/ft³ or 75 kg/m³, shear modulus 4.2 ksi or 29 MPa, compression strength 217 psi or 1.5 MPa) this is the reason fuselage faces of 0.14 mm are allowed only if the foam is well bonded: a debond or a dent in a 0.14 mm face is an immediate local-buckling failure. The inlet duct liner is the tightest such case: collapse margin is +0.15 at 0.3 mm over the washout mandrel (structlight DFM), so a wrinkle or thickness loss makes it negative.

::fig base:fuselage/figures/margins.png | [Rev E] Fuselage margins of safety by zone. | fuselage/ (stale)
::fig base:fuselage/figures/fea_zones.png | [Rev E] Fuselage finite-element zones. | fuselage/ (stale)

## 9.6 Finite-element method and hand-check cross-reference

Shell models are solved in CalculiX (CalculiX 2.21, S4 and S3 shell elements, membrane-equivalent orthotropic properties from the laminate, foam mass lumped on skin nodes) [@Bathe]. Pressure is applied as nodal forces scaled to 1.5 times the limit load; the root rib is clamped. Post-processing rotates surface stresses to each element's laminate axes and evaluates the first-ply failure index per ply angle. The 12 s per run time makes it practical to rerun for every perturbation. Known limits stated by the source: the elevon is excluded from the failure map (shell stresses 3 to 6 times the hand values at the load introduction), sliver elements below 0.12 in (3 mm) web height are dropped, and the fin load enters the wing at single slot-edge nodes, which exaggerates local peaks.

::fig base:wingstruct/figs/fig1_layout.png | [Rev E] Delta wing structural layout: front spar at 30 % chord, rear spar at 62 %, pivot beam and bearing line at 75 %, balanced pivoting panel at 38 % chord. | wingstruct/ (stale)
::fig base:wingstruct/figs/fig3_fields.png | [Rev E] Upper-skin deflection and first-ply failure index in LC2 at ultimate. | wingstruct/ (stale)
::fig base:wingstruct/figs/fig6_modes.png | [Rev E] Wing structural modes from CalculiX. | wingstruct/ (stale)

## 9.7 Wing results at Rev F.1 (F.1/F.2 reference)

The F.1 run (patch trim S1: tip-fin root patch of 8 extra 0° plies starting at 34 % chord instead of 10 %) gives these governing margins. Non-fin cases all exceed MS +1.3 (minimum {{j:struct:structlight/out/wing_trials_F1.json#1.MS_nonfin_min|x|2}}); the fin cases govern.

::gen struct.margins | Margins of safety by load case, F.1 wing finite-element set (S1 patch). The three fin cases are the thin ones. | structlight/out/wing_trials_F1.json (PR #76)

The patch trim saved {{j:struct:structlight/out/wing_trials_F1.json#0.patch_kg_half|kg|3}} of patch per half wing down to {{j:struct:structlight/out/wing_trials_F1.json#1.patch_kg_half|kg|3}} and cost 0.01 in MS (+0.12 to {{j:struct:structlight/out/wing_trials_F1.json#1.MS_fin_min|x|2}}); first wing modes stay at 165.6, 185.7 and 222.5 Hz against 166.3, 185.7 and 222.7 Hz baseline (source: LEVERS.md, hand-typed).

## 9.8 Margin of safety, Monte-Carlo and sensitivity

The governing margin was perturbed with FE reruns (wing load, fin load, ply thickness, allowable, patch plies) and a log-linear response surface sampled 20,000 times (lognormal sigma: wing load 8 %, fin load 20 % ASSUMED, ply thickness 3 %, allowable 8 %). The response is

$$ \ln FI = \ln FI_0 + \sum_i c_i\,\varepsilon_i, \quad \varepsilon_i\sim\mathcal N(0,\sigma_i^2), \qquad MS=\frac{1}{FI}-1 $$

with elasticity of the failure index to fin load of {{j:struct:structlight/out/mc_sens.json#S1_xi034.mc.coeffs.fin|x|2}}, to allowable −1.00, to ply thickness −1.09 and to wing load {{j:struct:structlight/out/mc_sens.json#S1_xi034.mc.coeffs.wing|x|2}} (the wing lift partly offsets the fin moment). The figure regenerates the sample from those coefficients.

::gen struct.mc | Monte-Carlo of the governing margin (FIN+LC2 at M1.1, 6 g) and tornado of ΔMS per sigma. | structlight/out/mc_sens.json (PR #76)

The fin side load is the only load that matters: the P5 to P95 range is {{j:struct:structlight/out/mc_sens.json#S1_xi034.mc.MS_p5|x|2}} to {{j:struct:structlight/out/mc_sens.json#S1_xi034.mc.MS_p95|x|2}}. Each patch ply moves MS by about 0.03 at 0.0042 kg per half (0.008 kg per aircraft). Patch sizing against a 1 % target was run on the same model:

::gen struct.patch | P(MS<0) on the design basis against patch size, with the aircraft mass added. | structlight/out/patch_reliability_F1.json (PR #76)

Plies alone cannot reach the +0.71 needed for 1 %: beyond 20 to 28 plies the governing element moves to the rib, front-spar web and skin beside the slot, and the single-node fin-load introduction gives artefacts (16 plies −0.71, 24 with a thicker rib −0.56), which are stress concentrations of the model, not physical trends. With limit load against mean laminate strength (10 % scatter) the physical failure probability of the 8-ply patch is {{j:struct:structlight/out/patch_reliability_F1.json#8 plies (S1).P_physical|x|6}}. The structures thread recommends not buying the extra 0.15 kg and replacing the model's point load with a solid-element fin fitting and the F.1 sideslip CFD fin load.

::open Fin side-load sigma of 20 % is ASSUMED; it controls three quarters of the spread. Needs refined fin CFD or a sideslip tunnel test, then a solid-element model of the tip-fin fitting (4 M3 per slot edge, 7075 angles, patch).
::open Coupons (test set X1) replace the 0.55 knock-down; until then P(MS<0) is a design-basis number only.

## 9.9 Canard, fin hinge loads and servo torque

The canard and pivot panels see a hinge moment <i>H</i> = <i>N</i>·<i>e</i>·<i>c̄</i>, with <i>N</i> the normal force, <i>e</i> the offset of the centre of pressure from the pivot in chord fractions (nominal 0.10 plus 0.07 for centre-of-pressure uncertainty) and <i>c̄</i> the mean chord. With constant planform shape, area scaling gives torque ∝ (S/S₀)<sup>1.5</sup> (load ∝ S, arm ∝ √S) and shaft stress ∝ torque / (diameter³) for a pivot shaft in torsion plus bending, with bearing reaction ∝ S [@Shigley]. The structures thread applied this to a CFD-derived load table (first order, not a rerun):

| Canard area | Shaft MS | Bearing MS | Torque mission / 6° / 10° (N·m) | Deflection at servo peak 5 N·m |
|---|---|---|---|---|
| 0.045 m² (F.1) | {{j:struct:structlight/out/canard_F2_scaling.json#0.MS_shaft|x|1}} | {{j:struct:structlight/out/canard_F2_scaling.json#0.MS_bearing|x|1}} | {{j:struct:structlight/out/canard_F2_scaling.json#0.T_mission|x|2}} / {{j:struct:structlight/out/canard_F2_scaling.json#0.T_6deg|x|2}} / {{j:struct:structlight/out/canard_F2_scaling.json#0.T_10deg|x|2}} | {{j:struct:structlight/out/canard_F2_scaling.json#0.deg_at_5Nm|deg|1}} |
| 0.068 m² (F.2) | {{j:struct:structlight/out/canard_F2_scaling.json#2.MS_shaft|x|1}} | {{j:struct:structlight/out/canard_F2_scaling.json#2.MS_bearing|x|2}} | {{j:struct:structlight/out/canard_F2_scaling.json#2.T_mission|x|2}} / {{j:struct:structlight/out/canard_F2_scaling.json#2.T_6deg|x|2}} / {{j:struct:structlight/out/canard_F2_scaling.json#2.T_10deg|x|2}} | {{j:struct:structlight/out/canard_F2_scaling.json#2.deg_at_5Nm|deg|1}} |

::gen struct.canard | Canard hinge torque against area for mission, 6° (M1.1 corner) and 10° (flutter check) against the Volz DA 26 peak and rated torque. | structlight/out/canard_F2_scaling.json (PR #76)

Shaft and bearings survive unchanged hardware at 0.068 m² (the bearing is first to go; two 12 × 21 × 5 mm class bearings or keep four). The servo is the constraint: the DA 26 (2.7 N·m rated, 5.0 N·m peak per the data sheet) no longer covers the 6° corner at M1.1 (5.5 N·m) or the 10° flutter case. Options from the source: schedule deflection below about 4.4° above 50 kPa (loses pitch authority at the dash), split servos (+0.27 kg for a DA 26, HV70 mass to be confirmed with avionics), or move the pivot aft 0.02 m of exposed MAC (needs the F.2 CFD table). Coordinator decision recorded in the structures handoff: deflection-limited single DA 26 for the 0.068 m² canard.

::open Source conflict: Rev E canard chapter gives worst mission torque 1.03 N·m and recommends a pivot at 0.41 exposed MAC; the F.2 scaling gives {{j:struct:structlight/out/canard_F2_scaling.json#2.T_mission|x|2}} N·m at the larger canard. The aeroelastics chapter quotes 35 N·m for a pivot at 30 % root chord at 10°; the pivot location, not the area, dominates. Open until CFD is rerun at F.2.

Tip fins: loaded by sideslip, fin side load and hinge moment of the rudder (no rudder in the baseline since the up-fin root is only 4.8 mm thick). The fin root is the governing wing case above. Rev E fin and joint results used as method background (STALE, Rev E geometry): the up-fin root saddle of 8 stand-off posts has bolt tension 526 lbf (2,342 N) ultimate at MS +5.1 and an installed root stiffness of 25 kN·m/rad (19 kip-ft/rad) against 13 required (joints chapter).

::fig base:fin/figs/hinge_layup.png | [Rev E] Fin hinge layup. | fin/ (stale)
::fig base:joints/figs/fig_hinge.png | [Rev E] Elevon hinge and horn finite-element result. | joints/ (stale)
::fig struct:deliver/chapters/structures/rollup_canard_fig2_pivot_torque.png | [Rev E] Canard hinge torque against pivot position. | deliver/chapters/structures (PR #76, stale)

## 9.10 Lug, bolted joint and local checks

Lugs and bolted attachments are checked with the standard set [@Bruhn; @Niu; @Shigley]:

$$ \text{bearing:}\; \sigma_{br}=\frac{P}{d\,t}, \qquad \text{net section:}\; \sigma_{net}=\frac{P}{(w-d)\,t}, \qquad \text{shear-out:}\; \tau=\frac{P}{2\,e_d\,t}, \qquad MS=\frac{F_{allow}}{FS\cdot\text{load}}-1 $$

with <i>d</i> the hole diameter, <i>w</i> the width, <i>e<sub>d</sub></i> the edge distance and <i>t</i> the thickness. In a laminate, bearing allowables need <i>e</i>/<i>d</i> ≥ 3 and <i>w</i>/<i>d</i> ≥ 4 (CMH-17 practice [@CMH17]); small M3 bolts in a 0.28 mm skin therefore need bonded bushings and doublers, which is why the hatches and flange rows get local plies. Joint results from the joints chapter (Rev E.6 geometry, STALE; the hot joint moves to about x = 2.2 m at F; numbers hand-typed from the chapter):

- Open hatches fail: belly hatch face stress 315 MPa (46 ksi), side hatch 488 MPa (71 ksi). Add local face plies, 2-ply belly and 3-ply side, about 0.150 kg; with these 100 and 113 MPa.
- Hot/cold joint: 20 mm Ti lap, 48 Ti M3; the continuous flange sees 220 MPa thermal von Mises if the lap is not film cooled, 73 MPa if cooled; margin about +0.35 under thermal plus ultimate. Lap length and thermal state buy margin, castellation does not.
- Wing aft lug: bolt is a heat bridge. A Ti-6Al-4V bolt, 18 mm Ti post and 8 mm polyimide break gets the lug underside to 123 °C (253 °F) against 126 °C for a CFRP lug block. The lug must float 0.5 mm radially (11 kN if mounted rigidly).
- Elevon horn: a 1.5 mm Al7075 blade has MS −0.04 with a fillet Kt of 1.5; use 2.0 mm Al7075 (MS +0.29) or 1.5 mm Ti (MS +0.72).

::fig base:joints/figs/fig_hatch_map.png | [Rev E] Hatch finite-element map. | joints/ (stale)
::fig base:joints/figs/fig_slip.png | [Rev E] Hot slip joint thermal and mechanical result. | joints/ (stale)
::fig base:joints/figs/fig_unit.png | [Rev E] Wing lug and fin root unit model. | joints/ (stale)

## 9.11 Fuselage, hot tubes and mount ring hand checks

The fuselage is five zones of 0.14 mm single-ply faces over 1.0 to 1.2 mm Rohacell, ring frames, longerons, a Ti aft tube (Z5) and an Inconel tail tube (Z6). The thread's hand checks shifted to the 8.2 ft (2.5 m) F.1 zones give the figures below. Thin tubes buckle thermally; Z5 in compression sees −24 MPa against a knocked-down critical 70 MPa at 0.3 mm (source: LEVERS.md, FE on the 2.8 m geometry).

$$ \sigma_{cr}=0.6\,\frac{E\,t}{r}\;\cdot\,\text{(knock-down)}, \qquad \sigma_{th}=\frac{E\,\alpha\,\Delta T}{1-\nu} \;(\text{fully restrained}) $$

::gen struct.tubes | Buckling margin of the Ti aft tube (Z5) and Inconel tail tube (Z6) against wall thickness; 0.3 mm leaves a factor of 3 to 4 against an unknown dent. | structlight/out/handchecks_F1.json (PR #76)

Mount ring wall 0.6 mm: MS cold {{j:struct:structlight/out/handchecks_F1.json#mount_ring.0.6.MS_cold|x|2}}, hot {{j:struct:structlight/out/handchecks_F1.json#mount_ring.0.6.MS_hot|x|2}} (b/t 20). Longeron caps 6 × 1.8 mm: MS {{j:struct:structlight/out/handchecks_F1.json#longerons_trim.Z4 engine bay.MS_trim|x|0}} in the engine bay. Rev E fuselage numbers used as method background (STALE): lean2 structure 4.85 lb (2.20 kg) against a 1.05 kg shell allocation; first free-free bending 69 Hz (58.6 Hz in the DLM chapter, below its 60 Hz floor).

::open Source conflict: the fuselage first bending frequency is 69 Hz in the fuselage chapter and 58.6 Hz in the doublet-lattice chapter (below the 60 Hz floor it states). Both are Rev E; rerun at F.2.
::open The fuselage finite-element model does not mesh the 2.5 m fuselage (CalculiX node 1825 at the tail); fuselage margins above are hand checks only.

## 9.12 Weight levers

::gen struct.levers | Structural mass levers by evidence level (hand-typed from the structures thread's lever list). | structlight/LEVERS.md (PR #76)
::gen mass.levers | Structural and systems levers adopted in the Rev F bill (Monte-Carlo input). | analysis/revF2_mc_sens.json

Total proven or probable saving is about 0.93 kg (0.85 kg on skid gear). Levers 1, 2, 4 and 7 are bookkeeping or ASSUMED corrections and need the owning fin, canard and wing threads to confirm that no real hardware stands behind the removed mass. Checked and rejected: wing-root frames (7075 band MS +0.47, no spare), 6 to 5 skin plies (flutter screen 0.95). The amateur-workshop review adds mass back (section 18).

::open Rerun wing, fuselage and joint FE at the Rev F.2 gauges and mass; joints finite-element model has not been rerun at F.1.
::open Bench-test the 0.6 mm titanium mount ring and the HV70 servo fitting before counting the saving.
::open Decision for Benny: delete the two engine-bay side hatches (about 0.15 kg) at the price of access by splitting the x = 1.75 m and 2.5 m joints. Not proven.

::open Awaiting rerun on Rev G: sections 9.1 to 9.12 are the Rev F.1/F.2 analysis (wing {{f2.geom.wing_area}}, F.1 finite-element set, bill {{f2.mass.total}}) and keep their f2 numbers. Only section 9.13 is Rev G; the wing and fuselage finite-element models, the V-n diagram on the 0.20 m² wing at the G.1 mass and the joints model have not been rerun, and their results are not scaled here.

## 9.13 Rev G.0/G.1: the 28 kPa dynamic-pressure cap and the aft module (detail behind 9.0)

Source: structure thread, branch of PR #76, <code>structbuild/BUILD_STRUCTURE.md</code> section 10 (Rev G.0 delta), with the outputs <code>structlight/out/g_fin_q28.json</code>, <code>mc_q28.json</code>, <code>mc_q28b.json</code>, <code>mc_q28c.json</code>, <code>fus_sizing_G.json</code> and <code>structbuild/out/aft_thermal_G.json</code>. Rev G is a single P550 (engine x 1.434 to 1.85 m) with an afterburner module (x 1.85 to 2.5 m, SS321 0.9 mm outer shell) and a 0.20 m² wing at x<sub>le</sub> = 1.6745 m. The G.1 bill has {{j:base:analysis/revG1_budget.json#groups.2.kg|kg|2}} for the fuselage structure, {{j:base:analysis/revG1_budget.json#groups.3.kg|kg|2}} for wing, canard and fins and {{j:base:analysis/revG1_budget.json#groups.7.kg|kg|2}} for joints; the F.2 values are {{j:base:analysis/revF2_budget.json#groups.2.kg|kg|2}}, {{j:base:analysis/revF2_budget.json#groups.3.kg|kg|2}} and {{j:base:analysis/revF2_budget.json#groups.7.kg|kg|2}}.

### 9.13.1 The cap and what it releases

The dynamic pressure is <i>q = ½ γ p M²</i> [@Anderson], and at fixed Mach it falls with static pressure, so the 8 to 9 km dash sits far below the F-series design point (M 1.1 at 3 km, about 59 kPa). The Rev G envelope cap is <b>28 kPa</b> (587 psf), to be held by the SAS and the flight plan in climb and descent. At Mach 1.05, 8 to 9 km the dash q is 24 to 27 kPa (REV_G1.md). The structure thread scales the F-geometry fin side load (<i>M<sub>x</sub></i> = 148 N·m) by 28/59 = {{j:struct:structlight/out/g_fin_q28.json#1.k|x|3}}, assuming the load is linear in <i>q</i>, which is an assumption until the G.0 sideslip CFD replaces it.

::gen struct.qcap | Left: dynamic pressure against altitude for Mach 1.05, 1.1 and 1.3 on the ISA troposphere, with the 28 kPa cap and the F-series 59 kPa fin-load reference. Right: the linear load scale used for the fin. | ISA troposphere computed here (theory curve); cap and reference from structbuild/BUILD_STRUCTURE.md 10.1

The cap releases the fin case, the canard and elevon torque and the flutter margin (the flutter q margin grows by 2); it does <b>not</b> release the wing skins, spars or fuselage, which are set by the +6 g manoeuvre and by the thermal rules (not by q). Items oversized by the lower q and not yet quantified: the elevon pivot bearings (0.126 kg, LC4 at 120 kPa is now excluded), the canard stub shaft and servos (12.7 N·m sized at the old q), see section 14.10.

### 9.13.2 Fin case at 28 kPa

| Fin case, 6-ply skin, ultimate | MS fin | MS non-fin | Patch kg per half |
|---|---:|---:|---:|
| 28 kPa, both fins, 8 plies | {{j:struct:structlight/out/g_fin_q28.json#0.MS_fin|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#0.MS_non|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#0.patch_kg_half|x|3}} |
| **28 kPa, up fin only, 8 plies** | **{{j:struct:structlight/out/g_fin_q28.json#1.MS_fin|x|2}}** | {{j:struct:structlight/out/g_fin_q28.json#1.MS_non|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#1.patch_kg_half|x|3}} |
| 28 kPa, up fin only, 6 plies | {{j:struct:structlight/out/g_fin_q28.json#3.MS_fin|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#3.MS_non|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#3.patch_kg_half|x|3}} |
| 28 kPa, up fin only, 4 plies | {{j:struct:structlight/out/g_fin_q28.json#2.MS_fin|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#2.MS_non|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#2.patch_kg_half|x|3}} |
| 28 kPa, up fin only, no patch | {{j:struct:structlight/out/g_fin_q28.json#4.MS_fin|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#4.MS_non|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#4.patch_kg_half|x|3}} |
| 28 kPa, both fins, 12 plies | {{j:struct:structlight/out/g_fin_q28.json#5.MS_fin|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#5.MS_non|x|2}} | {{j:struct:structlight/out/g_fin_q28.json#5.patch_kg_half|x|3}} |

At the old q the same 8-ply, both-fin case gave MS −0.55 (hand-typed, BUILD_STRUCTURE.md 10.1); at 28 kPa it is −0.05 and the up fin alone is +0.16. The up fin carries the moment (148 N·m against 16.5 N·m for the down fin), so deleting the down fins helps by about 0.2 of margin, not by half. The skin cannot be thinned: a 4-ply [45, −45, −45, 45] skin gives MS {{j:struct:structlight/out/g_skin_q28.json#1.MS_fin|x|2}} (fin) and {{j:struct:structlight/out/g_skin_q28.json#1.MS_non|x|2}} (non-fin), and [45, 0, 0, 45] gives {{j:struct:structlight/out/g_skin_q28.json#2.MS_fin|x|2}} on the fin. The wing shell is driven by the 6 g case, not by q. The load cases LC1 to LC8 for the up-fin case are in the margin chart below.

::gen struct.q28margin | Margin of safety by load case with the fin on at 28 kPa: wing load cases (blue) and the three fin cases (amber). | structlight/out/g_fin_q28.json (PR #76 branch)

### 9.13.3 Fin attachment reliability

A Monte-Carlo (N = 20,000, log-linear response surface, fin load σ 25 % scaled from F with no G.0 CFD, ply thickness σ 3 %, allowable σ 8 %) gives, for the 8-ply up-fin case, a base margin {{j:struct:structlight/out/mc_q28.json#MS_base|x|2}}, mean {{j:struct:structlight/out/mc_q28.json#MS_mean|x|2}}, P5 {{j:struct:structlight/out/mc_q28.json#MS_p5|x|2}} and <b>P(MS &lt; 0) = {{j:struct:structlight/out/mc_q28.json#P_MS_lt_0|pct|0}}</b>. The dominant exponents are ply thickness ({{j:struct:structlight/out/mc_q28.json#coeffs.ply|x|1}}), allowable ({{j:struct:structlight/out/mc_q28.json#coeffs.allow|x|1}}) and fin load ({{j:struct:structlight/out/mc_q28.json#coeffs.fin|x|1}}); the wing-load factor shows zero effect because the ultimate factor is not wired into this path, so 29 % is a lower bound. Patch size trade:

| Attachment | MS base | P(MS < 0) | Patch kg per half |
|---|---:|---:|---:|
| 8 plies, xi0 0.34 | {{j:struct:structlight/out/mc_q28b.json#0.MS_base|x|2}} | {{j:struct:structlight/out/mc_q28b.json#0.P_neg|pct|0}} | {{j:struct:structlight/out/mc_q28b.json#0.patch_kg_half|x|3}} |
| 12 plies | {{j:struct:structlight/out/mc_q28b.json#1.MS_base|x|2}} | {{j:struct:structlight/out/mc_q28b.json#1.P_neg|pct|0}} | {{j:struct:structlight/out/mc_q28b.json#1.patch_kg_half|x|3}} |
| 16 plies | {{j:struct:structlight/out/mc_q28b.json#2.MS_base|x|2}} | {{j:struct:structlight/out/mc_q28b.json#2.P_neg|pct|0}} | {{j:struct:structlight/out/mc_q28b.json#2.patch_kg_half|x|3}} |
| **24 plies** | **{{j:struct:structlight/out/mc_q28b.json#3.MS_base|x|2}}** | **{{j:struct:structlight/out/mc_q28b.json#3.P_neg|pct|0}}** | {{j:struct:structlight/out/mc_q28b.json#3.patch_kg_half|x|3}} |
| 16 plies wide (xi0 0.10) | {{j:struct:structlight/out/mc_q28b.json#4.MS_base|x|2}} | {{j:struct:structlight/out/mc_q28b.json#4.P_neg|pct|0}} | {{j:struct:structlight/out/mc_q28b.json#4.patch_kg_half|x|3}} |
| 24 plies wide | {{j:struct:structlight/out/mc_q28b.json#5.MS_base|x|2}} | {{j:struct:structlight/out/mc_q28b.json#5.P_neg|pct|0}} | {{j:struct:structlight/out/mc_q28b.json#5.patch_kg_half|x|3}} |
| 32 plies wide | {{j:struct:structlight/out/mc_q28b.json#6.MS_base|x|2}} | {{j:struct:structlight/out/mc_q28b.json#6.P_neg|pct|0}} | {{j:struct:structlight/out/mc_q28b.json#6.patch_kg_half|x|3}} |
| 8 plies + 8 spar-cap plies | {{j:struct:structlight/out/mc_q28c.json#1.MS_base|x|2}} | {{j:struct:structlight/out/mc_q28c.json#1.P_neg|pct|0}} | {{j:struct:structlight/out/mc_q28c.json#1.patch_kg_half|x|3}} |

::gen struct.q28fin | Left: fin-case margin at 28 kPa by ply count and fin configuration. Right: P(MS < 0) against patch mass for the standard and wide patch. The dashed line is the 1 % target. | structlight/out/g_fin_q28.json, mc_q28b.json (PR #76 branch)

The gains saturate because the governing element is far-field skin bending in the wing, so a local patch or spar cap cannot reach the margin of about +0.9 that 1 % would need with a 25 % load σ. The 1 % target is met instead by cutting the fin-load uncertainty: a SAS sideslip and rudder limiter that caps the fin load (σ 8 %) needs MS at least +0.42, which the 24-ply patch (+0.43) just reaches (16 plies gives about 2 %). Booked by the structure thread (hand-typed, BUILD_STRUCTURE.md 10.7): the 24-ply patch, +0.052 kg per half or +0.104 kg total over the 8-ply patch, plus a fin-load limiter requirement on the SAS (section 8). A spar-backed hard point was not modelled.

### 9.13.4 Fuselage, aft module and joints

The fuselage is rezoned (<code>fus_sizing_G.json</code>): Z1 nose and inlet lip (x 0 to 0.35 m), Z2 avionics and canard (0.35 to 1.0 m), Z3 fuel bay (1.0 to 1.434 m), Z4 engine bay (1.434 to 1.85 m, BMI skin with aerogel) and Z5 aft structural tube (1.85 to 2.5 m, SS321 0.9 mm). Hand-typed from BUILD_STRUCTURE.md 10.2 and 10.3:

- Pod cut-out: finite-element peak 488 MPa (rim 16×4 mm; 20×5 455; 24×6 439; no pod 66) is a sharp-corner singularity; build with at least a 10 mm corner radius and a 2-ply face doubler (+0.01 kg). Hand check: net section × 1.8 × K<sub>t</sub> 2.5 is about 170 MPa against 350 allowable.
- Both wing-root spar frames (x 1.87 and 2.07 m) sit on the hot module: Ti-6Al-4V frames (+0.04 kg each; 7075 is limited to about 120 °C). The chute hardpoint moves to the cold x 1.85 m frame.
- Z5 module shell: SS321 0.9 mm, buckling MS +15.6 on M 236 N·m and V 1,044 N; it is over-strength by an order of magnitude (thermal and stiffness set it, not strength).
- Slip joint moves to the engine and module interface at x about 1.85 m; the flux falls to 14 kN/m from 23.4, so the F.2 5-ply doubler goes back to 4 plies (−0.006 kg).

Shell temperature (analytic, liner 1100 K wet and 1050 K dry, blanket k 0.05 W/m·K ASSUMED), from <code>aft_thermal_G.json</code>:

| Outer shell, °C | bare | 2 mm blanket | 4 mm | 6 mm |
|---|---:|---:|---:|---:|
| Flight M 1.05, 9 km | {{j:struct:structbuild/out/aft_thermal_G.json#flight M1.05 9 km.0 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#flight M1.05 9 km.2 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#flight M1.05 9 km.4 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#flight M1.05 9 km.6 mm blanket.Ts_C|x|0}} |
| Flight dry M 1.1, 4 km | {{j:struct:structbuild/out/aft_thermal_G.json#flight dry M1.1 4 km.0 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#flight dry M1.1 4 km.2 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#flight dry M1.1 4 km.4 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#flight dry M1.1 4 km.6 mm blanket.Ts_C|x|0}} |
| Ground, 25 m/s fan | {{j:struct:structbuild/out/aft_thermal_G.json#ground fan 25 m/s.0 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#ground fan 25 m/s.2 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#ground fan 25 m/s.4 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#ground fan 25 m/s.6 mm blanket.Ts_C|x|0}} |
| Ground, still air | {{j:struct:structbuild/out/aft_thermal_G.json#ground still air.0 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#ground still air.2 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#ground still air.4 mm blanket.Ts_C|x|0}} | {{j:struct:structbuild/out/aft_thermal_G.json#ground still air.6 mm blanket.Ts_C|x|0}} |

::gen struct.aftthermal | Outer shell temperature of the aft module against blanket thickness for the four cases, with the CFRP and BMI limits. | structbuild/out/aft_thermal_G.json (PR #76 branch); ASSUMED conductivity

Build: a 2 mm aerogel blanket on the module shell (+0.09 kg) brings the flight temperature to about 66 °C. The ground-run fan (25 m/s or more) and the 60 s cool-down of section 9 stay mandatory: still air exceeds the BMI and titanium-adhesive limits even with the blanket.

### 9.13.5 Saving candidates, each tested (hand-typed, BUILD_STRUCTURE.md 10.4)

| Candidate | Verdict | kg |
|---|---|---:|
| Delete side hatches | confirm, conditional (uncut shell buckling factor 3.8 vs 1.39 capped; engine access by splitting the 1.434 and 1.85 m joints) | −0.17 |
| Delete down tip fins | confirm structurally (stability by six-DOF) | −0.15 |
| Module shell as the structural aft body (drop the 0.35 kg Ti Z5 tube, add 0.15 kg of flange and blanket) | conditional on the engine thread | −0.20 |
| Slip doubler 5 to 4 plies | confirm | −0.006 |
| Thin-ply faces, paint-free finish, lattice brackets | reject | 0 |
| 8 to 6 patch plies | hold | −0.012 |
| Added: blanket +0.09, Ti frames +0.08, corner doubler +0.01 | | +0.18 |

Net −0.35 kg if all conditional items hold (−0.15 kg without the module-shell item); the 24-ply fin patch of 9.13.3 (+0.104 kg) is not in that sum and must be added. REV_G1.md lists the Ti frames (+0.08 kg) and the 2 mm aerogel (+0.09 kg) as open rows not yet in the bill.

::open Source conflict: BUILD_STRUCTURE.md 10.1 says "Build: 8-ply patch (kept), up fins only" with MS +0.16, while 10.7 books a 24-ply patch (MS +0.43, +0.104 kg) and a fin-load limiter; the 8-ply case has P(MS < 0) of {{j:struct:structlight/out/mc_q28.json#P_MS_lt_0|pct|0}} and the 24-ply case {{j:struct:structlight/out/mc_q28b.json#3.P_neg|pct|0}}, so neither reaches the 1 % target without the limiter. The package follows 10.7 (later).
::open Source conflict: the structure thread books the down-fin deletion at −0.15 kg; the Rev G.1 joint table (<code>gj.fins</code>) uses the same lever, but with the fin load now carried by the up fin alone the margin depends on the unrun G.0 sideslip CFD.
::open The 28 kPa cap is an operating limit, not yet a flight-control requirement: the SAS must hold q at or below 28 kPa in climb and descent (section 8) and the V-n diagram at the cap on the 0.20 m² wing at the G.1 mass is not drawn.
::open Awaiting rerun: wing and fuselage finite-element at the G.1 gauges, the joints model (wing-lug stack with Ti frames), the G.0 sideslip CFD for the fin load, coupons for the allowables (set X1).
