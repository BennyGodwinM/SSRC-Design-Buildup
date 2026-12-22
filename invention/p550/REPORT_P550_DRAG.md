---
status: DRAFT REV A
date: 2026-12-22
---
# Recovering 80-120 N of transonic drag on G.0/G.2 (M1.05, 9 km)

`SECTION 0  SUMMARY`  (code invention/p550/{areaRule,areaopt,recovery_dash}.py, run on the G.2 geometry; PR #91)

**What the dash needs.** With the Reynolds loss and the owner's thrust prior, P(dash) at M1.05 for a total drag D at 9 km: **440 N (first CFD): 1-2 %**; 400 N: 7-15 %; 360 N: 40-49 %; **320 N: 85-88 %** (7-10 km all within 3 points; M1.03 adds 1-2 points). To get back to about 85 % the aircraft needs **-120 N of drag, or the equivalent thrust**. Altitude and Mach do not help (the Reynolds loss and the p-scaling cancel), so the recovery has to come from shape and thrust.

**What I can show analytically** (area-rule, von Karman integral, validated on Sears-Haack to 0.4 %; thrust from the project cycle):

| # | Lever | Raw N | Credited N (derated) | Mass | N per kg | Risk | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | **Smooth the area distribution** (remove the wall-bevel/duct ramp kinks at x 0.1-0.3 m, shrink to the duct/engine envelope r_min everywhere): raw model drops 266 -> 157 N (smoothing of S only), then -32 to -64 N more by shrink-only | -110 to -170 | **-40 to -60** | -0.05 to -0.15 kg (less skin) | free | medium (needs CFD; linear theory over-predicts) | **Do first** |
| 2 | Coke-bottle: allow +/-10 mm around the optimum (adds 2.2-2.5 L) | additional -30 | -15 | +0.1 kg skin | 150 | medium | after CFD of 1 |
| 3 | Down tip fins deleted (already in G.2) | chain -2.1 % = -8; area-rule +1 to +4 | -5 | -0.15 | 33 | SAS | keep |
| 4 | Wing t/c 0.04 -> 0.035 | -4 to -7 | -4 | +0.1 | 40 | structure, flutter | weak |
| 5 | Canard area x0.7 | -4 to -9 | -5 | -0.07 | 70 | control power (q 24 kPa) | weak |
| 6 | Tip fin t/c x0.8 | 0 to +2 | 0 | 0 | n/a | | drop |
| 7 | Inlet resized to P550 flow | 0 to -2 | 0 | 0 | n/a | | **drop: already sized** |
| 8 | Boat-tail / base | base is 7 N in the CFD | 0 to -4 | 0 | n/a | | nothing to gain |
| 9 | Laminar nose and wings (40 % chord, flush finish) | -18 max | -5 to -10 | 0 | free | high (finish, lip, roughness) | optional |
| 10 | Excrescence 8 % -> 5 % | -4 | -4 | 0 | free | finish | keep |
| 11 | Reheat 2000 -> 2200 K (phi about 1.0) | thrust x1.074 = +32 N-eq | +25 | liner heavier +0.1 | 250 | liner life, burn time | high |
| 12 | Rating 6 -> 8-10 % (thrust x1.04-1.07) | +20-30 N-eq | +15 | 0 | free | engine, EGT | high |
| 13 | Reheat gain better than the 0.92 realised (x1.05) | +15 N-eq | not credited | 0 | n/a | rig | |
| - | **Swell +30 mm for avionics** | **+69 to +84** | **+70** | +0.1 kg | **loses** | | **Reject: the single worst item** |
| - | Swell +15 mm at x 0.15-1.15 m | +12 to +16 | +13 | | | | avoid; at x 0.9-1.9 m (over the wing root) it is +74 to +97 N |

**Sum of the credible, low-risk items (1, 2, 3, 5, 10): -50 to -90 N; adding the high-risk thrust items (11, 12) is the equivalent of another -40 N. The full -120 N is reachable only if shaping works near its raw potential and the engine rating/reheat uprates are accepted.** With -70 N (440 -> 370 N) dash is about 35-40 %, with -90 N (350 N) about 55 %, -120 N 85 %. I do not have a lever that gives -120 N with confidence.

`SECTION 1  FIRST CHECK: IS 440 N RIGHT?`
Chain at M1.05, 9 km: wave 202 N, friction 131-145 N, base 7 N (343-357 N). CFD: pressure 288 N + friction 145 + base 7 = 440 N, mesh +/-10 %. My independent linear area-rule integral on the G.2 geometry gives 266 N with 0.02 m shock smoothing (157 N when the S(x) kinks are removed, 123 N at 0.05 m smoothing): it brackets the chain and sits below the Euler number, and it is not accurate at M1.05 (no shock-expansion, no lip suction). Two things to ask the CFD thread: (a) is the open-lip cowl wave and lip pressure drag in the 288 N, and how much of it is the wall-bevel ramp (S from 27 to 74 cm2 between x 0.12 and 0.25 m); (b) friction 145 N is the chain value, not computed: laminar/turbulent split and the 8 % excrescence factor are untested. The F.2 clean run tells whether the +83 N is a G.0 effect (resize) or a chain bias.

`SECTION 2  DERIVATIONS`
- **Area rule.** Wave drag of a slender configuration at M about 1 is the Munk/von Karman functional D/q = -(1/2 pi) INT INT S''(x) S''(xi) ln|x-xi| dx dxi of the normal-plane area S(x) = fuselage outer area minus the inlet streamtube (A0 38.7 cm2 ramping to the 78 cm2 jet at the tail) + wing + canard + tip fins (thickness x span, biconvex). Sears-Haack check: numeric 1.4075e-3 vs analytic 9 pi/2 (Smax/L)^2 = 1.4137e-3 m2. Smoothing scale (S filtered at 0.02-0.05 m) sets the absolute number (266/123 N) but the deltas keep their sign and rank.
- **Why the wing sits well.** The body area peaks at x 1.55-1.62 m (engine casing, S 0.0327 m2) and falls to 0.01 m2 by x 2.1; the wing (S 0.0066 m2 max) starts at 1.67 m: the wing replaces the area the body gives up. Moving it 0.2 m forward costs +13 to +21 N (smoothing 10) or -6 N (25); 0.2 m aft +36 to +64 N. Canard position: 0.2 m aft -2 N, 0.4 m forward +3 to +9 N: negligible. A +30 mm swell raises S by 6.5-14 cm2 over 1 m ahead of the peak: +69 to +84 N.
- **Inlet.** Lip 39.0 cm2 vs engine demand A0 = mdot/(rho V) 38.0 cm2 (8 km) and 38.6 cm2 (9 km): capture ratio 0.97-1.0. Normal-shock + subsonic-lip additive drag D_add = p_l A_l + mdot V_l - mdot V0 - p0 A_l is 0 to 2 N; even a 10 % lower flow from the Reynolds loss costs about 4 N. Resizing gains nothing.
- **Base and boat-tail.** Body taper from r 0.097 m (x 1.4) to 0.051 m (x 2.45) is 2.5 deg, well under the 5-8 deg separation limit; CFD base 7 N; with the reheat jet (78 cm2 at 82 cm2 base) the base is filled.
- **Friction.** 145 N is 33 % of the total. Laminar run of 0.3 m on the nose (Re_x 2.9e6: Cf 0.78e-3 vs 3.1e-3) saves 5 N; 40 % laminar on wing, canard and fins (0.7 m2 wetted, Re_c 6e6) up to 13 N. Needs polished, waviness-free surfaces; not credited above 10 N.
- **Thrust-side equivalents** (cycle, M1.05, 9 km): reheat Tt7 2100 / 2200 K gives thrust x1.037 / x1.074 over 2000 K; a rating step of 4 % rpm is worth about +4-7 % thrust (k 2-4.5 on rpm^k, realised 50-100 %).
- **Altitude and Mach trade.** With D scaled by the chain's p-dependence and the physical Reynolds loss: at D(9 km) = 360 N, P(dash) is 40 / 47 / 49 / 49 % at 7 / 8 / 9 / 10 km; M1.03 is +1-2 points.

`SECTION 3  RECOMMENDATION AND WHAT CFD MUST CONFIRM`
1. Redraw the outer mold line from a smooth area distribution (target: S(x) with no steps, wall-bevel ramp spread over >= 0.4 m, no local bulge), keep the wing at LE x 1.67 m, **cancel the +30 mm swell** (put the avionics in the 0.8 m engine bay or the nose volume, or accept a 15 mm swell forward of x 0.8 m at +13 N). Expected -40 to -60 N after derating.
2. CFD to run: (a) G.0 baseline with the bevel ramp vs a smoothed S(x) (2 meshes); (b) swell variants; (c) pressure-drag split by component (lip, cowl, body, wing, canard, fins); (d) friction check at the same mesh.
3. Engine side: rating 8 % and reheat 2100-2200 K are worth +20-30 N-eq each but need rig results; do not book.
4. Decision rule: with D below 360 N at 9 km the dash is at least a coin flip; with 320 N it is 85-88 %. The drag lever that is reachable by shaping alone is about -50 to -90 N, so expect 360-390 N, i.e. a **dash probability of 15-50 % at M1.05** unless the rating/reheat uprates land.
