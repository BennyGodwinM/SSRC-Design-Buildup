# Rev G.2 rc8 part set: gear switched to d3h6 (CAD thread "Switch CAD part set to rc8", 2026-12-23)
Units: US customary first where it matters, SI in parentheses; CAD tables in mm. ASSUMED = no source, workshop size chosen here. Branch claude/project-thread-hm6wr1 (base: PR 133 branch, itself on PR 96).

## 1. What was done
| Item | Result |
|---|---|
| Fairing | d3h6 outer surface (`gear_d3h6_cadskin`, CFD +12.6 N true skin) as the CFD shape; switch to h6b is `G3_FAIR_SRC=gear_d3h6b_cadskin python3 -m cadasm.g2.rc8.shell` and a rebuild. The h6 STL is not watertight (knife-edge end at x 2.310 m, inverted L file): repaired in `rc8/meshutil.py` (end faces dropped, fan cap, L = mirror of R, volume change nil). |
| Hardware as solids | MG-101 tube 16x1.5 bore 13 (hollow), MG-102 10 mm Ti rod, MG-111 gland insert + piston band annuli, MG-106 strut 8x1 hollow, MG-119 pedestal walls (Ti 1 mm U-channel, R3 lug bosses 3 mm), MG-118 4 mm pin, MG-103 slotted into a fork, MG-110 saddle, MG-105 housing, MG-114/115/116/117 as before. |
| Shell as built parts | Sandwich 1.4 mm (0.51 kg/m2) 591 cm2 per side, wheel door 66x66 and leg slot door cut from it, 5 ribs per side at x 1.50/1.70/1.90/2.10/2.24 m (0.5 mm, cut around the stowed hardware), 8 mm bonded flange (mass only). Parts GER-511/512, 521-525R/L, 531/532, 541/542; MG-108/109 retired. |
| Checks | Gear fit on real solids (clearance table), swing sweep, full interference pass (202 parts), mass vs bill, drawings, COTS register. |

## 2. Errors in the rc6 part set found and fixed (all affect any earlier drawing set)
1. Left-hand moving gear parts were never stowed: `p_g2` rotated the mirrored LH step files about the right-hand axis, so GER-101L...113L sat 0.21-0.47 m below the airframe. Now LH = y-mirror of the posed RH part (`rc8/pose.py`).
2. The hub knuckle fold (19.3 deg) was not applied: the stowed wheel was tilted. Now MG-104 is folded so the axle is vertical, as the fit check assumes.
3. MG-114 doubler lay inside the FUS-104 skin sandwich (10 cm3 overlap): moved inboard of the 1.48 mm skin.
4. The wheel pocket in the wing foam stopped at z 0, 4 mm below the wheel top: now 8 mm.

## 3. Pivot axis and the stowed tube (coordinator relay 15:23Z, structure ruling accepted: axis 7 mm, R3 lugs)
- d3h6 was drawn around a pivot axis 7 mm over the skin; structure used 8 mm. Part set is built at 7 mm.
- **Does the stowed tube dip below the OML? No.** Measured on sampled tube surface against BODY_OML: the 16 mm tube MG-101 is 0.03 mm above the OML at its closest point (x 1.752 m), i.e. tangent, never below. The 1.9 mm blanket gap therefore stays by the ruling, but there is zero margin: no skin slot needed.
- The strut MG-106 (12.5 mm outboard offset) is 0.46 mm BELOW the OML at its pivot end (x 1.744 m) and the guide bushing MG-116 is 0.8 mm above. The strut needs its own relief (or its offset raised 0.5 mm): open for the gear thread.
- Swing sweep at 7 mm (kinematics, `gear_d3_kin.json`): minimum swept clearance to the body 16.2 mm (rc6 at 8 mm: 16.9 mm). The 7.9 mm figure in the relay is a different metric (leg tube to the 18 mm tube basis); not rerun in that form here.
- Ruling conditions carried to the drawings: lugs R3 with 4 mm pin and 3 mm ears, hold hole and radius +-0.1 mm, add a 1.0 kN lug pull proof; bonded 0.2 mm PTFE/Kapton wear strip 20 mm wide along the stowed path (+0.003 kg); uplock preload; hard-anodised 7075 tube. These are notes on D-RC8-GEAR-01, not modelled solids (wear strip mass not in the CAD sum).

## 4. Fit: stowed hardware to the shell inner surface (mm; target >= 1.0)
Tube 1.06, bushings 1.55, wheel 0.89, strut 0.93, pedestal 0.58 (before the R3 fix R5 lugs were 0.4 into the wall), housing 0.35, hub/pawl/stop/rod/gland >= 3.3. Items under 1.0 mm: wheel, strut, pedestal, housing: they are inside the shell but below the 1.0 mm gap rule (the fit check margin was 2.4 mm to the OUTER surface, of which the sandwich takes 1.4). Saddle MG-110 and band MG-115 lie outside the teardrop (saddle up to 31 mm beyond, 0.3-1.5 mm proud): no CFD has seen them. Method: `rc8/shell.py gap_report` (surface samples outside body and wing, signed distance to the eroded fairing). The PR #123 `fit_check_h.py` equivalent (`fitcheck_h5.py`) was not rerun because this replaces it with the actual solids.

## 5. Open items (not done here)
- Shell STEP is a sewn faceted mesh (12k faces), not a lofted surface; a lofted STEP of the final shape is still owed (STL source is the CFD input).
- Hatch panels FUS-202/203 (x 1.50-1.78, y 79-98) sit on the pivot saddle and doubler region: relocate or notch (inherited from rc6).
- MG-112 clip-on 3:1 leg fairing (54 x 18) cannot ride on the tube inside the shell (tube clearance 1 mm): placeholder envelope kept, function needs a decision.
- Rod: CAD stack 158 mm = 0.055 kg against 0.026 booked (0.075 m of solid rod): +0.029 kg per leg unless the rod is hollow or shorter. Strut: CAD tube 0.013 kg, booked 0.040 includes clevis ends (not modelled).
- Strut line of action, body anchor and fold are ASSUMED. Pedestal wall shape ASSUMED. Wheel door / slot door hinge and release ASSUMED.
- Drawing text still carries Rev E strings in places (flagged on D-001). IBM Plex not installed.

## 6. Mass: CAD against the booking
- Fairing shell package (pair): shell 0.0603 + doors 0.0110 + ribs 0.0035 + flange 0.0178 = **0.0927 kg** from the geometry (591 cm2 per side at 0.51 kg/m2; edge 3.7 m per side), against the 0.108 kg reference (which includes clips 0.010): 0.0927 + 0.010 = 0.103 kg. Consistent with the booked +0.032 over the d3 shells (0.076).
- Tube 0.0509 vs 0.051 booked: matches. Saddle 0.0377 solid (the old 0.004 hat allowance now sits in MG-119, 0.0042). Pin 0.0024 vs 0.002.
- **Unreconciled: rod 0.0548 vs 0.026 booked (+0.029 kg per leg, +0.058 kg pair)**. If the rod really spans 158 mm the bill is 23.151 + 0.058 = 23.209 kg (51.17 lb). The gear thread must confirm rod length/stroke, or the rod becomes hollow.
- Strut tube alone 0.013 vs 0.040 booked (clevis ends and fittings not modelled): bill unchanged, no evidence.
- Wear strip (+0.003 kg, relay) and lug proof are not in the CAD sum.
- Whole-airframe comparison: CAD cannot reproduce the 23.151 kg rc8 bill because the CAD bill table is still the rc6 input (params/ssrc1_revG2E.json, 23.987 kg total); rc7/rc8 levers are booked outside the CAD. On the CAD basis: gear group (all GER- parts, 58 parts) 1.530 kg vs the rc6 bill gear lines 1.161 kg (+0.369; chute, nose gear and fairing shells are in the CAD group), CAD-modelled total 12.508 kg, CAD + unmodelled bill items 15.774 kg dry.

## 7. Interference pass
213 interfering pairs of 895 tested (rc6 part set: 236 of 920), 83 involve gear (was 106, many from the unstowed left hand). Shell, door and rib parts are mesh solids, excluded from the OCC pass (`skip_occ`) and checked by the mesh clearance in section 4. Remaining gear items, none new except the first:
- **MG-114 doubler vs PRP-111 blanket 5.65 cm3 per side (new)**: the doubler now sits inboard of the 1.48 mm skin as it must, but modelled 1.2 mm thick it leaves 0.4 mm of the 1.9 mm blanket gap. 6 plies are 0.84 mm: local blanket relief 1 mm under the 100 x 80 mm doubler (aerogel, hot zone: check).
- MG-112 clip vs MG-102/116 6.5 cm3 and MG-116 vs MG-101/111 (bushings modelled as solid envelope cylinders): placeholder envelopes, nested by design.
- Chute pack vs inlet duct (INL-102/GER-701 0.5), nose gear, band vs skin 1.6 (bonded on the skin, expected): inherited.
- Wheel vs wing ribs WNG-131/231 1.0 cm3 each: the rib notch at y 0.12 needs checking against the flat wheel (not widened in this pass).
- GER-117 well doubler vs RHT-141 hot liner 0.9 cm3: inherited, new in the list because the wheel pocket is deeper.

## 8. Rebuild
```
export SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json G3_DIR=gear_rc8 G3_RC8=1 G3_SO=0.007
python3 -c "from cadasm.ctx import Ctx; Ctx()"      # writes the G2E master; git checkout geom/ssrc_master.json AFTER the runs
python3 -m cadasm.g2.geard3_parts                    # hardware STEP + csv + cots_register_G2_rc8.csv
python3 -m cadasm.g2.rc8.shell                       # shell, doors, ribs (about 3.5 min)
python3 -m cadasm.build                              # about 35 min, cadasm/out_g2
python3 -m cadasm.g2.rc8.dims_rc8                    # D-RC8-GEAR-01, SHELL-01, SHELL-02
```
pip: cadquery scipy matplotlib pypdf numpy trimesh rtree shapely networkx manifold3d mapbox_earcut. Sheets: cadasm/g2/out/dims_rc8/SSRC1_RevG2_rc8_Sheets.pdf; full set cadasm/out_g2/SSRC1_RevG2_Drawing_Set.pdf; register cadasm/g2/cots_register_G2_rc8.csv.

## 9. CAD tables (generated by `python3 -m cadasm.g2.rc8.report_tables`)
### hardware per side (booked = gear_d3_parts.csv, solid = STEP volume x density; solid only where the CAD part is the real shape)
| part | booked kg | solid kg | note |
|---|---|---|---|
| MG-103 knuckle block + 5 mm pin axis x | 0.0250 | envelope | CUSTOM |
| MG-104 hub/axle stub + 50 x 20 mm wheel | 0.0650 | envelope | COTS |
| MG-105 retract drive: KST X10 Pro servo (30x10x33.5) +  | 0.0450 | envelope | COTS servo + CUSTOM |
| MG-112 clip-on 3:1 lenticular leg fairing 54 x 18 | 0.0200 | envelope | CUSTOM |
| MG-107 over-centre latch pawl + limit switch | 0.0120 | envelope | CUSTOM |
| MG-108 well door 64 x 64 x 1.6 CFRP sandwich | 0.0075 | envelope | CUSTOM |
| MG-109 slot door 25 x 40 x 1.6 CFRP sandwich | 0.0030 | envelope | CUSTOM |
| MG-113 down-lock hard stop (steel block on the knuckle, | 0.0050 | envelope | CUSTOM |
| MG-114 pivot bond doubler (x 1.74 ring, 58 N.m + 578 N) | 0.0100 | envelope | CUSTOM |
| MG-115 external belt band 360 deg, x 1.74, 1.2 x 25 mm  | 0.0844 | envelope | CUSTOM |
| MG-116 oleo guide bushings x2, PTFE-lined bronze, spaci | 0.0060 | envelope | COTS |
| MG-117 well lower-skin doubler 12-ply UD-heavy x 2.03-2 | 0.0280 | envelope | CUSTOM |
| MG-110 Ti saddle (bonded, bolts secondary) | 0.0377 | 0.0377 | CUSTOM |
| MG-101 oleo outer tube 16x1.5 7075-T6 round, bore 13, 0 | 0.0510 | 0.0509 | CUSTOM |
| MG-102 oleo rod 10 mm solid Ti-6Al-4V (rc8) | 0.0260 | 0.0548 | CUSTOM |
| MG-111 oleo internals: gland insert (tube end), piston  | 0.0550 | envelope | CUSTOM+COTS seals |
| MG-106 down-lock strut 8x1 + 7075 clevis (carries 830 N | 0.0400 | 0.0129 | CUSTOM |
| MG-118 pivot pin 4 mm A286/steel through the lug ears a | 0.0020 | 0.0024 | COTS |
| MG-119 pedestal U-channel walls 2 x 1 mm Ti-6Al-4V with | 0.0042 | 0.0042 | CUSTOM |

### fairing shell package (pair)
| item | kg |
|---|---|
| shell_kg | 0.0603 |
| door_wheel_kg | 0.0051 |
| door_slot_kg | 0.0059 |
| ribs_kg | 0.0035 |
| flange_kg | 0.0178 |
| total_kg | 0.0927 |

Gear group (all GER- parts incl. chute and nose gear): CAD 1.5300 kg, bill 1.1608 kg, n=58; CAD modelled total 12.508 kg, CAD + unmodelled bill items 15.774 kg, bill total 23.987 kg (rc6 inputs)

### interferences: 213 of 895 pairs total, 83 involve gear; top gear pairs (cm3)
| pair | cm3 |
|---|---|
| GER-112R / GER-116R | 6.53 |
| GER-112L / GER-116L | 6.53 |
| GER-112R / GER-102R | 6.53 |
| GER-112L / GER-102L | 6.53 |
| GER-116L / GER-101L | 5.94 |
| GER-116R / GER-101R | 5.94 |
| PRP-111 / GER-114L | 5.66 |
| PRP-111 / GER-114R | 5.65 |
| GER-403 / GER-504 | 3.15 |
| GER-701 / GER-703 | 3.09 |
| GER-301 / GER-302 | 1.95 |
| FUS-104 / GER-115 | 1.63 |
| WNG-131 / GER-104R | 1.00 |
| WNG-231 / GER-104L | 1.00 |
| GER-117L / RHT-141 | 0.90 |
| GER-117R / RHT-141 | 0.90 |
| GER-113L / GER-102L | 0.85 |
| GER-113R / GER-102R | 0.85 |
| GER-103R / GER-102R | 0.77 |
| GER-103L / GER-102L | 0.77 |
| GER-107L / GER-102L | 0.69 |
| GER-107R / GER-102R | 0.69 |
| GER-112R / GER-113R | 0.57 |
| GER-112L / GER-113L | 0.57 |
| GER-103R / GER-117R | 0.54 |
