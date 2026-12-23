# Rev G.2 rc8: belly main-gear (variant c) mechanism check

Script and numbers: `analysis/gear_belly/belly_gear.py`, `belly_gear.json`. Every number is a screening value; inputs are ASSUMED unless a source is named. Stations: axle x 1.67 m (5.48 ft), track 0.48 m (18.9 in), H 0.35 m (13.8 in) with nose leg +60 mm, CG 1.400 m full / 1.573 m landing, wheel 50 x 20 mm (1.97 x 0.79 in), pivot on the belly frame at z -0.100 m, y +-0.030 m.

## Verdict
Belly stowage is **feasible but not as simple as the rc8 text assumes**. Three things change the booking:
1. **A rigid leg cannot stow flat from a 43 deg splay.** Leg axis to axle is 47 deg and that angle is fixed by the fork. A single swing leaves the collapsed leg 43 deg off the horizontal, so the pivot sits 82-102 mm above the wheel (z -31 to -11 mm): inside the engine casing zone. A **wheel-fold hinge** (axis along x, 43 deg) is mandatory, on top of the skew swing (90 deg about an axis 43 deg from horizontal). This is a custom mechanism, driven by a slaved link.
2. **A shrink strut that reuses the oleo stroke is not drivable by the swing servo.** Collapsing 0.19 m compresses the gas spring from 155 N preload to about 450 N at 0.15 m and 770 N at 0.19 m (ASSUMED 15 mm bore, 127 psi, 0.268 m chamber, n 1.3): 62 J per leg. A 12 mm drum on an X10 pulls 86 N. It needs its own gearmotor per leg (about 8 W mechanical over 8 s, 21 W over 3 s) or a **separate non-gas shrink stage plus a trailing-link shock** (option B below).
3. **Mass credit is thinner than booked.** Hardware net +0.20 kg (range +0.10 to +0.30) against d3; the structure credit (S52 -0.160, S48 -0.049) brings it to about **-0.01 kg** (range -0.11 to +0.09 with credit, +0.10 to +0.30 without). rc8 books -0.07 kg. **Recommend booking 0.0 kg until structure confirms S52 and S48 vanish.** See mass table.

Nothing found makes belly infeasible. Tyre, brake, heat, track and stroke all close. The fallback if the fold or shrink fails bench test is wing-root d3e/d3f (+69-71 N, past the dash cliff) or accepting belly c as a fixed-wheel-pocket with a simpler **trailing-link leg (option B)**.

## 1. Kinematics
| Item | Value |
|---|---|
| Leg pivot to axle (extended) | 0.308 m (12.1 in), splay 43 deg from vertical (rc8 text said 38 deg; 43 deg follows from pivot y 0.030, axle y 0.240, z -0.100 to -0.325) |
| Angle leg axis to axle | 47 deg (invariant for a rigid fork) |
| Swing from stowed (leg forward along -x) to down | 90 deg about an axis in the y-z plane, 43 deg from horizontal |
| Wheel-fold hinge | 43 deg, axis along x, linked to the swing (4-bar or cam, workshop-buildable, about 0.015 kg per leg) |
| Collapsed length | 0.12 m (0.308 - 0.19 stroke); wheel centre stows at x about 1.55 m, inside the drawn plateau x 1.50-1.76 |
| Stowed envelope | wheel flat z -0.103 to -0.123 m; leg tube 18 mm at z -0.113 (2.4 mm clear of the 1.6 mm door at -0.1246); nothing intrudes above the skin line z -0.0986 except the pivot and fold hinge (at the belly frame) |

**Fold direction.** Forward stowing (wheel ahead of the pivot) makes retraction opposed by air and extension air-assisted, so a jam fails **stuck down** (abort), not stuck up (belly landing). That is the preferred failure order from the earlier gear thread. Down-lock needs a hard stop in the extension direction (air drives the leg past vertical).

**Option B (recommended to study, not drawn): trailing link.** Rigid leg 0.17-0.20 m, rocker about 0.15 m with an in-line air-oil shock, no shrink stage. Collapsed length about 0.20 m puts the wheel at x about 1.45 m, so the plateau extends 0.10 m forward (frontal area unchanged; wetted +0.01 m2). It removes the 62 J drive (-0.14 kg of gearmotors and lanyard; shock force at 4 g about 1 kN needs a custom shock). It trades one hard mechanism for another; the successor should size it.

## 2. Smallest stowed envelope for CAD
Frontal area is half-ellipse width x depth; rc8 booked +40.4 N for 22.9 cm2 (CFD, untuned OML, front +34 N over x 1.6-1.9). Linear scaling is the only available estimate (the wing-root fairings showed it does not hold when a swept LE is crossed; belly has no LE crossing).
| Layout | Width x depth (mm) | Frontal (cm2) | Drag if proportional (N) |
|---|---|---|---|
| gear_c as drawn, wheels side by side | 112 x 26 | 22.9 | 40.4 |
| tandem on the centreline (needs staggered stow) | 62 x 26 | 12.7 | 22.4 |
| tandem, wheel top 4 mm into the 8.6 mm gap | 62 x 22 | 10.7 | 18.9 |
| tandem, 14 mm wheel, top into gap | 62 x 16 | 7.8 | 13.8 |
- gear_c is already at the side-by-side minimum (two 50 mm wheels + 6 mm gap + 8 mm skin). No further width is available there.
- **Tandem cuts 45 %** but needs the two wheels 56 mm apart in x when stowed with equal deployed axle x: one leg collapses 56 mm longer than the other (or stows aft, which puts the extension against the air). Unsolved; the CAD thread should draw it only with a 10 mm stagger test first.
- Sinking the wheel top into the gap puts rubber 4 mm from the casing zone; the tyre estimate below allows it only with the blanket.
- Cheapest reduction: depth. 26 mm = 20 wheel + 4 clearance + 1.6 door + 0.4; 24 mm with 1 mm clearances saves about 1.7 cm2 (3 N).
- Recommend CAD **gear_c2 = tandem 62 x 22 mm** if the stagger works, else keep 112 x 24.

## 3. Track, tip-over, crosswind
| Check | Result |
|---|---|
| Lateral tip (static) | 32 deg (h_cg 0.38 m ASSUMED) |
| Turnover angle | 64.2 deg at full-fuel CG 1.400 m, 60.3 deg at landing CG 1.573 m; the 63 deg convention is exceeded at full fuel; track for 63 deg is 0.508 m (CG 1.400) or 0.427 m (CG 1.573) |
| Crosswind (crude, as gear_stow_cd_G2) | 10 m/s tips from about 34 m/s (66 kt); 5 m/s from about 47 m/s (92 kt), so wing-low technique is required in both; keep the 5 m/s limit for first flights |
The 63 deg figure is a transport-aircraft convention; I would not widen the belly track for it, but the structure and flight-test thread should know takeoff rolls at full fuel are 1 deg over. Tip-back and tail scrape are unchanged from the screening (axle x 1.67, H 0.35: tip-back 16.0 deg, scrape 19.9 body / 16.3 fin).

## 4. Wheel, tyre and brake
- 50 x 20 mm wheel (the rc8 size) turns 26,500 / 27,500 / 30,650 rpm at 135 / 140 / 156 kt (V / pi D). The only published JP Hobby 50 mm braked wheel I found is 50 x **16** mm, 187 g listed (pair vs single not stated), 4 mm axle, no load or speed rating: [motionrc.com, JPH6001-101](https://motionrc.com/products/jp-hobby-electric-brakes-with-50mm-1-96-x-16mm-rubber-wheels-for-4mm-axles-jph6001-101). A 20 mm width is the rc8/gear thread assumption (JP50MMWBS, unpublished). **Spin and load test is a gate.**
- Static load 84 N per main; ultimate 589 N (gear thread), about 2.4 MPa on an assumed 12 x 20 mm patch.
- Braking: friction-limited torque 0.73 N m per wheel (mu 0.35, 84 N, r 25 mm). With chute landing energy 9.6 kJ (4.8 kJ per wheel) a 0.044 kg steel rotor rises about 218 K (cap 350 K). Brakes are a minor decelerator; the chute is the stopper. Strip 2,900 ft (880 m) is unchanged by belly vs wing-root since axle station and track are the same.

## 5. Heat
Casing 250 C ASSUMED gives 3.8 kW/m2 radiant. Lumped 35 g tyre, 12 min:
| Case | Tyre end temperature |
|---|---|
| ramp 20 C, no blanket | 88 C |
| ramp 20 C, foil + felt | 25 C |
| cruise at 8 km (-37 C), foil + felt | -32 C |
| 300 C casing, foil + felt | 27 C |
88 C is below a typical rubber limit but above my comfort for a braked, loaded tyre, and the model ignores the skin and 8.6 mm gap between casing and pocket (conservative). Keep the 0.02 kg blanket; **bench test**: heat a mock casing plate to 250 C and measure pocket temperatures.

## 6. Retraction torque (forward fold, air-opposed)
Leg 18 mm fairing, Cd 0.5, wheel edge-on Cd 1.0 at arm 0.30 m:
| Speed (kt) | Air torque (N m) | Ratio needed (KST X10 Pro, 1.03 N m stall, 50 % derate, 1.25 margin) |
|---|---|---|
| 120 | 1.7 | 4.1 |
| 150 | 2.7 | 6.5 |
| 185 | 4.1 | 9.9 |
The rc7 4:1 toggle works only below about 120 kt; liftoff is 119-127 kt and retraction completes at 170-185 kt (six-DOF). Use 25-40 kg-cm servos with a 6:1 end-of-travel crank, or retract at 125 kt before accelerating, or add the gas-assist. Extension is air-assisted and falls free to a hard stop.

## 7. Door scheme
Two 1.6 mm leaves hinged on the centreline, opening down to hang vertical (26 mm) between the legs, clear of the leg arc (the leg crosses y 0.056 at z -0.128). Doors open before swing, close after the wheel fold (link-driven, no extra servo). With gear down the doors stay open (rating 150 kt gear-down limit). A jammed-open door in the dash costs the gear drag again: add a door-closed microswitch to the pre-dash checklist.

## 8. Loads at the belly attachment (per main, ultimate, ASSUMED)
Loads: 578 N vertical, 289 N drag, 257 N side. Plane model: pivot y 0.030 z -0.100, side brace from 55 % of the leg to a frame anchor at y 0.085 z -0.098.
| Case | Brace (N) | Pivot reaction (N) |
|---|---|---|
| vertical only | 2,407 | 1,044 outboard, 1,591 up |
| vertical + side outward | 1,260 | 289, 558 |
| half vertical + side inward | 2,350 | 1,276, 1,829 |
Roll moment about the pivot 121 N m; drag couple 52 N m. The short pivot-brace base (55 mm) is why loads are 2-3 times the vertical load. Structure should check: pivot lug 1.6-1.8 kN class, brace anchor 2.4 kN, a belly frame ring at x 1.58 (FUS-301) plus a second ring at x about 1.76, brace anchor moved outboard to y 0.11 (cuts brace load by about 30 %, not run). Lateral hardpoint spacing is only 60 mm, so the hardpoint should be one machined pivot bracket across both legs.

## 9. Mass (pair, kg, ASSUMED)
| Line | kg |
|---|---|
| shrink drive (2 gearmotors + lanyard and lock) | +0.140 |
| wheel-fold hinge and link | +0.030 |
| belly pivot hardpoint, frame ring, brace anchors | +0.050 |
| 25-40 kg-cm swing servos (+0.02 each) | +0.040 |
| heat blanket and foil | +0.020 |
| longer oleo, stroke 0.19 m | +0.040 |
| larger doors | +0.005 |
| belly skin 0.042 replaces d3 shells 0.076 | -0.034 |
| d3 skew unit replaced | -0.040 |
| d3 knuckle replaced by fold link | -0.050 |
| **hardware net vs d3** | **+0.201** |
| S52 saddle/band/lugs and S48 well doubler removed (needs structure to confirm) | -0.209 |
| **net with credit** | **-0.008** |
Gear plus chute vs the rc7 booking (1.72-1.78 kg incl. chute 0.22): **1.71-1.77 kg with the credit, 1.92-1.98 kg without.** Option B drops the shrink drive (-0.14) and adds a custom shock (+0.03): net about -0.12 kg with credit.

## 10. Bench tests needed (add to TEST_PROCEDURES.md)
- T10 **Fold link:** 200 cycles, wheel flat within +-1 mm, 12 min at 100 C chamber; no jam with the tyre loaded by a spring.
- T11 **Shrink drive:** pull oleo 0-0.19 m measuring force (expect 450-770 N) and current; 50 cycles; verify the gas force curve or replace the gas spring.
- T12 **Retract under air load:** wind tunnel or truck-mounted at 120-185 kt dynamic pressure on the faired leg and wheel; measure torque (expect 1.7-4.1 N m).
- T13 **50 x 20 wheel:** spin to 36,800 rpm, load 589 N, 5 min at 156 kt-equivalent; brake 4.8 kJ.
- T14 **Heat:** mock casing at 250 C for 12 min, thermocouples on tyre, rotor, servo and lanyard.
- T15 **Door/ground:** door-closed switch repeatability, door jam open at 150 kt gear-down limit.

## 11. Risks and fallback
| Risk | Effect | Fallback |
|---|---|---|
| Fold link jams | stuck down (forward fold): abort | none needed; open doors |
| Shrink drive too heavy or gas spring too stiff | +0.14 kg | trailing link (option B) |
| 50 x 20 wheel fails spin test | wheel 65-75 mm doubles frontal | wing-root d3 family or 45 x 14 mm wheel |
| Structure cannot absorb 2.4 kN at 55 mm base | frame +0.05-0.10 kg, credit lost | wing-root (past dash cliff): accept belly with 0.0 mass credit |
| Tandem stagger unsolvable | stays 22.9 cm2, +40 N | drag-cut CFD of gear_c2 side-by-side 112 x 24 |
No finding makes belly stowage infeasible. Treat -0.07 kg booking as unproven; book 0.0 kg.

## Sources and basis
gear_f/ JSONs (gear_stow_cd_G2, gear_speeds_G2, gear_sink27_G2, gear_d3_review_G2, gear_d2_mass_G2), cadasm/g2/oml3d/gear_c README and GEAR_VARIANTS.md, docs/revG/REV_G2_RC8_GEAR.md (PR #121), JP Hobby product page above. No vendor contact. Published data is limited to the wheel; shrink-strut and trailing-link parts have no published COTS data, so both are workshop designs.

# Addendum: option B (trailing link, no shrink stage) sized
Script `analysis/gear_belly/option_b.py`, `option_b.json`. **This corrects the 0.10 m plateau extension quoted above: it is 0.24 m.** Same screening basis as option A.

## Kinematics
Rigid arm 0.232 m (9.1 in) from the belly pivot (x 1.521 m) to a rocker hinge at y 0.240, z -0.200 m, arm splay 64.6 deg from vertical (flatter than A's 43 deg). Rocker 0.195 m (7.7 in) trails aft in the x-z plane, mean 50 deg from vertical, +-30 deg swing: vertical wheel travel 0.149 m, axle at x 1.67 m, so the axle station is unchanged (nose load, tip-back, scrape as before). The 43 deg wheel-fold hinge is still required (the rocker hinge axis lies along the axle, so it cannot flatten the wheel). Forward fold keeps the stuck-down failure.
**Stowed:** arm forward along -x, rocker folded along it, wheel centre at x about 1.31 m, plateau starts about 1.26 m instead of 1.50 m (+0.24 m, 9.5 in). The pocket stays outside the skin line, so it does not touch the tank; the wheel moves forward from the casing (x 1.43-1.78) and sees less radiant heat than A.

## Tandem 62 x 22 mm (CAD test)
**Helps.** The 56 mm stagger of the two stowed wheels comes from folding the left rocker forward over its arm and the right aft (the rocker hinge already exists), with equal deployed axle x. Option A had no spare degree of freedom for this. It needs a CAD check that the folded rocker and wheel stay inside the 22 mm depth with the 20 mm wheel and an 18 mm arm tube beside it (tight; 22 mm leaves 2 mm).

## Energy at 140 kt minimal flare (sink 2.7 m/s)
Kinetic energy per main 31 J (87 % of 19.6 kg landing weight on mains). Wheel travel 0.149 m at the 385 N limit load (n 4): 46 J at 80 % efficiency, margin 1.48 (A: 0.19 m shrink with 0.151 m working stroke, same margin). A rocker multiplies shock load: with a 60 mm shock arm the shock sees 959 N at limit over 60 mm (coil rate 16 kN/m); with 90 mm arm 639 N over 90 mm (7.1 kN/m). A gas shock would need a 25-35 mm bore, so use a **coil-over spring with a separate oil damper** (workshop design, a spring alone gives lower energy efficiency than an oleo, so ASSUMED 0.8 needs the drop test T5). No COTS part with published data covers 640-960 N at 60-90 mm travel; RC-car shocks top out at about 100-200 N (not checked against a datasheet, ASSUMED).

## Retract torque and servo
Arm 0.232 m, rocker and wheel in the air (forward fold, opposed): 2.7 / 4.2 / 6.3 N m at 120 / 150 / 185 kt, **55 % more than A**. KST X10 Pro (1.03 N m stall, 50 % derate, margin 1.25) would need 6.5 / 10.1 / 15.3 to 1, so use 25-40 kg-cm servos with an 8-10:1 end-of-travel crank, or retract at 125 kt before accelerating. Extension is air-assisted, same as A.

## Mass (pair, ASSUMED)
| | A (shrink) | B (trailing link) |
|---|---|---|
| leg hardware: arm tube 0.12, rocker plates 0.06, spring/damper shock 0.08, bearings 0.02 vs d3 oleo 0.288 | +0.040 (longer oleo) | -0.008 |
| shrink drive (2 gearmotors, lanyard) | +0.140 | 0 |
| fold hinge, hardpoint, servos, blanket, doors | +0.145 | +0.145 |
| skin, skew unit, knuckle replaced | -0.124 | -0.124 |
| 0.24 m longer fairing skin and doors | 0 | +0.036 |
| **hardware net vs d3** | **+0.201** | **+0.049** |
| with S52 and S48 credit (-0.209) | -0.008 | **-0.160** |
B saves 0.15 kg (0.65 lb). Gear plus chute with credit 1.56-1.62 kg (A 1.71-1.77); without credit 1.77-1.83.

## Drag
Frontal area is unchanged (same 112 x 26 or 62 x 22 mm section), but the fairing is 0.2 m longer: about 0.04 m2 extra wetted area, **about +3 N** (Cf 0.0025 at q 27.5 kPa, ASSUMED). On the dash-cliff fit (about 0.6 % per N) that costs about 2 % of P(dash); 0.15 kg is worth about the same in P(<=25 kg). The net is a wash, so the decision rests on risk.

## Recommendation: B
- B removes the 62 J gas-compress drive, the gearmotors and their second failure path (a shrink stage that does not shrink fails stuck-down as well, but adds bench-test items T11), and gives the freedom the tandem stow needs.
- B costs: +55 % retract torque, +0.24 m of fairing, 640-960 N shock loads at a rocker hinge, and a custom shock with no published COTS data.
- Choose B if CAD closes the arm, rocker and wheel-fold inside the 26 mm band (22 mm for tandem) by the next round; otherwise keep A. Both carry the same fold hinge, 50 x 20 wheel spin test and attachment loads. B's rocker hinge adds a bearing load: (pin reaction about 385 N plus the shock reaction of 640-960 N, to be resolved by structure).
Added bench tests: **T16** coil-over and damper drop test at 2.13 and 2.7 m/s (peak 450 N, rebound within 1 s); **T17** rocker hinge cycle (10,000 rocker swings at +-30 deg, no play).

# Addendum 2: servo placement and inherited MG parts (after structure check, PR #124)

## Inherited MG-110 / MG-114 / MG-115 (0.063 kg)
My d3 deletions covered only the skew unit (-0.040), knuckle (-0.050) and shells (-0.034). **MG-110 saddle (0.008), MG-114 doubler (0.010) and MG-115 band (0.045) stay in the d3 gear mass and I did not delete them**, and I replaced them with a 0.050 kg hardpoint line. Structure's numbers therefore apply without double counting: hardpoint 0.253 replaces the 0.050 and the inherited 0.063 is deleted. Corrected pair totals (kg, vs d3, ASSUMED):
| | Hardware net | With S52/S48 credit (-0.209) |
|---|---|---|
| A (shrink) | +0.201 - 0.050 + 0.253 - 0.063 = **+0.341** | **+0.132** |
| B (trailing link) | +0.049 - 0.050 + 0.253 - 0.063 = **+0.189** | **-0.020** |
Gear plus chute vs the rc7 booking: B 1.70-1.76 kg with credit, A 1.85-1.91 kg. rc8 books -0.07; the supported booking is **0.0 kg for B, +0.13 kg for A**.

## Retract servo placement
Needed torque (B, forward fold, air-opposed): 2.7 / 4.2 / 6.3 N m at 120 / 150 / 185 kt. A 25 kg-cm servo (2.45 N m stall, ASSUMED about 40 x 20 x 38 mm, 0.045 kg) through a 4:1 end-of-travel crank gives 9.8 N m, 4.9 N m at 50 % derate, margin 1.25 up to about 147 kt; an 8:1 end ratio reaches 185 kt. The X10 Pro (10 mm thick) cannot do it: 4:1 gives 2.1 N m derated, which is below the 120 kt load (3.3 N m with margin).
**Option B fits the servos inside the pod with no fuel cost.** The pivot is at x 1.521 and the plateau runs to x 1.76, leaving x 1.55-1.76 m (0.21 m) aft of the pivot free of wheel and arm. Two 40 x 20 x 38 mm servos lie flat side by side (60 mm wide inside the 62 mm tandem or 112 mm side-by-side section, 20 mm of the 24 mm internal depth) at x about 1.60-1.70, with a pushrod forward to each crank. This region is under the casing (x 1.43-1.78): wrap the servos in foil and felt (the 0.02 kg blanket already booked); lumped estimate at 250 C casing, 12 min: unblanketed 5.8 W on the servo top, about 0.3 W with foil and felt (+3 K), so servo case stays near ambient. Servo temperature rating not checked: bench test T14 includes it.
**Option A does not fit them:** pivot x 1.67 leaves only 0.09 m to the plateau end, and the closure aft of 1.76 loses depth. Servos would go inside the skin at x 1.2-1.35 behind a 25 x 40 mm pass-through, 0.1-0.2 L of volume. Tank 6.87 L vs 6.1 L needed for 4.90 kg leaves 0.7 L spare, so the fuel stays 4.90 kg, but the spare is gone. Alternative drives for A: a remote servo with a pushrod, or retract at 120-125 kt with gearing 6.5:1 (the 4:1 toggle cannot reach it).
**Mass:** servo pair +0.040 kg over two X10 is already in both tables. No change, no extra fuel volume for B.

## Effect on the recommendation
Structure's hardpoint (0.253 kg) leaves A heavier: A is now +0.13 kg while B is 0.0 kg, and only B has a place for the servos. **B is now the recommendation, not just a preference**; A stays as fallback only if CAD cannot close the B rocker and wheel fold within the 26 mm band.

# Addendum 3: true enclosing section and the B fold (after CAD packing)
Script `analysis/gear_belly/section_pack.py` (raster 0.5 mm, convex hull of wheel rectangles plus 3 mm clearance and 3.6 mm door, body circle r 98.6 mm); `section_pack.json`, `section_pack_wheels.json`. My numbers run 10-15 % below CAD's 33.9 cm2 for the flat 50 x 20 side-by-side case (clearance assumptions differ); trends matter, not the last digit.

## 1. The CFD'd gear_c under-states the section
CAD is right: the 112 x 26 ellipse (22.9 cm2) does not contain the flat wheels, whose edges at |y| 53 mm reach z -123 mm while the body circle is already 18 mm higher there. The enclosing section is **29-34 cm2 (+30 to +48 %)**. The +40.4 N CFD number belongs to the smaller shape. Scaling it linearly (ASSUMED, belly has no LE crossing) gives **about +53 to +60 N**, which sits at the dash-cliff 50 % point (60 N), not on the +40 N adoption rule. **gear_c2b / c3b need their own CFD before rc8 keeps a belly booking.**

## 2. Minimum enclosing sections (cm2, width mm)
| Wheel | Side-by-side | Tandem, wheel only | Tandem + beside 14 x 22 mm arms |
|---|---|---|---|
| 50 x 20 (rc8) | 29.1 (112) | 14.5 (56) | 23.4-25.7 (90) |
| 50 x 16 (JP6001-101, published) | 24.6 (112) | 12.2 (56) | 22.9 (90) |
| 45 x 14 (JP6001-100, published) | 20.3 (102) | 10.1 (51) | 21.1 (85) |
Sources: [50 x 16](https://motionrc.com/products/jp-hobby-electric-brakes-with-50mm-1-96-x-16mm-rubber-wheels-for-4mm-axles-jph6001-101), [45 x 14](https://motionrc.com/products/jp-hobby-electric-brakes-with-45mm-1-77-x-14mm-rubber-wheels-for-4mm-axles-jph6001-100), no load or speed rating on either. Wheel tilt to follow the body circle gave no gain (a flat wheel at 0 deg won the sweep; coarse). A 18 mm round arm in place of the 14 x 22 box adds about 1.3 cm2. A box arm 14 x 22 mm has a weak-axis I of 2,900 mm4 vs 2,670 for the 18 x 1.5 round, so it is no weaker (mass +27 %, about +0.03 kg pair).
- **Tandem with arms beside the wheel is not a gain**: it is about the size of the enclosed side-by-side 45 x 14 wheels. Tandem only pays if no arm lies beside a wheel in plan, i.e. the wheel stows ahead of the arm (the c2b fold, plateau from x 1.045).
- **The cheapest real reduction is the wheel**, not the layout: 50 x 20 to 45 x 14 side-by-side takes 29.1 to 20.3 cm2 (-30 %). It needs a 45 mm spin and load test: at 135-156 kt a 45 mm wheel turns 29,500-34,000 rpm (V / pi D), 11 % above the 50 mm case.

## 3. Is there a B fold that keeps the wheel aft of x 1.26?
Reach (arm + rocker with the wheel folded forward in line) is about 0.43 m for any rocker length or angle I tried (0.427 m at gamma 30 deg and 50 deg, 0.425 m at 90 deg), because the stowed chain is nearly the straight line from pivot to axle plus the trail. So **forward in-line cannot get aft of x 1.095** as CAD found. The aft fold needs the wheel centre at least 34 mm from the arm centreline (7 mm half arm + 3 mm plate + 2 mm + 25 mm radius), so wheel y is within 3 mm of the centreline when the arms sit at y +-35 mm. That forces a **tandem with arms beside it** and a **56 mm stagger of the two stowed wheels**, which the equal rockers (same Rk, same arm, same pivot x) cannot give.
Ways to get the stagger, all unsized:
1. **Asymmetric legs**: right pivot 56 mm aft with a shorter rocker (Rk 0.12 m, gamma 50 deg: trail 0.093, so axle x equal) and a longer arm 0.269 m. Needs a +-54 deg rocker swing (0.16-0.20 m of travel at the same load) and different shock geometry per side. Feasible on paper, adds a part number and a mirrored-but-unequal pair (+0.01 kg).
2. **Wheels offset +-12 mm in y** instead of both on the centreline: stagger needed falls to 46 mm, but arms must move to y +-47 mm and section width becomes 106 mm: no gain.
3. **Accept in-line forward, side by side** (c2b): enclosing 29-34 cm2 with 50 x 20, 20.3 with 45 x 14, plateau from x 1.045 (0.455 m longer than A).
## 4. Recommendation after this check
- The belly booking rests on a CFD number for a section that cannot hold the wheels. **Do not keep +40.4 N in rc8**: book **+53 N** (linear scaling to 29 cm2, ASSUMED) until gear_c2b CFD lands, or **+36 N** if the 45 x 14 wheel (20.3 cm2) is adopted.
- A (shrink strut) has its wheels beside the arm in plan the same way, so section area is the same 29 cm2 and no better.
- Best closed case today: **B forward in-line, side by side, 45 x 14 wheels**: 20.3 cm2, plateau from x 1.045, no stagger problem. Mass of 45 x 14 wheels slightly less than 50 x 20 (about -0.02 kg pair, ASSUMED); the drag estimate is the linear scaling of the CFD'd 22.9 cm2 case.
- The 50 x 20 tandem with offset-arm (item 1) is the aggressive alternative (25.7 cm2 but asymmetric legs).
- If neither wheel qualifies in the spin test, belly c loses most of its drag advantage over the +69 N wing-root fairings: about +53 N versus +69 N is a 16 N gain, not 29 N.
Test addition **T18**: 45 x 14 wheel spin to 41,000 rpm (1.2 x 34,000), load 589 N (static ultimate), brake 4.8 kJ.

# Addendum 4: does the gear_d3 mechanism fit under the gear_d3g teardrop?
Scripts `analysis/gear_d3g/stow_check.py`, `stow_check2.py` (ray-cast inside test and nearest-surface distance on the CAD STLs of gear_d3g_cadskin: fairing, body, wing); results `stow_check.json`, `stow_check2.json`. Stowed leg modelled as a straight 18 mm tube (Ti rod 12 mm below s 0.25 m) from the pivot P (1.740, 0.0893, -0.0390 m, standoff 8 mm) to the stowed wheel centre (2.085, 0.115, -0.006 m), as in cadasm/g2/geard3_kin.py. All ASSUMED where noted; no CFD.

## Verdict: it does not fit; the leg is outside the cover for x 1.74-2.04 m
Distance of the leg tube surface beyond the d3g outer surface (mm), at points along the stowed leg:
| x (m) | 1.74 | 1.78 | 1.82 | 1.86 | 1.90 | 1.94 | 1.98 | 2.00 | 2.02 | 2.04 |
|---|---|---|---|---|---|---|---|---|---|---|
| tube outside surface (mm) | 4.9 | 7.3 | 10.8 | 11.5 | **12.3** | 11.1 | 8.2 | 3.5 | 2.0 | 0 |
Why: the straight leg runs from the pivot, 8 mm off the lower flank, to the wheel in the wing root, but the body closes (radius falls) while the wing underside sits at z -0.0075 m. At x 1.9 the leg axis is 15 mm below the wing underside, tube bottom 24 mm below it, against a 10.3 mm cover. The d3g README predicted this ("tube sits proud").
**Wheel.** In y and x the 50 x 20 wheel (y 0.090-0.140) sits inside the 106 mm section with about 8 mm side margin at wheel-bottom height; all disc and door corners are inside the union of solids. **Vertical stack fails by 2.2 mm:** wing 15 mm thick (z -0.0075 to +0.0075), fairing bottom z -0.0184 at x 2.085, 1.6 mm door gives 0.8 mm under the wheel bottom (-0.016) vs the 3 mm each side rule. Needs the bulge at the wheel from 10.9 to about 13.1 mm (earlier gear_d3 raised it to 12.3 for the same reason; this is the same finding with the 3 mm rule).

## Minimum changes
1. **Local depth increase along the leg line**: required fairing depth (leg distance + 0.7 mm wall + 1 mm gap) about 16.9 / 19.3 / 22.8 / 23.5 / 24.3 / 23.1 / 20.2 / 15.5 / 14.0 / 12.0 mm at x 1.74 / 1.78 / 1.82 / 1.86 / 1.90 / 1.94 / 1.98 / 2.00 / 2.02 / 2.04, then 13.1 mm at the wheel (x 2.06-2.14), back to closure. That is a second teardrop under the leg, 24 mm deep at its peak, not a 10.3 mm constant depth.
2. **Oval leg tube 22 x 14 mm** in place of 18 round, short axis radial, pivot standoff 8 to 7 mm: weak-axis I 2,920 mm4 vs 2,670 for the round, strong 6,100, so no weaker; saves about 3 mm everywhere: peak depth about 21 mm. Mass +27 % tube (+0.015 kg per side). Standoff 7 mm leaves 7.8 mm to the casing blanket (>3 mm). Not checked in service orientation.
3. **Wheel bulge** 13.1 mm at x 2.0-2.14 (+2.2 mm; +0.4 cm2).
4. **Pivot hardware**: saddle pedestal 8 mm, drive housing blister 14 mm over 40 x 36 mm at x 1.68-1.72 sit inside the 16.9 mm local depth at 1.74 but 1.68-1.72 need 16-19 mm there too (not meshed).
5. A bent (cranked) leg tube that follows the closing body would cut the peak, but the rigid skew swing envelope changes; not evaluated.
No fix needs a different part of the mechanism: pivot, skew axis and hub fold stay as in gear_d3.

## Frontal area by band (forward-facing, cm2 per side, same method as the d3g README; mine is a proxy that scales the README bands with local depth)
| band x (m) | d3g | with minimum change 1 (depth 24 mm) | with change 2 (oval, 21 mm) |
|---|---|---|---|
| 1.5-1.6 | 0.4 | 0.4 | 0.4 |
| 1.6-1.7 | 4.1 | 5.7 | 4.9 |
| 1.7-1.8 | 7.5 | 13.0 | 11.0 |
| 1.8-1.9 | 6.8 | 15.4 | 13.4 |
| 1.9-2.0 | 3.5 | 7.2 | 6.2 |
| 2.0-2.1 | 0.7 | 0.9 | 0.7 |
| 2.1-2.4 | 1.4 | 1.4 | 1.4 |
| **total** | **24.4** | **44.0 (x1.8)** | **38.0 (x1.56)** |
Drag: d3g measured +21.3 N. Scaling with forward-facing area gives about **+32 to +38 N** with change 1 (the 27.5 kPa x area screen gives only +11 N more, so I take the proportional figure as the cautious one), **+28 to +33 N** with change 2. ASSUMED; needs CFD on a built gear_d3h.

## Comparison and recommendation
| Option | Drag (N) | Mass vs rc7 | Notes |
|---|---|---|---|
| d3g as drawn | +21.3 (CFD) | | does not contain the leg |
| d3g + deep leg teardrop (this addendum) | +28 to +38 (est.) | about +0.02 kg | keeps the drawn mechanism; saddle and band stay (no S52/S48 credit) |
| belly B 45 x 14 wheels | about +36 (est.) | -0.02 net | custom mechanism, wheel unrated |
| belly 50 x 20 | about +53 (est.) | | |
The wing-root teardrop with the leg trough is **no better than belly B with 45 x 14 wheels once the leg is covered**, and keeps the part of the mechanism that is already drawn, the wheel unchanged, and the structure PR #117 design. If the teardrop reaches +28 to +30 N in CFD it is the lower-risk path; if it reaches +38 N the two are equal and the decision rests on the wheel rating. **Ask CAD for gear_d3h (deep leg teardrop with 21 mm peak, oval tube, 13.1 mm wheel bulge) and run it.**
Added test **T19**: the oval 22 x 14 tube in the 3-coupon structure test (bending both axes, 134 N m).

# Addendum 5: fit check of gear_d3h and gear_d3i
Scripts `analysis/gear_d3g/fit_check_h.py d3h|d3i` (ray-cast inside test and nearest-outer-surface distance on the CAD STLs; signed margin, positive inside the outer surface, before the 0.7 mm wall) and the oval stress sweep (`oval_stress.json`). Stowed leg is an oval 22 x 14 mm, pivot standoff 7 mm, orientation scanned (0-165 deg about the leg axis), rod 12 mm, hub block r 12 mm, wheel 50 x 20 mm with 1.6 mm door, saddle pedestal (assumed 40 x 40 mm, 9.5 mm out) and drive housing (40 x 36 mm, 14 mm out at x 1.68-1.72). The pedestal and housing dimensions are my reading of REPORT_PIVOT.md, ASSUMED.

## gear_d3h: nearly fits; proud at three places, thin elsewhere
Best oval orientation: long axis horizontal (phi 0, short axis in the leg-and-vertical plane); the other orientations are worse by 0.6 to 4 mm (phi 90 is worst at -6.6 mm).
| x (m) | 1.74 | 1.76 | 1.78 | 1.80 | 1.84 | 1.86 | 1.90 | 1.94 | 1.96 | 1.98 | 2.00 | rod / hub (x 2.0-2.06) | wheel disc | wheel bottom + door |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| margin (mm) | **-2.6** | **-0.5** | 1.7 | 1.1 | 1.1 | 2.0 | 2.3 | 1.9 | 1.1 | 0.8 | **-2.0** | **-2.1 / -2.5** | 2.6 | 3.3 |
Margin required: 0.7 mm shell wall plus 1.0 mm gap = 1.7 mm.
- **Proud:** x 1.74 by 2.6 mm, x 1.76 by 0.5 mm, x 2.00 by 2.0 mm, rod by 2.1 mm and hub by 2.5 mm at x 2.0-2.06.
- **Thin (< 1.7 mm):** x 1.80-1.84 (1.1), 1.96 (1.1), 1.98 (0.8).
- **Pedestal and housing:** at the centreline of the 40 x 40 pedestal the cover is 3.6-3.9 mm over it; its edges (tangent +-20 mm) are 6-12 mm outside the cover. The housing outer face is 1.5 mm (centre) to 4.4 mm (edge) outside at x 1.68-1.72 (14 mm + 0.7 wall exceeds the 14.5 mm cover by 0.2 mm, and the section is narrow there). If the pedestal and housing are narrower than 20 mm and 36 mm in the tangent direction these shrink; 1.68-1.76 needs the saddle drawn.
- **Wheel:** fits, 2.6 mm margin on the disc, 3.3 mm at the door (3 mm rule met).

### Minimum corrections by x station (depth added to d3h, mm; d3h depth is 0.885 of the earlier table)
| x (m) | d3h depth | add | new depth |
|---|---|---|---|
| 1.68-1.72 | 14.5 | +2 (housing) | 16.5 |
| 1.74 | 15.0 | +4.3 | 19.3 |
| 1.76 | 16.0 | +2.2 | 18.2 |
| 1.78-1.84 | 17.1-20.2 | +0.6 | 17.7-20.8 |
| 1.96-1.98 | 17.9-17.9 | +0.9 | 18.8 |
| 2.00 | 13.9 | +3.7 | 17.6 |
| 2.02-2.06 | 12.4-13.1 | +4.2 | 16.6-17.3, then 13.1 at the wheel |
The depth is added toward the lower side (the leg stays put; this is the fairing deepening). Alternative for x 2.00-2.06: use the 12 mm rod in a 10 mm shaped sleeve and shorten the hub block (r 12 to 10 mm, -0.003 kg) to save 2 mm, so the add falls to +2. Frontal effect: the added depth is a local bump (area +about 3 cm2 per side for the 1.74 ramp and 2.00-2.06 bump); by the d3g README scaling d3h 19.2 becomes about 21-22 cm2 per side, drag about +2 to +3 N on top of the CFD to come. ASSUMED.

## Oval tube: structure and kinematics
- Bending: stress of the oval 22 x 14 mm (I 6,135 / 2,920 mm4, wall 1.5 mm) vs 18 x 1.5 round (I 2,670) at the pivot section, summing both principal axes (conservative), for vertical 578 N, vertical + drag 289 N, vertical + side 257 N each way and side only: ratio **0.54 to 0.88 for every orientation** from 0 to 165 deg. So the oval is never worse than the round; orientation is free for strength, so choose phi 0 for fit. Local buckling of the 14 mm flats at 1.5 mm wall (b/t 9) is not checked; add it to the 3-coupon test T19.
- Mass: oval 99 mm2 section vs 78 mm2: +27 % tube, about +0.015 kg per side (booked in addendum 4).
- Swing envelope: earlier swept clearance of the leg axis to the body is 16.9 mm; the oval's long half-axis is 11 mm, so 5.9 mm, minus 1 mm for the 7 mm standoff: about 4.9 mm against the 3 mm rule (not re-simulated; the earlier run used the axis only). The door slot MG-109 must be widened from 17.7 to 22 mm and the clip-on leg fairing MG-112 redrawn around the oval (3:1 on 14 mm = 42 mm chord). The fork is the knuckle block MG-103 on the hub (hub block r 12 mm in my check): needs a 24 mm round or an oval-to-round adaptor at the hub, 2.5 mm proud at x 2.0-2.06 as above.
- Casing: standoff 7 mm leaves 7.8 mm clear to the casing + blanket (earlier interpolation 8.8 at 8 mm), above 3 mm.

## gear_d3i (6 mm groove): not feasible as drawn
- Without the recess the oval is outside the d3i cover everywhere: -8.3 mm at x 1.74, -4.9 at 1.78, -1.3 to -2.9 from 1.80 to 2.00 (rod -1.5, hub -1.4). With the 6 mm recess (tube centre moved 6 mm toward the body) that gives -2.3 / -0.7 / +1.1 / +3.1 ... +4.5 mm: still proud at 1.74-1.76, thin at 1.78, fine from x 1.80, and the pedestal and housing are uncovered (cover 8.5 mm at x 1.70 as the README says).
- **The groove cannot be cut at the pivot end.** At x 1.74 the outer skin radius is 89.5 mm and the casing + blanket radius 87.6 mm (REPORT_PIVOT.md), so a groove can go at most about 0.9 mm into the skin before it touches the blanket: 6 mm is impossible from x 1.70 to about 1.88 over the engine.
- **Aft of x 1.88 the groove would be in the wing root** (lower skin 0.4 mm; wing 15 mm thick at y 0.10, spar at 30 % chord, well hole already cut at x 1.97-2.03): a 22 mm wide, 6 mm deep, 0.17 m long groove cuts the lower skin and 5 mm of the root core at the highest-bending section. Structure thread must check a local doubler and the 3-coupon test with the groove; I would not rely on it. d3i's frontal gain over d3h is 1.8 cm2 per side (17.4 vs 19.2), about 1.5 to 2 N, not worth it.
Recommendation: **d3h, with the corrections above, as the wing-root candidate; drop d3i.**

## Addendum 6: gear_d3h2 check (same script, oval, best phi 165 deg)
Does **not** fully fit. Oval margin (mm) at x 1.74 / 1.76 / 1.78 / 1.80 / 1.84 / 1.86 / 1.90 / 1.96 / 1.98 / 2.00: 1.5 / 2.3 / 1.5 / 1.3 / **0.8** / 1.2 / 1.9 / **0.9** / **-0.6** / **-1.6**; rod -1.5 and hub block -0.7 (x 2.0-2.06); wheel disc 2.6, door 5.4. Minimum **-1.6 mm at x 2.00** (proud), then thin 0.8-0.9 at 1.84 and 1.96 (target 1.7). The x 1.74-1.78 dip is fixed. Pedestal 40 x 40 mm centred: covered 5.8-7.4 mm on the centreline, tangent edges +-20 mm outside by 6-11 mm, so **a 40 mm pedestal needs local widening** (or narrow it to about 20 mm); drive housing edges outside 3.6-4.4 mm (one corner 12.6 at x 1.72). Fix: add +2.0 mm depth at x 2.00-2.06 (to about 19.6 at 2.00 and 18.4 at 2.06 if the bump follows the earlier table) and +0.9 at 1.84 and 1.96.

## Addendum 7: gear_d3h3 check
Oval margins (mm) at x 1.74 / 1.76 / 1.78 / 1.80 / 1.84 / 1.86 / 1.90 / 1.96 / 1.98 / 2.00: 2.1 / 2.6 / 1.7 / 1.4 / 1.1 / 1.7 / 2.3 / 1.8 / 1.5 / **-1.5**; rod -0.8, hub block -0.7 at x 2.0-2.06; wheel disc 2.6, door 6.7. So d3h3 still does not clear at x 2.00-2.06 (1.5 mm proud) although the depth there is 21 mm, which points to a lateral cause (the leg crosses from the flank to the wing root and the fairing centre path or half-width at x 1.98-2.06 is off the leg line) rather than depth; CAD should check the centre-path y against the leg line (y 0.109-0.115) there. Pedestal (40 x 40, assumed): centreline cover 6.6-7.5 mm, but the +-20 mm tangent edges are outside by 6-11 mm: the flank tangent is nearly vertical, so the shortfall is vertical extent, not width, and widening the flat bottom does not cover it. Housing (40 x 36, 14 mm): outside 3.4-4.8 mm at x 1.68-1.70, covered at x 1.72 (+4.7). A 20 mm pedestal fits the cover on the centreline margins (6.6-7.5 mm); it is realistic only if structure confirms an 8 mm hat of 20 mm footprint on the 100 x 80 flange carries 578 N (not checked). Sizes of pedestal (MG-110) and housing (MG-105, KST X10 30 x 10 x 33.5 mm plus crank) are my reading of REPORT_PIVOT.md and should be taken from the MG-105 and MG-110 sheets before the shape is frozen.

## Addendum 8: correction to the oval stress ratio (agrees with PR #124)
My 0.54-0.88 used a rectangular-tube section (I 2,920 weak axis); a true elliptical 22 x 14 x 1.5 mm ring has I 1,722 mm4 weak axis, so the stress is 1.21 times the 18 x 1.5 round, as structure found, and the 12 mm rod cannot pass a 14 mm minor axis. Structure's machined 24 x 15 bar with a 13 mm bore (elliptical: I about 2,570 weak, about 0.86-0.96 of round) is accepted; mass +0.054 kg per leg replaces my +0.015. Swing clearance to the body falls from about 4.9 to about 3.9 mm (12 mm half-axis) with a 7 mm standoff (casing clearance 7.3 mm): still above 3 mm, but only just, so re-run the swept check with the 24 x 15 section. Slot door MG-109 widens to about 27 mm, MG-112 chord 45 mm, hub block needs at least 24 mm round or the bar's own end boss (it already has a bar of 15 mm minor axis so the rod fits). The fit margins in addenda 5-7 used the 22 x 14 section: the 24 x 15 bar is 1 mm wider and 1 mm deeper, so re-run `fit_check_h.py` with a=0.012, b=0.0075 on the rebuilt fairing.

## Addendum 9: 16 x 1.5 round leg tube (structure section 6)
Mechanism effects: fork, hub, slot door (17.7 to 16 mm), clip-on fairing (chord shrinks) and swing clearance all improve against the 18 round or the oval (swing clearance to body about 16.9 - 8 - 1 = 7.9 mm). Concerns: (1) **13 mm bore on a 12 mm rod leaves 0.5 mm radial**: no room for an O-ring gland (needs about 1.2-1.5 mm) or a liner thicker than 0.5 mm; the oleo gland must be an external end cap (about 20 mm OD boss at the lower end, inside the 21 mm cover) or the rod must be 10-11 mm (hollow 12/8 Ti rod is acceptable for strength but its OD is the same problem; a 10 mm solid Ti rod gives 1.5 mm radial). (2) Piston area falls from 1.77 to 1.33 cm2 (bore 15 to 13): preload pressure rises 33 % (127 to 169 psi) for the same force; fine for a pump-charged oleo, check the valve. (3) Toe: 16 x 1.5 tube alone is about 9 N/mm lateral at the axle (I 1,815 vs 2,670) against the 32 N/mm service requirement, so the down-lock strut MG-106 must carry the lateral stiffness (60 N/mm estimate, ASSUMED); re-check. (4) The 16 x 1.5 was rejected earlier by the gear review at the 134 N m bound (MS -0.11); structure's MS +0.23 uses its own loads, which should be reconciled with the 134 N m figure. Not otherwise a mechanism break.
