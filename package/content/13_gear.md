---
id: gear
num: 13
title: Retractable landing gear, takeoff and landing
group: Flight
status: draft
basis: G
blurb: Rev G gear stations, fairings, the ER-150 and ER-200 mix, brake and chute sizing, packaging beside the avionics pod and the test ladder. Rev F.2 values are shown only as comparison.
links: [mass, performance, avionics]
reqs: [R2, R5]
---
::key Gear group in bill, Rev G.1 | {{gear.bill}}
::key Gear group, Rev G.0 and F.2 (comparison) | {{g0.gear.bill}} and {{f2.gear.bill}}
::key Main gear station and height | {{j:gear:gear_f/cad_input.json#main.x|m|2}} and {{j:gear:gear_f/cad_input.json#H|m|2}}
::key Main fairing length (5:1 ramps) | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.length|m|2}}
::status On Rev G the gear group is {{gear.bill}} in the G.1 bill ({{g0.gear.bill}} in G.0, {{f2.gear.bill}} in F.2). The gear workstream (report section 13, commit 6e808b9 basis) re-sized the aircraft at a 20 kg landing mass, mains at {{j:gear:gear_f/cad_input.json#main.x|m|2}}, nose gear at {{j:gear:gear_f/cad_input.json#nose.x|m|2}} forward of the pod, a touchdown near 117 kt and a chute-assisted roll near 600 to 660 ft (hand-typed from the report). Two things changed the gear design most: the mains do not fit inside the body or wing root, so they live in external 5:1 blisters ({{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.length|m|2}} long each side) that add door mass and drag, and the wing area fell to 0.20 m² so the stall, touchdown and rotation speeds rose. The six-DOF takeoff and the fairing CFD have not been rerun; the blister drag is a screening lower bound only.

## 13.1 Requirement and rule reading

Retractable gear is a hard requirement from the project owner (R2). The Boom rule text as read by the gear workstream allows wheeled or belly landing, and requires that the aircraft take off and stop under its own control and power on the ground, with nothing jettisoned [@BoomRules]. A retractable wheeled gear that stays on the aircraft complies under every reading. The text came through a summarizing fetch and is not verified against the raw page.

## 13.2 Geometry: where the wheels go, Rev G

For a tricycle gear, the nose-gear load share and the tip-back angle follow from the CG and the wheel stations. With the main gear at <i>x<sub>m</sub></i>, the nose gear at <i>x<sub>n</sub></i> and the CG at <i>x<sub>cg</sub></i>, the static nose load fraction is

$$ \frac{N_n}{W} = \frac{x_m - x_{cg}}{x_m - x_n} $$

and the main-gear load is the remainder [@Currey; @Raymer]. Typical practice puts 8 to 20 % of the weight on the nose gear. The CG moves with the fuel burn, so the fraction is evaluated across the CG range. The tip-back angle is the angle from the main axle to the CG measured against the ground line when the tail would scrape.

<b>Rev G stations.</b> Read from the gear workstream's CAD input (<code>cad_input.json</code>): mains at x = {{j:gear:gear_f/cad_input.json#main.x|m|2}} with an axle half-track of {{j:gear:gear_f/cad_input.json#main.y_axle|m|2}}, pivots at y = {{j:gear:gear_f/cad_input.json#main.pivot_y|m|2}}, a ride height H of {{j:gear:gear_f/cad_input.json#H|m|2}}, a strut of {{j:gear:gear_f/cad_input.json#main.strut_extended_len|m|2}} and a stroke of {{j:gear:gear_f/cad_input.json#main.stroke|m|2}}; nose gear at x = {{j:gear:gear_f/cad_input.json#nose.x|m|2}} with a 50 mm wheel. The G.0 CAD file has the nose bay at x 0.08 to 0.38 m, clear of the avionics pod; the later fairing study moves the nose gear to x = {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.x_deployed_wheel|m|2}} in a pod-integrated bay (option N2, 13.6). The G.0 CG is 1.434 m with full fuel and 1.574 m at light fuel, so the nose load fraction runs from {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.nose_load_fraction.0|pct|1}} to {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.nose_load_fraction.1|pct|1}}.

Hand-typed from the gear report section 13 (labelled, no JSON): tip-back 17.3° at light fuel, scrape 14.9° with a 14° limit (H of 0.30 to 0.32 m fails it), turnover 60°, and a nose blister 0.06 m wide that sits on a body of radius 41 to 62 mm. For comparison the Rev F stations were a nose gear at {{gear.xn}}, mains at {{gear.xm}}, half-track {{gear.ym}}, height {{gear.H}}, nose load {{gear.nose_min}} to {{gear.nose_max}}, tip-back {{gear.tipback}} and scrape {{gear.ts_body}}. The mains moved forward from the Rev F value to x 1.67 m because the wing leading edge moved forward to 1.6745 m (hand-typed from REV_G1.md); the Rev F tip-back figure is not comparable because the Rev F CG and the light-fuel case were different.

::gen avi.pkg | Side view of the Rev G.0 gear and packaging options: body radius, ventral pod A' (gear section 35 mm deep, avionics section 26 mm), swell B', main-gear fairings and nose-gear location. The vertical axis is stretched. | avionics_f/G0_package_dims.json and gear_f/gear_fairings_G0.json (PRs #78, #81)
::fig gear:gear_f/figs/fig1_layout.png | Rev E.6 and F gear layout and stations in side view (the Rev G.0 stations are in the figure above and the table in 13.6). | gear_f/src/geom_f.py (PR #81)
::anim base:package/assets/anim/gear_retract.gif | Animation (illustrative kinematics): nose gear folds forward, mains swing inward. Station positions, height and half-track come from the gear workstream; the stow paths are assumed, since vendor retract kinematics are not in the repository. | analysis/gear/geometry.json via package/figs_gen/anim.py

## 13.3 Selection: COTS first, and the Rev G mix

The gear workstream compared an all-COTS JP Hobby ER-200 set, three ER-150 retract units with COTS brake wheels and custom CFRP legs, and an all-custom design [@JPHobby]. On Rev G the question became the rating: the ER-150 is rated for 20 kg per unit, the G.0 landing mass is 20 kg (1.00 of the rating) and MTOW 24.94 kg on the takeoff roll is 1.25 of it; the ER-200 (30 kg) is at 0.83 of rating at MTOW (hand-typed from the report). Required stroke at 2.13 m/s and 4 g is still 91 mm and does not depend on mass, so the 90 mm custom oleo stays.

| Retract unit choice (hand-typed, gear report section 13) | Gear kg lo / nom / hi | Chute kg | Net nominal | Net P50 (P10 to P90) |
|---|---|---:|---:|---|
| all ER-150 (3 × 144 g) | 1.24 / 1.55 / 2.00 | 0.22 | 1.77 | 1.84 (1.76 to 1.92) |
| mixed: mains ER-200, nose ER-150 | 1.42 / 1.73 / 2.18 | 0.22 | 1.95 | 2.02 (1.94 to 2.10) |
| all ER-200 (3 × 234 g) | 1.51 / 1.82 / 2.27 | 0.22 | 2.04 | 2.11 (2.03 to 2.19) |

The report recommends the mixed set (every unit has a vendor rating at or above its load); the all-ER-150 set is 0.18 kg lighter and becomes the answer if JP Hobby confirms in writing that the 20 kg rating covers a 25 kg takeoff and 4 g landings. The mass in the bills: gear {{f2.gear.bill}} (F.2), {{g0.gear.bill}} (G.0) and {{gear.bill}} (G.1, which books 1.73 kg for gear and 0.22 kg for the chute, hand-typed from REV_G1.md; gear PR #81 had 1.95 kg for gear plus chute).

::fig gear:gear_f/figs/fig2_mass.png | Gear mass for each concept with the low and high bounds (Rev F set; the Rev G mix is in the table above). | gear_f/src/mass_f.py (PR #81)

## 13.4 Landing: energy, roll and the chute

Landing roll without a parachute follows from the touchdown energy. With brakes on from touchdown the deceleration includes aerodynamic drag, rolling resistance and braking:

$$ a = -\frac{1}{m}\left[\tfrac{1}{2}\rho V^2 S\,C_{D} + \mu\,(W - L)\right], \qquad s = \int \frac{V\,dV}{a} $$

and the energy the brakes absorb is the kinetic energy at touchdown less the energy dissipated by aerodynamic drag over the roll [@Currey]. On Rev G the wing is 0.20 m² and the landing mass is 20 kg, so touchdown is 117 kt in the gear workstream (hand-typed; chute CdA 0.31 m²). With the chute the roll is 603 to 657 ft and the brake energy 5.6 to 10.1 kJ; without it 1,238 to 1,589 ft and 23 kJ. The rotor is 0.061 kg with the chute and 0.109 kg without (chute case includes a 1.25 margin). Chute failure case: the rotor holds 21 kJ and then fades, roll 1,318 to 1,589 ft, strip about 1,987 ft. Chute load at touchdown speed: 578 N steady and 1,475 N ultimate, so the 400 lb kit riser (1.78 kN) passes by only +0.2 margin; use a 600 lb or heavier riser. All of these numbers are hand-typed from the gear report section 13, not read from a JSON.

For comparison the Rev F gear workstream gave a touchdown of {{gear.vtd}}, a no-chute roll of {{gear.roll}} and {{gear.ebrake}} of brake energy at {{gear.decel}} g peak. The six-DOF chain on the G.1 airframe ({{land.vs}} stall, {{land.vapp}} approach, {{land.vtd}} touchdown, flutter margin {{flutter.min}}) gives lower speeds than the gear report's 117 kt (see the open item on the conflict).

::fig gear:gear_f/figs/fig3_td.png | Takeoff and landing speed trade for the gear station choice (Rev F data). | gear_f/src/rotation_f.py, param_f.py
::fig base:package/assets/photos/shuttle_dragchute_ec94-42853.jpg | Reference photo: a drag parachute deployed during a high-speed landing roll (Space Shuttle Atlantis, STS-66), the same device class as the SSRC-1 chute. | Credit: NASA (AFRC photo EC94-42853-2), public domain, https://images.nasa.gov/details/EC94-42853-2
::fig gear:gear_f/figs/fig5_chute_install.png | Chute canister and hardpoint installation (dorsal canister x 2.05 to 2.30 m, hardpoint rated 3 kN; the G.1 open row moves the hardpoint to the cold x 1.85 m frame). | gear_f/figs (PR #81)

## 13.5 Takeoff: rotation authority

The aircraft rotates when the pitching moment from the canard, acting on the arm to the main gear, overcomes the weight moment about the mains. Treating the main gear as the pivot,

$$ V_{rot}^2 \propto \frac{W\,(x_m - x_{cg})}{\tfrac{1}{2}\rho\,S_c\,C_{L\delta}\,\delta_{max}\,(x_{cg} - x_c)} $$

so the rotation speed grows with the arm from the CG to the main gear and falls with canard area, deflection and arm. Moving the mains forward to cut the arm is limited by the tip-back angle at the light-fuel CG. On Rev G the gear workstream reports rotation at about 117 kt and liftoff at about 141 kt with the E.6 canard calibration and a canard of 0.068 m² (hand-typed; the report says a larger canard helps and asks for a six-DOF check). That is better than the Rev F.2 result (liftoff near 160 kt), but the E.6 canard calibration is the same one whose six-DOF moment was 8 times lower than the CFD value. Liftoff is the dynamic-pressure peak on the ground: the 28 kPa cap (11B, 9.13) does not apply to takeoff and landing, which are far below it.

## 13.6 Fairings, packaging and the P550 vehicle

The mains cannot go inside the body (engine casing r 0.0893 m plus a 4 mm wall in a body of r 0.1008 m leaves 7.5 mm), the wing root (16 mm thick at y 0.12 m, the wheel needs 27 mm) or the tip fins (3 % thick). Each main therefore sits in an external ogive-ramped blister (<code>gear_fairings_G0.json</code>):

| Main fairing, each side | Value |
|---|---|
| x start, plateau, end | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.x_start|m|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.x_plateau_start|m|3}} to {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.x_plateau_end|m|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.x_end|m|3}} |
| Length | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.length|m|3}} |
| Width, depth below the body | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.width|m|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.depth_below_body_surface|m|3}} |
| Ramps (fore, aft) | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.ramp_fore_to_depth|x|1}}:1, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.ramp_aft_to_depth|x|1}}:1 |
| Wheel deployed centre (x, y, z) | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.wheel_deployed_center.x|x|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.wheel_deployed_center.y|x|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.wheel_deployed_center.z|x|3}} m |
| Wing leading edge at y 0.14 m | x 1.96 m; the aft ramp ends at 1.910 m |

The ramp trade is the central result. Longer ramps lower the screening drag, but the curve flattens at 5:1, so the study chose 5:1 (751 mm) at about {{j:gear:gear_f/gear_fairings_G0.json#alternatives.L82_ramp_1p3_to_6.L82 mains, leg folded forward, ramp 5.0:1.D3_N_screening|x|0}} N each against {{j:gear:gear_f/gear_fairings_G0.json#alternatives.L82_ramp_1p3_to_6.L82 mains, leg folded forward, ramp 1.3:1.D3_N_screening|x|0}} N for 1.3:1. The doors are heavier: {{j:gear:gear_f/gear_fairings_G0.json#door_mass_kg.new_5to1|kg|2}} against the previously booked {{j:gear:gear_f/gear_fairings_G0.json#door_mass_kg.previous_booking_basis|kg|2}}, a change of {{j:gear:gear_f/gear_fairings_G0.json#door_mass_kg.delta|kg|2}} (the "gear fairings +0.10 kg" open row of REV_G1.md, not in the bill). The source warns that the screening model (Sears-Haack plus flat plate) does not capture bluntness and gave about +34 N where earlier CFD gave about +1,700 N for a 1.3:1 ramp: treat all drag in this table as a lower bound.

::gen avi.fair | Main-gear blister: screening drag (red, lower bound) and door mass (blue) against ramp ratio. | gear_f/gear_fairings_G0.json (PR #81, commit 34b45a9)

<b>Nose gear.</b> A separate nose blister cannot have a 5:1 fore ramp because the nose is only 0.04 to 0.06 m in radius there. The recommended option N2 folds the leg aft into the avionics ventral pod: wheel deployed at x = {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.x_deployed_wheel|m|2}}, stowed at x = {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.wheel_stowed_center_x|m|2}}, bulge over x = 0.425 to 0.705 m, and the pod needs {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.pod_local_depth_needed_m|m|3}} of local depth where it now has {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.pod_depth_now_m|m|3}}. The avionics thread's answer (section 14.8) is that pod A cannot share that bulge, so avionics move aft of the gear zone in pod A' (x 0.215 to 1.176 m) or the swell option B' takes both. Either way the nose-gear packaging and the pod decision are one open item shared with avionics.

::open Conflict: the gear workstream's touchdown speed (117 kt, wing 0.20 m², 20 kg) is above the G.1 evaluation chain's {{land.vtd}}; the chain's landing block uses its own CLmax and alpha floor, and REV_G1.md quotes an approach "about 125 kt with the alpha floor". The three differ and none is a six-DOF result.
::open Fairing CFD (main blisters at the dash, nose bulge in the inlet-lip shock zone) has not been run on G.0; all fairing drag is a screening lower bound. The previous bay drag figure (54 N at M1.1, 3 km) is a Rev F number.
::open Rotation authority: re-run the six-DOF takeoff on G.1 (wing 0.20 m², canard 0.068 m², mains at x 1.67 m) and reconcile the factor of 8 between the six-DOF and CFD canard moment.
::open Retraction rating: confirm in writing that the JP ER-150 20 kg rating covers a 25 kg takeoff and 4 g landings (else ER-200, about +0.15 kg), and the JP magnetic brake energy rating (dyno or ground run).
::open Chute riser: the 400 lb kit riser passes by +0.2 only; specify 600 lb or heavier, and decide the hardpoint frame (x 1.85 m, cold side) with structures.
::open Mount FEA of the wing-root frame is analytic only (bearing margin +1.7 on an assumed allowable); the Rev G frames at the hot module are titanium (section 9.13).

## 13.7 Test ladder

The gear and chute procedures are in the gear thread's <code>TEST_PROCEDURES.md</code> (draft; every limit is a proposal for review; written on F.1 inputs of 22.9 kg and 112 kt, not yet reissued for the 20 kg and 117 kt of Rev G). They are included in full in section 24 (test plan): T1 chute proof and static pull (1.7 kN hold, 30 s), T2 canister cycle (50/50 in 0.3 s), T3 truck tow test at 25, 40 and 55 mph (accept CdA at least 0.40 m² within 10 %, opening shock factor at most 1.7), T4 high-speed deployment on the aircraft at 60, 80 and 100 kt, T5 single-leg drop (limit 2.13 m/s, peak at most 450 N and stroke at most 85 mm), T6 200 retract cycles, T7 brake dynamometer (25 kJ equivalent, rotor below 850 K) and T8 landing sequence. The chute CdA required by the T3 acceptance (0.40 m²) differs from the 0.31 m² used in the Rev G.0 roll numbers; one of the two must be updated.

::fig gear:gear_f/figs/fig6_tow_test.png | Chute tow test set-up (T3). | gear_f/figs (PR #81)
::fig gear:gear_f/figs/fig7_drop_rig.png | Single-leg drop rig (T5). | gear_f/figs (PR #81)
::fig gear:gear_f/figs/fig4_main_install.png | Main gear installation on the wing-root frame. | gear_f/figs (PR #81)
