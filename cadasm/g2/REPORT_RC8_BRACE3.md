# Rev G.2 rc8: folding brace rebuilt with real rod-end and clevis solids (thread "Rebuild gear CAD with folding brace", 2027-01-01)
US customary first where it matters, SI in parentheses; CAD tables in mm. Stacked on PR 154 (down-lock decision) on PR 152. The d3h6 outer shape, body OML and CFD inputs are untouched. Code `cadasm/g2/rc8/lock/`: `brace3.py` (search), `brace3_verify.py` (exact manifold check), `brace3_export.py` (STEP parts), `stub_rc8.py` (Ti root stub); design `brace3_design.json`; STEP `out/oml3d/gear_rc8/brace3/`; part set `cadasm/out_g2/` (build 1,005 s, 228 parts, 1,033 pairs).

## 1. Answers to the six asks
| # | Ask | Result |
|---|---|---|
| 1 | Elbow head clears the shell by >= 1.0 mm | **Done, no fairing change.** Real SM4 solids (head r7 x 5.25, ball, neck r3.5, tubes r4, fork ears r5, 4 mm pin) re-searched (Powell from the PR 152 design, cost 30.5 to 0). Exact check at stow with every solid grown by 1.0 mm: elbow head, ears, pin, anchor and collar rod ends all 0.000 mm3 against fixed hardware, body, wing and the shell inner surface. Residuals: link 1 0.029 mm3 within 1 mm of the inner surface (a micron-scale sliver near the anchor) and link 2 0.21 mm3 within 1 mm of leg hardware beside the collar clamp (inside the 18 mm collar zone it is the clamp itself). |
| 2 | Anchor pad | **Structure's 70 x 60 mm pad centred on A does not fit**: 44 % of that footprint lies outside the fairing inner volume (the teardrop is only about 45 mm wide at x 1.847 m, A sits 3.7 mm from its edge). The largest pad containing A with >= 1 mm inside the shell is 108 x 42 mm. Modelled **100 x 42 mm, 1 mm CFRP (4,200 mm2, same area as 70 x 60), offset toward the body side**, 0.0065 kg. Pin height 9.4 mm over the skin (structure assumed 10). Pad to wing >= 15 mm, to hardware >= 21 mm. **Structure must re-check the peel and shear margins: the anchor is now at the edge of the pad (A at b = 0, pad b -42 to 0), not its centre.** |
| 3 | Lanyard and bistable spring | Spring drawn (leaf 10 x 3 x 0.4 mm on link 2, BRC-401, 0.0001 kg). **Lanyard cord, crank and stop not drawn** (no servo-side geometry to route to; booked 0.004 kg per leg in PR 154). |
| 4 | PR 152 interference fixes | **Not applied to geometry.** The three fixes (blanket relief under MG-114, rib to y >= 0.1426 m, well doubler clip at y 0.0685) remain as specified in PR 152 sec 5, and the same pairs remain in the interference list: blanket vs doubler 5.65 cm3 per side, wheel vs WNG-131/231 1.03 cm3 each. The 0.44 mm syntactic floor is a bill item only (PR 152). |
| 5 | D-006 part set rebuild and CAD bill | Built (228 parts, 183 sheets). Two sheets failed (GER-101SR/L, material key); fixed in `p_g2.py` after the run, needs a re-run of drawings only. Gear group **1.597 kg** against 1.534 kg in PR 150 (+0.063). See sec 4. |
| 6 | Smooth shell STEP | Not done (context). |

## 2. The design (RH, mm; LH is the y-mirror)
A = (1847.4, 78.9, -51.1) on the fuselage, 9.4 mm over the skin; link 1 170.8, link 2 73.8, fold (interior angle) 177.8 deg locked, 70.9 mid, **24.7 deg stowed**; over-centre 2.0 mm at the stop; brace arm 66.7 mm, **1.46 kN** at the 97.3 N m design moment (PR 154). The fold angle is bounded below at about 24 deg by the two 8 mm tubes (centre lines must stay 9 mm apart beyond 22 mm from the elbow); the search now enforces it (an early run folded to 15 deg and overlapped the tubes, the check was too weak and was fixed).
**Joint tilts (minimax single hinge axis at each joint, SM4 allows 14 deg):** anchor 2.8, collar 2.6, elbow rod end 9.8 deg (housing tilt) and 10.3 deg (fork-plane residual). These reproduce PR 154's 3.0 / 2.4 / 10.2. The elbow fork ears are canted to the hinge axis, which is not perpendicular to link 2 by up to 10 deg; the fork must be machined with that cant (drawing item).
Rod-end model: RBC SM4 from the product page (bore 4, ball width 7, ball dia 9.52, housing 5.25, head dia 14, centre to shank end 30, 9 g, 14 deg). Fork span 10 mm, 2 mm ears (PR 154 pin-bending basis).

## 3. Ti root stub and lap joint (side-load PR 155 sec 7, coordinator 05:00Z)
`stub_rc8.py`: MG-101S stub s 10-80 mm from the pivot (70 mm), 16 OD x 13 bore annealed Ti-6Al-4V, 25 mm spigot (OD 12.8, ID 10.6, passes the 10 mm rod) lapped into the 7075 tube MG-101T (s 80-275, 16 x 1.5, bore 13), 0.1 mm bond line, hot-rated film. Same 16 mm envelope, so clearances are unchanged (the tube was the 1.05 mm part; the stub has the same outer radius). The integral fork is **not modelled** (the lug and pedestal interface stay as PR 150). Mass: stub 0.0257 + tube 0.0374 = 0.0631 kg against 0.051 booked, **+0.0122 kg per leg, +0.0245 kg pair** (`stub.json`). Lap shear not checked here.

## 4. Mass (CAD-measured)
| Item | kg pair |
|---|---|
| Brace, 20 CAD parts per pair incl. pad 0.013, rod ends 0.054, links 0.025, clevises 0.015, fork 0.003, pins 0.016 | 0.1191 |
| Removed: MG-106 strut as booked 0.040 x 2 | -0.0800 |
| Ti stub + 7075 tube over the booked tube | +0.0245 |
| **CAD delta vs PR 150 part set** | **+0.0635** (gear group 1.534 to 1.597) |
Rod ends use the catalogue 0.009 kg each (six per pair). Not in CAD: threaded plugs 0.0036, lanyard/crank/stop 0.004 per leg (PR 154) = **+0.015 kg pair**. **CAD-measured working bill: 23.199 + 0.0635 + 0.015 = 23.278 kg (51.32 lb)**, against the coordinator's 23.288 (PR 154 brace 0.070 + stub 0.019); the CAD brace is lighter than booked by 0.02 kg (pad 0.0065 vs 0.012, links without plugs) and heavier on pins (0.0081 vs 0.0044 per leg, 14 mm solid pins). The full CAD bill still uses rc6 inputs plus the PR 151 reconciliation; I changed no bill file.

## 5. Interference pass (1,033 pairs, 244 overlaps)
Brace and stub pairs are all under 0.33 cm3 and nested by design (rod-end bore vs pin 0.32 cm3, links vs plug-end rod ends 0.18, collar clevis on the leg tube 0.1, pad vs FUS-104 skin 0.08). Bushing envelopes MG-116 vs the stub and tube 3.9 and 3.1 cm3 (solid envelope cylinders, as before). Gear pairs >= 1 cm3 are the PR 152 list (clip MG-112 6.5, blanket vs doubler 5.65, axle vs knuckle 2.1, band on skin 1.6, wheel vs ribs 1.0). No new real gear interference from the brace.

## 6. For the coordinator and structure
1. Pad 70 x 60 does not fit; 100 x 42 does. Structure re-check with A at the pad edge and 42 mm minimum width.
2. Structure's tapered tube (19 mm OD at the pivot) is not modelled and would lift the roof 1.5 mm (fairing change); the coordinator dropped it with the R6 lug when the Ti stub replaced it.
3. Open: lanyard routing, fork cant drawing, PR 152 interference fixes, smooth STEP, 2 failed sheets, collar clamp and plug detail, lap shear.
