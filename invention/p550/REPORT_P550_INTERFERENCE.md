# Rev G.2: where the interference drag comes from and how to take about 100 N out (round 6)

Branch claude/project-thread-4s2e0y, PR #91. Code `invention/p550/mc/` (`machcut.py`, `levers*.py`, `bodyfair.py`, `export_area.py`). Data: `/mnt/project-files/invention/p550/bodyopt/` and `invention/p550/out/machcut_*.json`.

## 1. Bottom line
1. The largest single lever is not the wing or the fins. It is the main-gear fairings in the 3-D long OML (`MAINGEAR_FAIRING_R/L`, 3.3 L each): in the Mach-cut analysis they add **+112 N (smoothing 25) / +146 N (smoothing 10)** to a body that is 110 / 217 N without them. Their ramps are 2.3:1 (area 3 to 58 cm^2 in 0.18 m); the CFD thread already found that 1.3:1 ramps are an artefact and that 4-5:1 is needed.
2. Lengthening the ramps to 5:1 with the same plateau section (95 x 80 mm, 60 cm^2 each) gives **−76 N / −109 N**. Moving that plateau 0.10 m aft gives a further **−18 / −21 N**. Reshaping the body to the area rule around the fairings (2.7 m, profile in CSV) gives another **−26 / −56 N**. Together the area-rule total goes from 222 to 102 N (SM 25) and from 363 to 177 N (SM 10): **−120 N / −186 N**. After my usual 50 % derate for linear theory, about −60 to −90 N.
3. Wing, canard and fin changes do nothing in linear theory (±3 N), while the CFD gives them 73 N and the junction 98 N. So that excess is nonlinear transonic interference, not area distribution. I cannot rank those levers with a validated tool; the numbers below for them are scaling estimates and all need 3-D Euler.
4. A body waist through the wing root is not available: the engine casing is r 97.3 mm and the skin 98.6 mm, so 1.3 mm.

## 2. Tool and validation
- Mach-cut (Ward/Hayes) equivalent-body wave drag at M 1.05: union of the STL bodies (trimesh + manifold), oblique planes at the Mach angle (72.1 deg, normal tilted 17.9 deg), cut area projected on the x-normal plane, 9 roll angles 0-180 deg (the aircraft is symmetric), von Karman integral per roll angle averaged over roll. Inlet capture 38.7 cm^2 subtracted ahead of the engine face (1.364 m), ramped to the 57.7 cm^2 dry exit behind, closed over 0.10 m after x = 2.57 m. Same smoothing parameter SM (grid points of 2.1 mm) as `areaRule.py`.
- Validation: body alone (no wing etc.) at SM 25 gives 117 N for the G.2 long OML with Mach cuts (112 N in the lever table with its 2.57 m closure) against the CFD axisymmetric Euler 117 N for the G.0 equivalent body. Sears-Haack matches analytic to 0.5 % (earlier). The absolute level depends on SM (SM 10 gives 212 N); SM 25 is the choice that matches the axisymmetric Euler. Only differences are used below.
- CAD's own Ward/Hayes screening (43-56 N) is unsmoothed and about 3-5x below the CFD, so neither theory reproduces the CFD total of 288 N.

## 3. Ranked levers (Mach-cut deltas against BASE = body + wing + canard + up fins + spine + gear fairings at 2.3:1, 222 N at SM 25, 363 N at SM 10)
| # | Lever | Delta SM 25 / SM 10 (N) | Basis | Needs 3-D Euler? |
|---|---|---|---|---|
| 1 | Gear fairing ramps 2.3:1 → 5:1, plateau and section unchanged (ramp 0.40 m, plateau x 1.45-1.82) | −76 / −109 | area rule on 3-D mesh; 3.4:1 gives −41 / −63, 7:1 −89 / −123 | yes, but sign and size are robust (area change is 100 cm^2 in a 270 cm^2 section) |
| 2 | Plateau 0.10 m aft (with 5:1 ramps); 0.10 m forward is +41 / +61 N worse | −18 / −21 | same | yes |
| 3 | Body reshaped to the area rule around the fairings, L 2.7 m, tail to reheat envelope E (radius table CSV) | −26 / −56 | axisymmetric optimiser with the fairing pair added to the area curve | yes (axi Euler is quick) |
| 4 | Fairing section 30 % lower (needs the wheel stowage envelope from the gear thread) | −50 / −67 | area rule | yes; conditional on wheel clearance |
| 5 | Wing, canard thickness x 0.75 (4 % → 3 %), fins 2.25 % | −3 / −8 linear; CFD-scaled −15 to −30 | thin-surface drag scales with t/c squared on the CFD's 73 N | yes, and needs structure check |
| 6 | Wing and fairings 0.10 m aft | −1 / −16 (0.20 m aft: +30 / +54 worse) | area rule | yes; CG effect not assessed |
| 7 | Up fins 100 mm inboard / single dorsal fin | −1 / −3 and +1 / +2 | area rule; CFD fin drag is 22 N, so ≤ 20 N possible | yes |
| 8 | Fins 150 mm forward | +4 / +13 | area rule | no |
| 9 | Body stretched 0.13 m with unchanged radius | −2 / +33 | the gain comes from shape (lever 3), not length | no |
| 10 | Waist at the wing root | not available (1.3 mm) | | n/a |
| 11 | Wing-root fillets | not computable here | literature only | yes |
Levers 1-3 are cumulative: BASE 222 → 102 N (SM 25), 363 → 177 N (SM 10). Lever 4 would add −30 to −60 N more; lever 5 is the main candidate on the thin surfaces.

## 4. Geometry for CAD and CFD
- Gear fairing (right, left mirrored): plateau 95 mm wide (y 0.093-0.188 m), 80 mm tall (z −0.066 to +0.014 m), area 60 cm^2, x 1.45 to 1.82 m; front ramp from x 1.05 m, rear ramp to x 2.22 m (5:1 on the 80 mm height); table `gear_fairing_J_definition_right.csv`. Check the rear ramp against the engine bay hatches and the fin roots (fins at x 2.4 m).
- Body: `radius_nose_L27_withfairings_sm25.csv` (101 points, x 0 to 2.7 m); area curves for axi_body.py: `area_3D_base_2p3to1_fairings.csv`, `area_3D_J_5to1_fairings_0p10_aft.csv` (normal cuts of the 3-D union, x, S in cm^2).
- Suggested CFD runs: axi Euler on both 3-D area curves (normal-cut total area) to see whether the 3-D excess tracks the area curve; then 3-D Euler of BASE against lever 1+2 (the largest, most certain pair).

## 5. Limits
- Linear theory at M 1.05 is at its edge; I apply no derate in the table, but plan on about half. Differences under 15 % are noise.
- The CFD's "clean G.0" case may not contain these fairings; if it does not, the 98 N junction term is separate and levers 5-7, 11 apply to it.
- Optimiser noise ±15 %. The gear envelope in lever 4 and the 0.9 overlap factor on the fairing area in lever 3 are assumptions.
