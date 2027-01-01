# Rev G.2 rc8: stub sleeve, interference fixes and unlock lanyard in CAD (thread "Finish gear lanyard and interference fixes", 2027-01-01)
US customary first where it matters, SI in parentheses; CAD tables in mm. Stacked on PR 156. The d3h6 outer shape, body OML and CFD inputs are untouched. Code: `cadasm/g2/rc8/lock/stub_rc8.py` (v4), `lanyard.py`, fixes in `cadasm/assemble.py` (env `G3_FIXES`, default on), parts in `cadasm/p_g2.py`. Part set `cadasm/out_g2/` (build 992 s, 234 parts, 1,049 pairs, 191 sheets). Rebuild recipe: `cadasm/HANDOFF.md` (stub_rc8, brace3_export, lanyard, cadasm.build).

## 1. Answers
| # | Ask | Result |
|---|---|---|
| 1 | PR 152 interference fixes | **Applied as geometry; the three pairs are gone from the list.** Blanket PRP-111 has a relief pocket under the doubler MG-114 (doubler grown 0.3 mm). Wing root rib WNG-131/231 is **notched** around the stowed wheel grown 1.0 mm (not moved to y 0.1426; the root rib is the fuselage attach rib, so structure must approve the remaining cap). Well doubler GER-117 clipped to y >= 0.0685 m; its mass falls 0.028 to 0.02485 kg each (-0.0063 kg pair, more than PR 152's 0.001 because the whole strip x 2.03-2.14 is removed). Inboard rim around the 56 mm cut-out is now 18.5 mm, not the 24 mm 6-ply rim: **structure to confirm.** Interference pairs 244 to 238. |
| 2 | Lanyard, crank, stop, Ti fork | Drawn (sec 3), **with a finding: the 5 mm stroke lanyard does not work as specified.** The integral fork on the Ti stub is still not modelled (lug and pedestal interface stay as PR 150). |
| 3 | Anchor pad | **Offset achieved: 0 mm along the 100 mm length (A at the centre), but A sits at the 42 mm edge across the width.** Reason below (sec 2). 120 x 42 does not fit. |
| 4 | Drawings | Rerun, 191 sheets, no failures; GER-101S/T sheets now build (material key fix from PR 156). |
| 5 | Part set and bill | Rebuilt. Gear group **1.617 kg** (was 1.597). **CAD-measured working bill 23.294 kg (51.35 lb)** (sec 4). |
| 6 | Smooth shell STEP | Not done (context). |

## 2. Anchor pad (structure sec 11 asked for A near the pad centre)
Tested slabs on the body tangent plane at A, each grown by 1 mm and counted outside (fairing inner volume + body + wing), `mm3`: 100 x 42 with A centred along the length and at the width edge, 0.09 (fits); 108 x 42, 1.65 (marginal); 120 x 42, 8.3 (no); any pad that crosses A to the wing side by 2 mm, 54 mm3 (no); 100 x 42 shifted 20 mm along x, 34-99 mm3 (no). The fairing is about 45 mm wide at x 1.847 m and A sits 3.7 mm from its outer edge, so **the anchor cannot be moved toward the pad's centre across the width without widening the fairing (CFD change, Benny's call).** Along the length A is at the centre of 100 mm. Structure's +0.71 centre margin was a one-dimensional check; it needs the two-dimensional peel check with A on the 42 mm edge (PR 156 item 2 stands). Pad kept at 100 x 42, 0.0065 kg.

## 3. Lanyard, crank, stop
Modelled (stowed set + extended pose file): horn disc r 12 x 1.5 mm with a 2 mm pin on the retract servo housing (BRC-403, 0.0019 kg per leg), eyelet tab on link 1 at the elbow (BRC-405, 0.00005), over-centre stop block 4 x 3 x 2 mm Ti on the fork bridge (BRC-404, 0.00011), 0.8 mm cord in the extended pose (BRC-402, file only). **Assumption: the servo MG-105 is only a 40 x 36 x 12 mm housing envelope in CAD; the output shaft and horn position are placed on its broad face nearest the elbow.** The stop overlaps the elbow rod end by 0.024 cm3 (nested, tab/stop sit on the same fork; fine-tune in drawings).
**Finding:** the cord from the crank pin to the elbow is 141 mm long with the leg down (f 0) and grows to 138, 216, 263, 296, 313 mm at f 0, 0.25, 0.5, 0.75, 1.0. The fixed crank and the moving elbow are not 5 mm apart: **take-up of 175 mm.** PR 154's "lost-motion 5 mm" only holds if the cord length is compensated along the swing. Options for the coordinator and mechanism: (a) a spring-loaded take-up spool at the servo (about +0.003 kg pair, unbooked); (b) a Bowden cable with the sleeve fixed to the leg near the pivot, so the cord only pushes the elbow at f 0; (c) a kicker lever on the leg tube driven coaxially through the pivot pin (cord length then almost constant). None is drawn; (a) is cheapest and cord clears body, wing, servo, pedestal and saddle at f 0 (0.000 mm3). The booked 0.004 kg per leg for lanyard, crank and stop is consumed by the three solid parts (0.0021 per leg) plus cord and spool.

## 4. Ti root stub (structure sec 11: the 70 mm stub with a 25 mm lap fails)
Asked: 150 mm stub, 7075 tube end turned to 14.6 OD in a 17.6 OD sleeve over 25 mm at 150. **Checked: a 17.6 mm sleeve at s 125-150 does not keep 1.0 mm to the shell** (0.0 mm3 overlap but 33.9 mm3 inside the 1 mm zone, 0.5-1.0 mm gap); windows at s 120-145, 130-155, 140-165 are also short (39, 28, 15 mm3), s 160-185 is 0.23 mm3 and **s >= 170 is clear (0.0 mm3 at 1.0 mm grow)**. Built instead: **stub s 10-170 (160 mm) 16 OD x 13 bore, external sleeve 17.6 OD x 14.8 ID s 170-195 (25 mm), tube end turned to 14.6 OD (0.8 mm wall) over s 170-195, full 16 x 1.5 tube from s 195.** Joint at 195 mm, 45 mm farther out than asked, at a smaller moment; collar clamp at s 209 is 14 mm beyond the sleeve. Fairing unchanged, roof not lifted. Internal spigot joint at s 150 (same 16 mm OD) is the fallback if structure wants the lap at 150; not modelled. Mass: stub 0.0563 kg, tube 0.0178 kg, **+0.0232 kg per leg, +0.0465 kg pair over the booked tube (was +0.0245; +0.022 kg for this change, about +0.003 more than the +0.019 structure expected because the joint moved out).**

## 5. Mass
| Item | kg pair |
|---|---|
| Stub/sleeve v4 over PR 156 stub | +0.0220 |
| Lanyard parts in CAD (crank, tab, stop) | +0.0042 |
| Well doubler clip | -0.0063 |
| Gear group change in CAD (1.597 to 1.617) | +0.0202 |
PR 156 bill 23.278 already carried +0.008 kg for lanyard/crank/stop as "not in CAD"; now in CAD, so **23.278 + 0.0202 - 0.0042 = 23.294 kg (51.35 lb)**. Not booked: take-up spool (about +0.003), integral fork mass, threaded plugs still in the old 0.015. Effect on P(<=25 kg): about 0.03 to 0.2 points at PR 149's numbers; not rerun.

## 6. Open
1. Structure: peel check with A at the pad's 42 mm edge; approve the rib cap and the 18.5 mm doubler rim; lap shear at the new sleeve (s 170-195).
2. Mechanism/coordinator: choose the lanyard take-up (sec 3). Servo output shaft position is ASSUMED.
3. Smooth shell STEP not done; inherited avionics/blanket interferences not mine.

## 7. Addendum after structure's answers (PR 149 sec 12, coordinator 06:46Z)
1. **Rib cap: there is none.** Measured on the rebuilt STEP: WNG-131 has no material for x 2.060-2.110 m at any z (slices every 10 mm); the rib is cut **full height** by the existing 56 mm round well (x 2.057-2.113), and the wheel-plus-1 mm notch (x 2.059-2.111) lies inside it, so the notch stays within the well plus 1 mm (margin 2 mm each end). PR 152's "2 mm cap" was for a notch alone; with the well cut, the rib is two pieces at y 0.120 (fuselage attach rib, 14 mm tall). Structure's 6 mm cap condition cannot be met without removing the well cut; the 6-ply flanges on the two notch edges are not drawn. Structure must check the severed root rib.
2. **Pad, cheap option (rotate clevis so the pin sits at the pad centre) fails.** The limit is the fairing width across the pad (about 45 mm, A 3.7 mm from the edge, 2.7 mm with the 1.0 mm rule): a pad centred on A needs 21 mm on each side. Offsetting along the long axis, or turning the pad, does not change the pin's distance to the fairing edge, so a pad centred on A is at most about 5 mm wide. The insert route stays: potted syntactic or CFRP insert in place of Rohacell, 8 mm feather under the pad flange, 2 extra plies on the open side, +0.0055 kg pair. **Not modelled** (no context for a rebuild).
3. Stub joint s 170-195 and the 18.5 mm doubler rim approved by structure.
4. Bill with the insert: 23.294 + 0.0055 = **23.2995 kg (51.37 lb)**, matches structure's 23.300.
