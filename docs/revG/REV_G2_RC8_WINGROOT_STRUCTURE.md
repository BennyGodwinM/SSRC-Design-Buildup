# Rev G.2 rc8: wing-root gear under the d3h4 teardrop, structure check

Fairing: /mnt/project-files/cadasm/g2/oml3d/gear_d3h4_cadskin/ (about x 1.28-2.40 m, up to 22 mm deep). Code: `structlight/pivotfe2.py` (PR #117, calibrated: reproduces its 0.94 / 219 MPa / 386 MPa), `structlight/wingroot_rc8.py` (hand checks), results `structlight/out/pv_ped*.json`, `wingroot_rc8.json`. US customary first for reading, SI in parentheses. ASSUMED = no source.

## Answer
1. **Pedestal MG-110: the fairing must enclose 50 mm (x) x 50 mm (tangential) x 8 mm, with lug ears to about 13 mm above the skin; 50 x 40 is the minimum.** The CAD's 40 x 40 x 9.5 fails structurally (skin FI 1.6-1.9, band yields). The "0.004 kg" is the old d3 hat; the real part is already inside S52 (0.006 per side), so mass is unchanged.
2. **Oval tube: the 22 x 14 x 1.5 oval cannot be built.** Its inside minor axis is 11 mm; the 12 mm oleo rod and a 13 mm bore need an outside minor axis of at least 15 mm. The gear check's stress ratio 0.54-0.88 is also not reproduced (my 22 x 14 ring is 1.2x the round tube's stress in the weak direction). A **machined 24 x 15 mm bar with a 13 mm bore** works (0.96x the round's stress, MS +0.67), at +0.07 kg pair against +0.03 booked. Local buckling is not an issue. T19 shrinks to a first-article proof.
3. **Fairing shell: 0.7 mm solid CFRP would weigh about 0.19 kg pair; a 1-ply faces + 1 mm Rohacell sandwich weighs about 0.09 kg.** With bonded flanges, 5-6 ribs per side, doors: **about +0.045 kg over the d3 shells (0.076) booked, range +0.01 to +0.12**, against the +0.03 assumed. Panel flutter fixes rib pitch at 0.2 m (8 in).
4. **PR #115 and #117 results do not change** (the fairing is non-structural and the pivot and well loads are unchanged), with two flags: the 1.2 mm band is a forward-facing ring outside the fairing (drag, not in any CFD), and a hot-rated adhesive is needed.

## 1. Pivot pedestal MG-110
Part sheet gap: MG-110 is "Ti saddle (bonded, bolts secondary)" 0.02 kg in the COTS register (old d3); the saddle, pedestal and band moved into S52 after PR #117. No sheet defines the pedestal footprint. FE sweep on PR #117's own model (x 1.74, R 96.6 mm, saddle 100 x 80 x 1.5 mm Ti, doubler 6-ply, band 1.2 x 25 mm 7075, loads Fz 578, Fx 289, Fy 258 N, Mx 77, My 127 N m ultimate; hat base a x b = fore-aft x tangential, 1 mm wall, 8 mm standoff):

| Base (mm) | Skin FI h 3 / 2 mm | Ti saddle MPa (MS) | Band MPa (yield MS) | Verdict |
|---|---|---|---|---|
| 30 x 24 | 2.05 / 2.55 | 726 (+0.3) | 729 (-0.38) | fails |
| 40 x 40 (CAD assumption) | 1.63 / 1.85 | 477 (+1.0) | 638 (-0.29) | fails |
| 44 x 36 | 1.19 / 1.49 | 408 (+1.3) | 636 (-0.28) | fails |
| 40 x 50 | 2.85 / 3.68 | 726 (+0.3) | 1507 (fails) | fails |
| 40 x 60 | 1.56 / 1.91 | 458 (+1.1) | 989 (fails) | fails |
| 46 x 40 | 1.22 / 1.53 | 275 (+2.5) | 450 (+0.01) | marginal |
| **50 x 40** (PR #117) | 0.94 / 1.17 | 219 (+3.4) | 386 (+0.18) | passes |
| **50 x 50** | **0.55 / 0.68** | 168 (+4.7) | 337 (+0.35) | **recommended** |
| 56 x 44 | 4.2 / 5.1 | 1032 | 2098 | not credible: mesh-alignment artefact (the structured grid gives this at some sizes; same as 'x 1.60' erratic runs), ignore |
Fore-aft length (x) drives it: 40 mm in x fails whatever the width, 50 mm passes. Edge FI still rises with refinement (singular corner, as PR #117), so the 3-coupon test remains the gate.
Hat by hand (50 x 50 x 1 mm box, 8 mm tall; axial 2, bending 36, shear 5 MPa) 72 MPa against Ti 950, MS +12. Wall buckling MS above +2 (PR #117).
**Envelope for CAD (d3h4):** hat footprint 50 x 50 mm centred at the pivot (x 1.715-1.765, tangential +-25 mm), 8 mm high to the pivot axis, lug ears to **13 mm above the skin** (pin axis at 8 mm, ear radius 5 mm), plus the 1.5 mm saddle flange feathered out to 100 x 80 mm and the 1.2 mm band over x 1.7275-1.7525. The fairing here is 16.9-19.3 mm deep (stow check), so margin about 4 mm at the lug top if the roof stays that deep at x 1.715; recheck the forward corner. The current 40 x 40 x 9.5 envelope is 10 mm short in x and 3.5 mm short in height at the lug.

## 2. Oval leg tube
- Section check (`wingroot_rc8.py`): round 18 x 1.5: I 2,668 mm4, area 78 mm2, bore 15 mm. **Oval 22 x 14 x 1.5 ring: I 1,724 (depth bending) / 3,653 (width), area 79 mm2, inside minor 11 mm**. The oleo needs a 12 mm rod plus gland in a 13 mm round bore, so the minor axis must be at least 15 mm (1 mm wall). The gear check's I 2,920 / 6,135 is not reproduced by a 22 x 14 x 1.5 ring.
- **Machined 22 x 15 bar, 13 mm bore:** I 2,243 / 6,438, area 126 mm2, wall 1.0 mm. SRSS 100 N m, both axes summed over orientations 0-165 deg: 377 MPa against 337 MPa for the round (1.12x), MS +0.43 on 7075-T6 Ftu 540 (round +0.60). **24 x 15:** I 2,574 / 8,777, 323 MPa (0.96x), MS +0.67. Choose 24 x 15 (width is free; fairing depth is set by the 15 mm minor axis, 1 mm more than the 14 assumed).
- Mass: 24 x 15 bar 0.42 kg/m, 0.265 m long: 0.112 kg per leg against the round tube 0.058: **+0.054 per leg, +0.11 kg pair**, not +0.015 per side. 22 x 15: +0.036 per leg (+0.07 pair). A round 16 x 1.5 (bore 13) costs 0.051 per leg (lighter than 18 x 1.5) and is 1 mm deeper than the oval; its stress is 1.3x the 18 mm round (MS +0.16, gear review). **A tapered round tube is the lighter alternative** (18 mm at the pivot, 16 mm and then 15 x 1 below s 0.15 m where the bending moment has fallen by half); not designed.
- **Local buckling:** thin oval at the flat ends (radius a2/b = 17 mm): sigma_cr about 1,900 / 1,260 / 870 MPa at 1.5 / 1.0 / 0.7 mm wall with a 0.5 knock-down, 1.7 to 3.8 times yield. Not critical. (The gear check's wall 0.7 mm is the fairing, not the tube.)
- **Oval-to-round hub adaptor:** machine it as one piece: the bar stock is 24 mm round, so the oval is milled over the stowed length and the 24 mm round stays at the hub fork. A separate sleeve would carry the 100 N m as a 4 kN couple over 25 mm: bond shear 5.7 MPa against 7.7 MPa (MS +0.35), so bond plus a 5 mm cross pin; the one-piece route avoids it.
- Bushing spacing 0.12-0.135 m and PTFE-lined bronze stay; the swept clearance (oval half-axis 12 mm now, 4.9 to 3.9 mm left against the 3 mm rule) is not resimulated and is the tightest item.
- **T19:** a 3-coupon bending test is no longer needed for strength with 24 x 15 (stress at or below the accepted round); replace it with a first-article proof (150 N m, both axes, 100 N m limit) and the bushing breakout test. If 22 x 15 is chosen, keep the 3-coupon bend test (1.12x the round).

## 3. Fairing shell (d3h4)
Exposed area per side from the STL (outside the body radius and the wing slab): **about 880 cm2 (136 in2)**, +-20 % (wing planform and thickness taken from the CAD formula, constant chord ASSUMED). Loads ASSUMED: +-15 kPa limit (Cp about 0.55 of q 28 kPa), x1.5 ultimate 22.5 kPa; forward-facing patches near stagnation 1.3 q = 36 kPa locally.

| Shell | D (N m) | Max streamwise panel for flutter (lambda 500, M 1.05) | kg/m2 | Mass pair |
|---|---|---|---|---|
| Solid CFRP 0.7 mm (CAD wall) | 1.57 | 0.165 m | 1.09 | 0.19 kg |
| Solid CFRP 0.35 mm | 0.20 | 0.083 m | 0.54 | 0.095 kg |
| **Sandwich 1 ply + 1 mm Rohacell 71 + 1 ply** | 3.96 | 0.224 m | 0.51 | **0.090 kg** |
Strength (sandwich, 45 mm clamped strip, 22.5 kPa): face 27 MPa, core shear 0.45 MPa against 1.3 (Rohacell 71) ; wrinkling allowable 130 MPa; deflection 0.04 mm. Strength and stiffness are not the driver; **panel flutter and drag-mandated smoothness are**. Panel flutter (flat-panel Dowell parameter, 2 q a^3 / (beta D) below 500, beta 0.32) bounds the unsupported streamwise length: 0.22 m for the sandwich, so ribs every 0.2 m (5-6 per side over x 1.28-2.40), conservative as curvature stiffens the panel. Both a solid shell and the sandwich are acceptable on this basis, the sandwich is half the mass.
**Attachment:** bond the fairing edge flange (8 mm, hot-rated film adhesive, skin 66 C in flight, 150 C ground-run with the fan) to the body skin forward of the wing and to the wing lower skin aft; no screws through the tank wall (x 1.28-1.354 overlaps the tank end). The forward segment (x 1.28-1.9) over the pivot needs an access panel: keep it as a separate removable shell on four M2 nutplates into the saddle flange and band, with the slot door MG-109 (widened to 24 mm) and clip-on leg cover MG-112 on the leg.
**Mass:** sandwich shell 0.090 + flange adhesive 0.009 + ribs 0.010 + doors and clips 0.010 = 0.12 kg pair against the 0.076 kg of the d3 shells it replaces: **+0.045 kg (range +0.01 to +0.12)** against the +0.03 assumed. The 0.7 mm solid shell would be +0.13. Sandwich thickness 1.4 mm instead of 0.7 mm moves the outer surface out by 0.7 mm (inside the 1.7 mm fit margin).

## 4. What changes in PR #115 and #117
- **Well (S48, 0.049 kg):** unchanged. The fairing is non-structural; the doubler FE did not credit the bulge. A bonded sandwich across the well would only see the wing's chordwise strain (the fairing runs along x, the wing root bends along y), and the arc cross-section is soft in y; no strain-sharing credit taken. Wheel clearance at the well is the gear thread's (13.1 mm bulge).
- **Saddle and band (S52, 0.16 kg):** pedestal base 50 x 40 became **50 x 50 recommended** (+0.001 kg, margins up: skin 0.55, band +0.35). All other S52 results stand.
- **Not enclosed: the band.** The 360 degree band (1.2 mm, 25 mm wide at x 1.74) is mostly outside the teardrop (the fairing covers the lower flank). A 1.2 mm forward step is inside the boundary layer (about 10-15 mm at x 1.74), screening drag **about 2-5 N** (ASSUMED, local q fraction 0.2-0.5 of 27.5 kPa on 7 cm2); never in any CFD. Ramp the band edges 10:1 with filler (+0.003 kg) and ask the drag-cut CFD for a ring case.
- **Hot adhesive:** the saddle and band bond at x 1.62-1.76 over the casing and now the fairing sits over it; same temperature rule as the belly check (150 C ground).
- The belly hardpoint (PR #124 first report) is parked; its method and FE files stay for the fallback.

## 5. Unproven
Saddle corner (singular, 3-coupon test); mesh-alignment artefact at some pedestal sizes (grid noise, not physics; 50 x 50 and 50 x 40 pass both h); exposed fairing area +-20 %; pressure coefficients; oval swept clearance; bonded fairing flange peel; panel flutter flat-panel formula (no model of the d3h4 curvature).

## 6. Getting mass back (added 09:20Z, `structlight/mass_back_rc8.py`, `out/mass_back_rc8.json`)
Booked after section 2: 24 x 15 bars +0.11 kg pair, sandwich shell +0.045 kg (rc8 gear +0.155). Model, ASSUMED: leg bending moment falls linearly from 100 N m (SRSS ultimate) at the pivot to zero at the axle (s 0.348 m); tube length 0.265 m; bore 13 mm for the 12 mm rod; 7075-T6 Ftu 540 MPa; margin target +0.25 on ultimate. All masses per airframe (pair) unless stated; 1 N of dash drag is worth about 0.05 kg on the gear thread's own exchange (0.15 kg = 3 N = 2 % P(dash)), and about 1 N per mm of fairing depth (ASSUMED, from +18 to +25 N over a 20 mm mean depth).

**Key finding: the oval is the wrong shape.** Loads are applied in both planes (pitch 58, roll 82 N m), so the strong axis of a 24 x 15 bar is mostly unused material: 0.112 kg per leg against 0.051 for a plain 16 x 1.5 7075 tube that has the same 13 mm bore. The oval buys 1 mm of depth (15 against 16).

| # | Change | Saves (pair) | Margin | Cost in depth / drag | Build effort | Test |
|---|---|---|---|---|---|---|
| 1 | **Round 16 x 1.5 7075 tube (bore 13) in place of the machined 24 x 15 bar** | **0.122 kg** (0.112 -> 0.051 per leg; 0.014 lighter than the rc7 18 x 1.5) | MS +0.23 at the pivot (gear review +0.16 on its 16 x 1.5) | +1 mm deeper than the oval (+1 N ASSUMED, about 0.05 kg) | Easier than the bar: COTS 7075 tube, no oval milling; the hub transition is a plain turned shoulder | Proof 100 N m both axes on the first article; bushing breakout (existing). T19 not needed |
| 2 | Step the tube: 16 mm to s 0.13 m, 15 x 1.0 beyond (turn down one shoulder) | 0.018 kg | MS +0.25 held (round 15: MS +0.25 from s 0.131) | -1 mm at the depth peak (x 1.87-1.94, where the fairing is deepest), so the net drag is below #1's +1 N | One lathe pass, 0.5 mm shoulder; keep the 13 mm bore | Same proof; check the bushing land is inside the 16 mm part |
| 3 | Hollow rod 12 / 8 mm Ti-6Al-4V (tube stock or gun-drilled) | 0.034 kg (0.017 per leg, rod 0.038 -> 0.021) | MS +0.29 at 100 N m (conservative: the rod sees about 30 N m, MS +4) | none (also adds gas volume) | Medium: Ti tube 12 x 2 is not a verified stock item; gun-drilling 8 mm Ti is slow; chrome or nitride the surface anyway | Bend proof 100 N m; gas seal and pressure test (existing oleo tests) |
| 4 | Thin-ply faces 0.085 mm (about 130 gsm) with 1.2 mm Rohacell 71 in the fairing sandwich | 0.019 kg (0.090 -> 0.071 shell) | core shear MS +0.5 at 22.5 kPa; flutter panel limit 0.216 m against 0.20 m rib pitch (tight) | none | Thin-ply prepreg (published 50-100 gsm products); same moulds | Coupon: 3-point bend and flatwise shear; ground vibration of one panel |
| | **Total of 1-4** | **0.193 kg** | | about +1 N | | |
Rc8 gear +0.155 would become **about -0.04 kg** (and the drag-equivalent penalty is about 0.05 kg, so the net recovery is about 0.14 kg).

Rejected or not worth it:
- **Keep the 18 x 1.5 round** (0.058 per leg, saves 0.108 kg against the bars): 3 mm deeper than the oval (+3 N, 0.15 kg equivalent). Round 16 beats it on both counts.
- **Pocket the 24 x 15 bar**: the flank material only helps one bending plane; removing it just turns the bar into a worse round tube. No.
- **Titanium tube** (Ti-3Al-2.5V annealed, ASTM B338 Gr 9 min 620 MPa, 4.48 g/cm3, bore 13): OD 15 fails (MS -0.10), 14.4 x 0.7 fails (MS -0.39) and weighs 0.036 per leg, no lighter than a 7075 15 mm tube; Ti-6Al-4V 14.4 mm (950 MPa) is MS -0.06. The 13 mm bore, not strength, sets the size. No gain.
- **Fewer ribs**: pitch 0.2 m is already at the flat-panel flutter limit (0.216 to 0.224 m); 5 ribs to 4 saves 0.004 kg and breaks it. Keep 5-6.
- **Rohacell 51 or 31 core**: 51 saves a further 0.005 kg but core shear MS falls to +0.12 on assumed pressures; 31 fails (MS -0.31). Not recommended.
- **First-article proof releases a thinner tube** (needs three proof articles to ultimate 100 N m, margin to +0.05): 15.7 mm round to s 0.09 m then 15 mm saves only a further 0.011 kg; not worth the loss of margin on a part with no fatigue data.
Caveats: moment shape and the 100 N m are the gear thread's ASSUMED values; hollow-rod availability unverified; thin-ply allowables and the 130 gsm ply mass are published-range figures (no vendor contact); drag per mm of depth is a scaling guess, +-100 %.

## 7. Recommended leg, load basis, seal and stiffness (added 09:45Z; `leg_loads_rc8.py`, `leg_env_rc8.py`, `leg_stiff_rc8.py`)
**Corrections to section 6:** the 16 to 15 mm step (item 2) is **withdrawn** (with the strut-credited moments it has MS +0.02 at the strut node and stiffness falls to 37 N/mm); the hollow rod is replaced by a 10 mm solid rod (below). Section 6 total becomes about 0.16 kg.

### 7.1 Which design moment is right (answers point 1)
Vector method on the d3 geometry (pivot 1.740, 0.0893, -0.039 m; axle 1.670, 0.235, -0.3467 m; leg 0.348 m; tyre contact 25 mm below the axle), ultimate ground loads Fz 578, drag 289 (spin-up), side 257 N, tube bending = moment about the pivot minus the torque about the leg axis:

| Case | Tube bending at the pivot if the leg is a plain cantilever (N m) | roll plane / pitch plane |
|---|---|---|
| V | 93 | 86 / 37 |
| V + drag (level landing, spin-up) | 109 | 85 / 68 |
| V + side, outboard force (one-wheel, drifting) | **175** | 173 / 29 |
| V + side, inboard | 44 | 1 / 44 |
| V + drag + side outboard (all three, bound) | 188 | 172 / 76 |
So **the gear review's 100 N m (pitch 58 + roll 82) omits the side load, and its 134 N m sits between the level (109) and side (175) cases**. 175 N m is the real cantilever ultimate for a side-load landing (the side load is the friction limit 0.44 x vertical, same limit factor).
**Margin at those loads, plain cantilever, 7075-T6 Ftu 520 MPa (published minimum for drawn tube):** 18 x 1.5: MS +0.41 (109), **-0.12 (175)**, -0.18 (188); 16 x 1.5: +0.08 (109), **-0.33 (175)**, -0.37 (188). At 134 N m: 18 x 1.5 +0.15, 16 x 1.5 -0.12 (reproduces the gear review's -0.11). **So neither tube works as a plain cantilever under a side load: the down-lock strut credit is a condition of the existing 18 mm baseline too, not something the 16 mm tube adds.**
**With the strut credited** (roll plane pinned at the pivot about the retract axis and propped at the node 0.4 L from the axle, pitch plane cantilever; peak at the node, s 209 mm): tube moment 68 (V+D), 74 (V+side out), 79 (bound) N m. **16 x 1.5: MS +0.72, +0.60, +0.49**; 18 x 1.5: +1.25, +1.10, +0.95. The gear review's 100 N m case happens to bound the strut-credited peak (74-79 N m), which is why 16 x 1.5 passed there at +0.16 to +0.23.
**Strut load** from the side case: transverse reaction about 830 N (R = P L/a), axial about 1.2 kN at 45 degrees (ASSUMED line of action) against Pcr 3.76 kN (8 x 1, gear review), yield stress about 53 MPa; the hard stop MG-113 and latch MG-107 must hold the same 0.83 kN. Add to the bench list: **leg proof with the strut: 830 N lateral at the axle, deflection about 9-16 mm, no yield**.

### 7.2 Seal arrangement (point 2)
The 13 mm bore on a 12 mm rod leaves 0.5 mm radial: no room for the 1.2-1.5 mm O-ring gland or a PTFE-bronze bushing in the tube. **I would build the 10 mm solid Ti-6Al-4V rod in the 16 x 1.5 tube (bore 13): 1.5 mm radial fits a 10 mm rod seal and a 1.2 mm PTFE-lined bushing in a gland insert at the tube end, no boss, the tube end stays 16 mm.** Why not the others:
- 12 mm rod with an external end-cap gland: needs a 20 mm boss (+0.007 kg per leg) at x about 2.0, the shallowest part of the fairing, and the thing the fit check calls tightest. 
- Hollow 12/8: needs the same boss, plus Ti tube stock or an 8 mm gun-drilled hole.
Rod bending (bushing at 108 mm from the contact point, extended): 33 / 53 / 57 N m for V+D / side / bound: 10 mm solid MS **+1.84 / +0.77 / +0.65** (Ti 950 MPa); 12/8 hollow +2.9 / +1.5 / +1.3. Rod buckling under 578 N, 0.2 m free length: Pcr 13.8 kN. Gas: the rod seal is on the rod, so the preload force acts on the rod area: 155 N needs about 2.0 MPa (290 psi) with the 10 mm rod (127 psi booked); tube hoop stress at 2 MPa is 8.7 MPa, trivial; piston and charge valve to be checked by the gear thread. Piston: 13 mm OD with a PTFE band as the upper guide; guide spacing at full extension is the 0.115-0.12 m of tube length beyond the stroke (the tube is 0.265 m for 0.15 m stroke).
### 7.3 Lateral stiffness (point 3)
Beam model (mm, N; tube E 71 GPa, rod E 114 GPa, prop at 0.6 L from the pivot). Axle stiffness in N/mm (service requirement 32):

| Leg | Plain cantilever | With rigid strut | Strut node 3 kN/mm | Strut node 1.5 kN/mm |
|---|---|---|---|---|
| 18 x 1.5 + 12 rod | 13.4 | 80 | 75 | 70 |
| **16 x 1.5 + 10 solid rod** | **9.0** | **52** | **49** | **47** |
| 16 x 1.5 + 12 rod | 9.2 | 57 | 54 | 51 |
| 16 x 1.5 + 12/8 hollow rod | 9.1 | 56 | 53 | 50 |
| 16 to 15 x 1 step + 12 rod | 7.9 | 37.5 | 36 | 35 |
The cantilever 9.2 reproduces the gear thread's 9 N/mm and the rigid strut 57 N/mm its 60. A node stiffness of only about 0.5 kN/mm still holds 32 N/mm for the 12 mm rod; an 8 x 1 strut over 100 mm is about 15 kN/mm axial. The real limit is **play and compliance in the knuckle, pivot clevis and strut joints (ASSUMED, not in the model)**: the 1.6x margin on 32 N/mm allows about 20 N/mm of equivalent joint softness. Test: measure axle stiffness on the first leg (lateral load at the axle, 100 N, target above 40 N/mm).

### 7.4 Recommended leg and mass (pair, kg, against the 18 mm round baseline of rc7)
- Tube: **7075-T6 16 x 1.5 round, bore 13, constant section, 0.265 m**: 0.051 per leg (18 x 1.5: 0.058), MS +0.60 (side load, strut credited).
- Rod: **10 mm solid Ti-6Al-4V**, 0.026 per leg (12 mm solid as booked 0.038), MS +0.77 at the side case.
- Seal: gland insert with rod seal, PTFE-bronze bushing and wiper inside the 13 mm bore; piston band as the upper guide; no boss.
- **Mass: -0.007 (tube) - 0.012 (rod) = -0.019 per leg, -0.037 kg pair against the 18 mm round baseline; against the current rc8 booking (+0.108 for the 24 x 15 bars) it is -0.145 kg pair.** (Hollow 12 mm alternative with boss: -0.034 pair against the baseline.)
- Depth: 16 mm, 1 mm deeper than the oval 15 mm, 2 mm shallower than the 18 mm round; stowed-leg fit margins improve by about 1 mm over the 18 mm round, worse by 1 mm than the oval (CAD d3h4 uses the oval).
- Tests: first-article proof 100 N m in both planes on the tube plus rod; leg and strut proof at 830 N lateral; axle stiffness measurement; seal breakout and 50 cycles with side load (the 10 mm rod bearing area is 0.83x the 12 mm).
- Unproven: strut line of action and the pinned-at-the-pivot assumption (if the clevis also carries roll moment the peak at the pivot is 0.2 P L, lower); the side-case combination with spin-up drag is a bound (MS +0.49 still); joint compliance.
Revised mass recovery against rc8 as booked (+0.155): 16 x 1.5 tube and 10 mm rod **-0.145**, thin-ply shell **-0.019**: total **-0.164 kg**, giving about **-0.01 kg** for the gear. The step and hollow rod are not taken.

## 8. Can the pivot hardware be lower? (added 10:40Z; `pivot_stand_rc8.py`, hand checks)
**Short answer: the lug ears are not what sets the roof, so shortening them buys nothing by itself. The leg tube and the drive housing do, and the only structural-safe lever is the pivot axis height (about 1.5 mm).** I cannot see the d3h4 CAD roof, so heights below are the ones in the stow check and README (ASSUMED where marked).

Heights above the skin at the pivot (x 1.68-1.80), baseline build shape:
| Item | Top above skin (mm) | Roof needed (item + 0.7 wall + 1.0 gap, mm) |
|---|---|---|
| Leg tube 16 mm round, axis 8 mm up | **16.0** (rises aft as the body closes: 16.9 / 19.3 / 22.8 required at x 1.74 / 1.78 / 1.82 in the stow check for the 18 mm tube) | 17.7 and rising |
| Drive housing MG-105 (40 x 36 x 12, centre 8.4 mm, x 1.68-1.72) | 14.4 | 16.1 |
| Lug ears (pin axis 8 mm, ear radius 5) | 13.0 | 14.7 |
| Pedestal hat, saddle 1.5, band 1.2 | 8.0 / 1.5 / 1.2 | 9.7 |
The shoulder at x 1.75-1.80 follows the **tube** climbing away from the closing body (the roof must go from about 17.7 to 21 mm in 60 mm), then the ears and housing sit under a roof that is already there. Depth along the leg moves with the axis height one for one.

| Option | Height effect on the roof | Structure (skin FI, band, saddle) | Mass | Build effort |
|---|---|---|---|---|
| 1. Shorter ears: pin 4 mm, ear radius 3.5, ears 3 mm each | ears 13.0 -> 11.5 (-1.5), **roof unchanged** (tube 16 and housing 14.4 are higher) | Lug MS +3.9 at the 696 N pivot resultant (Kt 2.5, Ti 950 MPa; radius 3.0: +2.3); base couples unchanged | -0.001 kg | Trivial; pin 4 mm steel double shear MS +48 |
| 2. Ears laid tangentially | not possible: the pin axis is the skew axis (113 degrees to the body axis, fixed by the kinematics); no change | - | - | rejected |
| 3. Pedestal lower, axis lower (hat 8 mm -> 6.5 mm) | tube top -1.5 along the whole leg (to 14.5 at the pivot) | Base couples change by only F x h: 2.3 + 2.1 N m at 8 mm, 1.9 + 1.7 at 6.5 against 127 and 77 N m: skin FI, Ti and band margins change by about 2 %, i.e. structure is not the limit. **The tube then sits 1.5 mm below the skin line**: needs a leg slot in the skin (25 x 40, Kt 3, MS above +3 with 2-ply rim, BUILD_STRUCTURE 10.13) and 1.5 mm of the 1.9 mm blanket gap | +0.003 (rim, relief) | Medium: slot, local blanket relief 1-1.5 mm (aerogel), heat shield foil; tube 0.4 mm from the blanket; **hot-zone seals and oleo gas to be checked (ground run 150 C with the fan)** |
| 4. Flush (recessed) saddle: Ti saddle as the skin patch in a cut-out with a 12 mm lap | pedestal base -1.5 mm (saddle thickness removed from the step); same net as 3 once the tube axis follows | Cut-out 100 x 80 in a 0.4 mm skin: not modelled, edge-lap peel to be tested (the corner singularity of PR #117 gets worse); 3-coupon test would need a cut-out coupon | +0.005 | High: new laminate lay-up around the saddle |
| 5. Ears inside the skin line, leg through a slot | the gap to the blanket is 1.9 mm: no room for ears or a clevis | rejected |  |  | rejected |
| 6. Drive housing off the roof: lay the X10 flat (housing 40 x 36 x 12 -> 38 x 34 x 10) | housing 14.4 -> 12.4 (-2.0), **roof unchanged** while the tube top (16) governs | none (the housing carries only the 5 kg-cm class drive load) | -0.002 | Medium (crank and link geometry change); worth it only after 3 |
| 7. Move the retract servo into the wing root behind the 62 % spar (x 2.17+) with a long rod | removes the housing from x 1.68-1.72; roof then set by the tube alone | rod path through the spar bay (wing structure thread) | +0.01 to +0.03 (rod, bellcrank) | High; not assessed here |
| 8. Crank the leg tube toward the body (follow the body closing) | removes the shoulder for good (the tube would sit 3-5 mm lower from x 1.80 aft) | Cranked tube: stress concentration at the bend, MS of the 16 x 1.5 tube falls with the bend moment arm; the skew envelope changes (gear thread) | +0.01 | High; kinematics, not structure |

**Recommendation:** (a) option 3 at 1.5 mm (axis 8 -> 6.5 mm) is the only item that lowers the roof at the pivot and along the leg, structurally neutral, at the cost of a skin slot and blanket relief and with a heat question; do it only if the gear thread accepts the tube 0.4 mm from the blanket; (b) do 1 and 6 anyway for fit margin (they remove the ears and housing as roof drivers, -0.003 kg); (c) the larger gain is kinematic (option 8 or moving the pivot forward), which is for the gear thread. At the drag price the CFD gives (+25.6 N on the shoulder against +18.4 N), 1.5 mm is worth about 1.5 N by the earlier 1 N per mm rule (ASSUMED), so even option 3 recovers only a small part of the +7 N difference. Proper fix: re-run CFD with the roof lowered 1.5 mm along x 1.68-1.95 to see the response.
**FE note:** a pedestal-height sweep with the PR #117 model (stand 8 / 6 / 4 / 2 mm) gave skin FI 0.55 / 16 / 2.9 / 14 at 3 mm mesh: the pedestal beam and rigid footprint are ill-conditioned at short heights, so only the 8 mm result is credible. I use the hand argument (the base couple changes by F x h, about 2 % of the leg couples) and do not claim FE margins for the lowered cases; they must come from the 3-coupon test.

## 9. Ruling: pivot axis 7 mm over the skin, R3 lug bosses, tube tangent to the skin (added 15:40Z)
**Structure accepts 7 mm with R3 bosses.** Nothing in the saddle, pedestal, band or lug depends on 8 mm, and 8 mm is the worse choice (0.13 mm shell clearance, ears 1.4 mm into the wall). Conditions below.
- **Pedestal MG-110 and saddle:** the base couples change only by force x height: Fx h + Fy h = 2.3 + 2.1 N m at 8 mm, 2.0 + 1.8 N m at 7 mm, against 127 and 77 N m. Skin FI, Ti saddle and band margins therefore stay where section 1 has them (50 x 50 hat: skin 0.55 / 0.68 at 3 / 2 mm mesh, band MS +0.35 / +0.46) to within about 2 %; hat 1 mm lower is slightly better for wall buckling. FE at other heights is not credible (section 8 note), so the proof stays the 3-coupon test.
- **R3 lug bosses:** pin 4 mm steel, boss radius 3.0, 3 mm per ear, pivot resultant 696 N ultimate (578 / 289 / 258): net section tension 116 MPa, x Kt 2.5 = 290 MPa, **MS +2.3** (Ti-6Al-4V Ftu 950); bearing 29 MPa, MS +48; pin shear 28 MPa. The edge distance e/D is 0.75 (rule of thumb asks 1.5), allowed here only because the stress is low: the ligament is 1.0 mm each side of the hole, so hold hole position and radius to +-0.1 mm and add a **lug pull proof of 1.0 kN (1.5 x the 696 N resultant is not needed at limit, 1.0 kN is) to the 3-coupon list**. R5 at 8 mm gave MS +7.2; R3 is the floor.
- **Tube tangent to the skin:** acceptable if no part of the tube is below the skin OML in the stowed pose. A 16 mm tube with its axis 7 mm up has its bottom 1.0 mm below the OML at the pivot, so the CAD's "tangent" must mean the tube lies on the skin where the body falls away aft; the gear thread must confirm the swept pose at the pivot end (if the tube really dips 1 mm, you need the skin slot of section 8 option 3, 2-ply rim MS above +3, and 1 mm of blanket relief leaving 0.9 mm gap). The 1.9 mm skin-to-blanket gap is not used by a tangent tube, so with a tangent tube the blanket stays untouched; the "gap gone" in the CAD note is the case that needs the slot.
- **Chafe and contact:** tube resting on a 0.4 mm skin over a 1.2 mm core: contact line load from leg inertia 0.3 kg x 6 g x 1.5 = 27 N over 0.3 m plus uplock preload is 0.1 N/mm, crushing pressure about 0.05 MPa against a core crush of 1 MPa: no structural issue. Wear: add a **bonded 0.2 mm PTFE or Kapton strip 20 mm wide along the stowed tube path (x 1.74-2.05, +0.003 kg)** and an uplock preload that keeps the tube pressed (no rattle at 28 kPa), and use 7075 hard-anodised tube. Skin there is 66 C in flight, 150 C on a fan-cooled ground run: the Al tube and PTFE are inside their limits; do not run the engine in still air with the gear stowed.
- **Swing clearance:** the earlier 7.9 mm swept clearance (axis based) falls by 1 mm; the gear thread must rerun the sweep for the 16 mm tube at 7 mm.
- **Mass:** R3 bosses -0.001, 1 mm lower hat -0.0005, wear strip +0.003: **net +0.001 kg per airframe** (slot version: +0.004 kg, plus the blanket relief).
**Do not move the fairing 1 mm up** on structural grounds: nothing requires 8 mm. If CAD's tube really goes below the OML, tell me; that is the only case that changes the answer (slot and blanket relief, +0.004 kg, hot-zone seal check).
