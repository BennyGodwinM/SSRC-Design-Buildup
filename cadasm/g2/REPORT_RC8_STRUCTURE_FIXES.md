# Rev G.2 rc8: structure fixes applied to the gear CAD (thread "Apply structure fixes to gear CAD", 2027-01-01)
US customary where it matters, SI in parentheses; CAD tables in mm. Stacked on PR 162. Asks are PR 149 sec 14. The d3h6 outer shape, body OML and CFD inputs are untouched. Part set `cadasm/out_g2/` (252 parts, 1,325 pairs, 206 sheets). Checks: `cadasm/g2/rc8/lock/structure_fix_checks.py` -> `structure_fix_checks.json`.

## 1. Answers
| # | Ask | Result |
|---|---|---|
| 1a | Doubler notch distance to the well edge | **Two of three notches open into the well edge (0.0 mm), the third is 9.8 mm (0.39 in). All three are inside 12 mm.** Closed with a local pad-up (sec 2). |
| 1b | Rib lower return flange >= 8 mm wide, wholly on the 6-ply rim, >= 5 mm from the rim outer edge | **Fixed for position, one dimension short (sec 3).** Tab now sits at r 28.5-38.6 mm (1.12-1.52 in) from the well centre (limit 28 to 41.5 mm). Forward tab is 8.0 mm across the rib but only 6.0 mm (0.24 in) along it. |
| 2 | Ti stub fork lug merge >= 6 mm with 1.5 mm fillet, no end web | **Merge done, fillet not modelled (sec 4).** Lugs run s 0-16 (overlap with the ring s 10-16 = 6 mm). Shell clearance 1.05 mm. |
| 3 | Wing lower skin strip y 0.071-0.120 m | **Added** as WNG-112/212, 0.0134 kg per side (sec 5). |
| 4 | Rebuild, interferences, bill | 275 of 1,325 pairs interfere (PR 160: 253 of 1,243); CAD bill **23.342 kg (51.46 lb)**, of which only +0.0030 kg is new to the project bill (sec 6). Smooth shell STEP **not done**. |

## 2. Doubler GER-117 notches (ask 1a)
Method: the uncut doubler (`doubler.py`) is intersected with each hardware part grown 0.3 mm (the same cut the build makes); the distance is from the well edge (r 28 mm) to the nearest point of the removed material, in plan. Same on R and L.

| Notch | Removed volume | Distance to the well edge | Reaches r |
|---|---|---|---|
| GER-102 (wheel rod) | 228 mm3 | **0.0 mm (open to the hole)** | 48.6 mm |
| GER-103 (knuckle block) | 302 mm3 | **0.0 mm (open to the hole)** | 38.4 mm |
| GER-107 | 195 mm3 | **9.8 mm (0.39 in)** | 49.8 mm |

Sampling the cut doubler on rings at r 29, 34, 39, 40 mm: covered 82, 92, 97, 96 % of the circumference. The gap is one arc on the forward side, azimuth about 150-212 deg at r 29 (about 30 mm of arc, 0 deg = +x, 180 deg = forward of the well) and still 175-190 deg at r 40 mm. So the ring is not continuous within 12 mm over that arc, which is where the FE says the peak index sits (2-10 mm from the edge). A pad cannot close a hole that the hardware itself occupies, so the structure rule (pad-up or move the hardware) is met by a pad around the notches, not by covering them; **structure should confirm that a pad around the notches is acceptable when two of them are open to the well**. The hardware cannot move: GER-102/103 are the wheel rod and knuckle at the stowed wheel.
- **Modelled:** GER-117PR/PL, a 6-ply (0.75 mm) annular sector r 28-40 mm, azimuth 135-240 deg, on the inner face of the doubler (`doubler.padup`), cut around GER-102/103/104/105 (+0.3 mm), the root rib, rib 2, the front spar web and the foam. 368 mm3, booked at 0.0009 kg per side (3 notches x 0.0003 kg, PR 149 sec 14.1); CAD volume alone would be 0.0006 kg. No interference with any part.
- GER-107 was not cut from the pad: it does not touch it (0.0 mm3), and its grown copy made the boolean fail.

## 3. Rib lower return flange (ask 1b)
Fault found: the root rib was cut by the well only above z 0, so its lower half ran to the wheel envelope, and the flange tab started at r 25.9 mm, **2.1 mm inside the 56 mm hole**. Fix (`assemble.py`, G3_RIBWELL=1): the root rib WNG-131/231 is cut by an r 28.5 mm cylinder over its full height. Result, lower tab plan footprint (R; L identical):

| Tab | r min | r max | Along the rib (x) | Across (y) | Limit |
|---|---|---|---|---|---|
| Forward (WNG-13FR) | 31.7 mm | 38.6 mm | **6.0 mm (x 2049.3-2055.2)** | 8.0 mm | r 28 to 41.5 mm |
| Aft (WNG-13AR) | 28.5 mm | 38.6 mm | 8.0 mm | 8.0 mm | same |

Both are on the rim with at least 2.9 mm to the outer-edge limit (41.5 mm) and 0.5 mm from the hole edge at the aft tab. **The forward tab is 2 mm short along the rib** because the knuckle block GER-103 (+0.3 mm) cuts it; its bonded area is 48 mm2 instead of 64. I did not move the knuckle. Structure should accept 6 mm x 8 mm, or ask for 2 mm of relief in GER-103. The lower tab still only touches the doubler top (0.031 and 0.047 cm3 overlap with GER-117, contact), so the bond line is the 0.2 mm gap-fill of PR 149 sec 14.1. Rib 2 (y 0.132) is not cut this way and has no flange.

## 4. Ti stub fork (ask 2)
`stub_rc8.py`: lug slabs now end at s 16 (were 12), so the merge with the ring (s 10-16) is 6 mm, end web still off. Closeout check: **1.05 mm** to the fairing inner surface (was 1.05), 0 points under 1.0 mm. Stub 0.0605 kg per leg (was 0.0599): **+0.0012 kg pair**.
**The 1.5 mm fillet is not in the solid.** OCC fails on the concave lug-to-ring junction edges (the lug slab sits at 6-9 mm from the pin axis, partly outside the r 8 ring, and the junction is an ellipse on a skewed plane). Only convex roundings worked, which is the wrong sign. It stays a drawing note (R1.5 machined, smooth blend), worth about 0.0001 kg. `STUB_FILLET=1.5` retries it.

## 5. Lower skin strip (ask 3)
WNG-112/212: lower half only (z < 0), box xi 0-0.62, 3 plies per face as WNG-111, y 0.071 to 0.120 m, x 1.820-2.166 m, 8.7 cm3, **0.0134 kg per side, 0.0269 kg pair** at the CFRP density used for the other skins (about 0.55 kg/m2 from the layup, PR 149 estimated 0.58). The well cut (r 28 mm) also cuts it. Gaps left: no foam strip (1.0 mm Rohacell) under it and no upper skin strip between y 0.071 and 0.12; the well FE and coupon A do not need them.
New interferences with the strip, 18 pairs, 0.76 cm3 total, all sub-0.11 cm3: GER-103 0.10, GER-113 0.07, GER-107 0.06, GER-101T 0.05, PRP-101 (blanket) 0.05, FUS-105/106, GER-112, WNG-301/302. These are hardware and the blanket poking a millimetre or so into the new skin. Not resolved here (the skin needs relief around the hardware or the hardware needs lowering 1 mm: structure/CAD decision).

## 6. Rebuild, interferences, bill
- Rebuild (1,236 s including checks): env as `cadasm/HANDOFF.md` (PR 160), `stub_rc8`, `cadasm.build`. `G3_STRIP`, `G3_RIBWELL`, `G3_PADUP`, `STUB_LUG_END` switch each change off.
- **Interferences:** 275 of 1,325 pairs (PR 160: 253 of 1,243). +18 are the strip, +4 other. The stub pair GER-101S / GER-119 went 0.08 to 0.09 cm3 (longer lug), GER-101S / GER-116 5.99 cm3 is unchanged from PR 160 (5.94). The pad has none.
- **Bill:** PR 160 CAD-measured 23.312 kg + fork 0.0012 + pads 0.0018 + strip 0.0269 = **23.342 kg (51.46 lb)**. The strip is CAD completeness only: the parametric project bill already includes the whole wing (PR 149 sec 14.3), so the **project bill change is +0.0030 kg** (fork + pads): working bill 23.199 + 0.003 = 23.202 kg (51.15 lb). Effect on P(<=25 kg): none visible. Rib cut at r 28.5 mm removes a negligible 0.0000 kg.

## 7. Open
1. Structure: accept pad-up around two open notches; forward flange tab 6 x 8 mm or relieve GER-103; R1.5 lug fillet as a note; strip relief around hardware.
2. CAD: smooth (non-faceted) shell STEP (not done); lug fillet solid; foam and upper skin strips; retract drive (other thread).
