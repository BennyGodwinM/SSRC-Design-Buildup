# Rev G.2 rc8: well doubler re-seat, servo shaft, drive link (thread "Fix gear well doubler and drive link", 2027-01-01)
US customary where it matters, SI in parentheses; CAD tables in mm. Stacked on PR 159. The d3h6 outer shape, body OML and CFD inputs are untouched. Part set `cadasm/out_g2/` (248 parts, 1,243 pairs, 203 sheets). Code: `cadasm/g2/rc8/doubler.py`, `cadasm/g2/rc8/lock/{unlock_rc8,drive_link,stub_rc8,closeout_checks}.py`, cuts in `cadasm/assemble.py`.

## 1. Answers
| # | Ask | Result |
|---|---|---|
| 1 | Doubler GER-117 on the skin, rib flanges onto its rim | **Done.** Doubler is now a 1.6 mm spline plate on the inner face of the lower skin (z -0.0094 to +0.0010 m, was -0.0187 to -0.0171). The rib flange lower tab now overlaps the doubler by 0.002 cm3 (it lands on the rim). Details in sec 2. |
| 2 | Servo shaft from mechanism data, horn 1.0 mm inside the shell | **Done, with a changed geometry (sec 3).** Horn is now an arm (hub r 3.5, bar 4 mm, boss r 2.5) at r 6 mm, 1.67 mm to the shell inner surface (was -0.35). Sleeve 1.16 mm. Shaft position comes from the KST X10 drawing, not from a repo file (none had it). |
| 3 | Drive link with 41 mm slot at s 100, check through the stroke | **Drawn, and it does not fit (sec 4).** Collar and pin at s 100 stick 3.1 mm out of the fairing; a straight link is 7 mm out; a direct crank needs a 47 mm radius. Parts BRC-601/602 are written as `DRV-601/602_stowed_R.step` and are NOT in the part set or the bill. |
| 4 | End web off the Ti stub fork | **Done.** Fork keeps its two 3 mm lugs and their 2 mm overlap with the ring; stub 0.0599 kg per leg (was 0.0610), **-0.0022 kg pair**. Shell clearance unchanged (1.05 mm). Structure must accept the lug-to-ring bond without the web (sec 5). |
| 5 | Pad clevis base overlap 0.81 cm3 | **Handled in the part set** (body shell parts are cut around GER-B302). The interference check still prints 0.81 cm3 for FUS-105 / GER-B302L because it runs with a 0.2 mm fuzz; an exact boolean gives 0.0 cm3 on both sides (contact, not overlap). |
| 6 | Rebuild, interferences, bill | Sec 6. **CAD-measured working bill 23.312 kg (51.39 lb)**, 253 interfering pairs (255 before). |
| 7 | Smooth shell STEP | **Not done** (context). |

## 2. Well doubler (CAD fault 1 of PR 159)
- **Cause.** `geard3_parts.py` placed MG-117 at `-(wing_half_t + 0.0123) + 0.0024`. The 0.0123 is the old 12.3 mm bulge offset from rc5, so the plate sat 9 to 11 mm below the skin.
- **Fix.** `doubler.py` builds a spline face on the analytic lower skin (z = -2 tc c xi (1 - xi), which matches WNG-111 to 0.01 mm at y 0.175), offset 0.75 mm to the skin inner face, extruded 1.6 mm along z. Footprint x 2.03-2.14, |y| 0.074-0.175, 56 mm round well hole at (2.085, 0.115). Mass stays at the booked 0.028 kg (it includes the 6-ply rim; the plate alone is 0.020 kg).
- **Two changes to the footprint.** (a) The forward-outboard corner was ahead of the thin leading edge (half thickness under 1.75 mm there, so skin + plate would not fit): the plate is trimmed to xi >= 0.065 (volume 13.0 cm3). (b) The inboard edge moves from y 0.0685 to 0.074 because the fuselage shell is at r 0.0737 at x 2.03 (0.05 cm3 overlap).
- **Cuts around it.** Rib WNG-131/231, front spar web WNG-121/221, rib 2 WNG-132/232 and foam WNG-141/241 are cut by a cutter 0.6 mm deeper than the doubler (a cutter with faces within tolerance of the skin-side faces gave invalid foam solids: 8-46 % of the volume lost). The doubler is notched by GER-102 (wheel rod), GER-103 (knuckle block) and GER-107 + 0.3 mm. **Structure should check those notches** (GER-107 and GER-102 lie across the front of the plate).
- **Two CAD gaps found while doing this.** (1) The wing skin in the part set starts at y_b = 0.12 m (root rib), the body is only r 0.0708 at x 2.085, and the well hole spans y 0.087-0.143. **There is no wing lower skin modelled between y 0.071 and 0.120** under the wheel, so that part of the doubler sits on an analytic surface with no skin part. It is a known root simplification, not new, but the 3-coupon geometry should not use it. (2) The doubler at y 0.074-0.12 has nothing to bond to in CAD.
- **Rib flanges.** With the rib cut by the doubler, the lower return tab starts at the doubler top and lands on the rim: GER-117 vs WNG-13F 0.002 cm3, WNG-13A 0.000.

## 3. Servo shaft and horn
- **Source.** KST X10 Technical Specification 2017/2 (dimension sheet, [KST X10 PDF](https://cdn.shopify.com/s/files/1/0759/8009/files/KST_X10_20210615.pdf)): case 30 x 10 x 35.5 mm, shaft from the 30 x 10 end face, 3.3 mm proud, centred across the 10 mm, about 6 mm from one short end. The repo (and PR 123) give 33.5 mm for the X10 **Pro**; the published Pro sheet was not reachable from this environment, so the X10 drawing is used. The Pro is the booked servo: **check the Pro shaft offset when its drawing is available.**
- **Orientation.** The MG-105 housing (40 x 36 x 12) is tilted about 24 deg: its 36 mm axis is (0, -0.40, -0.92). A 35.5 mm servo only fits with its shaft on that axis, so the shaft end faces are the top and bottom of the housing. The bottom end is next to the shell. The far (top) end was tried and is worse (search worst clearance -0.25 mm, horn -0.86 mm).
- **Result (near end, shaft 9 mm off the housing centre toward A, horn plane 1.8 mm above the housing face).**

| Item | Clearance to shell inner surface |
|---|---|
| Horn disc r 8 (PR 159 style), horn plane 3.0 mm above the housing face | -1.91 mm |
| Horn arm r 8, plane 1.8 mm | horn 1.83 mm, but the sleeve end -0.34 mm |
| Horn arm r 6 (chosen) | 1.67 mm |
| Sleeve + cable + spring | 1.16 mm (was -0.35 with the assumed position) |
| Stub fork + sleeve (unchanged) | 1.05 mm |
| Tab, detent, clamps, elbow pin | 3.4-15 mm |

The search also found a much better route (worst pose clearance to fixed hardware and leg 1.58 mm, was -0.25), but **the loop radius over A at the lock is now 10.4 mm** (was 12.4). Bend radius 10.4 mm for the 2.5 mm PTFE-lined sleeve is a bench item. Horn radius 6 mm gives 29 deg for the 3 mm cable stroke (X10 travel is +-50), and the servo torque for the 42-64 N cable pull drops from 0.34-0.51 to 0.25-0.38 N m. Sleeve 292 mm. Horn mass -0.0012 kg pair.

## 4. Retract drive link (lost motion 25 deg)
`drive_link.py`, numbers in `drive_link.json`. Pickup pin on the leg at s 100 (collar r 11 x 8 mm, 4 mm pin along the pivot axis, 6 mm lug) and a 3 x 8 mm 7075 link with a 4.2 x 45.2 mm slot. Pickup radius from the pivot axis 96.9 mm (94.7 mm on the tube axis), so the slot is 42.0 mm (41.0 mm on axis). Slot for 25 deg at other arm radii: 6.5 / 10.8 / 17.3 / 26.0 mm at r 15 / 25 / 40 / 60 mm.

| Check | Result |
|---|---|
| Pin + collar swept f 0 to 1 vs fixed hardware (1 mm grid) | 4.1 mm minimum (stowed) |
| Stowed collar + pin vs fairing inner surface | **-3.1 mm (199 of 1,423 points outside)**. At s 209, where the brace collar already is, it is +0.3 mm (collar r 11 is oversize there; the existing brace collar clears) |
| Straight link at f 1 (pin at the near slot end), plane normal to the pivot axis | **-7.0 mm** (609 of 1,093 points outside the shell): it has to leave the fairing to reach the servo |
| Link at f 0 (lost-motion rest) | 5.8 mm to fixed hardware, inside the shell volume grid |
| Pin-to-shaft distance over the stroke | 82 mm (f 0), 99, 115, 128, 135 mm (f 1) |
| Crank radius for a direct crank-to-pin link | **47 mm** (half the 53 mm distance change plus half the 41 mm lost motion); the housing is 40 mm long |

**Findings for the mechanism thread.** (1) The literal "pin at s 100, 41 mm slot" cannot be built in the d3h6 fairing: the collar is 3 mm too big and a straight link would have to leave the shell. (2) A single crank and link cannot do the stroke: a crank of the 12 mm that fits in the housing changes the pin-to-shaft distance by at most 24 mm, the leg pin moves 53 mm and the lost motion adds 41 mm. The assumed "crank + toggle 4:1" needs an intermediate lever (bellcrank on the pivot collar at a radius of 25 mm or so, where 25 deg of lost motion is a **10.8 mm** slot and the throw is 42 mm) or a 4-bar, none of which exists in CAD. (3) The servo shaft is 28.7 deg off the pivot axis, so the link end at the crank needs a ball link (M2 COTS, about 0.8 g) to keep a plane-normal-to-pivot-axis slot working. **Requirement for the next mechanism thread:** drive arm on the pivot collar (r about 25 mm, 10.8 mm slot, 3 mm thick) and a crank-link layout that reaches 42 mm of pin travel with the crank at 12-21 mm; keep every part 1.0 mm inside the fairing. Mass if built as drawn (not booked): +0.0144 kg pair.

## 5. Stub fork and pad clevis
- **Stub fork web.** `STUB_WEB=0` (default now). The 2 mm end web (r 8.0) is removed; the fork lugs still run s 0-12 and overlap the ring end by 2 mm (s 10-12), section unchanged. Bore is open (not checked against the gas spring and rod MG-102 that run in it); **structure must re-check the lug-to-ring bond shear and the pin bending with no web.** `STUB_WEB=1` restores PR 159.
- **Pad clevis base.** After the potted insert is cut from the body shell parts, the shell parts are also cut by GER-B302R/L. Exact overlap 0.0 cm3, 0.19 cm3 of FUS-105 removed.

## 6. Rebuild, interferences, bill
- **Rebuild steps used** (about 55 min including the interference check): `brace3_export`, `stub_rc8`, `brace_grid`, `unlock_rc8 search` then `unlock_rc8`, `pad_rc8`, `drive_link`, `closeout_checks`, `cadasm.build`. Env: `SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json G3_DIR=gear_rc8 G3_RC8=1 G3_BRACE3=1 G3_STUB=1 G3_SO=0.007 HORN_OFF=1.8 HORN_R=6 PYTHONPATH=.:src`. Do not copy `/mnt/project-files/.../part_set_rc8/gear_rc8` over the tracked folder (older).
- **Interferences:** 253 of 1,243 pairs (PR 159: 255 of 1,227). New doubler pairs: GER-117 vs FUS-106 0.018, vs WNG-13F 0.002 cm3; GER-117 vs GER-107 undecided on both sides (boolean timeout, plate is notched by GER-107 + 0.3 mm, so it is a contact). Rib flange pairs WNG-111 vs WNG-13F/A 0.067 / 0.026 cm3 (flange on the skin, expected). Pairs unchanged and not mine: doubler MG-114 vs blanket, wheel vs ribs, hot liner, avionics/blanket.
- **Bill.** PR 159 23.315 kg + stub web -0.0022 + horn arm -0.0012 + sleeve length (fixed booking 0.0016, no change) = **23.312 kg (51.39 lb)**. Doubler mass unchanged (booked 0.028). Drive link not booked. Effect on P(<=25 kg): none visible.

## 7. Open
1. Mechanism: drive arm + crank/link layout (sec 4); bend radius 10.4 mm for the sleeve; X10 Pro shaft offset; cable friction and sleeve buckling from PR 159 still unchecked.
2. Structure: notches in the doubler (GER-102/103/107), lug bond with no web, the unmodelled root strip (y 0.071-0.12) under the well.
3. CAD: smooth shell STEP; wing lower skin from y 0.071 to 0.12; inherited avionics/blanket interferences.
