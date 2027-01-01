# Rev G.2 rc8: folding down-lock brace and gear interferences (thread "Resolve gear brace and interferences", 2027-01-01)
Units: US customary where it matters, SI in parentheses; CAD tables in mm. Stacked on PR 151 (branch claude/project-thread-u5b6f6), which is stacked on PR 150. The d3h6 outer shape, the body OML and the CFD inputs are untouched. Code: `cadasm/g2/rc8/brace_grid.py`, `brace.py`, `brace_verify.py`, `brace_slot.py`, `brace_export.py`, `brace_fig.py`; design `rc8/brace_design.json`; exports `out/oml3d/gear_rc8/brace/`; figure `figs/fig_rc8_brace.png`.

## 1. Result
| Item | Result |
|---|---|
| Old rigid strut MG-106 | It was a tube parallel to the leg. A force along the leg has **zero moment about the skew (retract) axis**, so it locked nothing. It is replaced. |
| Lock requirement | Proof vector (0, 257, 578) N at the tyre (PR 149) gives **64.5 N m about the skew axis**. Brace force = 64.5 N m / arm, so the structure's 830 N transverse / 1.2 kN axial design load needs an arm of 54 mm (2.1 in) or more (78 mm for 830 N). |
| Brace found (free-space, ball ends) | Anchor A (1845.8, 81.0, -44.9) mm, 3.7 mm over the body skin, inside the fairing 110 mm aft of the pivot. Links 171.8 mm (6.76 in) and 75.5 mm (2.97 in), tube 8 x 1 7075. Collar on the leg at s 0.209 m, 10 mm off the tube axis. **Arm 66.5 mm (2.6 in), brace force 970 N (218 lbf)**: Euler Pcr of the long link 3.28 kN, margin +1.2 at 1.5 x 970 N. |
| Over-centre | Elbow 2.0 mm past the A-N line at f = 0 (interior angle 177.8 deg), stop load about 37 N at 970 N compression. Tension pulls the links straight, so the brace also holds in tension (no reliance on the stop). Fold: 177.8 deg extended to **24 deg stowed**; A-N distance 247 to 107 mm. |
| Stowed clearance (exact boolean, 1.0 mm sphere growth) | f = 1: touches nothing; 1 mm growth hits the shell inner surface by 0.39 mm3 (sliver, so the clearance is about 0.95-1.0 mm). Fixed hardware 0, leg hardware 0. f = 0 to 0.95: no contact with body, wing, pedestal, saddle, housing, pin or the swung leg parts. |
| Slot | The brace sweep through the shell adds **24.5 cm2 (3.8 in2) per side** of slot (bbox x 1.83-2.02 m, y 73-110 mm, z -62 to -31 mm) on top of the 20 mm leg slot; the cut piece becomes part of the slot door (0.0013 kg per side moves from shell to door, net 0). The d3h6 outer shape is unchanged; the door is a flush panel. This replaces the 17.5 cm2 figure for the rigid strut. |
| **Blocking finding** | The brace is **not buildable with ordinary joints**. The link direction swings **128 deg at the anchor and 133 deg at the leg collar** over the stroke (rod ends take 15-30 deg). The two ends need large-range spherical or gimbal joints; with universal joints the loop is over-constrained. See sec 3. |
| Interferences | Three real gear items resolved with numbers (sec 5); 213 pairs classified (sec 6). |
| Mass | Brace +0.007 kg vs the 0.040 booked, anchor pad +0.012 kg: **estimates, not booked** (`rc8/bill/bill_G2H_rc8_addenda.csv`). Lug +0.012, flush +0.002 and the band film floor +0.006 (coordinator, structure PR 149 sec 9) give **23.199 kg (51.14 lb)**; with the two brace estimates 23.218 kg (51.19 lb). |

## 2. How the brace was found
Grids (1 mm voxels, signed distance) of the shell inner volume, fixed obstacles and the leg-attached hardware; differential evolution over anchor position, collar direction, elbow side, link ratio. Constraints: 4 mm tube radius plus 2.0 mm margin stowed, 0.5 mm in the stroke, anchor pad 3-9 mm off a fixed surface and inside the shell, two links at least 9 mm apart beyond 20 mm from the elbow (tubes do not stack), force <= 1.2 kN. Six seeds converged to the same anchor within 5 mm (x 1844-1847, y 79-81, z -43 to -48). Exact check: `brace_verify.py` (manifold booleans, 13 poses). Caveats: rod ends, clevises and the elbow are 10 mm x r5 bosses, not drawn parts; the leg collar is a 10 mm offset stand-in; the elbow passes through straight by an **unlock actuator** not yet designed (about 40-60 N at the elbow at the lock, ASSUMED; a bench item).

## 3. Why this is blocking, and the options
| Option | Status |
|---|---|
| A. This free-space brace with large-range ball/gimbal ends (custom, about +0.012 kg) | Geometry verified; the joints are not specified, and a 130 deg ball is beyond catalogue rod ends. Needs the mechanism thread. |
| B. Planar brace (anchor in the plane of the collar circle, so all three pins are parallel to the skew axis; plain pinned clevises) | Searched twice (9 seeds, collar offset free, 1.5-2.0 mm margin). **Best design is 3-8 mm short**: it hits the stowed leg hardware by 3-5 mm at f = 0.9-1.0 and leaves the shell by about 3 mm at f = 1. Buildable joints, but needs about 5-8 mm more room, i.e. a fairing change (CFD), which is Benny's decision. |
| C. Sector lock at the pivot (not modelled) | A toothed 25 mm radius sector on the pedestal and a Ti pawl: arm 25 mm gives about 2.6 kN per tooth for 64.5 N m, no link swing, no slot widening. Needs structure sizing and 1.0 mm clearance inside the 50 x 50 mm pedestal. Suggested as the fallback. |
Recommendation: the mechanism thread checks A (joint catalogue / custom gimbal) and C in parallel; B only if the fairing may grow.

## 4. Strut and slot (item 1)
The rigid strut clipped the 10 mm slot from f = 0 to 0.9 (16.5 mm reach). With the brace the slot is cut to the brace sweep plus 1.0 mm (sec 1); after that cut no brace pose touches the shell (by construction, the sweep was grown 1 mm).

## 5. Real gear interferences (item 3), solved on the committed out_g2 STEP set
| Pair | Measured | Fix |
|---|---|---|
| MG-114 doubler vs PRP-111 blanket (5.65 cm3 per side) | doubler 1.17 mm thick penetrates the blanket by **0.78 mm max**; the blanket there is **4.1 mm** radial | Relief pocket in the blanket under the 100 x 80 mm pad: 5.8 cm3 (8.3 cm3 with a 0.3 mm gap), depth up to 1.1 mm, leaves **3.0 mm (73 %)**. Mass effect -0.001 kg. Thermal check on the hot side is a condition. |
| WNG-131/231 ribs vs flat wheel (1.0 cm3 each) | the stowed wheel (x 2.060-2.110, y 0.090-0.140, z -16 to +4 mm) lies **across** the rib at y 0.120; it would remove 25 % of the rib (1.02 of 4.10 cm3), a notch 50 mm long leaving a 2 mm cap | Notch leaves a cap only: **move the rib to y >= 0.1426 m (wheel edge 0.140 + 1 mm + half thickness)**, or notch and have structure approve the cap. Elevon servo at y 0.14 needs a check either way. |
| GER-117 well doubler vs RHT-141 hot liner (0.9 cm3 each) | doubler edge penetrates the liner by **2.99 mm** over x 2.050-2.138 m, y 61-68 mm | Clip the doubler's inboard edge to y >= 0.0685 m (removes about 0.9 cm3, saves 0.001 kg); check the 24 mm rim around the 56 mm cut-out still closes. With a 0.5 mm gap the trim is 1.5 cm3. |

## 6. The 213 pairs (out_g2 model.json, 895 tested)
- Gear-gear: 52 pairs, 56 cm3: nested placeholder envelopes by design (MG-112 clip on tube and rod, MG-116 bushing cylinders in the tube, axle in the fork). Not real. Action: model the bushings as annuli and the clip as a clip when the part set is next rebuilt.
- Gear-other: 31 pairs, 19 cm3. Real: the three in sec 5 and the band on the skin (FUS-104/GER-115 1.6 cm3, bonded, expected). Small (under 0.3 cm3): hatch panels FUS-202/203 vs band, wing bay vs knuckle GER-103 (0.27), wing ribs vs wheel rim (0.23).
- Other (not gear): 130 pairs, 47 cm3; **all 13 pairs of 1 cm3 or more are avionics pod / blanket / fuel problems inherited from rc6** (FUS-102 vs AVN-PKE 6.85, PKB 5.13; wing bays vs avionics 2.7 each; PRP-102/103 vs blanket 2.1; RHT-101/142 1.7; and others). They need an avionics packaging thread, not the gear thread.
- Undecided: **9 pairs** in the committed set (FUS-203/GER-110L, GER-115/GER-110L, INL-106/FUL-103, INL-108/FUL-104, WNG-122/AVN-PRIR, WNG-234..237/WNG-241); the "45" of PR 150 is the count before the set was cut. The two GER-110L pairs are saddle against the hatch panel and the band: same zone as the flush groove; not re-run.

## 7. Not done
- Smooth (lofted) shell STEP: not practical; a loft through 12k faces has no guide curves and the CFD STL stays the authority.
- Full D-006 rebuild on G2H (about 35 min): not run. The brace, slot door and the three interference fixes are not yet in the part set; `brace_export.py` writes the brace solids for it.
- Hinge pins, rod ends, collar and the unlock link are not drawn; the brace and pad masses are estimates.
- Band film floor (+0.006 kg) and doubler-laminate outer ply: no geometry change (0.44 mm floor replaces the 0.44 mm core under the 0.8 mm groove); carried in the addenda CSV and the bill only.

## 8. Rebuild
`SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.brace_grid` (about 70 s, writes /tmp/brace_grid.npz), then `... -m cadasm.g2.rc8.brace search <seed>` (free-space) or `planar <seed>`; verify: `BRACE_JSON=cadasm/g2/rc8/brace_design.json ... -m cadasm.g2.rc8.brace_verify`; slot: `brace_slot`; STEP: `brace_export`. Needs cadquery, trimesh, manifold3d, scipy, pillow. Six parallel searches need about 2 GB each of the 16 GB limit; run at most four.
