# Rev G.2 rc8: flush saddle and band, strut swing, CAD bill on rc8 (thread "Fair gear saddle and band flush", 2027-01-01)
Units: US customary first where it matters, SI in parentheses; CAD tables in mm. Stacked on PR 150 (branch claude/project-thread-1t51t2). The d3h6 outer shape and the body OML are not touched; no CFD input moves. Code: `cadasm/g2/rc8/flush.py`, `strutkin.py`; data in `cadasm/g2/out/oml3d/gear_rc8/flush/`.

## 1. Result
| Item | Before | After |
|---|---|---|
| Band MG-115 outside the d3h6 skin | 13,091 mm3, 1.8 mm proud, 368 mm2 frontal, about 5.6 N (estimate) | **recessed flush, 0.8 mm joggle; exposed volume 106 mm3 = 0.005 mm mean over the ring, which is mesh tessellation noise** |
| Saddle MG-110 outside the skin (per side) | 2,615 mm3, 1.54 mm proud, about 3.6 N | **apron sunk flush; exposed 28 mm3 (mesh noise)** |
| Drag from both | about 13 N unfaired vs 2 N booked | about 0 step drag (skin friction only). Booking of +20 N left unchanged; the band's 2 N is now spare, not released |
| Mass | band 0.0844 kg | band -0.0007 kg; saddles +0.0024 kg per pair; **net +0.0017 kg** (below the 0.001 kg rounding of the bill; not booked) |
| Strut MG-106 through the stroke | not checked | strut never touches body, wing, housing or saddle; pedestal overlap is the pivot-end seat (3.5 mm3). **It does hit the leg slot in the shell for f = 0 to 0.9** (35-133 mm3): slot must be widened, see sec 3 |
| CAD bill | 23.987 kg (rc6 code) | **23.178 kg = project bill, reproduced by the same code**, itemised in `rc8/bill/bill_G2H_rc8.csv` (sec 4) |

## 2. Flush design (keeps the outer surface exactly)
- **Band.** The fuselage sandwich at x 1.74 m is 1.48 mm (ASSUMED layup: 0.24 ply + 1.0 mm core + 0.24 ply; verify with the shell drawing). A 1.2 mm joggle does not fit, so the band becomes 0.8 mm deep and wider at the same area: 41.5 mm wide at the surface, 33.5 mm at the floor (11 deg walls, 4 mm run), cross-section 29.9 mm2 against 30.0 before, so the hoop area and the mass stay. The groove removes the outer ply and 0.56 mm of core and leaves 0.68 mm of the sandwich (0.44 mm core and the inner ply) under it, so the inner face is untouched and the 1.9 mm blanket gap is unchanged. The band follows the body cone (radius 90.06 to 88.87 mm over x 1.728-1.752, the old band was a straight cylinder, 0.6 mm inside the skin at one edge and 0.6 mm proud at the other). Seam to skin is filled to the OML; a 1:30 filler feather covers the 0.1 mm build tolerance. Structure to confirm: hoop strength is unchanged by area, the band now also replaces the outer ply locally, and the bond gets wider.
- **Saddle.** The plate under the fairing is kept as drawn (6,033 mm3). The two zones of the plate outside the teardrop (lower corner y 48-72, z -78 to -55; top edge y 87-93, z -14 to 0) are replaced by a 0.8 mm apron in the same groove technique (3,106 mm3). The step from the thick plate to the apron happens under the fairing. A 1:30 feather would need 46 mm at 1.54 mm and would not fit the 100 x 80 plate, so sinking is the better route.
- Check: new solids minus d3h6 fairing minus body = 28 mm3 (saddle) and 106 mm3 (band ring); faceting of the revolved solid against the STL body explains both.

## 3. Strut MG-106 (anchor re-aimed 38 deg, 12.5 mm offset)
Rigid swing about the skew axis, f = 0 extended to 1 stowed, 11 steps (`strutkin.py`, overlap volumes in mm3):
- Strut vs body 0, wing 0, housing 0, saddle 0 at every step; vs pedestal 3.5 and pin 0.15 (pivot-end seat, expected).
- Strut vs shell with the slot as drawn (radius 10 mm about the leg): 41, 37, 36, 35, 37, 40, 42, 47, 64, **133** (f 0.9), 0 stowed. The strut is 12.5 mm off the leg axis with r 4, so it reaches 16.5 mm and the slot (10 mm) is too narrow. Widening the slot to envelope the strut sweep +1 mm removes at most 17.5 cm2 (2.7 in2) per side (hull sweep, an upper bound), mass-neutral because the cut piece becomes the larger slot door (0.0009 kg per side moves from shell to door). d3h6 outer shape unchanged.
- Leg tube vs fixed parts: zero until f 0.9, then 20 mm3 (pedestal) and at f 1 **77 mm3 saddle, 36 mm3 pedestal**: this is the pivot end of the tube seated in the lug region (min distance 0.22 mm to the pedestal), a nested envelope, not a new conflict. The tube and the strut share the same rigid swing, so their 12.5 mm separation holds over the stroke.
- Not done: the strut is a rigid tube in the CAD. The real down-lock is a two-link folding brace; its elbow, the body anchor and the over-centre lock angle are still ASSUMED and need the mechanism thread (anchor point, link lengths, lock stop loads).

## 4. CAD bill on rc8
Cause of the 0.150 kg gap in PR 150: the CAD branch carried old `revf.py` and params. Its G2E bill lacked the levers S42-S50, Y96, Y97 and had P08 3.025, S40 -0.03 (23.987 kg). With the rc8 params and `revf.py` from branch claude/project-thread-tqs8wt (copied in, no other code change) `ssrc.massprops.bom.build` gives G2E **24.137 kg** and G2H **23.178 kg**, the project bill. So the former "untraced" 0.558 kg is fully itemised. Rc6 to rc8 (G2E to G2H), kg:
| Row | Change | kg |
|---|---|---|
| P01 | JetCat P550 5.40 to 5.00 (published incl. ECU etc.) | -0.400 |
| U01 | fuel 5.15 to 4.90 | -0.250 |
| Y94 | avionics pod cut-out rim caps dropped | -0.120 |
| H01 | hot-section increment over bill removed | -0.106 |
| T91 | tailpipe sleeve removed | -0.081 |
| Y97 | avionics firm set 0.079 to -0.001 | -0.080 |
| S41 | fuller aft body 0.05 to 0.015 | -0.035 |
| S48 | wheel-well doubler 0.075 to 0.049 | -0.026 |
| F01 | bladder bags (fuel-linked) | -0.025 |
| C01 | contingency (3 % of dry) | -0.021 |
| S52 | gear pivot saddle, pedestal, band, lug plates (G24) | +0.160 |
| S53 | d3h fairing and 16 mm round leg tubes (G26) | +0.025 |
| **Total** | 24.137 to 23.178 | **-0.959** |
Full row list: `cadasm/g2/rc8/bill/bill_G2H_rc8.csv` (126 lines incl. the second S40 row). Add +0.012 kg (lug R5, PR 149 sec 1.3a) and +0.002 kg (this flush change) for the current **23.191 kg**. Not traced: the CAD part-set mass by bill group against these rows (D-006) needs a full `cadasm.build` with SSRC_REV=G2H; not re-run here.

## 5. Not done
- Gear interferences (doubler vs blanket 5.65 cm3 per side, wheel vs rib 1.0 cm3 each, GER-117 vs hot liner 0.9 cm3 each) are still the PR 150 findings; the actions stand (1 mm blanket relief under the doubler, rib notch at y 0.12, liner trim). Not re-solved.
- Smooth shell STEP not attempted (sewn 12k-face STEP; CFD STL stays authoritative).
- Band 0.8 mm groove and the 1.48 mm sandwich layup need the structure thread; slot/door change needs the mechanism thread.

## 6. Rebuild
`python3 -m cadasm.g2.rc8.flush` (env G3_FLUSH_DEPTH, G3_BAND_W, G3_BAND_WALL); `python3 -m cadasm.g2.rc8.strutkin` (swing table); needs cadquery, trimesh, manifold3d, networkx, scipy, rtree (not used with embree). Bill: `SSRC_REV=G2H PYTHONPATH=src python3 -c "from ssrc.reve import load_E; from ssrc.massprops import bom; print(sum(r['kg'] for r in bom.build(load_E())))"`.
