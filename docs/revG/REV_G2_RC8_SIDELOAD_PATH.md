# rc8 main gear: independent check of the side-load path (PR 149 sec 10)

Scope: independent 3D free body of one main leg (d3 kinematics, pivot P (1.740, 0.0893, -0.039) m, axle (1.670, 0.235, -0.3466) m, leg 0.348 m, tyre contact 25 mm under the axle, brace anchor A (1.8458, 0.0810, -0.0449) m, collar N (1.7068, 0.1811, -0.2233) m from `brace_points.csv`). Skew axis recomputed from the d3 kinematics recipe: **k = (0.429, -0.551, -0.716)**, 64.6 deg from the body axis. Code: `structlight/sideload_freebody_rc8.py`, `sideload_brace_opt_rc8.py`, `sideload_stroke_rc8.py`. Derived before reading PR 149 sec 10. Ultimate loads, Fz 578 N, drag 289 N, side 257 N (PR 124 sec 7.1).

## 1. Answer
**The problem is real.** The brace is a two-force member: it supplies one force along N-A, which balances the moment about k (arm 67.6 mm). All other moment (two components perpendicular to k) must go through the two-ear pivot as a couple, and it is also the bending at the tube root. The side case needs **212 N m** at the root and lug couple, and the leg cantilever has no other support. PR 124 sec 7.1's "strut credit" assumed the hinge axis lay in the roll plane; k does not. I agree with PR 149 sec 10, and the numbers match to 6 %.

| Case (ultimate) | Moment about k | Brace force | Pivot force | Moment perpendicular to k (lug couple = root bending) | PR 149 sec 10 |
|---|---|---|---|---|---|
| V + forward drag 289 (braking, "V+D") | 97 N m | 1,433 N comp | 900 N | **113 N m** | 107 |
| V + aft drag 289 (spin-up) | -69 | 1,025 N tens | 1,410 N | **94** | 98 |
| V + side 257 outboard | 63 | 936 N comp | 831 N | **212** | 208 |
| V + side 257 inboard | -36 | 528 N tens | 1,109 N | 6 | 4 |
| V + D aft + side out (bound) | -20 | 292 N | 811 N | 202 | 213 |
Differences (under 6 %) come from the pivot standoff (7 to 8 mm) and rounding. Their "V+D" is forward-acting drag; I reproduce their brace 1,462 N and pivot 919 N with it.

Bending along the leg, V + side out: 212 (s 0), 178 (50 mm), 144 (100), 110 (150), 77 (200 mm, just above the collar at s 208). Slope about 670 N m per m. **The brace makes the root worse in this case**: the moment about P with no brace at all has a perpendicular part of 164 N m, the braced leg 212, because the brace force line does not lie in the plane normal to k. In V + aft drag it helps (151 without, 94 with).

Tube 16 x 1.5 7075-T6 (Ftu 520 MPa, fitting factor 1.15, Z 227 mm3, allowed 103 N m at the root): MS **-0.52** (side out), -0.09 (V + forward drag), so **even the plain drop case is marginal**, independent of the side load.

## 2. Is the side case the right size?
Source: PR 124 sec 7.1, side = 0.44 x vertical (friction limit), same factor as vertical, i.e. 171 N limit together with the full drop-test peak of 385 N limit (about 1.7 x aircraft weight W per main). Compare with 14 CFR 23.485 (side load; [text](https://pilotfriend.com/FARS/6/Sec.%2023.485.htm)): level, **static** shock and tyre positions, vertical factor 1.33 split between mains, side inertia 0.83 W split 0.5 W inboard on one main and 0.33 W outboard on the other, drag zero. For W = 228 N (23.2 kg) that is 75 N limit outboard with 0.665 W vertical (151 N), ratio 0.50, ultimate 113 N with 227 N. Running it through the same free body: root **89 N m**, lug 89 N m, below the V+D case (113). So:
- The ratio 0.44 is not the issue (FAR uses 0.5). The project **superposes peak drop vertical and the full friction side load**, 2.3 x FAR's outboard side force.
- The free body above is **at full extension**. The peak vertical in a drop occurs near full stroke, when the leg is shorter and both lever arms shrink. Moving the contact up the leg (script `sideload_stroke_rc8.py`), perpendicular moment in N m:

| Stroke used | 0 | 50 mm | 100 mm | 150 mm (full, stroke 0.15 m per PR 124) |
|---|---|---|---|---|
| V + forward drag | 113 | 97 | 81 | 64 |
| V + aft drag | 94 | 80 | 67 | 54 |
| V + side out | 212 | 183 | 153 | 124 |
| FAR outboard | 89 | 76 | 64 | 52 |
Which stroke goes with which load is a gear/six-DOF input that I do not have (oleo curve not read). Spin-up drag happens early in the stroke, the friction side load with the big vertical later. I treat 212 as the conservative bound and 124 to 168 as the stroke-aware range (ASSUMED stroke at peak 0.075 to 0.15 m).
- Crosswind is limited to 5 m/s on first flights (about 4 deg crab at 140 kt), and six-DOF P90 sink is 1.08 m/s, far below the drop-test sink behind 385 N. A full-peak drift landing is a survival case, not a normal one.

## 3. Brace cannot be fixed by geometry
Random search over brace direction (collar 0.15 to 0.30 m down the leg, 10 mm off axis, force capped 2.6 kN, cases V+D both signs and V+S out): best max perpendicular moment **156 N m** (same as PR 149's 156), so a single stay cannot approach 100.

## 4. Fixes that keep the d3h6 fairing, ranked
Section options (7075-T6, bore 13 mm, root allowable = Ftu x Z / 1.15; MS at 113 / 168 / 212 N m):

| Root section | Z (mm3) | Allowed (N m) | MS 113 | MS 168 | MS 212 | Roof |
|---|---|---|---|---|---|---|
| 16 x 1.5 (baseline) | 227 | 103 | -0.09 | -0.39 | -0.52 | none |
| 17 OD | 317 | 144 | +0.27 | -0.15 | -0.32 | +0.5 mm |
| 18 OD | 417 | 188 | +0.67 | +0.12 | -0.11 | +1 mm |
| 19 OD (PR 149 taper) | 526 | 238 | +1.10 | +0.42 | +0.12 | +1.5 mm |
| Ti-6Al-4V STA 16 x 1.5 (Ftu 1030) | 227 | 203 | +0.80 | +0.21 | -0.04 | none |
| Ti annealed (895) | 227 | 177 | +0.56 | +0.05 | -0.17 | none |
| 17-4PH H1025 16 x 1.5 (1070) | 227 | 211 | +0.87 | +0.26 | 0.00 | none |

1. **Fix the design basis first (0 kg).** Make the side case stroke-aware (oleo curve) and keep the friction side load as an ultimate case only at the stroke where that vertical occurs, with the FAR 23.485 case (89 N m) as the separate normal requirement. Owner of this: gear/six-DOF thread. This alone moves the side case from 212 to 124-168 N m.
2. **Ti-6Al-4V STA root stub (bar stock, turned and bored, threaded into the 7075 tube at s 0.165 m).** No fairing change. Mass +18 g per leg, **+0.036 kg pair**. Closes V+D (+0.80) and the stroke-aware side case (+0.21 at 168, +0.6 at 124). At the full-extension 212 case it is -0.04 at s 0 but the moment at the hub exit (s 25 mm) is 196, so MS +0.0; thin, so pair it with item 1. Ti STA is a heat-treat service on bar (not ordered tube); availability and cost are ASSUMED, no vendor contact made. Same performance from 17-4PH H1025 for +0.19 kg pair (rejected on mass, PR 149 10.1).
3. **Taper 19 mm (PR 149 proposal), +0.033 kg pair, roof +1.5 mm.** The only aluminium route that passes the full 212 (MS +0.12). Needs a CFD look and the owner's decision; about 1.5 N by the 1 N per mm rule, inside the +7.4 N of the +20 N booking not yet measured.
4. **Lug.** Not re-derived, I rely on PR 149 10.2 table. Ear load scales with R/2 + M/w: at 23 mm, R5 / 5 mm ears / 6 mm pin fails at 208 (net -0.30, pin -0.26). Scaling their numbers by load: 168 N m gives -0.14 / -0.09 (still fails), 124 N m gives +0.14 / +0.20 (passes). R6 / 6 mm / 7 mm pin passes at 212 (+0.05) for +0.003 kg pair but is 1 mm taller (clearance to shell 0.15 mm, below the 1.0 mm CAD rule); this is a tolerance question for CAD, not a fairing change. A longer axle does not help: ear spacing along k is what is limited (40 mm did not fit, PR 150).
5. **Second side stay.** Indeterminate with the brace, doubles the fold mechanism, likely +0.05 kg and a second anchor pad; not needed if 1 and 2 hold.
6. **Operating limit.** Keep crosswind at or below 5 m/s, no drift landings, inspection after any hard or side-loaded landing. Zero mass; supports item 1, does not replace it.

## 5. Recommendation and mass (superseded by section 7: stroke-paired design moment 124 N m, annealed Ti stub 70 mm, R5 lug kept, bill 23.288 kg)
Do 1, 2 and the R6 / 7 mm pin lug (or lug at 23 mm if the stroke-aware case lands at or below 124 N m). Keep the 19 mm taper as the fallback and only if the leg proof (PR 149 1.4, gauges at s 20 and 100 mm) shows root moment above about 170 N m. Mass against the 23.269 kg working bill: +0.036 (Ti stub) + 0.003 (lug) - 0.002 (anchor pad, PR 149) = **+0.037, bill 23.306 kg (51.38 lb)**; PR 149's taper route is 23.303. P(<=25 kg) moves by well under 1 point. No fairing change, no owner decision unless the fallback is used.

## 6. Caveats
d3 kinematics (pivot, axle, k) as in PR 149; brace treated as a pinned two-force member (rod-end friction ignored); no flexibility, so the split between ears, tube and brace is statically determinate but the real leg is softer; the rod inside the tube (10 mm Ti, overlap 0.115 m at full extension, full length when compressed) is not credited at the root (rod overlaps only s >= 0.15 m extended; a compressed-stroke credit would help and is unquantified); stroke at peak load is ASSUMED; Ti STA stock, price and threaded joint not designed. Lug margins are PR 149's, not mine. FAR 23.485 is a manned-aircraft reference used as a benchmark, not a requirement here.

## 7. Closure (coordinator request): stroke paired with load, final design moment, lug and rod check
Sources for the pairing: `gear_f/gear_sink27_G2.json` (PR 81 gear priced for 2.7 m/s sink: limit per main 385 N at the full stroke 0.151 m, so F = 385 N at 151 mm; preload 155 N from PR 124 sec 7.1 rod-area note, ASSUMED limit force at zero stroke), six-DOF landing sets (REPORT_RC8_SIXDOF.md, REV_G2_RC8_LANDING_RECOVERY.md: sink P50/P90 0.7 to 1.1 m/s, 4 of 24 draws above 2.13 m/s). Gear spring model: linear from 155 N at 0 to 385 N limit at 151 mm (energy check: 11.6 kg at 2.7 m/s gives 155 mm, matches the source 151 mm; at P90 sink 1.08 m/s: stroke 37 mm, V limit 211 N). The six-DOF logs no side velocity, side load or per-wheel vertical history, so the side load is the friction bound 0.44 V applied at the V of that stroke (ASSUMED simultaneous with peak V at every stroke: conservative). Script: `sideload_stroke_paired_rc8.py`.

Paired ultimate loads (V from the spring, drag 0.5 V, side 0.44 V) and the perpendicular moment (N m):

| Stroke (mm) | 0 | 30 | 50 | 75 | 100 | 125 | 151 |
|---|---|---|---|---|---|---|---|
| V ultimate (N) | 232 | 301 | 347 | 404 | 461 | 518 | 578 |
| V + side out | 85 | 101 | 109 | 117 | 122 | 124 | **123** |
| V + forward drag | 46 | 54 | 58 | 62 | 64 | 65 | 64 |
| V + aft drag (spin-up) | 38 | 45 | 48 | 51 | 53 | 54 | 53 |
FAR 23.485 outboard (static stroke about 30 mm): 76 to 89 N m, below the side row. **Final design moment: 124 N m ultimate (side out at 125 to 151 mm), pivot force 560 to 590 N.** The 212 N m earlier is the unphysical pairing of full 578 N vertical with the extended leg. Along the leg at full stroke (s from the pivot): 123 (0), 111 (20 mm), 99 (40), 87 (60), 76 (80), 64 (100), 35 (150), 7 (200 mm). If someone insists on the extended bound, the section 4 table stands (212).

**Tube and stub at 124 N m** (fitting factor 1.15, allowable = Ftu x Z / 1.15, Z 227 mm3 for 16 x 1.5 with 13 mm bore):
| Root section | Allowed | MS at 124 | MS at the 212 bound |
|---|---|---|---|
| 7075-T6 16 x 1.5 (Ftu 520) | 103 | **-0.17** (passes from s 35 mm outward) | -0.52 |
| 7075-T6 17 x 2 OD (Z 317) | 144 | +0.16 | -0.32 |
| Ti-6Al-4V annealed bar AMS 4928 (Ftu 895, [SAE AMS 4928](https://saemobilus.sae.org/content/AMS4928/)) | 177 | **+0.43** | -0.17 |
| Ti-6Al-4V STA (Ftu 1030, heat-treat service) | 203 | +0.64 | -0.04 |
**Annealed Ti is enough; STA is not needed.** Stock note: seamless 6Al-4V tube is sold commercially ([TW Metals](https://www.twmetals.com/products/tubing/titanium/6al-4v.html)) but I found no AMS tube spec for it (AMS 4935 is extrusions; AMS 4943 is the 3Al-2.5V tube, too weak). So make the stub as a **machined root stub from AMS 4928 annealed bar**, 16 OD x 13 bore, fork hub integral, 70 mm long (moment at its end 82 N m, tube MS +0.26 there), joined to the 7075 tube by a 25 mm lap with hot adhesive and two cross pins (the joint, not designed; add to the leg proof coupon list). Mass: Ti 21.7 g vs Al 13.4 g per leg = **+0.017 kg pair, joint and pins +0.004**. The 17 mm aluminium root (+0.010 kg pair, roof +0.5 mm over the top 60 mm, only a CFD-shape change) is the no-Ti fallback; the 19 mm taper is no longer needed.

**Lug (my own check, collinear model of PR 149 10.2: ear load = (R/2 + M/w) x 1.15, w 23 mm, net section Kt 2.5 on Ti ears Ftu 950, 17-4PH H1025 pin Ftu 1070 with bending form factor 1.4, load offset 4 mm (ear 5 + hub lug 3, half sum)).** This reproduces PR 149 at 212 N m: R5 / 5 mm / 6 mm pin net -0.31, pin -0.28 (theirs -0.30 / -0.26); R6 / 6 / 7 pin +0.03 / +0.01 (theirs +0.05 / +0.05). At the paired design case (M 123, R 593 N) the **existing R5 ears, 5 mm thick, 6 mm pin at 23 mm pass: net +0.17, pin +0.23, bearing 216 MPa MS +5.6**. Other paired cases: V+D and spin-up +1.2 to +2.6 net. So **no R6 lug and no 1 mm height rise; R5 stays** (mass +0.000). Script `sideload_lug_rc8.py`. Caveats: arrangement (pedestal ears outside, hub lugs inside) is my reading of PR 149; pin bending at 0.23 is thin: hold the 17-4 pin at H1025 with an H900 option (+5 % Ftu) and add it to coupon C at 1.5 x 123 N m.

**Rod credit at the root: none.** With the rod as a separate beam guided by the gland bushing (s 0.265 m) and the piston band (at s_p = 0.265 - 0.115 - stroke, i.e. 0.150 m extended, 0.0 at full stroke), the bushing and piston forces on the tube sum to the same moment as the tube alone at any section above the piston (I derived it: tube moment = P x distance to load for s < s_p). Below the piston the tube moment falls linearly to zero at the bushing, so the rod only relieves the lower tube, where the moment is already small. It adds high local contact forces (piston force = P L / a, side case about 1 to 2 kN, 13 mm band) for the gear thread.

**Final numbers for the coordinator:** design moment 124 N m ultimate (212 N m bound not used); tube 16 x 1.5 alone MS -0.17 over s 0 to 35 mm; annealed Ti-6Al-4V stub 70 mm MS +0.43 (STA +0.64); lug R5 / 5 mm / 6 mm pin at 23 mm MS +0.17 net, +0.23 pin; mass +0.021 kg pair (stub +0.017, joint +0.004), anchor pad -0.002 (PR 149) gives +0.019, **working bill 23.288 kg (51.34 lb)**; no fairing change. Open: adhesive and pin lap joint coupon, Ti stub machining (13 mm bore, 70 mm deep), hot adhesive, piston-band contact load, simultaneity of peak V and friction side load (ASSUMED, conservative), spring curve shape (linear ASSUMED).
