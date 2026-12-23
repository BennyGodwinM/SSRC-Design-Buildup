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
