# ABM thrust levers at M1.05, 8-9 km (round 3, 2026-12-22)
`DRAFT` · files: `thrust_levers.py` (model), `levers_mc.py` (Monte-Carlo, n = 400), `late_fuel.py` (wall with late outer-layer fuelling), `out/levers.json` (9 km), `out/levers_8000.json`, `out/late_fuel.json`, `figs/figL1_levers.png`.

## 1. Answer
- The present installed net thrust at M1.05, 9 km is **P10/P50/P90 = 420/446/479 N** in my model (6 % rating, 2000 K, convergent one-shot nozzle, burner efficiency 0.88, Reynolds weight 0.5, installed factor 0.937). Against 470 N drag with externals, the chance thrust >= drag is 0.26, which agrees with your "under 10 %" at 440-470 N once you add the chain's extra losses. At 8 km the baseline is 463/492/528 N.
- **Recommended maximum-thrust configuration (R): 2100 K + 8 % rating for the dash seconds + C-D wet nozzle + nozzle Cv 0.99 + cold loss halved + outer layer fuelled late in the burn + plume filling the base.** Net gain **+56 N P50 (P10 +44, P90 +70)** at 9 km, **+60 N (+47/+76)** at 8 km. P(thrust >= 470 N drag) rises from 0.26 to 0.81 at 9 km. The gain is 2-3 levers' worth, no single lever gets there.
- The unfuelled outer layer is **expensive above 2000 K**: Cantera gives 2.6 % of fuel energy left as CO/H2 at 2000 K, 6.8 % at 2100 K and 15.9 % at 2200 K when all fuel is confined to 81 % of the area. So 2100/2200 K alone give only +11 N; with the outer layer fuelled they give **+24 N and +42 N**.
- Fully maximal, not recommended: 2200 K + 10 % + everything = **+100 N (+84/+118)**, but wheel burst margin, EGT and wall limits are all violated or unproven (section 4).

## 2. Lever table (net N, installed, 9 km; delta P10 / P50 / P90 vs baseline, same samples)
| Lever | Δ N 9 km | Δ N 8 km | Mass / fuel | Wall (nom / hot, 0.5 mm unless stated) | Flame, burn time | Rig must show |
|---|---|---|---|---|---|---|
| L1a reheat 2100 K, outer layer unfuelled | +8 / +11 / +15 | +9 / +13 / +16 | fuel 20.4 g/s vs 17.4 (+0.045 kg/15 s) | 1198 / 1336 K | phi_total 0.90 -> 0.93, holds better | static net thrust vs fuel flow at 2000/2100 K |
| L1a+L5 2100 K, outer layer fuelled | **+22 / +24 / +27** | +24 / +27 / +29 | as above + 0.40 kg if liner 0.8 mm (needed, see 3) | 0.8 mm, late fuel: 1182 / 1369 K | burn: outer fuel only last 5 s | exit-plane Tt/pt rake, wall TCs at 15 s |
| L1b+L5 2200 K, outer layer fuelled | +39 / +42 / +46 | +43 / +47 / +51 | fuel 23.5 g/s (+0.09 kg), liner 0.8 mm (+0.40 kg) | 0.8 mm, late fuel: 1228 / 1433 K | phi_total 0.96, near stoichiometric | as above, plus CO at exit |
| L2 fixed C-D wet nozzle (area ratio 1.26, exit D 99 mm, throat 88 mm) | -4 / +6 / +16 | -5 / +6 / +17 | +0.10-0.20 kg ASSUMED (8 divergent petals) | petals ~1500 K, 3 mm to skin | none | NOT measurable on the stand (its NPR is about 1.15 against 3.9 in flight); needs flight or a high-NPR test cell |
| L3 nozzle Cv 0.975 -> 0.99 (smooth, sealed petals, no hot distortion) | +2 / +8 / +14 | +2 / +9 / +16 | 0 | - | none | gross thrust vs mass flow and pt7 with calibrated nozzle |
| L4 cold loss halved (shaped gutter, longer diffuser) | +1 / +2 / +3 | +1 / +2 / +3 | +0.05-0.10 kg | - | gutter shape trade vs flame | measured pt5-pt7 at cold flow |
| L5 outer layer fuelled late in the burn (at 2000 K) | +3 / +5 / +7 | +3 / +5 / +7 | +0.04 kg for a second manifold valve | 0.5 mm late fuel 1248 / 1412 K (switch 10 s); 0.8 mm 1138 / 1306 K | fuel in last 5 s of the 15 s burn; dash must sit in that window | Tt profile at exit |
| L6a rating 8 % for dash seconds | +14 / +17 / +20 | +15 / +18 / +22 | 0 | wall +25 K | EGT Tt5 1245 K (assumed +85 K per 6 %) | Gate B stepped rating, burst margin, EGT |
| L6b rating 10 % | +27 / +34 / +39 | +30 / +37 / +43 | 0 | wall +35 K | Tt5 1273 K | as above, not credible yet |
| L7a inlet / duct recovery +1 point | +6 / +6 / +7 | +6 / +7 / +7 | 0 | - | none | pt2 rake in flight, or CFD |
| L7b +2 points | +12 / +12 / +13 | +13 / +14 / +15 | 0 | - | none | as above |
| L8 base / boat-tail recovery, plume fills the fuller tail | +3 / +6 / +10 | +4 / +6 / +11 | 0 | - | none | CFD plus flight drag decomposition; no static test |
| L9 burner efficiency +0.04-0.08 at fixed fuel (0.50 m, finer spray) | +2 / +6 / +9 | +2 / +7 / +10 | +0.07 kg per 0.10 m of liner | raises wall 30-40 K | helps | Gate A efficiency measurement |
| **R recommended (L1a+L5, L6a, L2, L3, L4, L8 scaled 0.73 for the C-D exit)** | **+44 / +56 / +70** | **+47 / +60 / +76** | +0.6-0.8 kg (liner 0.8 mm 0.40, C-D 0.15, valve 0.04, fuel 0.05) | 1182 / 1369 K + 25 K | fuel 20.4 g/s | all of the above |
| R2 maximum: 2200 K + 10 % + all + efficiency | +84 / +100 / +118 | +91 / +110 / +129 | +0.8-1.0 kg | 1228 / 1433 K + 35 K | - | not recommended |

Net thrust baseline and R at 9 km: 420/446/479 N -> 471/502/542 N. Figure: `figs/figL1_levers.png` (9 km), `figs/figL1_levers_8000.png`.

## 3. Method and verification
- **Model 1 (mine):** core md, m5, pt5, Tt5 from the P550 geometry file (9 km: md 0.550, pt5 115.6 kPa, Tt5 1131 K); rating by md ~ (1+r)^1.5, pt5 ~ (1+r)^b with b calibrated so dry net thrust follows (1+r)^k, k = 2.6-3.5, and Tt5 +85 K per 6 % (ASSUMED, the predecessor's figure); reheat by Rayleigh heat addition with Cantera burned-gas properties and dissociation (n-dodecane, equilibrium, `chemA.json`); fuel metered for design efficiency 0.89 so lower efficiency lowers Tt7; nozzle choked or C-D with Cv/divergence factors; installed factor 0.937 and Reynolds factor (weight 0.5, rr 0.876 at 9 km) from the predecessor chain.
- **Model 2 (check):** the predecessor reheat deck (`reheat_calc.wet`, constant cp 1250, no dissociation, P1000 scaled by 0.5) gives +17 N (2100 K) and +34 N (2200 K) with the outer layer fuelled. Model 1 gives +24 N and +42 N. The two methods bracket **+17-27 N and +34-46 N**; the difference is cp variation and dissociation (my fuel flow at 2000 K is 17.4 g/s at efficiency 0.89, not the booked 21.2 g/s, which used efficiency 0.80 and constant cp).
- **Wall:** same lumped heat-sink model as before, liner IN625, 15 s, limits nominal 1300 K, hot 1400 K (solidus 1563 K). Late fuelling is modelled in burn time: w = 0.7 for 10 s, then 1.0 for 5 s. Full-time outer fuelling is not acceptable: 0.5 mm gives 1295 / 1454 K at 2000 K and 1345 / 1516 K at 2100 K. A 0.8 mm liner with late fuelling keeps 2100 K at 1182 / 1369 K and 2200 K at 1228 / 1433 K. The 0.40 kg extra liner mass is therefore **part of the price of 2100 K**. 0.5 mm with late fuelling at 2100 K gives 1296 / 1475 K hot, over 1450.
- **C-D nozzle:** isentropic expansion to NPR 3.9 gives area ratio 1.26 (exit D 99-102 mm, exit radius 50 mm against the tail radius 59.8 mm at the end: 9 mm for petals and clearance, so petals must be bare). Real gain is 6 N at P50 because of divergence loss (Cvd 0.95-0.985) and off-design: it only pays at the dash pressure ratio. The C-D exit also takes base area, so the base-recovery lever is reduced by 0.73 when both are used.
- **Cold loss, Cv, base recovery, inlet recovery:** assumption-based; no independent second method here. Base recovery uses Cp_base -0.15 to -0.05 and 30-90 % recovery with the plume; I did not find a verified published figure for this body, so it needs CFD. Inlet recovery is the pt2 multiplier, scaling md and pt5 together.

## 4. What does not hold or is unproven
- **Rating 8-10 %:** burst-speed margins from the previous screen (wheel material unpublished): Ti 1.23 at 8 % (about 1.21 at 10 %), aluminium 1.08 (about 1.06), hot Inconel wheel 1.04 (about 1.02). Allow 1.2 or more normally, so 8 % is a **Gate B decision, not a design assumption**. Tt5 +142 K at 10 % is above the 750 C probe limit (published EGT range 480-750 C).
- **2200 K:** hot wall 1433 K with late fuelling is within 130 K of the solidus; the uncertainty is larger than the margin.
- **Late fuelling:** the outer layer is fuelled only in the last 5 s of the 15 s, so the extra 20-40 N exists only in that window. The dash must be placed there, and the six-DOF thread must confirm that the acceleration phase still closes without it.
- **Efficiency at higher temperature and richer local mixture** (phi_total 0.93-0.96) is not tested: CO at the exit is the check.
- **Base recovery 6 N** and **inlet recovery** depend on CFD, not on this thread.
- The Cv spread (0.955-0.99), efficiency spread (sd 0.075) and Reynolds weight (0-1) are sampled; the stated percentiles include them.

## 5. Recommended maximum-thrust configuration
1. **Reheat 2100 K** (fuel 20.4 g/s), **0.8 mm liner** (+0.40 kg), **outer layer fuelled for the last 5 s** (second manifold and valve +0.04 kg). Not 2200 K.
2. **C-D wet nozzle**, area ratio 1.26, bare petals, Cv target 0.99, **+0.15 kg**; exit radius 50 mm fits the G.2 tail (59.8 mm).
3. **8 % rating for the dash seconds only**, treated as a Gate B item. If the wheel cannot be cleared, drop to 6 %: R falls to about +39 N (R minus L6a).
4. **Shaped gutter and longer diffuser** for cold loss; pursue **inlet recovery** and **base recovery** through CFD.
5. Module mass about **+0.6-0.8 kg** over the booked 2.79 kg net; fuel +0.05 kg.

Each 10 N is worth 8-10 points of dash chance on your numbers, so R is worth about 45-55 points of chance at best; I did not recompute the dash probability with your chain.

## 6. What the rig must show to claim each lever
- **Gate A (throttled-inlet static stand, 0.64 bar):** efficiency, cold loss, wall and exit Tt profile (late fuelling), CO at exit, thrust vs fuel flow at 2000 and 2100 K; nozzle discharge coefficient at the unchoked stand NPR only; **C-D benefit and flight Cv cannot be shown on the stand** (NPR about 1.15).
- **Gate B:** stepped rating 6 -> 8 % on the sacrificial engine with burst margin and EGT; 10 % is out of scope.
- **Not provable on the stand:** inlet recovery, base recovery, Reynolds effect: CFD and flight.

---
# Addendum R3.1 (10:40Z): lightest 2100 K, Cv 0.99 nozzle, thrust baseline reconciliation
Files: `light21.py` -> `out/light21.json`, `reconcile.py` -> `out/reconcile.json`.

## A. Lightest route to the 2100 K lever (+24 N P50, P10-P90 +22 to +27 N, outer layer fuelled late)
Wall peaks at the **aft end of the burner (x 0.40 m)**, not along the whole liner, so thickness can taper. Hot case (eta 1, h x1.25, eps 0.18), 15 s, conservatively with Tt7 held at the lever value for the whole burn, quantised to 0.5/0.6/0.7/0.8 mm foil:
| Option | Liner mass (uniform 0.5 mm = 0.673 kg) | Hot peak | Extra kg | Thrust (P10/P50/P90) |
|---|---|---|---|---|
| 2100 K, 5 s window, uniform 0.8 mm | 1.08 | 1368 K | +0.40 | +22/+24/+27 N |
| **2100 K, 5 s window, tapered: 0.5 mm to x 0.20, 0.6 to 0.25, 0.7 to 0.37, 0.8 to 0.40, hot limit 1400 K** | 0.81 | <= 1400 K | **+0.14** | +22/+24/+27 N |
| 2100 K, 5 s window, tapered, hot limit 1450 K (0.5 mm to 0.29 m, 0.6 aft) | 0.71 | <= 1450 K (solidus 1563 K) | **+0.04** | same |
| 2100 K, 4 s window, tapered, limit 1400 K | 0.78 | <= 1400 K | +0.11 | same during window; 4 s is shorter than the 5 s dash |
| 2050 K, 5 s window, tapered to 1400 K (0.5/0.6/0.7) | 0.75 | <= 1400 K | +0.08 | **+13/+14/+16 N** |
| 2050 K, uniform 0.5 mm | 0.673 | 1443 K | 0 | +13/+14/+16 N, margin 7 K to 1450 K |
Recommendation: **2100 K with tapered liner, +0.04 kg at a 1450 K hot limit or +0.14 kg at 1400 K**. This is the cheapest +24 N: 0.04-0.14 kg against the 0.40 kg of the uniform liner. A shorter window helps by about 0.03 kg per second but the dash needs 5 s. Caveat: foil of different gauge is joined by lap or rolled sections (extra bonds not in the mass); the gauge steps are ASSUMED manufacturable (water-jet or rolled IN625 sheet in 0.5-0.8 mm is COTS; step joints need welding). Fuel extra 3 g/s in the window only = 0.015 kg (nothing if the whole burn is at 2100 K: 0.045 kg).

## B. Cv 0.99 nozzle, and the C-D section
- **R-lite** = 8 % rating + Cv 0.99 at fixed 2000 K: **+24 N P50 (P10 +18, P90 +32)**, matching your +25 N. Adding 2100 K with the outer layer fuelled and tapered liner gives **+50 N (+42/+58)**; with 2050 K, +40 N (+32/+47).
- **What Cv 0.99 means in hardware** (published convergent nozzle coefficients are typically 0.95-0.99; I did not verify a specific source here): (1) smooth convergent contour with 12 deg half angle and throat rounded to at least 0.5 throat diameters; (2) 8 petals with overlapped, spring-loaded or fibre-seal edges so total leak gap is under 0.3 mm x 15 mm x 8 = 36 mm^2 against a 6,080 mm^2 throat (0.6 % mass flow lost, the allowance already inside the 0.99); (3) petal and ring thermally matched so the throat does not distort more than 0.5 mm at 1,400 K; (4) throat area set within +-2 % of the wet-size target (reset in the ground-reset step), because area error shifts pt5 and moves thrust more than Cv does; (5) bare outside surface, 0.2 mm radiation shield. The stand measures only the unchoked discharge coefficient; the flight Cv stays unproven until a flight or a high-NPR cell.
- **C-D section alone: not worth 0.15 kg.** +6 N P50 with P10 -4 N and P90 +16 N, so about +5 points of dash chance against -5 points of mass (0.15 kg x 3.5 points per 0.1 kg). Expected value near zero, and it takes base area from the base-recovery lever. The stand cannot test it (NPR about 1.15), so do not count on a Gate A answer. If a C-D is wanted, a **short fixed bell of 0.05 kg (0.2 mm Ti sheet) at area ratio 1.15** would capture about 60 % of the gain; not modelled in detail.

## C. Reconciling 446 N with the chain (493 N) and the owner's Monte-Carlo (397 N), M1.05, 9 km
I reran the owner's thrust model (PR #74 `engine_survey/revg_mc.py` / `revG2/dash_scen.py`, `propulsion/weight/engine_uncertainty.py` from PR #82, 400 draws): P10/P50/P90 with no / mid / full Reynolds = 389/414/442, 370/**397**/428, 347/382/417 N; deterministic chain thrust 493 N. Installed factor 0.937 (P10 0.902, P90 0.969) in both models.

How my 446 N treats each item:
- **Reynolds:** thrust x (1 - w x 0.124), w uniform 0-1 (mean 6.2 %); owner mid case: mean 3.9 %.
- **Installation / inlet recovery:** installed factor 0.937 (the same as the owner's `inst`); inlet recovery is inside that factor, nothing extra.
- **Bleed:** none (ABM-1 has no film bleed; engine bleed unchanged).
- **Engine-to-engine prior:** mine samples only rating exponent k 2.6-3.5, burner efficiency (sd 0.075), cold loss, nozzle Cv; the owner draws the P1000-deck flow-exponent prior (P10-P90 about +-7 %) instead. Medians are similar; spreads differ.
- **Dry thrust:** both start from about 250-270 N installed dry (owner 251 N; mine 254-273 N depending on nozzle Cv).

Waterfall from my model to the owner's assumptions (medians, N): mine **450** (this run; 446 in the lever table) -> Reynolds as owner **+11** (461) -> rating uplift as owner **-42** (419) -> reheat increment realised x tri(0.75, 0.92, 1.08) as owner **-10** (408) -> remainder **-11** (to 397: cycle ratio and dry thrust differences, not resolved).
**The biggest term is the rating uplift:** the owner's engine uses a thrust gain of x1.06-1.12 (U(0.5,1) x 12 %). 12 % equals a **4 % rating** at k 2.9, the old figure. G.0 specifies 6 %, which on the deck law (k 2.6-3.5) gives x1.16-1.22. If G.2 keeps 6 %, the owner's median should be about 397 + 40 = **440 N**, consistent with my 446. If the rating is really only worth x1.09, then **R-lite's 8 % rating is the main lever lost** and the gap to the chain (493 N) is the engine prior and Reynolds. Whoever owns the rating exponent should state which is intended; the rig (Gate B) measures it: a stepped rating on the sacrificial engine gives the thrust-vs-rpm slope directly.

---
# Addendum R3.2 (11:00Z): lightest R-lite module, Gate B for 6-8 % rating, G.2 drawing set
Files: `g2_geometry.py` -> `out/g2_geometry.json`, `out/g2_profiles.csv`, `figs/figG1_g2_tail.png`, `figs/figG2_details.png`.

## A. Lightest credible module for R-lite (8 % rating + Cv 0.99 nozzle, 2000 K, ABM-1 127 mm)
Baseline to start from (kg, P50): gross 3.13 (round 2 table) + O6 staging and 26 mm gutter 0.12 + hybrid insulation 0.04 = 3.29; net = 3.29 - 0.354 (removed stock tail pipe and nozzle) + 0.10 (relight) - 0.08 (no film line) + **0.05 (own engine controller, ECU delta, range 0-0.10 ASSUMED)** = **3.00 kg**.
| Item | Change | Δ kg | Condition |
|---|---|---|---|
| Staging (second manifold + valve) | drop, keep the 26 mm gutter | **-0.10** | rig shows the flame holds. Keeping it is worth more: flame-hold chance 0.94 vs 0.82 without, i.e. +12 points of the joint chance for 0.10 kg (3.5 points per 0.1 kg) |
| 18 mm gutter instead of 26 mm | | -0.02 | hold falls to 0.69: not recommended |
| Diffuser 0.4 mm skin, lower quartile | | -0.03 | none |
| Nozzle-section blanket deleted (bare petals + 0.2 mm shield) | | -0.04 | radiation test passes; envelope not binding there |
| Controller and sensors, one board with the engine controller | | -0.02 | shared with ECU delta |
| Brackets, shell as the V-band carrier | | -0.02 | none |
| Cv 0.99 petal seals (fibre overlap) | | +0.03 | needed for R-lite |
| Single igniter, none redundant | | -0.02 | Gate A proves lighting (ignition delay 0.5-1.2 ms at 1,131-1,216 K, so hot gas lights the spray); not before |
| **Unconditional lightest** | | **-0.04** | **2.96 kg** |
| **With the rig-gated items** (staging, nozzle blanket, igniter) | | **-0.20** | **2.80 kg** |
- **ECU delta:** a stock ECU limits rpm and EGT, so 6-8 % over 83,000 rpm needs the own engine controller (+0.05, range 0-0.10 kg). Whether JetCat's own ECU can be re-parameterised is unpublished; do not assume it.
- **Firewall P06 (booked 0.228 kg, 0.15 kg proposed):** I do not have P06's geometry or loads (not in the repository I can read). The hot side is the module shield at about 705 K (hybrid stack, hot case 787 K for 6 mm fibre alone) behind which the cold face is below 450 K for 15 s; Ti-6Al-4V keeps most strength to 600 K, so 0.15 kg (0.66 x the thickness) is credible **only if** it carries thermal and pressure load alone and sits behind the fibre-plus-aerogel stack. CAD should send the P06 outline and loads for a check.

## B. Gate B for 6 % and 8 % rating
**What is published:** the JetCat P550 datasheet gives 26,000-83,000 rpm, 480-750 C EGT probe limit, but **not** wheel materials, burst speed or overspeed margin (I found nothing further in a search of manufacturer pages). Cert benchmark: 14 CFR 33.27 requires rotors of certified engines to withstand 120 % of maximum permissible rpm; hobby engines are not certified and I did not check the text here. So material and margin are unknown: use the screen (`p550d.json`, centrifugal stress, crude): burst-speed margin at 8 %: Ti 1.23, aluminium 1.08, hot Inconel turbine wheel 1.04 (6 %: 1.26/1.10/1.06). Rating rpm: 6 % = 88,000, 8 % = 89,600 against 83,000.
**Seconds at 8 %:** the dash needs 5 s of Mach > 1.0 net of uncertainty. With a 1.5 s ramp each side and a 1 s margin the rating is held about **8-10 s per dash**, inside the 12 s reheat window; two reciprocal flights = 16-20 s per run of the programme; about 100 s over ten flights. The extra thrust is +17 N P50 from 8 % over 6 %, so the dash needs only the window, not the whole burn. (Six-DOF should confirm the window.)
**Stepped test (sacrificial engine, own controller, 2 engines budgeted, $12k):**
1. Stock-ECU baseline: 30 s holds at 70, 85, 100 % to log thrust-vs-rpm slope, EGT, vibration (two accelerometers on the case), fuel flow.
2. Own controller, steps +2, +4, +6 % above 83,000 rpm, 15 s hold each, 60 s cool between; accept each step if vibration < 1.5 x baseline at the 1x frequency, EGT probe < 750 C, no rub tone, rpm overshoot < 1 %, thrust slope inside the deck band (k 2.6-3.5).
3. +8 % for 10 s (the real dash hold), twice; inspect blade-tip growth with feeler or optical check after each and after 3 hot cycles.
4. **Proof on the second engine only:** +11 % (92,100 rpm) for 5 s behind the containment ring. The screen puts the hot Inconel wheel's burst speed at 92,900 rpm, so this proof sits at 0.99 of it: a pass means the screen is conservative, a burst means it was right; either is the information wanted, and it is why the engine is sacrificial. Do not fly an engine that has seen the proof.
5. Pass for flight at 8 %: steps 2-3 clean and a proof pass at +11 % (1.03 x the 8 % rpm), and a proper margin of 1.10 over the 8 % rpm needs a burst speed that this test cannot show without destroying the engine, so the flight decision stays a judgment on the wheel material; otherwise fly at 6 % (R-lite then +7 N from Cv only, 8 % lost: +17 N).
**Containment:** rotor kinetic energy 2.1 kJ at 83,000 rpm (assumed inertia from the earlier screen) rises to **2.45 kJ at 89,600 rpm** (x1.17); the steel ring thickness from the rig screen grows by about 8 %; fragment energy dominated by one blade-sized piece, ring and 25 mm plate or sand-bag wall around the engine, personnel 10 m away behind a wall during the test.
**Life:** EGT +142 K at 10 %, +113 K at 8 % (ASSUMED +85 K per 6 %), few seconds per dash; low-cycle fatigue and creep life not computed (wheel material unknown): record cumulative seconds above 83,000 rpm and retire the engine after a set total (suggest 150 s at 8 %).

## C. G.2 drawing set: 127 mm + O6 + Cv 0.99 nozzle (`figG1_g2_tail.png`, `figG2_details.png`, `g2_profiles.csv`)
Liner: diffuser 0.20 m from radius 52 mm (flange gas path 104 mm ASSUMED) to 63.5 mm, burner 0.40 m at Ø127, convergent nozzle 0.12 m to Ø90 throat (half-angle 9.2 deg, 8 overlapped petals), liner 0.5 mm IN625 (tapered to 0.8 mm aft if the 2100 K fallback is used), insulation stack 11.2 mm, V-gutter ring 26 mm wide, three struts, six spray bars (two manifolds if staging kept).
**Fit in the G.2 tail** (skin 75.6 mm over x 2.1-2.3 m, 59.8 mm at 2.57 m, linear between 2.3 and 2.57; skin ahead of 2.1 m assumed >= 75.6 mm):
| Engine exit plane x_e | Worst margin | Fix |
|---|---|---|
| **<= 1.706 m** | >= 0 (module ends 2.43 m) | none |
| 1.78 m (engine 0.07 m forward of 1.85) | -4.3 mm at x 2.38 m | reduce burner end to Ø118 over the last 0.08-0.25 m (liner radius -4.5 mm) |
| 1.85 m (as G.0) | -8.4 mm at x 2.45 m | reduce burner end to Ø110 over the last 0.15 m (radius -8.5 mm) or Ø77 over the last 0.08 m (not usable) |
The binding point is the aft end of the burner, where the skin starts falling; the nozzle section does not bind (bare or blanketed gives the same worst margin). A taper to Ø118 at the burner end costs about 0.01 in efficiency (estimate, not computed); Ø110 costs more and should be checked against the Gate A efficiency threshold 0.72 (P10 0.75 at 127 mm). So the **engine exit plane should be at x 1.706 m or the burner tapered**, a CAD decision for the owner. CAD can use `out/g2_profiles.csv` (liner radius, required envelope blanketed and bare, skin radius, x_e = 1.706 m).
Not drawn at this level: the V-band flange bolt pattern and gas-path ID (unpublished), the fuel line routing, and the controller bay.

---
# Addendum R3.3 (11:25Z): fit against the actual G.2 skin table
Correction to R3.2 section C: I used an assumed linear skin (75.6 mm at x 2.3 m falling to 59.8 mm at 2.57 m). The actual `/mnt/project-files/cadasm/g2/oml_table_G2_long.csv` is 75.6 mm over x 2.05-2.30 m, **76.1 at 2.35, 76.7 at 2.40**, then 74.2 at 2.45, 67.5 at 2.50, 60.9 at 2.55 and 59.8 at 2.57 m. The earlier -8.4 mm for the engine exit at x 1.85 m was wrong; the correct result is below. Script `g2_fit_real.py` -> `out/g2_fit_real.json`, `out/g2_min_skin.csv`.
Convention: available inner radius = r_oml - 0.4 mm skin; required = liner radius + 0.5 mm wall + 11.2 mm (4 mm fibre + 2 mm aerogel + 0.2 mm shield + 5 mm gap), nozzle blanketed (+11.7) or bare (+3.5). CAD's packaging report compares 75.2 mm blanketed outer radius with 75.6 mm r_oml (margin 0.4 mm); with the 0.4 mm skin counted the margin on the flat is 0.0 mm. Both agree the flat x 2.05-2.30 m is exactly full.
| Layout (exit plane 1.85 m) | Worst margin (my convention / CAD's convention) | Where |
|---|---|---|
| **As booked: diffuser 0.20, burner 0.40, nozzle 0.12 (module ends 2.57 m)** | **-1.4 mm / -1.0 mm** | x 2.45 m, the burner end (127 mm liner against the skin falling to 74.2 mm) |
| Diffuser 0.15, burner 0.40, nozzle 0.17 | 0.0 mm / +0.4 mm | the flat, x 2.05-2.30 m; no shortfall elsewhere |
| Diffuser 0.12, burner 0.40, nozzle 0.20 | 0.0 / +0.4 mm | same |
| Diffuser 0.20, burner 0.35, nozzle 0.17 | 0.0 / +0.4 mm | same, but burner 0.35 m costs efficiency (P10 0.75 -> about 0.65) |
| Booked lengths, exit plane 1.78 m (engine 0.07 m forward) | 0.0 / +0.4 mm | same |
So the untapered 127 mm burner at exit x 1.85 m fits the G.2 skin **if the diffuser is shortened from 0.20 to 0.15 m and the convergent nozzle lengthened to 0.17 m** (module still ends 2.57 m; diffuser half-angle 4.4 deg instead of 3.3 deg; nozzle half-angle 6.2 deg, so Cv is unaffected, and burner efficiency is unchanged since the burner is still 0.40 m). Otherwise CAD must lift the skin by **1.4 mm at x 2.45 m** (to 75.6 mm there instead of 74.2 mm). Shortfall profile (`g2_min_skin.csv`): 0.3 mm at x 2.438 m, 1.4 mm at 2.45 m; with a **bare nozzle** nothing beyond 2.45 m, with a **blanketed nozzle** also 0.85 mm at 2.46, 0.5 mm at 2.47 and 0.4-0.45 mm to x 2.53 m, a smaller change than tapering the burner. The diffuser-loss increase for the steeper 0.15 m diffuser is inside the 0.10 q1 loss coefficient already used; verify at Gate A. Margin is zero on the flat: any added insulation, a blanket seam or a 5 mm gap that shrinks costs radius directly.


## Addendum R3.4 (11:50Z)
Drawings regenerated on the confirmed layout (diffuser 0.15, burner 0.40, nozzle 0.17, exit plane 1.85 m, ends 2.57 m) against the actual G.2 long OML table; zero clearance on the flat before CAD's +2 mm tolerance. Build pack in `buildpack/` (module build, rig build, Gate A, Gate B, controller, BOM $32.6k + 25 % contingency = $40.7k, up from $29.6k). Correction: the throttled-inlet stand has NPR about 1.15, so it cannot show the C-D benefit or the flight nozzle Cv; earlier statements that it could are withdrawn (fixed above).

---
# Addendum R3.5 (12:30Z): burn duration 15/20/25 s, rating hold, lighting envelope
Files: `burn_time.py` -> `out/burn_time.json`, `out/lighting.json`, `out/lighting_kcrit.txt`.
## A. Burn duration at 2000 K (outer layer unfuelled, w 0.7; 0.5 mm IN625 liner everywhere; outer side adiabatic = conservative)
| Burn | Hot-case peak wall, 0.5 mm (nominal) | Liner gauge by station | Liner mass | Fuel at 17.4 g/s | Extra fuel vs 15 s |
|---|---|---|---|---|---|
| 15 s | 1292 K (1163 K) | 0.5 mm all stations | 0.67 kg | 0.26 kg | 0 |
| 20 s | 1314 K (1197 K) | 0.5 mm all stations | 0.67 kg | 0.35 kg | +0.09 kg |
| 25 s | 1321 K (1209 K) | 0.5 mm all stations | 0.67 kg | 0.44 kg | +0.17 kg |
**The wall saturates: a longer burn costs no liner mass at 2000 K as long as the unfuelled outer layer works** (hot peak 1321 K at 25 s, 79 K under the 1400 K limit). The only cost is fuel, +0.09 kg (20 s) and +0.17 kg (25 s), plus the heat soak into the shield (blanket back face not recomputed; 4 mm fibre + 2 mm aerogel showed 705 K at 15 s, expect about +30 K at 25 s).
Sensitivity to the outer layer, hot case, 0.5 mm / 0.8 mm: w 0.7: 1321 / 1298 K at 25 s; w 0.85: 1396 / 1379 K; w 1.0 (outer layer fuelled): 1471 / 1459 K, and even 1.5 mm gives 1357 K (+1.35 kg). So the long burn depends on the buffer layer and on w staying at or below about 0.85. The second method (radial diffusion) gave w at the exit of 0.40-0.84, so the 25 s case sits at the edge of the limit at its pessimistic end. The late-fuelling and 2100 K options of R3 and R3.1 are limited to short windows and are **not** compatible with a 20-25 s burn without thicker aft gauge (not recomputed here; the aft-end tapered liner would need roughly 0.7-0.8 mm at 25 s).
## B. Holding the 8 % rating for the whole burn
12 s per flight was my planning value for a 5 s dash. A 20-25 s burn at 8 % is 40-50 s per two-flight attempt, and the engine life would need a limit above the suggested 150 s (cumulative above 83,000 rpm); I did not compute creep or low-cycle life (wheel material unknown), so the cost in engine life is **unquantified**, bounded only by the Gate B test. Recommended schedule: **6 % rating from light-off (about M0.9) and 8 % only for the dash window** (7.5 s above Mach 1.02 plus ramps: about 10 s). That is 20-25 s at 6 % and 10 s at 8 % per flight: about 7 flights to 150 s above 83,000 rpm. Gate B step 4 changes to: 25 s at 6 % (three times), then 10 s at 8 % (twice); a full 25 s at 8 % is an extra step with its own inspection and is accepted only if the wheel identification and the proof test (doc 40) are clean.
## C. Lighting envelope (light at M0.9)
Burner state at M0.9 scales from the M1.05 state by the ram pressure ratio and total temperature (pt5 x0.82-0.94, Tt5 1077 K before rating); rating on first (C5) adds +85 to +113 K. Flame hold by the PSR (Longwell) model with the 26 mm gutter and staging, wake factor prior log-uniform 0.2-3.6, pressure effect on the wake time scaled by 1/pt5 (ASSUMED), full fuel (phi 0.80):
| Condition | no rating | 6 % | 8 % | k needed at 6 % |
|---|---|---|---|---|
| M1.05, 9 km (design) | 0.78 | 0.90 | 0.94 | 0.26 |
| M0.9, 8 km | 0.70 | 0.83 | 0.87 | 0.32 |
| M0.9, 9 km | 0.65 | 0.78 | 0.82 | 0.38 |
| M0.9, 10 km | 0.60 | not computed | not computed | - |
(P(flame holds); the wake factor needed rises about 40 % from M1.05 to M0.9.) So **lighting at M0.9, 8 km is about 7-13 points worse than at the dash point; lighting at 9 km M0.9 is worse again**, and the flame must be lit at a **fuel level high enough to hold**: with staging, holding at M0.9, 8 km needs total phi at least 0.53-0.66 for k between 1.0 and 0.5 (about 40-70 % of full fuel), not 15 %. A 15 % light-off (phi 0.41) would not hold at M0.9 unless the wake factor is above about 3. So the controller sequence C5 changes to: rating on; nozzle release; spark with about 50 % fuel; confirm light; ramp to full in 1 s. The hard-light risk (pressure spike at 50 % fuel with a fuel-rich gutter pocket) is a Gate A item; at 1077 K the ignition delay is 2.7 ms against 1.18 ms at 1131 K, so volumetric autoignition no longer helps and spark ignition in the wake is needed. Altitude: pressure lowers hold probability by about 4-5 points per km above 8 km at M0.9; below 8 km it improves. Minimum: **M0.9 at 8 km is acceptable with the rating on (P about 0.83-0.87); M0.9 at 9-10 km is marginal (0.78-0.82)**. Gate A must therefore run its stability map at the M0.9 state (0.55 bar plate, inlet Tt as the engine gives it), already in the matrix (0.55 bar).

---
# Addendum R3.6 (18:10Z): rated burn time, two burns per flight, fuel flow for the simulation
Files: `burn_start.py` -> `out/burn_start.json`, `burn_time.py` -> `out/burn_time.json`, earlier R3.5 above.
## A. Which burn time is right
- The 2.96 kg R-lite module was **booked and reported at a 15 s burn** (heat-sink liner, 0.5 mm IN625). Its liner gauge does not change for 20 s or 25 s at 2000 K (R3.5), so **2.96 kg is also the mass for 20 s and 25 s**; only fuel grows: +0.09 kg (20 s), +0.17 kg (25 s) at 17.4 g/s. (The earlier "20 s" in my replies to you referred to the sensitivity case, not the booked rating.)
- **Corrected assumption:** my first liner model started the wall at 650 K. In flight the liner sits in the dry core exhaust (Tt5 about 1131 K) before reheat, so it starts the burn at about 1000-1100 K. I reran with starting wall temperature 650 / 850 / 1000 / 1100 K (`out/burn_start.json`); the peak is nearly independent of the start because the wall saturates:
| Burn | hot peak, 0.5 mm, start 650 K | start 1100 K | 0.8 mm start 1100 K | 1.0 mm start 1100 K |
|---|---|---|---|---|
| 15 s | 1292 K | 1315 K | 1292 K | 1276 K |
| 20 s | 1314 K | 1321 K | 1309 K | 1298 K |
| 25 s | 1321 K | 1323 K | 1317 K | 1310 K |
(Nominal case is about 110 K lower. Limit 1400 K hot, 1300 K nominal; IN625 solidus 1563 K.)
- **Qualified by analysis:** the 0.5 mm burner liner for continuous 15-25 s at 2000 K from a warm start, **margin about 77-85 K to 1400 K hot**. That margin holds only while the outer-layer factor w <= 0.85; at w 1.0 the liner reaches 1465-1470 K and no gauge helps (1.5 mm: 1357 K at +1.35 kg). The second method gave w 0.40-0.84 at the exit, so the pessimistic end touches the limit.
- **Nozzle petals are NOT qualified:** the throat region has about 1.7 times the mass flux of the burner (h scales about with mass flux to the 0.8 power), and the petals see 2000 K gas. With that heat-transfer factor (and the 1.25 hot-case factor on top) a 0.5 mm petal peaks at **1386 K (15 s) to 1390 K (25 s), about 10 K under the limit**, and 1417 K for the extreme factor 2.2; 1.0 mm gives 1355-1383 K. This is a rough scaling, not a nozzle thermal model; the bare, unshielded petal and the thin boundary layer are not resolved. Treat the nozzle as the weak point and put a petal temperature test in Gate A (thermocouples on two petals, 25 s runs).
- **Rating to book:** 20 s continuous (margin on the liner, marginal on the petals), 25 s only after the Gate A petal test. For six-DOF with a 20 s cut-off: use 20 s.
## B. Two burns in one flight (an aborted first dash, then a second)
- **Thermal:** after the first burn the wall relaxes back to the dry exhaust temperature within about 40 s (time constant: rho c t / h = 8440 x 580 x 0.0005 / 213 = 11.5 s; 90 % in about 26 s). The second burn therefore starts from the same 1000-1100 K and peaks at about the same 1315-1323 K. **Allowed after a cool-down of at least 45 s in dry exhaust** (engine at full power, reheat off). Cumulative life (creep and thermal-fatigue cycles) is not computed; set a limit of 20 burns per liner (ASSUMED) with inspection after each flight, and extend the Gate A duty test from 20 x 15 s to 10 x 25 s plus 5 double-burn sequences (second burn 45 s after the first).
- **Mechanical:** the one-shot nozzle stays wide after the first release, so the second burn runs on the open nozzle (fine for reheat) but **the dry thrust between burns is the open-nozzle value, 0.44 of closed at takeoff conditions and 0.67-0.73 at M0.8-1.05, 9 km** (R2). A reclosable nozzle (+0.10-0.15 kg) would restore it; if two attempts per flight are a requirement, book it.
- **Hardware:** manifold purge 2 s and flush between burns; spark and valves are reusable; fuel for two burns is 2 x the burn fuel (a 20 s burn is 0.35 kg at 9 km, 0.39 kg at 8 km); the pump and the 12 s per flight 8 % rating guidance need re-planning (rating only for the dash windows, R3.5).
## C. Fuel flow in reheat for the simulation (2000 K, metered for design efficiency 0.89)
| State | core flow | reheat fuel |
|---|---|---|
| M1.05, 8 km, 6 % rating | 0.69 kg/s | **19.4 g/s** |
| M1.05, 9 km, 6 % rating | 0.61 kg/s | 17.4 g/s |
| M1.05, 10 km, 6 % rating | 0.54 kg/s | 15.6 g/s |
Rule: reheat fuel flow = 0.0315 x core flow (kg/s) at 2000 K (higher rating changes it by under 1 %; 8 % rating at 8 km: 19.3 g/s). If the module is metered for design efficiency 0.80 instead of 0.89 the flow is 21.6 g/s at 8 km (11 % more; the earlier booking of 21.2 g/s was this conservative value). Light-off: about 50 % of this flow (9.7 g/s at 8 km) for 1 s, then full; the ramp is 1-2 s. Burnt fuel at 8 km: 0.19 kg for 10 s, 0.39 kg for 20 s. The simulation should drop the 15 % light-off assumption (R3.5).
