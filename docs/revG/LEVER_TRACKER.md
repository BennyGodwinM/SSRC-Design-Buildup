# Rev G lever tracker (booked / conditional / rejected). One list; evidence needed to move a row. Updated 2026-12-22 08:30Z
Mass kg negative = lighter. P-effect is on joint at M1.05, 8 km, basis F (see MASS_BASIS.md), approximate.

## Booked in G.1 bill (24.66 kg)
| ID | Item | kg | Evidence still owed |
|---|---|---:|---|
| G2 | Single P550-GH group 5.40 kg | -2.49 vs P1000 | weigh on receipt |
| G6 | M6 reheat module 3.32 kg (0.7 m duct, film liner, one-shot nozzle, relight) | -0.38 vs G.0 | burner bench test; 20 % sigma row |
| G7/G8 | gear 1.73 + chute 0.22; avionics net -0.151 | +0.29 / -0.15 | ER-150 rating vendor statement (published data only), bench tests |
| S/V/E levers | structure FE-proven and avionics parts | about -1.9 | FE, bench BT-06, HV70 servo gate |

## Conditional (not in params; each needs the stated evidence)
| ID | Item | kg | Evidence | P-effect |
|---|---|---:|---|---|
| M5 | 0.5 m reheat duct, 2.36 kg | -0.60 | burner efficiency >= 0.72 on throttled-inlet bench; reheat thread | +25 pts |
| T1 | Delete down tip fins | -0.15, drag -2.1 % | SAS Cnb 0.36 vs 0.33 criterion; sideslip CFD; structure says needed at 28 kPa | +4 |
| T2 | Delete side hatches | -0.17 (structure 08:15Z; was -0.12) | split-joint engine access | +1 |
| Q1 | 28 kPa dynamic-pressure cap as operating limit (adopted in G.2) | structure | six-DOF climb/dash schedule must live under it (dash q 24-27 kPa) | enabling |
| ST1 | Reheat shell as structural aft body | -0.20 | afterburner thread | +5 |
| TK | Tank 5.0 / 4.5 kg | -0.56 / -1.12 | six-DOF racetrack fuel (needs 5.4-6.0 now) | +17 / +29, not credible yet |
| L1 | Liner 0.6 mm, DA15 servos, fin skin | -0.4, -0.2, -0.05 | thermal test, bench, GVT | +4 |

## Adds not yet booked
| ID | Item | kg | Note |
|---|---|---:|---|
| ST2 | Ti wing-root frames +0.08, 2 mm aerogel on module +0.09, corner doubler +0.01 | +0.18 | structure 08:15Z; netted in T2 row above |
| GP1 | Fuel volume: 7.08 L needed vs 4.74 L annulus; shell bump 3.7 mm (+7 N drag) or swell +24 mm | +0.05..0.13 | dash-critical, CFD |
| GP2 | Gear fairings 5:1 | +0.10 | CFD |
| GX1 | External item drag; any item above 20 N costs about 5 points | risk | CFD clean G.0 vs F.2 |

## Rejected
Delete chute (violates requirement, X1 excluded), brake deletion, engine casing as structure, thin-ply, paint-free, lattice, 4-ply skins (wing is 6 g driven), weigh-as-built credit (unsupported by the project's growth history), wing-root frame deletion, 6->5 plies.

## Added 08:30Z (structure, BUILD_STRUCTURE.md 10.7)
| ID | Item | kg | Status |
|---|---|---:|---|
| ST3 | Up-fin attachment at 24-ply patch (MS +0.43; 10 % chance MS<0 at 25 % fin-load sigma, about 1 % if a SAS sideslip/fin-load limiter holds sigma to about 8 %) | +0.104 vs 8 plies | BOOK in G.2; trim to 16 plies (-0.04) if G.0 sideslip CFD is low |
| SAS1 | Sideslip/fin-load limiter as a SAS requirement | 0 | REQUIREMENT for G.2 |
| Q1 | 28 kPa cap adopted as operating limit | 0 | G.2 |
Housekeeping for G.2: fix "Rev E" name fields in params/ssrc1_revG*.json and analysis/revG_eval.json.

## Six-DOF fuel (08:29Z, prelim, PR #80 branch, P550 deck, full Reynolds loss, 8 km close-in racetrack)
Burn 4.21 + 0.15 ground idle = 4.36 kg; with 0.10 unusable + 60 s idle reserve tank about 4.8 kg nominal (5.5 kg is 0.7 kg over before dispersions). Breakdown: takeoff 0.10, climb 2.12, accel 0.36 (reheat 11.7 s), dash 0.32, idle descent 0.83, landing 0.42. 28 kPa cap held in climb/descent; at M1.05 27.4 kPa only if reheat trimmed near M1.06. Reheat about 12 s supports the short-duty module.
G.2 candidate: tank 4.8-5.0 kg (size at fuel MC P90, policy to be stated). TK row becomes credible at 5.0 kg (-0.56). Candidate on basis F: structure firm + ST3 + tank 5.0, no M5: MTOW shift -0.60, P(<=25) 45 %, joint 43/41/37 % (basis A 79/76/68, D 36/34/31).

## ABM-1 replaces M5 and M6 (08:40Z, customengine/abm, PR #92 7d683b3)
M5 (0.5 m, 2.36 kg) withdrawn: 2 % film bleed gives effectiveness < 0.05, liner peaks about 1,380 K, 6 mm gutters hold flame only at the top of the wake-factor range. ABM-1: 127 mm liner, 0.40 m burner, 0.72 m total, one 18 mm V-gutter, fuel only to r = 57 mm, 0.5 mm IN625 heat-sink liner, 15 s, no film; net 2.79 kg (gross P10-P90 2.94-3.32). Booked in G.2 as P08 = 3.09 kg (2.79 + 0.30 relight/controller as before; 2.79 already holds 0.10 relight + 0.10 controller, up to 0.20 may be double counted: resolve with the afterburner thread). Optional blanket +0.25.
Visible factors in the joint: P(flame holds) 0.72 (ASSUMED log-uniform wake factor 0.2-3.6, ABM-1 needs k >= 0.49; the rig replaces it), P(wall < 1,400 K) 0.99 (peak 1,157 K, P90 1,228 K, two analytical methods sharing one heat-transfer coefficient).
Basis F, joint at M1.05 8 km none/mid/full Reynolds (mass x dash, then x flame x wall):
| G.2 case | MTOW P50 | P(<=25) | mass x dash | with flame and wall |
|---|---:|---:|---|---|
| structure firm, ST3, ABM-1, tank 5.0 | 24.91 | 53 % | 50/48/43 | 36/35/31 |
| same, tank 5.5 kept | 25.47 | 34 % | 32/30/27 | 23/22/19 |
| same, tank 4.8 | 24.77 | 58 % | 55/53/47 | 39/38/34 |
| tank 5.0 and ABM-1 blanket +0.25 | 25.16 | 44 % | 42/40/36 | 30/29/26 |
Both reports agree the unmeasured items (flame stability, burner efficiency, 6 % rating, Reynolds loss) now carry more of the risk than mass.

## CAD fit (08:42Z, PR #77 branch): tail and swell placeholders for G.2
GX2 ABM-1 does not fit the G.0 tail (needs 79 mm outer radius to x 2.57 m; boat-tail 72.6 mm at 2.05, 51.5 mm at 2.45, fuselage ends 2.50 m). Options: near-cylindrical 80 mm tail with blunt base, or engine and gear 0.07 m forward with fuller aft tail (lean). G.2 placeholder: tail drag +10 N (+2.5 % of about 400 N), mass +0.05 kg (fuller tail) or +0.15 kg (near-cylindrical). Sensitivity from revg_mc: each 1 % drag is about 3.3 dash points at mid Reynolds (-2.1 % drag = +7 points), so +10 N is about -8 points: joint on the G.2 candidate falls from 48 to about 44 % (mass x dash, mid Reynolds), 35 to 32 % with flame and wall. +0.15 kg mass costs about 4 mass points. CFD to price the real base drag; CG shift from moving the engine forward 0.07 m to be checked by the CAD and stability threads.
GP1 revised: +30 mm swell gives 11.2 L usable vs 6.9 L needed (tightest avionics clearance 3.7 mm): swell can be trimmed; trimming lowers swell mass and drag (not quantified; CFD).

## Afterburner round 2 and module choice (08:46Z, PR #92 48c4286)
Corrections: module mass carries only the ECU-replacement delta +0.075 outside the 2.79 kg (not 3.09); O6 (26 mm gutter, staged fuel) +0.12 kg raises held flame 0.69 -> 0.94; insulation 4 mm fibre + 2 mm aerogel +0.04 kg (not +0.25); shell-as-structure credit -0.20 NOT established (0.4 mm Ti shell carries about 570 N m for +0.25 kg): ST1 moves to rejected/unproven. Stuck-open nozzle gives about 0.44 of dry thrust at takeoff: no full-weight go-around; reclosable nozzle +0.10-0.15 kg if six-DOF needs it.
Option choice, basis F, tank 5.0, structure firm, ST3 (revG2/mass_basis.py), joint at M1.05 8 km none/mid/full Reynolds:
| Option | module kg | MTOW P50 | P(<=25) | mass x dash | x flame x wall x efficiency | factors |
|---|---:|---:|---:|---|---|---|
| 1 ABM-1 127 mm + O6, fuller tail, engine 0.07 m forward | 3.03 (+0.05 tail) | 24.89 | 54 % | 47/45/39 | 43/41/37 | flame 0.94, wall 0.99, eff 1.0 (not limiting), tail +10 N = -8 dash points |
| 2 ABM-1b 110->95 mm in existing tail | 2.56 | 24.37 | 70 % | 67/64/57 | 39/37/33 | flame 0.84, wall 0.99, eff P(>=0.72) 0.70 ASSUMED (P10 is 0.60) |
Near tie. Option 2 wins on mass, option 1 on flame and efficiency; the result flips if option 2's efficiency gate probability is above about 0.80 (47/45/40 at 0.85). Both numbers are unmeasured: tail base drag (CFD) and burner efficiency (throttled-inlet bench). Recommend option 1 as the G.2 baseline because its weak factor is a CFD number and its flame and efficiency are the lower-risk bench items; keep 1b as the fallback if CFD prices the fuller tail above about +15 N.

Structure correction 08:46Z: shell-as-structure credit ST1 is -0.07 kg (deletes 0.35 kg Ti aft tube, adds 0.28 kg), conditional on the afterburner thread; net structure delta -0.12 kg with the 24-ply patch (my firm -0.042 plus ST1 -0.07). Aft body ultimate bending 236 N m at x 1.85 m. Effect on the option table: -0.07 kg is about +2-3 mass points (joint +1-2 points); not booked until the module shell design confirms.

CAD check 08:47Z: ABM-1b also does not fit the existing tail (-4.0 mm at x 2.41 m by the afterburner thread's profile; the reported +0.2 mm does not reproduce); 127 mm version -18.3 mm at x 2.35 m. Both need tail growth (about 4 mm for 1b, about 18 mm for 127 mm unless the engine moves forward). Option 2 as stated ("existing tail", no tail drag) is withdrawn: it needs a small tail growth, so give it about +3 N and +0.02 kg as a placeholder (about -2.5 dash points, joint about 36/34/30 %). Option 1 stays baseline; its +10 N tail placeholder is soft until CFD.

Efficiency gates 08:48Z (afterburner thread, MC on assumed spray size): P(eff >= 0.72) 0.92 for 127 mm + O6, 0.69 for ABM-1b. Option 1 joint with the efficiency factor 0.92 (was 1.0): 40/38/34 % (none/mid/full); option 2 about 36/34/30 % with its small tail placeholder. Option 1 is the G.2 baseline. Tail growth: +18.4 mm aft skin radius (127 mm) or +4.4 mm (1b).

## Fuel volume and avionics without the swell (09:20Z; chain Design G.2, `model.volume_check`)
Need: 5.0 kg at 0.80 kg/L = 6.25 L, 6.44 L with 3 % ullage (6.9 L was the 5.5 kg figure). Annulus outside the duct at 3 mm wall: 4.74 L (0 mm 8.23 L, 6 mm 1.99 L): 1.16 L per mm of wall, about 0.45-0.6 L per mm of outer radius (x 0.15-1.15 / 0.3-1.5). Avionics (0.6 L) inside the annulus would add 0.6 L to the need. Net gap duct-to-skin is 8 mm at x 0.6-1.4 m (13 mm at 0.2-0.4, 16 mm at 1.6), so packs (23 mm) and the flight-computer stack (32 mm) cannot sit in the body; the nose is the inlet (duct radius 35 mm at x 0), and nothing goes aft of x 1.8 (hot).
Fuel alone, volumes with ramps 0.3 m at both ends, x 0.3-1.4 m:
| Option | Fuel L | Peak area added | Drag (rate 0.55 N/cm2 of peak area, linear, conservative) |
|---|---:|---:|---|
| Wall 3 -> 2 mm only | 5.88 | 0 | 0 (fails: short 0.56 L) |
| 1 mm bump, wall 3 mm | 5.41 | 6 cm2 | +3 N (short) |
| 1 mm bump + wall 2 mm | 6.56 | 6 cm2 | +3 N, closes (margin 0.12 L) |
| 3 mm bump, wall 3 mm | 6.77 | 18 cm2 | +10 N, closes; +0.03 kg skin |
| 2 mm bump, wall 2 mm | 7.25 | 12 cm2 | +7 N, closes with 0.8 L spare (avionics 0.6 L in annulus then fits volume-wise) |
Avionics (no swell): (a) ventral pod A' (x 0.215-1.18, gear section 70 x 35 mm, avionics section 92 mm wide, 26 mm proud, 6:1 ramps; 18 cm2 frontal, shares the nose gear): about +13-25 N, rim caps 0.12 kg already in the bill (Y94); (b) local +15 mm bump x 0.4-0.8 (area-rule +13 N from the drag study; 72 cm2 peak, 9.5 L annulus): holds packs with 1 mm to spare (net gap 24 mm vs 23) but not the 32 mm stack (28 mm). A +20 mm bump holds both but costs more (about +20-40 N, unpriced). Recommendation: fuel from a 1-2 mm bump with a 2 mm wall (+3-7 N), avionics in pod A' (+13-25 N): total +16-32 N against +69-84 N for the +30 mm swell, saving 40-60 N, about 10-13 % of the 440 N CFD drag. Needs: structure confirms a 2 mm wall (skin + 0.2 mm TPU bladder + clearance) or accepts the 3 mm bump; CFD prices pod A' with the ramps; thermal and EMI for the pod; nose gear stowage confirmed in the 35 mm gear section.
Note the dash pressure: drag budget at 9 km is about 360 N chain, 440 N CFD; any item above about 20 N costs about 5 dash points.

## Chain drag build-up vs CFD split (09:25Z, G.2 params, M1.05, 9 km, q 23.7 kPa)
Chain (357 N): friction 145, base 7, induced 3, wave/pressure 203 = **body 103 + increment 100**. The body term is a fixed D/q table (0.0043 m2, M1.02-1.3) from a Rev D axisymmetric Euler run of the Rev D body (8 mm wall, 0.3 m tail gap): it does not respond to the G geometry (tail gap 0.65 m, reheat closure, 0.2 m2 wing, shorter body). The increment (wing, fins, canard, junction interference) is the Rev C/D 3-D CFD at M1.1 scaled by 1/beta (63 N interference term from a Rev B run included).
CFD clean G.0: body 215 (nose 27, ramp 14, x 0.25-1.10 5, x 1.10-1.80 93, aft closure 76) + wing 42 + fins 22 + canard 9 = 288 N. So the chain is low on the body by about 112 N (+109 %) and high on thin surfaces by about 27 N (100 vs 73; CFD thin-surface drag may fall 20-40 %, and the closed body has no junction interference). Replacing the body term with the G.0 CFD and keeping the chain increment gives about 443-470 N total (215 + 73..100 + 155), which is the CFD total, not a further gap. Two caveats pull down: the 76 N aft closure assumes the dry jet (reheat nozzle open, fuller tail: unknown, possibly -30 to -50 N); thin-surface drag not converged. Two pull up: inlet additive drag and nozzle base are not in the CFD number.
G.2 action: replace the fuselage D/q table with an axisymmetric Euler run of the G.2 body (open reheat nozzle, fuller tail, 1-2 mm bump) before G.2 final; F.2 uses the same stale table, so the F.2 comparison point and its T/D 1.09 carry the same issue.

Booked for G.2 final (structure hand check 09:22Z): 2 mm tank wall = solid 4-ply 0.5 mm skin + 0.25 mm TPU bladder + 1.25 mm clearance, shell-buckling bending margin +1.1, **+0.14 kg**; risks: handling dents, pod and hatch cut-outs; wet integral tank (mass-neutral) needs a leak-test article, not baseline. With the 1 mm bump (+3 N, 6.56 L, margin 0.12 L) this closes the 5.0 kg tank. Effect: +0.14 kg costs about 3-4 points of P(mass <= 25) on basis F. Not yet in params (G.2 provisional e540b34 carries the 5.0 kg tank without it).

Avionics layout L (09:24Z, avionics_f/G0_package_dims.json) replaces pod A' as the G.2 placeholder: boards inside the body x 0.20-0.50 m (0.43 L of fuel annulus), cells in a dorsal spine (3.6-5.8 cm2 frontal, x 0.12-1.17 m), elevon servo blisters 1.8 cm2 each; added frontal 9.4 cm2 (pod A' 18), +0.066 kg, screening drag +48 N (assumed). My ramp-based estimate for 9.4 cm2 with 5:1 ramps is 5-15 N, so 48 N implies an effective CD of about 2.2 on 22 N of dynamic force (bluff); carry 48 N as the pessimistic placeholder, 10-25 N as the plausible range, CFD to price. Fuel volume then needs 6.44 + 0.43 = 6.87 L: 1 mm bump + 2 mm wall gives 6.56 L (short 0.31 L), 2 mm bump + 2 mm wall 7.25 L closes (+7 N, +0.03 kg skin).
Wall check: Design.r_min already sets the outer radius at duct radius + 4 mm + wall_extra (gap 8 mm at x 0.6-1.4). `volume_check` then subtracts a further 3 mm outer wall and 2 mm duct clearance, so the 4.74 L is a 3 mm net fuel layer at x 0.6-1.4; the 8 mm gap is gross (shell, bladder, clearance, duct liner), not free annulus. This is consistent: the 2 mm wall option just moves the 3 mm outer-wall term to 2 mm in `volume_check`, if the structure thread's 2 mm covers shell + bladder + clearance (they say yes, 0.5 + 0.25 + 1.25). CAD to confirm the OML is unchanged.

Layout Z (zero external bumps, 09:26Z; risk high: 8 mm pouch cells at 2C, boards in the annulus x 0.20-0.50 m, heater at altitude, elevon servos buried in the wing root 2 x KST X10 on a 3:1 lever, canard servos in the annulus 3 per panel on a rocker; mass -0.10 kg vs L). Fuel need 6.44 + 0.8 = 7.24 L: with a 2 mm wall a 2.1 mm bump over x 0.3-1.4 m (ramps 0.3 m) gives 7.3 L (+7 N, +0.03 kg skin); 2.0 mm gives 7.25 L, no margin. Correction to my 09:25Z note: body lengthening is NOT cheap volume: net annulus at x 0.6-1.4 is 2.0 L/m at a 2 mm wall, so +0.1 m is only +0.2 L; 1.6 L would need +0.8 m. Use the bump.
Net drag, Z vs L plus bump: Z +7 N (bump only); L +5.5 N bump (1.6 mm for 6.87 L) + 10-25 N plausible (48 N screening) blisters/spine = +15-30 N (+54 N screening). Z saves 8-23 N plausible (47 N screening) and 0.10 kg less 0.03 = 0.07 kg, at high risk (cell C-rate, heater, buried servo mechanisms). The buried elevon servos remove two blisters (1.8 cm2 each) on their own: book in G.2 final unless CAD finds a clash. Decision: G.2 baseline = L + 2 mm wall + 1.6 mm bump; Z is the upgrade path if CFD prices L above about +25 N.

## CORRECTION 09:45Z: fuel volume and shell growth (supersedes the 1.6 / 2 mm bump rows above)
Reconciliation with the CAD thread: my `volume_check` 4.74 L integrates the whole body x 0-2.5 m, including the engine-bay annulus x 1.28-2.5 m (2.6 L around the 700 K engine casing and the hot liner), which cannot carry fuel. Over x 0.08-1.28 m the same Design G.2 geometry gives **4.70 L at zero walls**, the CAD thread's 4.7 L (agreement), and **3.34 L** with a 2 mm tank wall and 0.6 mm duct wall (2.15 L with the 3 mm / 2 mm walls). The earlier "1.16 L per mm of wall" is for the whole body; over x 0.08-1.28 it is about 0.55 L per mm. So the 1.6 mm bump was wrong: 3.34 L + 1.6 mm bump = 4.2 L, not 6.87 L.
Shell growth needed (strict walls, 2 mm tank + 0.6 mm duct), uniform over x 0.08-1.28 m: 6.4 mm for 6.87 L (layout L), about 7.2 mm for 7.3 L (layout Z); uniform over x 0.3-1.2 m only: about 10 mm (L) and 11 mm (Z). The CAD thread's figure of 18.7 mm is for a base of 0.45 L usable; I cannot reproduce their 0.45 L (it implies a gross duct-to-skin gap of only about 3.4 mm, my Design has 8 mm at x 0.6-1.4, 13-15 mm at x 0.2-0.4): they must be using a larger duct outer radius or a thinner master skin radius than `Design.r`. Open for CAD: the radius pair (outer, duct) at x 0.2, 0.4, 0.8, 1.2.
Drag: peak added area 2 pi r dr = 32 cm2 at 6.4 mm over x 0.08-1.28 (50 cm2 at 10 mm), linear estimate 0.55 N/cm2 gives +18-28 N as an upper bound; the CAD thread's area-rule screen (shaped, about 9 N at 18.7 mm) and the drag study (+13 N for +15 mm forward of 0.8 m) suggest +5-15 N. Mass +0.05-0.10 kg of skin. Carry **+6.4 mm uniform (or equivalent shaped), +5-28 N, +0.08 kg** as the G.2 placeholder, replacing the 1.6 mm bump. Other volume sources, all unpriced: aft annulus x 1.28-1.8 m around the engine casing (about 2.0-2.6 L at 2 mm walls; needs aerogel and radiation shield, kerosene next to a 700 K liner is a fire-safety risk: high risk), wing root tanks (about 1 L estimate, pivoting panels: rejected), smaller fuel (tank 4.8 kg saves 0.3 L).

## FUEL VOLUME: one statement for G.2 final (09:55Z; reconciled with cadasm/g2 exports)
Master OML radius in the CAD exports equals `Design.r` (checked at 14 stations, identical to 0.1 mm). The difference is the **duct radius**: CAD moved the engine 0.07 m forward (engine face 1.364 m vs 1.434 m, casing radius reached at x 1.214 m vs 1.284 m) for the ABM-1 tail fit, which makes the diffuser steeper and the duct larger earlier (gap 3.6 mm at x 0.7 vs 8.0 mm). Plus tank only x 0.30-1.214 m (I used 0.08-1.28 m), inner tank wall 0.5 mm, usable fraction 0.93, deductions boards 0.43 L, cells, nose-gear pocket. With their duct my calculation gives 1.16 L geometric at the master skin (CAD 1.03 L with the 1.6 mm bump and its own wall set): agreement. My 3.34 L (x 0.08-1.28, master engine position, 2/0.6 mm walls) and the earlier CAD thread's 2.7-3.2 L are the same quantity before the engine moved forward.
Requirement: usable 6.44 L for 5.0 kg (6.25 + 3 % ullage); usable = 0.93 x (geometric - deductions), so geometric 7.5 L (strict deductions 0.55 L) to 8.1 L (CAD fit deductions 1.2 L).
**Shell growth to carry in G.2 final: 15 mm equivalent uniform growth over x 0.3-1.2 m (14 mm with 0.55 L deductions, 15.2 mm with 1.2 L), range 12-19 mm; 11.5-12.8 mm if the engine stays at its master position; CAD's shaped fit 18-25 mm over x 0.3-1.0 m with 4 mm at x 1.2 m closes the same 6.87 L.** Peak added area about 75 cm2 (CAD max OML radius about 100 mm vs 93.7 master). Drag +13 N (CAD area-rule screen: 56 N fit vs 43 N frozen master, slender-body only) to +40 N (my linear 0.55 N/cm2): carry +25 N central, CFD to price. Mass +0.13 kg (about 0.085 m2 of extra skin and bladder). Sensitivities: each litre of geometric volume is about 2 mm of growth; engine forward 0.07 m costs 1.2 L = 2.4 mm; avionics deductions 1.2 L = 2.4 mm; tank 4.8 kg saves 0.31 L = 0.6 mm; extras the CAD thread found (nose 0.47 L, ahead-of-engine 0.33 L, 1.2 L if raised 10 mm) would save 1.6 mm if used. **The 1.6 mm bump is withdrawn; it is the G.2 placeholder that moves most (+25 N, 5.7 % of the 440 N CFD drag, about -15 points of dash at 9 km on my sensitivity).**
Decision options for the coordinator: (a) keep ABM-1 127 mm with engine forward and 15 mm growth; (b) ABM-1b (smaller, tail growth 4.4 mm instead of engine forward) keeps the engine at its master position: saves 2.4 mm of tank growth (about 6 N) but has lower flame (0.84) and efficiency (0.69) gates; (c) trade fuel: tank 4.5 kg saves 0.75 L (1.5 mm) with six-DOF P50 fuel 4.7 kg means no reserve.

## Tail lengthening (T) vs engine forward (E) for ABM-1 (09:58Z, estimate; chain CG and gear data)
T: fuselage 2.50 -> 2.57 m, engine stays at its master station (face 1.434 m). E: engine face 1.364 m, body 2.50 m with fuller tail.
| Item | E (engine forward 0.07 m) | T (tail +0.07 m) |
|---|---|---|
| Fuel annulus | -1.2 L vs master duct: growth 14-15 mm | master duct: growth 11.5-12.8 mm (12 mm carried) |
| Shell growth drag | +25 N (13-40) | +20 N (10-33) |
| Tail/closure drag | +10 N placeholder (fuller tail) | friction +3 N (0.026 m2 x about 97 N/m2), gentler closure about -5 N (aft closure 76 N, scaled 1/L) = about -2 N |
| Mass | +0.13 kg growth + 0.05 tail | +0.10 kg growth + 0.04 kg tail (Ti/Inconel aft tube about 0.5 kg/m) |
| CG (engine group about 9.2 kg: engine 5.4 + module 3.0 + mount/hot rows) | forward about 27 mm (0.64 kg m / 23.8 kg): SM at M0.3 already 39.7 %, M0.95 85 %; adds about 6 points of MAC, less pitch authority and harder rotation (liftoff 119 kt P50 already marginal) | aft about 2 mm (0.04 kg at x 2.55 vs CG 1.494 m) |
| Tail strike (gear H 0.33 m, mains x 1.67, tail radius about 50 mm) | 18.6 deg | 17.3 deg: still above the 8 deg rotation hold and above flare alpha (about 12-14 deg); -1.3 deg |
| Gear/nose pocket/pod stations | engine forward moves pocket and CG | unchanged |
| Net drag vs master | about +35 N | about +21 N |
**T is better by about 14 N (3 % of the 440 N CFD drag, about 8-10 dash points at 9 km) and keeps the CG.** Open: the 2.57 m fuselage changes the chain length (fineness, friction, the stale fuselage table), the aft body structure (236 N m at x 1.85 m, unchanged), and the ABM-1 sliding rear mount; CAD to confirm tail radius 79 mm to x 2.57 m is feasible with the 10 mm point closure, and CFD to price the longer closure. Recommended G.2 final: T with 12 mm growth, +20 N + 3 N, +0.14 kg total, SSRC length 2.57 m.

## Diagnosis refined (09:50Z, CFD): the body table is not stale, the increment is low
G.0 equivalent body alone, axisymmetric Euler, M1.05, 9 km: 117 N (chain table 103 N, +14 N). 3-D aircraft 288 N: so wing 42 + fins 22 + canard 9 = 73 N of thin-surface drag and about 98 N of body-in-3-D / junction interference (3-D body 215 N vs axisymmetric 117 N), total increment 171 N against the chain's 100 N: chain low by about 70 N, and 14 N on the body. (My 09:25Z statement that the table is stale for the G geometry was too strong; the table gives 103 N where a 117 N body-only run gives 117.) The chain increment is the Rev C/D M1.1 3-D CFD scaled by 1/beta (interference term 63 N at M1.1). Interference at about 98 N is the largest single non-body item and the target for area-rule shaping (wing-body fillets, waisting at the wing root, canard/tip-fin placement); thin-surface drag (64-73 N) may fall 20-40 % with mesh refinement. Deleting the two down tip fins removes about 7-11 N of fin drag plus their interference share. Same total conclusion: chain 357 N vs CFD 440 N; for G.2 final replace the increment by the CFD split, keep the body term.

| T7 | Up-fin LE sweep 18 -> 45 deg (same area, root 142.7 mm, tip 57.3 mm, h 292.5 mm, t/c 3%) | -15.9 N CFD (up-fin pressure 15.9 -> 1.0 N; airframe 215.7 -> 199.8 N, M1.05, 8 km, medium mesh, plume cap excluded), 40 deg run -12 to -15 N expected | CONDITIONAL: mapped 36 ms control run queued (medium confidence); +29 N.m tip moment so the 40-ply plug (booked, 0.8% failure at the swept load per BUILD_STRUCTURE 10.9) and hard point need a recheck; flutter speed -3 to -5% (DLM not run); sideslip limiter and dutch roll with the swept fin | not booked (rc5 15:55Z); mass change about 0 to +0.03 kg for the fin, joint effect about +3 to +5 points per -15 N at the dash |

| T8 | Thickness x0.75 on all lifting surfaces (wing, canard 3%, fins 2.25%) | -25.8 N CFD (wing -17.5, canard -2.9, fins -6.6; M1.05, 8 km, medium mesh, baseline 215.7 N); with 45 deg fins about -35 N (not run combined; T7 40 deg -12.4 N, 45 deg -15.9 N) | CONDITIONAL: structure thread pricing (thinner wing: stiffness, flutter, fuel/gear volume, 4% -> 3% wing t/c cuts wing mass margin; fins 2.25% root bending); mapped-control offset to measure | not booked (rc5 17:10Z) |

## rc6 structure pricing (2026-12-22 17:10Z; source PR #76 BUILD_STRUCTURE.md 10.10, structlight/g_thin_levers.py, out/g_thin_levers.json)
- CORRECTION to ST3: the 24-40 ply up-fin patch margins are NOT valid. The wing is 7.6 mm deep, so above about 14 plies the patch is a solid plug and the shell model overstates section modulus 2-3x (true plug about 1.2x a 14-ply patch). The <1% fin-failure target is not demonstrated (needs the solid sub-model with a plug). 8-ply +0.16 and <=16-ply results stand. Fin hard point = OPEN RISK in rc6; the +0.104 kg ST3 booking is not evidence of closure.
- T7 (sweep 45 deg; 40 deg about 0.84x): +29 N m drops fin margin +0.16 -> -0.07 at 8 plies; fin mass about +0.01 kg; fin flutter better, wing flutter -3 to -5% (assumed). CONDITIONAL, take only after the plug trial.
- T8 (thickness x0.75): REJECTED except canard-only (3%, -0.01 kg, -2.9 N). Full span: 6-ply skin fails (MS -0.57), 8 plies +0.25 (+0.018 kg); first bending 164 -> 125 Hz, flutter -15 to -25% (assumed, no G run); fin root plug cannot fit (5.7 mm); fins at 2.25% need faces x1.8 (about +0.1 kg per up fin, assumed), no room for rudder servo; not workshop-buildable (+/-0.2 mm = 7%). Outboard-only +0.028 kg but loses most of the drag credit.

## rc6 up-fin hard point (2026-12-22 17:25Z; source PR #76 BUILD_STRUCTURE.md 10.11, structlight/finfit_g.py, mc_q28d.py)
- A plug does not work: margin is set by far-field wing skin outside the patch (failure index 0.86 straight, 1.07 swept 45 deg).
- Wide patch (18-ply face + 8 caps): MS +0.36, P(fail) 6.7% straight / 9% swept at 17% load sigma; +0.148 kg vs 8-ply patch = +0.044 kg vs the 24-ply patch rc5 carries (ST3 +0.104). BOOK in rc6 as the mass delta.
- Shorter fin (same area): arm x0.86 -> 1.5% / 2.2%; <1% needs arm x0.80-0.82, fin height 292.5 -> ~235 mm (root ~178, tip ~71 mm). Alternative: load limiter holding load sigma to ~8%.
- Planned geometry for rc6 = 235 mm fin with 45 deg sweep (T7), PENDING directional-stability check (six-DOF, requested by coordinator) and drag CFD on the shorter fin; T7 drag credit stays unbooked until then.
- Wing-load term not wired, so P values are lower bounds. Fin hard point stays an OPEN RISK; the <1% target is met only by wide patch + 235 mm fin.

## rc6 drag-cut E5 (2026-12-22 17:41Z; PR #100, cfd_dragcut/)
Single 0.07 m2 dorsal fin (45 deg LE sweep, 3%) replacing the two tip up fins: airframe pressure drag 211.0 N vs 215.7 N baseline = -4.7 N, which is 11 N WORSE than the 45 deg swept tip fins (199.8 N). The dorsal's case is structure/flutter/mass only (docs/revG/DORSAL_FIN.md -0.15 kg), not drag. Not booked. Pending: 235 mm swept tip fin and 3 deg sideslip cases (Cn-beta, fin root moment) for current fin, short swept fin and dorsal; G.2 NP and wing-aft 0.06 m variant (low-speed CFD); six-DOF landings with SAS at CG 1.52/1.55/1.58 m.

## rc6 landing concept and gear price (2026-12-22 18:36Z; six-DOF diagnosis; gear_f/gear_sink27_G2.json on PR #81)
Hard landings came from lift margin at the 120 kt approach (alpha 10-12 vs 14 deg limiter). Concept: 72 m/s (140 kt) approach, minimal flare, chute on touchdown; sink P90 2.1 / P99 2.7 m/s, touchdown 131/140/156 kt; pass 7/7 calm, 4/6 light, 5/11 moderate; failures are lateral offset (no rudder), retune pending.
Gear for 2.7 m/s sink at 140-156 kt: +0.059 kg (gear+chute 2.02 kg): 151 mm stroke, 231 mm oleo tubes 16x1.5, trough +0.06 m (frontal +2 cm2, assumed); tyres spin-tested to 28,300 rpm (fallback 75 mm wheels +0.03 kg); roll 613-835 ft with the 0.31 m2 chute, 2,000-2,900 ft if the chute fails; no option keeps touchdown <135 kt.
BOOKED in rc6 as planned: +0.059 kg and the 140 kt concept. Operating limits: strip 2,900 ft, calm/light turbulence only. Pending: six-DOF lateral retune.

## rc6 gear decision (2026-12-22 18:46Z) - SUPERSEDES the +0.059 kg booking above
Six-DOF 140 kt minimal-flare, CG 1.55 m: light turbulence wind 0-5 m/s 23/24, wind 0-10 m/s 23/24 (96%, lower bound about 80% on 24 runs), sink P99 1.8 m/s, touchdown 133-153 kt; calm 7/7; moderate 5/11 (failures are lateral offset, not sink). DECISION: keep the 2.13 m/s gear (covers sink P99 1.8 m/s with 18% margin) and book only the 16x1.5 oleo for 156 kt spin-up, +0.010 kg. The 2.7 m/s option (+0.059 kg) would not make moderate turbulence landable (lateral offset limits it), so it buys nothing for 0.049 kg (about 2 joint points). Operating limit: no worse than light turbulence, wind up to 10 m/s, strip 2,900 ft. Revisit if the lateral retune lifts the moderate-turbulence pass rate.

## rc6 up-fin geometry decision (2026-12-22 18:50Z; six-DOF /mnt/project-files/sixdof_g/FIN235_CHECK.md, assumed aero ratios, no CFD)
Facts: 235 mm straight: Cn-beta about 0.39 at M0.3 (criterion 0.33 met; minimum straight height about 200 mm). 235 mm swept 45 deg: about 0.29 (NOT met; needs 280 mm or rudder). Open-loop Dutch-roll damping on approach is poor for every fin (0.026-0.040); a rudder on the up fins with yaw-rate + roll-rate feedback gives >= 0.48 for all three. Root moment per degree of sideslip x0.7, allowed sideslip x1.3-1.5.
Pricing (both include the two rudder servos 0.17 kg already booked in the tip system, DORSAL_FIN.md; the yaw loop is needed in BOTH because open-loop damping fails either way, so it is not a differential cost):
| Option | Mass vs rc5 | Dash drag | Structure | Stability | Joint effect |
|---|---|---|---|---|---|
| S: 235 mm straight + wide patch (+0.148 kg vs 8-ply) | +0.044 kg vs the rc5 24-ply booking; fin +0 (same area) | 0 +/-5 N (vs 292 mm 18 deg baseline; not CFD) | 1.5% fail at arm x0.86; <1% at x0.80-0.82 (lower bound, wing-load term unwired) | Cn-beta 0.39 meets; damping 0.48 with SAS | mass -2 pts (0.044 kg) |
| W: 235 mm swept 45 deg + wide patch | about +0.054 kg (fin +0.01) | -16 N (292 mm swept CFD; 235 mm not run) | 2.2% fail swept (+29 N m); wing flutter -3 to -5% (assumed) | Cn-beta 0.29 fails static criterion; relies on rudder loop and a stuck-rudder case | -2 pts mass, +3 to +5 pts drag, if CFD confirms |
DECISION rc6: book option S (235 mm straight, wide patch +0.044 kg) as the planned geometry. It meets the static criterion without leaning on the rudder, has the lower structural risk (1.5% vs 2.2%) and needs no new servo. Option W stays CONDITIONAL (T7, unbooked): upside +3-5 joint points; adopt only if (a) CFD sideslip at M1.05 shows a drag credit on the 235 mm swept fin, (b) six-DOF shows Cn-beta 0.29 + rudder loop is acceptable including a rudder-failed case, (c) the plug trial passes. Open: 235 mm straight drag not CFD-checked (queued in the drag-cut thread); the +0.044 kg replaces ST3 (+0.104) with +0.148 kg total for the fin patch.

## rc6 drag-cut T7 CFD (2026-12-22 19:03Z; PR #100, M1.05, 8 km, medium mesh)
Mapped control reproduces baseline within 0.9 N (214.8 vs 215.7 N), so deltas >= 4 N stand. vs baseline 215.7 N: 40 deg 292 mm -12.4 N; 45 deg 292 mm -15.9 N; 45 deg 235 mm swept (root 178, tip 71 mm, 3%) -10.3 N (205.4 N; fins 15.9 -> 4.4 N); dorsal -4.7 N. 235 mm STRAIGHT not run (requested), so the S option drag stays 0 +/-5 N. Option W (235 swept) drag credit is now CFD -10.3 N (replaces the -16 N estimate), joint upside about +2 to +3 points; still conditional on 3 deg sideslip cases (running), six-DOF Cn-beta 0.29 acceptance and the plug trial. Nothing booked.

## rc6 main gear d2 (2026-12-22 21:06Z; gear_f/gear_stow_cd_G2.json, PR #81) - PLANNED, book when structure confirms the root notch
d as drawn (axle at 2.00 m) REJECTED (nose load 32/27%, rotation speed x1.66). Carry d2: pivot 1.66 m on the existing gear ring, leg folds aft along the root to the wheel at 2.00 m, extended axle stays 1.67 m: nose load 13.3 / 7.1%, tail strike unchanged; leg splay 24 deg, track 0.46-0.48 m (turnover 62-63 deg vs 63 limit); 23 mm local root + spar notch (structure checking). 50 x 20 mm wheel 27,500 rpm at 140 kt, 30,700 at 156 kt, test to 36,800 rpm; brake +0.026 kg. Gear + chute 1.93 kg (1.99 at 2.7 m/s sink); c 1.99 / 2.05 kg. Frontal about 18 cm2 pair (partly assumed) vs 32 now. Crosswind 5 m/s first-flight limit. NEW DEVELOPMENT ITEM: custom skew-axis retract (one rotation 101-118 deg; COTS 85 deg unit cannot stow the wheel flat), bench build and test required. CG rebook (gear down = rc5, gear up +0.008 m) stands. NP 1.556 m. rc6 mass: 1.93 kg vs rc5 gear+chute 1.96 = -0.03 kg unbooked until structure confirms; my 2.13 m/s gear decision (+0.010 kg) is inside the 1.93 kg figure. Dash drag of d2 pending drag-cut CFD; CAD thread modelling gear_d2.

## rc6 d2 BOOKED (2026-12-22 21:07Z; PR #76 BUILD_STRUCTURE.md 10.12, structlight/g_gear_root_d*.py)
Structure: feasible with the 23.7 mm root bulge ramped 20:1 (fin MS +0.59 vs +0.62 without, non-fin +0.89, first bending unchanged, no flutter penalty), 6-ply rim round the 55 mm well, 12-ply bypass strap only if the spar is notched. Mass +0.14 kg (both sides), net about +0.02 kg vs the old sponson skins (0.12). Variant c simpler structurally (+0.07 kg, Ti saddle at x 1.67) but needs ground-run fan and cool-down.
rc6 booking: gear + chute 1.93 kg (vs rc5 1.96 = -0.03) + structure net +0.02 = net -0.01 kg. CHECK before the bill is rebuilt: the 0.12 kg sponson skins removed must be the same items as G06 (0.136 kg bay fairings and doors) inside the 1.96 kg, so the -0.03 and the -0.12 are not double-counted. Open for the CAD thread: the buried elevon servo at y 0.14 m collides with the well (move servo or well inboard; wing too thin outboard of y 0.16 m); fin patch inner end at y 0.10 m overlaps the well. Development item: custom skew-axis retract bench test. Dash drag of d2 pending.

## rc6 d2 structure update (2026-12-22 21:07Z; BUILD_STRUCTURE.md 10.13) - supersedes +0.02 kg above
Gear-down loads go into the x 1.66 ring via a bonded external Ti saddle (bonding mandatory); the root well carries only the stowed wheel. Trough x 1.66-1.82 m cannot be recessed (1.5 mm clearance to the engine blanket): leg outside under a half-round cover 14 mm high x 0.16 m long (+0.02 kg, drag to run in CFD). Down-lock strut and clevis +0.04 kg. Structure total +0.17 kg both sides, net +0.05 kg vs old sponson skins. rc6 booking: gear + chute 1.93 kg (-0.03 vs rc5) + structure net +0.05 = net +0.02 kg (same double-count check on G06 as above). 14 mm half-round cover adds frontal area and drag: unbooked pending CFD.

## rc6 d2 mechanism (2026-12-22 21:14Z; gear_f/gear_knuckle_G2.json, PR #81; CAD oml3d/gear_d2/) - supersedes the 1.93 kg gear figure above
Skew-axis leg swing plus a 12 deg hub-fold knuckle with latch and limit switch. Frontal 10.7 cm2 pair (was 64), skin 0.042 kg pair (was 0.122). Gear + chute 1.99 kg at 2.13 m/s sink (2.05 at 2.7 m/s), includes the knuckle (+0.05 kg pair) and the cover. NEW FAILURE MODE: unlatched knuckle folds the wheel on landing (latch redundancy, limit switch in the pre-landing checklist and sequencer).
rc6 booking: gear + chute 1.99 kg vs rc5 1.96 = +0.03 kg; structure net +0.05 kg, of which the 0.02 kg cover is probably already in the 1.99 kg: book +0.03 to +0.05 kg structure, so d2 total +0.06 to +0.08 kg vs rc5 (not -0.01). Resolve the cover double count with the gear thread when the bill is rebuilt; use +0.08 kg (conservative) until then. CFD NP and dash drag on gear_d2 running.
