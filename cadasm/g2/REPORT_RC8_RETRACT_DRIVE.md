# Rev G.2 rc8: retract drive linkage (thread "Design gear retract drive linkage", 2027-01-01)
US customary with SI in parentheses; CAD in mm. Stacked on PR 160. The d3h6 outer shape is untouched. Code: `cadasm/g2/rc8/lock/drive_synth.py` (3-D kinematic search against the real shell/hardware grid), `drive_check.py` (energy bound and candidate check), results in `drive_check.json`. Not built as CAD solids (see sec 7).

## 1. Answer
1. **The drive does not close, and the reason is energy, not fit.** A lossless linkage gives T_leg dψ = T_servo dθ, so the work over the stroke is limited by the servo: KST X10 Pro, 1.03 N m (9.1 in lbf) at 7.4 V, 1.13 N m at 8.4 V, **travel 120 deg** (not 100 deg: [X10 Pro spec](https://stgaws.robu.in/wp-content/uploads/2024/02/X10_Pro_Technical_Specifcation.pdf), [servodatabase](https://servodatabase.com/servo/kst/x10-pro)). The Bowden unlock takes 29 deg of the same shaft, leaving 91 deg for the leg's 113 deg: **1.18 J derated (0.8 x 0.9), 1.63 J at lossless stall**. The extension load in the repo (1.9 N m at 150 kt with the leg fairing, PR 149 / REPORT_GEAR_D3) integrates to **2.3 J at 140 kt (2.9 J with the 1.25 margin)**. No pin station, bellcrank or 4-bar changes this.
2. **Gear-extension speed the X10 Pro can do** (margin 1.25, derated, 7.4 V / 8.4 V): **92 / 96 kt** on the repo's load, **113 / 119 kt** on my raw Cd model (x1.0); lossless stall 108 / 133 kt. Landing is 140 kt and liftoff 118-122 kt, so the aeroplane cannot fly slow enough to extend the gear inside that envelope. The earlier "4.1 N m at the down end vs 4 N m needed" only compared peak torque at one angle; the stroke energy was never checked.
3. **Retract is not the hard case.** The air load helps stowing (the leg swings aft). Gravity alone (0.30 kg leg, CG at 0.63 of the leg) is 1.0 J: 1.28 J with margin vs 1.18 J derated (0.92), so retract at zero airspeed (ground cycling) is marginal; with any airspeed it passes.
4. **Layout.** Fit in the d3h6 fairing is possible only as a spatial RSSR with a small arm: crank r 8.2 mm on the servo, Z-bend wire link (Ø2 mm, 1.4 in long), coaxial drive arm r 5.9 mm at the pivot axis, slot pickup at r 9 mm. Against the real shell it keeps **1.8 mm (0.07 in) to the inner surface in all poses**, but the straight link clips the servo housing (about 2 mm over 2 of 41 sample points, at the crank end) and the pedestal (about 3 mm at the stowed end), so it is **not yet clear of fixed hardware**; a bellcrank or a 1 mm pin lift should remove this, not verified. No local shape change to the fairing is needed for the linkage, and none would fix the energy.
5. **Decision for Benny / the mechanism owner (sec 5):** add actuator energy (second X10 Pro, or a spring that the air load charges), or limit gear-down speed to about 90-110 kt, which the flight plan cannot meet today. I did not change the fairing.

## 2. Loads (`drive_synth.demand`)
Skew axis (0.432, -0.543, -0.720), stroke 113.16 deg, leg 13.7 in (0.3475 m). Wheel CdA 0.0010 m2 and leg+fairing CdA 0.0005 m2 (ASSUMED), drag along x at 0.5 of the leg for the leg, q at the speed shown; gravity 0.30 kg at 0.63 of the leg. My raw model gives 1.23 N m at 150 kt (extended); the repo value is 1.9 N m, so a **x1.52 factor** is used as the design case and x1.0 as the sensitivity. Friction 0.2 N m. Result: extension demand peaks at 1.8 N m at the down end and falls to 0.2 N m near stowed; the air load assists retraction (leg swings aft) and opposes extension, gravity opposes retraction (0.42 N m peak).

| Case | Work over stroke | X10 Pro available |
|---|---|---|
| Extend 140 kt, x1.52 | 2.29 J (2.86 J with 1.25) | 1.18 J derated / 1.63 J stall |
| Extend 140 kt, x1.0 | 1.46 J | same |
| Retract, no air load | 1.02 J | same |

The ASSUMED flat 2.5 N m retract torque of the down-lock report would be 4.9 J: it cannot be met by any linkage on this servo either.

## 3. Kinematics (`drive_synth.py`)
Drive arm coaxial with the leg skew axis (free on the pivot collar), angle ψ: 0 = down stop, -25 deg = rest, ψ = leg angle up to 113.2 deg. Lost motion is the arm's slot against a pin on the leg: slot = 2 r_s sin(12.5 deg), 3.9 mm at r_s 9 mm (10.8 mm at 25 mm): **3.9 mm slot, pin force T/0.009 m, 200 N at 1.8 N m**, 4 mm 17-4PH pin in single shear 16 MPa, bearing 17 MPa on the 3 mm arm: fine. Link force is capped by the servo: F = 1.03 / 0.0082 = **125 N**; Ø2 mm wire buckling (pinned, 35 mm) 1.33 kN, stress 40 MPa.
Torque ratio R = dθ/dψ from the 3-D closure (RSSR: crank axis 28.7 deg to the pivot axis, shaft 36.9 mm from the pivot). Because the leg needs 113 deg and the crank has 91 deg, the average R is 0.8 (torque loss) and the torque at the down end has to come from a toggle. **Best geometry found (seeds 0-3, differential evolution, clearance-first):** arm plane +8.7 mm along the axis, arm r 5.9, crank r 8.2, link 34.9 mm, R 0.37 at ψ = -25 deg, 0.66 at ψ = 0, mean 0.79 over the leg stroke, crank range 101 deg (including the cable), out-of-plane link angle 25 deg (ball-free Z-bend limit I set). Worst margin ratio at 140 kt is 0.27 (need 1.25): the search put clearance first, so this geometry does **not** use the toggle; its speed limit is 54-66 kt. The energy bound (sec 1) is the real limit; a toggle-optimised version of this layout can approach it but not pass it.

## 4. Alternatives compared
| Option | Energy | Fit | Mass pair | Verdict |
|---|---|---|---|---|
| A. Arm r 5.9 + Z-bend link + crank r 8.2 (sec 3) | energy-limited, 92-113 kt at best | 1.8 mm to shell; 2-3 mm clash with housing/pedestal | about +0.010 kg | fits only with a small fix |
| B. A + bellcrank on the body | same | removes the straight-link clash | +0.004 | use if A's clash stays |
| C. Different pin station (leg pickup r 25 mm, slot 10.8 mm) | none | the r 25 arm sweeps outside the fairing at the ring (free arc of hardware at r 8, h 0-4 is only 38-46 percent of 360 deg; at r 25 it is 6 percent) | | rejected |
| D. Direct crank to the s 100 pin | none | 47 mm radius, PR 160 | | rejected |
| E. Gear sector at the pivot | none | servo axis 28.7 deg off the pivot, 36.9 mm away, needs bevel | +0.02 | no gain |
| F. Second X10 Pro on the same arm | doubles it: 2.4 J derated, extension to about 127 kt (x1.52, scaled from 2.29 J at 140 kt); about 140 kt on the x1.0 load | needs a second 30 x 10 x 33.5 mm bay in the 45 mm wide fairing, not found | +0.050 + housing | CAD question |
| G. Spring assist charged by the air load on retract | spring 1.2-1.5 J gives extension at 140 kt (0.8-1.0 J margin) and retract at 120 kt with the air help | fits (a torsion pack at the collar) | +0.010 | but ground cycling with no air is then impossible without help; gate for Benny |

## 5. Decision needed (not mine to take)
The extension-energy gap appears in every option. The cheapest is **G** plus a gear-down speed limit; the most robust is **F** (second servo). A third route is a lower gear-down speed by a drag device, which the SAS and six-DOF work has not assumed. Both F and G change the bill (+0.010 to +0.050 kg: working bill 23.312 kg (51.39 lb) becomes 23.322 (51.41) for A alone, up to 23.37 (51.52) with F).

## 6. Servo shaft check
Published: X10 Pro case **30 x 10 x 33.5 mm**, 25 g, 120 deg, 10.5 / 11.5 kgf cm at 7.4 / 8.4 V; 25T spline. The shaft offset from the case end is **not in any text I could fetch** (the drawing is an image). PR 160 used the X10's 35.5 mm case with the shaft 6 mm from the end; the Pro is 2 mm shorter, so the shaft moves about 1 mm: the 1.67 mm horn clearance is not verified for the Pro.

## 7. Not done
1. No CAD solids of the arm, crank and link (the synthesis is a point/line model against the real shell and hardware grid, 1 mm voxels); no STEP, no part-set change, bill not booked.
2. No toggle-optimised design (clearance-first search); the energy bound makes that moot until sec 5 is decided.
3. Three items from the structure thread (PR 149 sec 14) were not started: doubler notch distances (12 mm rule), stub fork lug merge >= 6 mm (s 0-16, 1.5 mm fillet, else web back +0.0022 kg pair), and the missing wing lower skin strip y 0.071-0.12 m (bill +0.02 kg pair).
4. The load model (CdA, 0.30 kg leg, x1.52) is ASSUMED; a wind-tunnel or bench torque curve of the built leg is the fix (bench item: pull the leg through the stroke in a fan at 60-100 kt with a force gauge).

## 8. Added-energy options, published data only (coordinator request 10:40Z)
Need 2.9 J at 140 kt (x1.52 load) over the leg stroke, derated 0.72 (0.8 x 0.9).
| Option | Data | Energy over leg stroke | Fits the 40 x 36 x 12 mm housing / 45 mm fairing | Mass pair vs X10 Pro | Verdict |
|---|---|---|---|---|---|
| One X10 Pro, Bowden on the same shaft (PR 161 base) | 1.03 N m, 120 deg | 1.18 J | yes | 0 | limit 92-113 kt |
| One X10 Pro + dedicated Bowden servo (KST X12-508: 23 x 12 x 27.5 mm, 20 g, 0.51 N m at 7.4 V, +-50 deg, [spec](https://cdn.shopify.com/s/files/1/0759/8009/files/KST_X12-508_20210614.pdf)) | frees 29 deg | 1.55 J, 140 kt x1.52 needs 2.9 J: limit about 103 kt | second small bay needed | +0.040 | **not enough alone** |
| Two X10 Pro on one arm, Bowden shared on one | 2 x 1.03 N m | 1.18 + 1.55 = 2.7 J: about 137 kt | second 30 x 10 x 33.5 bay not found in the 45 mm fairing | +0.050 + arm/gear | marginal at 140 kt; CAD to find the bay |
| Two X10 Pro + X12-508 for the Bowden | | 3.1 J: 140 kt with 1.25 | two extra bays | +0.090 | enough, heavy |
| One larger servo: KST X20-7.4-M-830 (40 x 20 x 40 mm, 80 g, 3.8 N m stall / 0.9 N m rated, +-100 deg, [spec](https://cdn.shopify.com/s/files/1/0570/1766/3541/files/X20-7.4-M-830.pdf)) | | more than 5 J | **no**: 20 mm thick vs a 12 mm housing, needs a blister (CFD change) | +0.110 | rejected |
| KST X15-755X (35.5 x 15 x 32.5 mm, 9.0 kgf cm at 7.4 V) and X12-508 (0.51 N m) | lower torque than the X10 Pro | | | | rejected |
**No single COTS servo within the 12 mm housing delivers more than the X10 Pro (1.03-1.13 N m);** the 10-12 mm class tops out there, and the next class (15 mm and above) is thicker than the housing. The only in-fairing route to 2.9 J is **two X10 Pro on the arm**, which depends on a second bay the current CAD does not have (fairing 45 mm wide at the cover). That bay search, the solids, and the pin/arm loads for the two-servo arm are **not done** (context used up); the solids and clearance checks in sec 7 still stand open. If no bay exists, the fallbacks left are the air-charged spring (ground cycling then needs outside help) or a gear-down speed limit, both of which the coordinator excluded; that would then be a decision for Benny (fairing blister for an X20-class servo).
