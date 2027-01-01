# Rev G.2 rc8 CAD close-out (thread "Close rc8 CAD open items", 2027-01-01)
Units: US customary first where it matters, SI in parentheses; CAD tables in mm. Branch claude/project-thread-1t51t2, stacked on PR 138 (claude/project-thread-hm6wr1). The d3h6 outer shape is unchanged; no CFD input moved.

## 1. Result
| Item | Before | After |
|---|---|---|
| Strut MG-106 | 0.91 mm to shell, 0.46-0.95 mm below the body OML at the pivot end, and **overlapping the leg tube by 330 mm3** (offset was 12.5 mm along world y, only 11.3 mm true separation against tube r8 + strut r4) | offset re-aimed 38 deg about the leg axis at a true 12.5 mm separation: shell gap **1.8 mm**, penetration into body 0.00 mm, tube overlap 0 by construction |
| Housing MG-105 | 0.26-0.35 mm | dropped 0.9 mm and height 12 -> 11.5 mm: **1.2 mm**, no body penetration (a 1.3 mm drop at 12 mm height dips 0.38 mm into the skin, so the height cut is needed) |
| Pedestal MG-119 | 0.2-0.58 mm | wall clipped to the specified 50 x 50 footprint (the slab was 120 mm, the wall ran out onto the wing root): **1.0 mm** with the new R5/5 mm ears (1.5 mm at R3) |
| Wheel MG-104 | 0.89 mm | stowed axle trimmed 0.28 mm (0, -0.2, -0.2 mm) inboard-down: **1.1 mm**; a tolerance-size trim of the stow angle, no shell change |
| Tube, bushings, rod, gland, hub, pawl, stop, pin | 1.05 to 9+ | unchanged (tube 1.05 is the smallest of the rest) |
Gap = shell inner surface to hardware, body and wing excluded, 0.8 mm surface sampling (`cadasm/g2/rc8/shell.py` gap_report, rerun: R and L within 0.05 mm). Every stowed hardware part is now >= 1.0 mm; the smallest are the pedestal (1.0) and the tube (1.05). The pedestal has essentially no margin left.

## 2. Lug change from the structure thread (PR 149 sec 1.3a)
Modelled as requested: ears R5, 5 mm thick, 23 mm centres (outer faces +-14 mm), 6 mm pin, pivot axis 7 mm over skin. Ear spacing sweep for the 1.0 mm rule (R5): 17 mm 2.6 mm gap, 22 mm 1.7, 24 mm 0.6, 26 mm -0.3, 34 mm -4.6, **40 mm -7.9 (does not fit)**; the limit is about 23 mm because the d3h6 teardrop is narrow around the pivot, which is why 23 mm is the structure ask. The 16 mm tube fits between ears 18 mm apart with 1 mm each side (hub lugs 3 mm adjacent: thickness is not modelled; the hub block is not in this part set). R5.5 ears are not checked. Solid mass: pedestal 0.0062 kg (booked 0.0042), pin 0.0064 kg (booked 0.002) per side: **+0.0128 kg per pair** over the booking (structure says +0.012).

## 3. Saddle and band outside the teardrop (quantified, no CFD)
Method: stowed solids minus the d3h6 fairing minus the body, faces facing the flow (`saddle_band_rc8.json`).
- Saddle MG-110 (per side): 2,615 mm3 outside the fairing, x 1.690-1.790 m, max 1.54 mm proud, 236 mm2 frontal area, all on shallow faces (1-10 deg, the feathered edge).
- Band MG-115 (one per airframe): 13,091 mm3 outside the fairing at x 1.728-1.752 m, max 1.8 mm proud, 368 mm2 frontal area on shallow faces.
- Drag (ASSUMED Cp about 0.55 for 1-10 deg faces at M 1.05, q = 0.7 p M2 = 27.5 kPa at 8 km, so about 15 N per 1,000 mm2 of frontal area): saddles 2 x 3.6 = **7 N**, band **5.6 N**, about **13 N** total if left unfaired, against 2 N booked for the band. This is an estimate, not CFD.
- Fix that keeps the d3h6 shape: set the band in the joggle structure described (flush, zero step) and lengthen the saddle feather to 1:30 (about 1.9 deg). Not modelled yet. If neither is accepted, this is a 4-13 N drag risk; the dash curve tolerates +25 N (24/24) but the booking of +20 N has only about 7 N spare.

## 4. Interferences (206 of 891 pairs; rc6 set: 236 of 920; PR 138: 213 of 895)
- 45 pairs are undecided (boolean timeouts, AVN-WNG). 29 decided pairs >= 1 cm3, 57 at 0.1-1, 120 below 0.1.
- Gear-gear 47 pairs, 59 cm3: placeholder envelopes nested by design (clip MG-112 on tube and rod, bushings MG-116 as solid cylinders, rod and gland in the tube, axle through the knuckle fork MG-103/MG-104 2.1 cm3). **Not real**, needs no action other than replacing the envelopes.
- **Real**: MG-114 doubler vs blanket PRP-111 5.65 cm3 per side (local 1 mm blanket relief under the doubler, aerogel, hot zone: check); wheel vs wing ribs WNG-131/231 1.0 cm3 each (notch the rib at y 0.12); GER-117 vs hot liner RHT-141 0.9 cm3 each; FUS-104/GER-115 band on skin 1.6 cm3 (bonded, expected); hatch panels FUS-202/203 vs saddle (inherited).
- Real but inherited, not gear: avionics pod vs fuselage shell FUS-102/AVN-PKE 6.8 cm3, PKB 5.1, PKA 1.9, AVN-PKE/SPN 2.7, bay vs wing WNG-141/241 2.7 each, FUL-103/AVN-FPV 2.0, PRP-102/103 vs PRP-111 2-2.1, RHT-101/142 1.7. These are rc6 avionics and blanket fit problems and need their own thread.

## 5. CAD bill
CAD-modelled 12.512 kg against the rc6 bill lines 15.023 kg (same groups); CAD plus unmodelled bill items 15.778 kg dry; full bill total from the rc6 inputs **23.987 kg**. The rc8 bill is 23.179 kg (51.10 lb). Reconciliation (the levers G22-G26 and other mass-basis bookings are not itemised in params, so the last line is a residual, not a derived number):
| Step | kg |
|---|---|
| rc6 bill (params G2E, CAD input) | 23.987 |
| fuel 5.15 -> 4.90 (G2H params) | -0.250 |
| lever bookings outside the CAD (G22-G26 and related, incl. G26 +0.025 and Ti rod +0.029), **residual** to the rc8 bill | -0.558 |
| **rc8 bill** | **23.179** |
| lug ears R5 + 6 mm pin from this pass (CAD solid vs booked, pair) | +0.013 (structure says +0.012) |
The CAD bill code (`ssrc.massprops.bom`) still reads the rc6 lines; a true move to rc8 needs the lever-by-line table from the mass basis (`revG2/mass_basis.py`, branch claude/project-thread-tqs8wt), which this thread did not import. Gear group CAD 1.534 kg vs rc6 bill gear lines 1.161 kg (CAD group includes chute, nose gear, shells).

## 6. Not done
- Smooth (lofted) shell STEP: not practical here; the shell remains a sewn 12k-face STEP and the CFD STL is the authoritative surface.
- Hub lug (3 mm) and pin bore solids, hatch panel relocation, strut line of action and body anchor (ASSUMED; the strut anchor direction changed with the re-aim: the gear thread must re-check the strut kinematics).
- Housing lowering and height cut assume the servo housing can be 11.5 mm tall (servo 10 mm: 0.75 mm walls); check with the gear thread.
- Drawing sheets rebuilt with the build; text strings still carry some Rev E labels.

## 7. Rebuild
Defaults in `geard3_parts.py` and `rc8/pose.py` now carry the values above; run the section 8 recipe of REPORT_RC8_PART_SET.md (G2E master step first, restore `geom/ssrc_master.json` afterwards). Env switches: G3_LUG_R, G3_LUG_SP, G3_EAR_T, G3_PIN_R, G3_PED_CLIP, G3_STRUT_OFF/PERP/THETA, G3_HOUSE_DROP/H, G3_WHEEL_SHIFT.
