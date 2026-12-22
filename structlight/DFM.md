# Design-for-manufacture review, amateur workshop (structure), 2026-12-22

Brief (Benny, 2026-12-22): the airframe must be buildable in an amateur workshop. Reference shop used below ("well-equipped amateur"): vacuum bag plus an oven or hot-box to 150 C, freezer for prepreg, hobby CNC router (about 600 x 900 mm) and manual lathe/mill, TIG welder (AC/DC, pulse), sheet-metal brake and slip rolls, spot or capacitor-discharge welder, resin and filament 3D printers, hot-wire foam cutter, impulse heat-sealer, and bought-in parts and outsourced waterjet/laser cutting (a bought blank counts as a purchased part, not as a shop process). No autoclave, no 5-axis, no RF welder, no vacuum furnace.
Basis: Rev E.6 structure as merged (mfg plan PARTS table, `fuselage/data/sizing_lean2.json`, `wingstruct/`, `fin/results/`). The Rev F compact airframe (about 2.5 m, 0.20 m2 wing, PR #74) is not frozen; the verdicts below do not depend on size except where noted (thinner tips, shorter shell).

## Verdict per part
| Part | Process in plan | Amateur verdict | Where it fails | Alternative and mass effect |
|---|---|---|---|---|
| Wing panels (6-ply 0.75 mm skin on Rohacell 71, 4 % t/c) | CNC/hot-wire foam, prepreg, vacuum bag, oven cure, 2-part mold | OK with out-of-autoclave (VBO) prepreg | Tip is about 3 mm thick (0.07 m chord at 4 %): 0.75 mm skins on 1.5 mm foam; mold match and bag bridging at the tip | Make the outer 0.05 m a solid CFRP laminate (no foam), about +0.01 kg per half. Moves to a 1.0 mm shell if the Rev F chord is smaller |
| Wing patch and doublers (8 extra 0-deg plies, 1.625 mm root doubler) | Co-cured, local | OK (ply drops cut by hand template) | none | none. W1 trim makes this easier (shorter patch) |
| Elevon pivot panels, pivot beam, 3 bearings per panel, 0.5 mm radial float | Foam panel + CNC 7075/Ti lugs, bought bearings | OK | Bearing alignment over 3 stations within 0.1 mm needs a drilling jig | Printed or CNC drill jig; no mass effect |
| Wing-root frames, G10 ring, root bolts | 7075 band 2.5 x 25 mm bent, waterjet CFRP plate | OK | none | none |
| Canard (0.5 mm skins on 60 kg/m3 foam, 7075 shaft, 4 bearings) | Mold + bond | OK | Shaft-to-panel bonded tang | Pin the tang (already in plan); none |
| Tip fins up (1.5 mm solid skin, 3 % t/c, 4.8 mm root) | Foam core + prepreg | OK | At 3 % t/c the skins are effectively solid: core only 0.0024 kg; needs a two-part metal or tooling-board mold, thickness tolerance about 0.1 mm | Cure between two machined tooling-board plates, no core (0 kg effect) |
| Fuselage shell Z1-Z4 (single 0.14 mm ply faces, 1.0-1.2 mm foam) | Prepreg faces on thermoformed Rohacell 51 in 2-piece female mold | ONLY IF a 120 g/m2 prepreg exists | `fus_size.py` flags the 0.14 mm ply as ASSUMED: the common range quoted for 8552 fabrics is 193-370 g/m2. A 0.14 mm face is also hard to handle and dents | See mass table A: +0.14 kg at 150 g/m2, +0.28 kg at 200 g/m2. Ask suppliers for 100-150 g/m2 spread-tow or 93 g/m2 fabric before freezing |
| Inlet duct liner (0.3 mm, 12 stiffening rings) | Wash-out printed mandrel | OK, but duct collapse is MS +0.15 at 0.3 mm | Collapse margin is the weakest in the structure; any wrinkle or thickness loss makes it negative | Keep 0.3 mm only if built over the wash-out mandrel with rings co-cured; else 0.5 mm duct +0.07 kg (MS +0.97) |
| Frames, longerons, hatches, doors | Waterjet CFRP plate, bonded | OK | CFRP dust control when routing | Outsource waterjet; none |
| Aft Ti tube Z5 (0.3 mm) and Inconel tube Z6 (0.25 mm), slip joint | Roll, TIG seam | NOT in a normal amateur shop at 0.25-0.3 mm | Pulse-TIG on 0.25 mm Inconel 625 burns through; Ti needs trailing shield and back purge; roundness of a rolled 0.25 mm tube | Buy a laser-welded rolled blank from a job shop, or accept 0.4 mm gauge and a lap seam (rivets or CD spot welds): +0.11 kg (undoes lever 5) |
| Engine mount rings (Ti hat-section 8 x 12 x 0.6 mm wall) | Formed and welded Ti | NOT in-house | Forming a 0.6 mm hat-section ring to 0.126 m radius with welded closure | CNC-machine from Ti plate by a shop (web 1.0 mm min): +0.03 kg over lever 6 (net lever 6 becomes 0.07) |
| Circumferential joints (24 M3 per flange), hot joint 48 M3 Ti | Bonded flanges plus bolts | OK | Bolt-hole pattern in 0.28 mm skin needs a drill jig and bonded bushings | Printed jig; none |
| Hatches (local 2-3 ply faces) | Local plies | OK | none | none |
| Fuel bladders, 4 annular compartments, 0.20 mm TPU | Weld film | Marginal | RF welding is not available; impulse sealing is hard on an annular 8 mm gap and unproven for Jet-A over time | Buy or commission bladders (PU-coated nylon, proven in RC jets); fit mass allowance +0.1 kg. Do not use the foam-core shell as an integral tank |
| Thermal protection (aerogel, ceramic blanket, 0.05 mm Ti foil) | Wrap | OK | none | none |
| Landing gear | Bought gear, CFRP legs | OK | Retract actuators and brakes are bought; leg tube is bought CFRP tube | none |
| Paint | Clear coat outside hot zone | OK | none | none |

## Mass effects of amateur-proofing (kg, vs the lever list)
| Item | Best | Worst | Note |
|---|---|---|---|
| A. Fuselage and duct plies: 120 g/m2 not available | 0 | +0.30 | 0.65 kg of face laminate; 150 g/m2 = +0.14, 200 g/m2 = +0.28; duct +0.02 |
| B. Wet layup instead of prepreg (no freezer or oven control): resin content 40 % vs 32 %, allowables about -15 % | 0 | +0.25 | About 2.0 kg of CFRP laminate x 10 %; wing patch to 9 plies (+0.01); this takes the wing patch from MS +0.11 to about +0.03 so keep prepreg for the wing and fins |
| C. Aft tube built in-house (0.4 mm, lap seam) | 0 | +0.11 | Lever 5 only holds with an outsourced welded blank |
| D. Mount rings machined | 0 | +0.03 | |
| E. Tip foam deleted (solid outer wing and fin laminate) | 0 | +0.02 | |
| F. Fuel bladder supplier | 0 | +0.10 | |
| Total | 0 | about +0.8 | Recommended path (prepreg, quoted 150 g/m2 cloth, outsourced Ti blank, machined rings): about +0.3 kg against the lever totals |

## What is not yet checked
- Coupon allowables for the actual cloth (X1 test set in the mfg plan) replace every ASSUMED knock-down here.
- Wing and fin molds: tooling-board mold tolerance (about 0.2 mm) versus the 0.1 mm thickness tolerance needed at 3 % t/c; a thickness survey on the first fin is the check.
- Cure oven uniformity for a 0.7 m wing half with a 6.7 mm-thick root next to a 3 mm tip (thermal lag), needs a witness-coupon thermocouple on the first cure.
- Compact airframe: every area and thickness above scales with the Rev F params; rerun after PR #74 freezes.

## COTS-first review (Benny 2026-12-22: always prioritise COTS)
| Part | COTS route | Mass effect vs plan | Status |
|---|---|---|---|
| Tip fin skins (1.5 mm solid, 3 % t/c, camber radius about 1.3 m) | Two COTS 1.5 mm CFRP plates (twill, cut by waterjet) bonded over a CNC foam wedge, no mold; tip fin down 0.5 mm plate | about 0 to +0.02 kg (plate Vf about 50 % vs 60 %) | idea, needs a coupon bend test |
| Wing skins (6 plies, +-45/0) | COTS 0.5 mm twill plate rotated 45 deg plus 0.25 mm UD tape for the 0 deg plies, bonded to hot-wired Rohacell | +0.04 to +0.08 kg (plate resin), loses spanwise-0 stiffness: flutter screen to be rechecked | not recommended for the wing (flutter 1B separation); fine for ribs, patch and doublers |
| Frames, doublers, hatch doors | COTS CFRP plate 1-3 mm, waterjet | 0 (already planned) | adopted |
| Gear legs | COTS CFRP tube (planned) | 0 | adopted |
| Aft hot tubes Z5/Z6 | COTS thin-wall stainless (321/304) exhaust tube, ID about 150 mm, 0.5 mm | about +0.28 kg over Ti 0.3 / IN625 0.25 mm | fall-back if no welding shop is available; check the engine maker for an extension tube first (unverified) |
| Engine mount rings and tabs T02/T03 (0.26 kg) | Engine-maker mounting clamps or COTS machined mount kit (unverified availability and mass) | unknown | ask vendor |
| Fuel bladders | COTS RC fuel bladders (cylindrical, 1-2 L) in place of 4 annular bags | +0.10 to +0.20 kg and a different tank layout (fuel thread must repackage) | decision for the fuel/Rev F thread |
| Fasteners, bearings, hinges, pins, nut plates | COTS M3 A286/Ti, flanged miniature bearings, piano or pin hinges | 0 | adopted |
| Hatch latches | COTS quarter-turn fasteners | +0.03 kg over bolts | optional |
| Canard shaft | COTS ground steel or 7075 rod cut and drilled | 0 | adopted |
| Duct liner | No COTS equivalent (diffuser taper); a straight COTS CFRP tube for the constant-area section is worth checking | unknown | open |
