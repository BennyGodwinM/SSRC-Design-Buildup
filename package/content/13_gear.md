---
id: gear
num: 13
title: Retractable landing gear, takeoff and landing
group: Flight
status: draft
basis: F2
blurb: Gear stations, COTS selection, brake energy and the takeoff and landing speeds that do not yet close.
links: [mass, performance]
reqs: [R2, R5]
---
::key Gear group in bill | {{f2.gear.bill}}
::key Approach speed | {{f2.land.vapp}}
::key Touchdown speed (no chute) | {{gear.vtd}}
::key Landing roll, no chute | {{gear.roll}}
::status Takeoff and landing speeds are high for a runway RC jet. The gear workstream computes touchdown at {{gear.vtd}} and a landing roll of {{gear.roll}} without a parachute, with {{gear.ebrake}} of brake energy. The six-DOF simulation (PR #80) shows liftoff near 160 to 170 kt because the mains sit behind the CG and the canard cannot rotate the aircraft earlier. This does not close in Rev F.1.

## 13.1 Requirement and rule reading

Retractable gear is a hard requirement from the project owner (R2). The Boom rule text as read by the gear workstream allows wheeled or belly landing, and requires that the aircraft take off and stop under its own control and power on the ground, with nothing jettisoned [@BoomRules]. A retractable wheeled gear that stays on the aircraft complies under every reading. The text came through a summarizing fetch and is not verified against the raw page.

## 13.2 Geometry: where the wheels go

For a tricycle gear, the nose-gear load share and the tip-back angle follow from the CG and the wheel stations. With the main gear at <i>x<sub>m</sub></i>, the nose gear at <i>x<sub>n</sub></i> and the CG at <i>x<sub>cg</sub></i>, the static nose load fraction is

$$ \frac{N_n}{W} = \frac{x_m - x_{cg}}{x_m - x_n} $$

and the main-gear load is the remainder [@Currey; @Raymer]. Typical practice puts 8 to 20 % of the weight on the nose gear. The CG moves with the fuel burn, so the fraction is evaluated across the CG range. The tip-back angle is the angle from the main axle to the CG measured against the ground line when the tail would scrape.

The Rev F.2 chosen stations are a nose gear at {{gear.xn}} aft of the nose, retracting forward, and main gear at {{gear.xm}}, a half-track of {{gear.ym}} and a gear height of {{gear.H}}. These give a nose load between {{gear.nose_min}} and {{gear.nose_max}} of weight, a tip-back angle of {{gear.tipback}}, a turnover angle of {{gear.turn}} and a body scrape angle of {{gear.ts_body}}. The mains sit forward of the delta leading edge, so they hang in external blisters and mount to the wing-root frames rather than to a ring across the engine casing.

::fig gear:gear_f/figs/fig1_layout.png | Rev F gear layout and stations in side view. | gear_f/src/geom_f.py (PR #81)
::anim base:package/assets/anim/gear_retract.gif | Animation (illustrative kinematics): nose gear folds forward, mains swing inward. Station positions, height and half-track come from the gear workstream; the stow paths are assumed, since vendor retract kinematics are not in the repository. | analysis/gear/geometry.json via package/figs_gen/anim.py

## 13.3 Selection: COTS first

The gear workstream compared an all-COTS JP Hobby ER-200 set, three ER-150 retract units with COTS brake wheels and custom CFRP legs (concept H), and an all-custom design. Concept H was chosen because the all-COTS ER-200 set costs 1.3 kg more and the all-custom floor is only 0.18 kg lighter [@JPHobby]. The gear group in the bill is {{f2.gear.bill}}.

::fig gear:gear_f/figs/fig2_mass.png | Gear mass for each concept with the low and high bounds. | gear_f/src/mass_f.py (PR #81)

The ER-150 retract is rated for 20 kg per unit and the landing mass is 22.9 kg; the margin depends on a vendor statement that has not yet been obtained.

## 13.4 Landing: energy and roll

Landing roll without a parachute follows from the touchdown energy. With brakes on from touchdown the deceleration includes aerodynamic drag, rolling resistance and braking:

$$ a = -\frac{1}{m}\left[\tfrac{1}{2}\rho V^2 S\,C_{D} + \mu\,(W - L)\right], \qquad s = \int \frac{V\,dV}{a} $$

and the energy the brakes absorb is the kinetic energy at touchdown less the energy dissipated by aerodynamic drag over the roll [@Currey]. The gear workstream integrates this in <code>gear_f/src/param_f.py</code> and obtains {{gear.ebrake}} for the no-chute case at {{gear.vtd}} touchdown, with a peak deceleration of {{gear.decel}} g. The earlier E.6 estimate of about 1,035 ft is about 5 % low even under its own inputs (110 kt, friction coefficient 0.35); adding a 0.5 s brake delay gives 1,141 ft.

::fig gear:gear_f/figs/fig3_td.png | Takeoff and landing speed trade for the gear station choice. | gear_f/src/rotation_f.py, param_f.py
::fig base:package/assets/photos/shuttle_dragchute_ec94-42853.jpg | Reference photo: a drag parachute deployed during a high-speed landing roll (Space Shuttle Atlantis, STS-66), the same device class as the SSRC-1 0.4 m² chute. | Credit: NASA (AFRC photo EC94-42853-2), public domain, https://images.nasa.gov/details/EC94-42853-2

## 13.5 Takeoff: rotation authority

The aircraft rotates when the pitching moment from the canard, acting on the arm to the main gear, overcomes the weight moment about the mains. Treating the main gear as the pivot,

$$ V_{rot}^2 \propto \frac{W\,(x_m - x_{cg})}{\tfrac{1}{2}\rho\,S_c\,C_{L\delta}\,\delta_{max}\,(x_{cg} - x_c)} $$

so the rotation speed grows with the arm from the CG to the main gear and falls with canard area, deflection and arm. The gear workstream's rotation study fits <i>V<sup>2</sup> ≈ 81,600 (a + 0.004)</i> in the sim's calibrated canard authority, where <i>a</i> is the CG-to-main arm. Moving the mains forward to cut the arm is limited by the tip-back angle at the light-fuel CG, so the best reachable liftoff is near 133 kt for rotation and about 160 kt at liftoff, far above the 110 to 115 kt target.

::open Rotation authority is the limiting item: either 1.4 times the canard authority, or a tail bumper with the mains at 1.91 to 1.93 m, is needed to reach 110 to 124 kt. This is a Rev F.2 decision (larger canard).
::open The six-DOF simulation uses a canard moment 8 times lower than the CFD value; the discrepancy has to be reconciled before takeoff results are final.
::open Nose-gear blister sits in the inlet lip shock zone and needs CFD; the gear-bay drag (54 N at M1.1, 3 km) is not yet in the main CFD table.
::open Mount FEA of the wing-root frame is analytic only (bearing margin +1.7 on an assumed allowable).
::open Retraction rating: confirm the JP ER-150 20 kg rating against the 22.9 kg landing mass with the vendor.
