# SSRC-1 Rev F gear and chute test procedures (DRAFT, 2026-12-22)
Figures: gear_f/figs/fig6_tow_test.png (tow), fig7_drop_rig.png (drop). Inputs: params F.1, 22.9 kg landing mass, 112 kt touchdown. Every limit below is a proposal for Benny's review.

## T1 Chute proof and static pull (before any deployment)
1. Rig the chute canister and riser on a mock tail section bolted to a rigid frame. 2. Pull the hardpoint with a hand winch and a 5 kN load cell to 1.7 kN (1.4 x limit 1.2 kN) hold 30 s; inspect eye, riser stitching, frame doubler. 3. Pass: no slip, no cracks, deflection under 3 mm. 4. Then pull to 1.8 kN (ultimate) on a spare coupon only, not on flight hardware.

## T2 Canister and release servo cycle
50 open/close cycles on the bench with the packed chute, at 3.5 and 7.4 V supply and at 0 and 60 C (heat gun) ; pack the chute per the vendor diagram each time. Pass: 50/50 doors open within 0.3 s, no snag.

## T3 Chute tow test (fig 6.1)
1. Truck, 30 m tow line (2 kN rated, 5 kN breaking), 0-5 kN load cell at 100 Hz, camera on canopy. 2. Pass 1 at 25 mph, pass 2 at 40, pass 3 at 55 mph (q at 55 mph is 0.25 of q at 110 kt). Release the canopy from the mock canister by the servo at speed. 3. Record peak and steady load; CdA = F_steady / q. 4. Accept if CdA >= 0.40 m2 within 10 % at 55 mph and opening shock factor (peak / steady) <= 1.7 and the canopy inflates in under 1.5 s. 5. Scale: expected steady load at 105 kt is q x CdA = 715 N; expected 55 mph value is 180 N. 6. Repeat at 40 mph with 15 deg yaw to check stability. If CdA misses the target, choose a bigger canopy or add a second one; redo the brake energy and mass sums.

## T4 Chute high-speed deployment on the aircraft
1. After taxi and brake tests (T7), on a long runway with the engine at idle, accelerate to 60 kt, cut thrust, deploy the chute, brake to a stop; log load if instrumented. 2. Step to 80 kt, then 100 kt. 3. Stop the series if the canopy shows burns, riser heat damage (check the riser for melting at the first inch), or the airplane yaws more than 5 deg. 4. After each run inspect the riser, canopy and hardpoint. The chute must stay attached to the airframe (rule 3.1).

## T5 Single-leg drop test (fig 6.2)
1. Guide rails, 11.5 kg drop mass (half of 22.9 kg), the production main strut, wheel and tire, load plate and an accelerometer on the drop mass, linear potentiometer or a paint ring on the strut. 2. Drop heights 0.115 m (1.5 m/s), 0.231 m (2.13 m/s, limit), then 0.474 m (3.05 m/s, reserve energy). 3. Pass at limit: peak axial load <= 450 N (4 g), stroke <= 85 mm, no leak, no bottoming, rebound within 1 s. 4. Pass at reserve: no structural damage, stroke may bottom, no retract-pivot bearing play after. 5. Adjust gas preload (about 127 psi extended) and orifice size between drops.

## T6 Retract cycling
200 up/down cycles with 11.5 kg dead weight on each main leg in the down position (unloaded in the up cycle), then 20 cycles in a simulated 100 kt airload (use a fan or pull weights as in the vendor manual). Pass: all cycles complete within 8 s, locks engage, current within the unit rating.

## T7 Brake and taxi
1. Brake dynamometer or tow test: spin the wheel with the production brake to 12,000 rpm on a lathe or test stand, apply the brake, measure torque against the expected 1.9 N m; measure rotor temperature with a thermocouple. 2. Run a 25 kJ stop equivalent (or 3 stops of 8 kJ with 2 minutes cooling) and check rotor temperature stays below 850 K and the pads do not glaze. 3. Taxi 50 m at 20 kt, brake to a stop, steering and differential response check.

## T8 Landing sequence on the aircraft
Start with fast taxi and short hops at 110 kt, then full landings with sink under 1.5 m/s. Compare logged stroke and load with T5. Inspect rotors, riser and hardpoint after every flight; replace the chute pack per vendor schedule.
