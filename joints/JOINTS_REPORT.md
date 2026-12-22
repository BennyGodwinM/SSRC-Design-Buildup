<span class="tag">SSRC-1 REV E · JOINTS · DRAFT</span>

# Structural joints and hot-zone fittings: local FEA

Local CalculiX models of the open structural items from the fuselage, wing and fin threads: hatch cut-outs, the hot/cold joint at x = 8.2 ft (2.50 m), the wing aft root lug and fin root over the hot aft tube, and the elevon hinge ear and horn. Loads are the ultimate loads of those threads (1.5 on limit); thermal loads are limit. All stresses are linear-elastic peaks.

## 1. Findings and decisions

1. **Hatches (sandwich lean2 skin, 1-ply faces).** Open hatches fail: belly hatch face stress 315 MPa (46 ksi) in compression and buckling factor 1.2 (ideal), side hatches 488 MPa (71 ksi). The 8 x 2 mm edge caps in the fuselage list are not enough. **Add local face plies: belly 2-ply faces, side hatches 3-ply faces** around the hatch (about 0.150 kg total). With these, face stress 100 MPa (belly) and 113 MPa (side), knocked-down buckling factor 1.2 and 1.6.
2. **Hot/cold joint at x = 2.50 m.** With the Ti lap shortened to 20 mm and the tube heated to 696 F (369 C), the continuous flange sees 220 MPa (32 ksi) thermal VM if the lap is not film cooled, 73 MPa if it is. Castellated fingers (24, 20 mm) give 182 MPa hot. Under thermal plus ultimate load both reach about 400 MPa remote against 555 MPa allowable at 700 F: MS about +0.35. **Castellation is not what buys margin; lap length, the BMI doubler and the thermal state at the lap are.** Fingers also cost tangential shear stiffness under fin roll torque (30 mm fingers fail). Recommendation: keep the 20 mm lap, 48 Ti M3, either flange type; castellated 20 mm is the hot-case choice (lowest thermal stress, same ultimate margin). Fuselage thread's 24 ksi rigid-joint figure is confirmed (here 32 ksi hot).
3. **Wing aft lug at x = 2.62 m.** A bolted lug directly on the hot frame reaches 535 C. 3 mm of polyimide is not enough (217 C with a 12 mm post and 5 mm break and A-286 bolt). **The bolt is a heat bridge: a Ti-6Al-4V bolt, 18 mm Ti post and 8 mm polyimide break gets the lug underside to 123 C**, which passes a CFRP lug block (126 C) and misses Al7075 (120 C) by 3 C: use CFRP or Ti lug blocks. Radiation to the lug is not modelled, so the margin is 3 to 6 C only: add a foil shield or move the lug forward. The stand-off axial stiffness (25 MN/m) turns the 0.35 mm radial growth of the hot frame into 11 kN if mounted rigidly: **the lug must have a float of 0.5 mm radial (slotted hole or spherical washer)**.
4. **Fin root.** The tongue with two bolt rows 0.09 m apart in depth (fin thread, attach.json) does not fit: the tube radius at x = 2.62 m is 2.98 in (75.8 mm) and an assumed 3.2 in (81 mm) diameter jet pipe leaves about 1.0 in (26 mm) of depth. **Replace it by a saddle: 8 stand-off posts, 4 each side at y = +/-1.8 in (45 mm), vertical M5 bolts.** Bolt tension 526 lbf (2,342 N) ultimate, MS +5.1 (A-286, preload and prying not included). Root stiffness: posts 368 kN m/rad, in series with the fuselage local 54 kN m/rad knocked down by 2 gives **25 kN m/rad** against 13 target (9.6 required). Lug (fin rib) underside 131 C at 18 mm post, 5 mm break, Ti bolt; with the 8 mm break 124 C mean and 150 C local maximum (CFRP limit 126 C): the rib needs a local BMI doubler or a Ti bolt-seat plate.
5. **Elevon hinge and horn.** The 1 mm hinge ear is not the problem (peak 75 MPa, bearing MS above +5). **The horn blade root bending is**: Al7075 1.5 mm blade has MS -0.04 with a fillet Kt of 1.5, and a CFRP horn fails at both thicknesses. Use an Al7075 2.0 mm blade (MS +0.29) or Ti 1.5 mm (MS +0.72). Rotational stiffness 740 to 1,500 N m/rad (550 to 1,100 lbf-ft/rad): compliance at the 6.75 N m hinge-moment cap is 0.4 to 0.5 deg.
6. **Mass.** Net change +0.627 lb (+0.285 kg) after removing the 0.10 kg fin-root line and 24 flange bolts: see section 7. Mass margin is about 0.2 to 0.3 kg, so the hatch plies (0.15 kg) and stand-offs (0.17 kg) consume most of it; the integration thread must decide.

## 2. Hatch cut-outs

![FIG 2.1](figs/fig_hatch.png)

**FIG 2.1** Face stress and knocked-down buckling by case. Source: joints/hatch.py, CalculiX S4. Yellow line: face allowable 350 MPa (tension) and buckling factor 1.0.

![FIG 2.2](figs/fig_hatch_map.png)

**FIG 2.2** Side hatch, face von Mises, open vs capped. Source: joints/hatch.py.

Model: 0.7 m cylinder segment, clamped at one end, ring loads at the free end give ultimate bending M and shear V of the zone (belly: 158 N m, 764 N; side: 329 N m, 1,396 N) at the hatch, with the moment gradient from V. Equivalent homogeneous S4 shell (CalculiX has no composite S4): t_eq = sqrt(3) h, E_eq = 2 E_f t_f / t_eq; face stress recovered from the top/bottom surface stress as sigma_face = sigma_m t_eq/(2 t_f) + sigma_b h/(2 t_f). Cut-out corner radius 0.31 in (8 mm). Edge caps = 8 mm bands of 2.5 mm CFRP (modulus scaled, CalculiX cannot factor unequal shell thicknesses sharing nodes); hoop bands at the hatch ends. The stressed door is not modelled (open hatch is the lower bound, door bolts restore it).

**TBL 2.1** Results (ultimate; buckling lambda1 is ideal, knock-down 0.30 as in fus_size).

| Hatch | Case (M sign, belly) | Face VM, MPa | MS strength | lambda1 | x0.30 | MS buckling |
|---|---|---|---|---|---|---|
| belly | uncut_+M | 72 | +3.89 | 3.71 | 1.11 | +0.11 |
| belly | open_+M | 305 | +0.15 | 1.20 | 0.36 | -0.64 |
| belly | capped_+M | 171 | +1.04 | 2.09 | 0.63 | -0.37 |
| belly | uncut_-M | 70 | +3.98 | 8.74 | 2.62 | +1.62 |
| belly | open_-M | 253 | +0.38 | 7.25 | 2.17 | +1.17 |
| belly | capped_-M | 139 | +1.53 | 8.26 | 2.48 | +1.48 |
| side | uncut_+M | 53 | +5.62 | 3.85 | 1.16 | +0.16 |
| side | open_+M | 478 | -0.27 | 0.98 | 0.29 | -0.71 |
| side | capped_+M | 297 | +0.18 | 1.87 | 0.56 | -0.44 |
| belly_tf280 | capped_+M | 101 | +2.48 | 3.97 | 1.19 | +0.19 |
| belly_tf280 | capped_-M | 75 | +3.69 | 18.36 | 5.51 | +4.51 |
| belly_tf420 | capped_+M | 68 | +4.13 | 6.13 | 1.84 | +0.84 |
| belly_tf420 | capped_-M | 50 | +5.96 | 30.68 | 9.20 | +8.20 |
| side_tf280 | capped_+M | 168 | +1.09 | 3.40 | 1.02 | +0.02 |
| side_tf420 | capped_+M | 113 | +2.09 | 5.26 | 1.58 | +0.58 |

Core transverse shear is not reported: the S4 output is not reliable for that quantity here. The foam allowable (Rohacell 51, 0.8 MPa) must be checked in the pseudo-test panel; the in-plane shear flow is carried by the faces. Edge close-out with potted inserts is needed at the bolt rows.

## 3. Hot/cold joint at x = 2.50 m

![FIG 3.1](figs/fig_slip.png)

**FIG 3.1** Ti maximum von Mises (bolt-tie elements excluded; point ties are singular). Source: joints/slip.py.

15-degree sector (24 pitches) of the Ti-6Al-4V aft tube (0.4 mm) lapping 20 mm over a BMI shell (sandwich equivalent forward, 4-ply doubler in the lap). Uncoupled steady heat conduction plus film, then thermal stress and ultimate joint loads (bending flux 23.4 kN/m from 530 N m, fin roll torque flux 15.7 kN/m from 710 N m). Tube wall 369 C at x = 2.50 m rising to 537 C at the tail (fuel_thermal PR #25); BMI at 248 F (120 C) at the forward end; film 140 W/m2K lumped to 195 F (91 C) for the cooled case, none for the hot case. Two M3 bolts per finger, tied.

**TBL 3.1**

| Variant | Ti VM thermal, cooled / hot (MPa) | Ti VM thermal+ULT, cooled / hot (MPa) | BMI doubler VM hot (MPa) | bolt-zone Ti VM (singular) | Ti at bolt, hot (C) | MS Ti hot vs 555 MPa |
|---|---|---|---|---|---|---|
| Continuous flange, 20 mm lap | 73 / 220 | 286 / 393 | 292 | 646 | 370 | +0.41 |
| Castellated, finger 12 mm | 170 / 273 | 314 / 409 | 289 | 646 | 370 | +0.36 |
| Castellated, finger 20 mm | 67 / 182 | 478 / 416 | 286 | 758 | 370 | +0.34 |
| Castellated, finger 30 mm | 67 / 190 | 675 / 583 | 267 | 963 | 370 | -0.05 |

Non-obvious: the tangential torque flux loads each finger as an in-plane cantilever, sigma = 6 F L / (t w^2): a 30 mm finger sees 6 times the stress of a 12 mm finger in the thermal+ultimate case. Slot-end relief holes (r = 0.06 in, 1.5 mm) are needed. Allowable at 700 F: 0.62 Ftu assumed (555 MPa), to be replaced by vendor data.

## 4. Wing aft root lug (x = 2.62 m)

Solid C3D10 unit (gmsh/OCC mesh, 60 to 75 thousand nodes): Ti pad on the hot frame, hollow post, polyimide break, Al7075 lug, bolt with nut under the pad. Hot face 1,000 F (540 C), film 25 W/m2K to 212 F (100 C). Loads per unit (4 units on the wing): 1,222 N pull, 250 N lateral, ultimate from the wing root couple (4,890 N flange force, 923 N lift per side). The bolt bonded in the lug hole; seats bonded.

![FIG 4.1](figs/fig_unit.png)

**FIG 4.1** Lug underside temperature, all stand-off configurations (red above 126 C). Source: joints/unit.py.

**TBL 4.1** Stand-off units (wing and fin). Thermal and mechanical stresses are bounded by the sum of the separate maxima (the two meshes are not guaranteed identical). Stack growth is the free thermal elongation with the lug top free.

| Unit | Bolt | Post / break (mm) | Lug underside T (mean / max, C) | Stack growth (um) | k axial (MN/m) | k lateral (MN/m) | Rigid-mount preload swing (kN) | VM bound pad / post / wash / lug / bolt (MPa) |
|---|---|---|---|---|---|---|---|---|
| wing | A-286 | 0 / 0 | 535 / 537 | 130 | 1500.6 | 653.13 | 720.3 | 1094 / - / - / 1664 / 971 |
| wing | A-286 | 12 / 5 | 217 / 219 | 130 | 29.6 | 1.18 | 14.2 | 950 / 785 / 120 / 381 / 1517 |
| wing | A-286 | 18 / 5 | 188 / 189 | 138 | 28.6 | 0.80 | 14.0 | 1026 / 741 / 114 / 444 / 1557 |
| wing | Ti-6Al-4V | 12 / 5 | 148 / 149 | 97 | 27.6 | 1.14 | 12.4 | 512 / 823 / 112 / 395 / 576 |
| wing | Ti-6Al-4V | 18 / 5 | 131 / 131 | 98 | 26.4 | 0.78 | 11.8 | 523 / 814 / 98 / 389 / 558 |
| wing | Ti-6Al-4V | 18 / 8 | 123 / 123 | 105 | 24.8 | 0.59 | 11.3 | 552 / 860 / 102 / 383 / 569 |
| fin | A-286 | 0 / 0 | 536 / 537 | -1 | 1441.3 | 731.28 | 502.6 | 1158 / - / - / 1080 / 1682 |
| fin | A-286 | 12 / 5 | 193 / 282 | 118 | 25.6 | 1.57 | 12.0 | 1203 / 1083 / 178 / 904 / 1873 |
| fin | A-286 | 18 / 5 | 172 / 245 | 128 | 24.9 | 1.07 | 11.9 | 1273 / 1035 / 160 / 19557 / 61565 |
| fin | Ti-6Al-4V | 12 / 5 | 148 / 194 | 91 | 24.4 | 1.53 | 10.8 | 756 / 1160 / 170 / 471 / 719 |
| fin | Ti-6Al-4V | 18 / 5 | 131 / 163 | 91 | 23.7 | 1.05 | 10.5 | 755 / 1146 / 152 / 386 / 646 |
| fin | Ti-6Al-4V | 18 / 8 | 124 / 150 | 99 | 22.7 | 0.81 | 10.2 | 795 / 1195 / 146 / 422 / 751 |

Preload swing assumes the 0.35 mm radial frame growth (alpha 8.9e-6 per K x 520 K x 2.98 in) is imposed on the stack: a rigid mount would exceed the M4 Ti bolt capacity, so the float is mandatory. The 'direct' entry (no stand-off) shows the failure case.

## 5. Fin root over the hot aft tube

Same stand-off unit with an M5 bolt, 24 mm CFRP rib lug, 450 N lateral and 2,350 N axial per post (8 posts). Bolt check: F = 843 N m / 0.09 m / 4 = 526 lbf (2,342 N); A-286 M5 tension 3,192 lbf (14,200 N); shear 456 N per post. K from the unit axial stiffness: 8 x 23 MN/m x (0.045 m)^2 = 368 kN m/rad, series with the fuselage K of 54 kN m/rad knocked down by 2: 25 kN m/rad. The CFRP tongue directly over the Inconel tube (no break) would sit at about 1,000 F: not allowable for CFRP (limit 259 F) and not for BMI (450 F) either; Ti/BMI alone does not remove the tube radiation, so the break is required.

## 6. Elevon hinge and horn

![FIG 6.1](figs/fig_hinge.png)

**FIG 6.1** Horn root stress and stiffness. Source: joints/hinge.py.

**TBL 6.1** Hinge ear (R/2 = 75 N per ear, 2 mm pin, e/D = 2, cosine bearing pressure on the half hole).

| Ear material / t (mm) | Hole-edge max principal (MPa) | Kt on net section | Bearing (MPa) | Ft / Fbr (MPa) | MS tension | MS bearing |
|---|---|---|---|---|---|---|
| CFRP_QI / 1.0 | 75 | 6.0 | 38 | 350 / 248 | +3.67 | +5.56 |
| CFRP_QI / 1.5 | 49 | 5.9 | 25 | 350 / 248 | +6.10 | +8.83 |
| AL7075 / 1.0 | 75 | 6.0 | 38 | 462 / 800 | +5.12 | +20.19 |
| AL7075 / 1.5 | 50 | 6.0 | 25 | 462 / 800 | +8.24 | +30.79 |
| TI64 / 1.0 | 75 | 6.0 | 38 | 825 / 1400 | +9.98 | +36.09 |
| TI64 / 1.5 | 50 | 5.9 | 25 | 825 / 1400 | +15.66 | +54.63 |

**TBL 6.2** Control horn (240 N pushrod, 38 mm arm, base bonded to the elevon spar, no fillet in the solid, root sampled 2 to 5 mm above the base).

| Horn material / blade t (mm) | Root VM (MPa) | x Kt 1.5 | Ft (MPa) | MS root | Hole bearing / Fbr (MPa) | Tip deflection (um) | Rot. stiffness (N m/rad) |
|---|---|---|---|---|---|---|---|
| AL7075 / 1.5 | 320 | 479 | 462 | -0.04 | 53 / 800 | 471 | 737 |
| AL7075 / 2.0 | 239 | 359 | 462 | +0.29 | 40 / 800 | 355 | 976 |
| TI64 / 1.5 | 320 | 480 | 825 | +0.72 | 53 / 1400 | 307 | 1128 |
| TI64 / 2.0 | 240 | 359 | 825 | +1.30 | 40 / 1400 | 232 | 1495 |
| CFRP_QI / 1.5 | 320 | 480 | 350 | -0.27 | 53 / 248 | 676 | 513 |
| CFRP_QI / 2.0 | 240 | 359 | 350 | -0.03 | 40 / 248 | 510 | 679 |

Bond peel at the horn base: 1.6 MPa nominal (24 x 20 mm). The elevon shell itself stays analytic (wing thread).

## 7. Mass to the mass model

| Item | Mass, lb (kg) | Note |
|---|---|---|
| Belly hatch: +1 ply faces local patch (arc 125 deg, 0.33 m, both faces) | 0.047 (0.022) | 2-ply faces (0.28 mm); hatch caps (0.064 kg) already in fuselage list |
| Side hatches x2: +2 ply faces local patch (arc 90 deg, 0.38 m, both faces) | 0.264 (0.120) | 3-ply faces (0.42 mm) local; caps (0.074 kg) already in list |
| Hatch hoop bands (2.5 mm CFRP, 2 per hatch x 3 hatches) | 0.018 (0.008) | bands 8 mm x ~45-130 mm arc |
| Aft-tube lap collar (Ti 0.4 mm x 20 mm, ring) | 0.042 (0.019) | castellated or continuous: same mass |
| BMI 4-ply lap doubler (70 mm) | 0.037 (0.017) | x0.5 over the 0.28 mm face already present |
| 48 x M3 Ti bolts (2 per finger pitch) | 0.116 (0.053) | 1.1 g each ASSUMED, replaces 24 of the 96 flange bolts counted earlier |
| Delete 24 M3 steel bolts + nuts from fuselage joint line (x=2.5 flange) | -0.074 (-0.034) | 1.4 g each ASSUMED |
| Wing aft root stand-offs (4 units: Ti pad + 18 mm post + 8 mm polyimide break + Ti M4) | 0.098 (0.045) | 11.1 g per unit; lug blocks belong to wing structure (PR #26) |
| Fin saddle stand-offs (8 units, Ti pad + 18 mm post + 8 mm break + Ti M5) | 0.277 (0.126) | 15.7 g per unit; replaces the 0.10 kg fin-root frame line only in part |
| Remove fuselage 'fin root frame + fittings' line (replaced by the saddle posts; the CFRP fin rib is fin structure) | -0.220 (-0.100) | fuselage/data/sizing_lean2.json line 0.10 kg |
| Horn: Al7075 2.0 mm blade, 24x20x2 base (x2 horns) | 0.022 (0.010) | per elevon; 2 elevons |
| **Total delta** | **0.627 (0.285)** | |

## 8. Assumptions and open items

- ASSUMED: jet pipe radius 1.6 in (40 mm); tube wall temperatures from the fuel/thermal thread; Ti allowable at 700 F (0.62 Ftu); polyimide properties (Vespel SP-1 class); film coefficients; radiation to the lugs not modelled; 0.30 sandwich knock-down; Kt 1.5 for the horn fillet; the stack growth values are for free expansion.
- Bolts are bonded seats, not contact; bearing, prying and preload are hand checks only. Singular tie nodes in the slip model are excluded.
- Needs: vendor tail-cone drawing, polyimide vendor data at 500 F, coupon test of the hatch panel (core shear, stress concentration), lug thermal test on the thrust rig, wing/fuselage thread agreement on the 0.5 mm float.

Sources: fuselage/data/sizing_lean2.json; wingstruct/out/wing_structure_results.json (hand checks); fin/results/attach.json; fuel_thermal HANDOFF (PR #25); Hexcel HexPly 8552 data sheet; DuPont Vespel SP-1 data; MMPDS-class Ti-6Al-4V and Al7075; CalculiX 2.21.
