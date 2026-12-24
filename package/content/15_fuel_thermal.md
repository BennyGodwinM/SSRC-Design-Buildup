---
id: fuel_thermal
num: 15
title: Fuel system and thermal: P550 with a separate reheat fuel circuit
group: Systems
status: draft
basis: G
blurb: Fuel flow of the P550 and its reheat circuit, mission fuel (point-mass against six-DOF), tank volume closure for the 5.5 kg load, CG with burn-off, aerodynamic heating at 8 to 9 km and the reheat-bay thermal load. F.2 numbers kept as comparison.
chapters: [fuel_thermal, mission]
links: [mass, propulsion, avionics, performance]
reqs: [R8]
---
::key Fuel load booked, Rev G.2 rc8 (unchanged from rc7: light-air P90 burn 4.31 kg + 0.45 reserve, +3 % unusable) | {{g2c.tank}}
::key Per-attempt fuel adequacy prior, rc8 (as rc7; light-air P90 by construction) | {{rc7.adeq}}
::key Tank fuel in the Rev G.1 bill (history) | {{fuel.tank}}
::key Tank fuel in the Rev F.2 bill (comparison) | {{f2.fuel.tank}}
::key Volume needed for the bill fuel with 3 % ullage, Rev G.1 closure | {{j:base:analysis/revG1_closure.json#volume.required_L_with_3pct_ullage|x|2}} L
::key Annulus volume at 3 mm wall, Rev G.1 closure | {{j:base:analysis/revG1_closure.json#volume.annulus_L_wall_3mm|x|2}} L
::key Reheat fuel flow at 9 km (model) | {{j:ceng:customengine/out/p550.json#fuel.mf_ab_g_s|x|1}} g/s
::status Rev G.2 rc8 keeps the rc7 fuel load of {{g2c.tank}} (light-air P90 burn 4.31 kg + 0.45 kg that must remain after the approach = 4.76 kg usable, +3 % unusable = 4.90 kg) and the **tank volume sized for 5.4 kg**. The rc8 gear fairing d3h6 does not change it: the six-DOF dash with the booked +20 N and the fairing lift and moment increments holds Mach 1.02 for 5 s and lands 24 of 24 at 4.90 kg, burn P50/P90 4.03/4.40 kg, reheat P50/P90/max 10.8/14.2/19.2 s of the 20 s limit (sixdof_g/REPORT_RC8_SIXDOF.md section 7). The per-attempt fuel adequacy prior is {{rc7.adeq}}; per attempt including fuel {{rc7.attempt.pol}} policy / {{rc7.attempt.aud}} audited, bill {{rc5.bill_c01}} incl. C01. Above about +40 N of extra drag the dash fails because the 20 s reheat limit expires on thrust-limited draws, not because the tank is small: 5.15 and 5.40 kg change no counts at +69 N (19 of 24 each). Open: the volume closure of the 5.4 kg case is not shown to the last 0.1 L, the landing CG with the rc8 gear is not rebooked, and the low-speed lift loss of the fairing does not change the landing fuel reserve (six-DOF with the elevon reflex: fuel at touchdown P50 0.512 kg against 0.514 kg with no fairing, minimum 0.297 against 0.298 kg; PR #145). Sections 15.1 and 15.4 to 15.6 are theory and reheat-bay thermal reference; 15.2 and 15.3 are Rev G.0/G.1 data (5.5 kg tank, 7.08 L need) kept as history. The reheat adds a second fuel circuit with its own pump: {{j:ceng:customengine/out/p550.json#fuel.flow_L_min|x|1}} L/min for the reheat flow, about {{j:ceng:customengine/out/p550.json#fuel.flow_20s_kg|x|2}} kg for 20 s (the ABM report R3 quotes 0.39 kg for 20 s at 8 km). Each 0.5 kg of fuel is 0.5 kg of MTOW on an aircraft whose margin after growth is {{mass.margin}}. History: rc6 carried 5.15 kg (P80 of the earlier Monte-Carlo), rc5 4.75 kg, rc2c 4.9 kg.

## 15.0 Rev G.2 rc8: fuel load {{g2c.tank}}, tank volume for 5.4 kg, 20 s burn, shell growth

**Fuel basis, set at rc7 and kept at rc8 (REV_G2_RC7.md, 23:15Z; hand-typed from the six-DOF Monte-Carlo, 60 runs; rc8 check below).**

| Quantity | All air | Excluding moderate turbulence |
|---|---:|---:|
| Burn P50 | 3.98 kg | 3.95 kg |
| Burn P90 | 4.70 kg | 4.31 kg |
| Burn P99 | 5.15 kg | 4.55 kg |

*TBL 15.0r Six-DOF fuel burn, rc7 Monte-Carlo that sets the rc8 load (60 runs; 59 of 60 hold Mach 1.02 for 5 s).* The load is the light-air P90, 4.31 kg, plus the 0.45 kg that must remain after the approach (0.30 kg reserve and 0.15 kg unusable; with less, 8 to 10 of 24 landing runs pass), which is 4.76 kg usable; +3 % unusable gives **4.90 kg**. Moderate turbulence is a flight limit already in the landing concept, so the all-air P90 of 4.70 kg is not the sizing basis. The load fell 0.25 kg from rc6 (5.15 kg, the P80 of the earlier MC) and the per-attempt fuel adequacy prior rose from 0.80 to 0.90 (it is P90 by construction in light air; 0.95 at the old load). Headline: MTOW P50 {{g2c.pol.p50}} policy / {{g2c.aud.p50}} audited, P(≤ 25 kg) {{g2c.pol.p_le25}} / {{g2c.aud.p_le25}}, joint ex-fuel {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}}, per attempt including fuel **{{rc7.attempt.pol}} / {{rc7.attempt.aud}}** (rc8 rebooking 16:00Z, REV_G2_RC8_GEAR.md; the mass change of the gear is below the rounding of the odds). **rc8 check (sixdof_g/REPORT_RC8_SIXDOF.md, 24 paired draws per point, light-off Mach 0.90, 20 s limit, 4.90 kg).** The d3h6 booking (DRAGN 30, with the fairing increments dCL -0.031, dCm +0.0062 ramped over Mach 0.80 to 0.95) gives 24 of 24 hold and land, burn P50/P90 4.03/4.40 kg, below the 4.90 kg load. With a larger extra drag the same tank is the limit only through the reheat clock: burn P50/P90 4.18/4.90 kg at +69 N and 4.57/4.90 kg at +100 N, tank dry in 5 and 11 of 24 runs. A 300 m dive instead of level acceleration gains nothing (burn P50 4.21 against 4.26 kg) and a 9 km dash is worse (8 of 24 land, tank empties in the longer climb). Fuel mass buys at most one run in 24 and does not trade usefully against the 25 kg cap, so the rc8 load is not raised. **Volume:** the tank is sized for 5.4 kg. By the closure rule of 15.1 (0.8 kg/L, 3 % ullage) 5.4 kg needs about 6.95 L (computed here: 5.4 / 0.80 × 1.03), against the packaging study's 6.87 L usable and the part-set bags' 7.89 L geometric after cuts (about 7.3 L at the 0.93 usable factor, computed here): the sources agree within about 0.1 L and the closure of the 5.4 kg case is **not shown to the last 0.1 L**. The CAD full-bag centroid is x 0.669 m (job-c model 0.69 m), well forward of the bill's 1.085 m convention. The rc8 gear change (wing-root fairing, belly stowage dropped) does not alter the tank volume, but the rc8 CAD part set (draft PR 138) has not re-run this closure, so it is carried from the rc7 packaging study. The rc8 decision file quotes a need of 6.1 L for 4.90 kg against 6.87 L, which is the same rule without oil and ullage; this section keeps the stricter 6.3 L (computed here: 4.9 / 0.80 × 1.03).

**CG with burn (CG_TRAVEL.md, REV_G2_RC6.md, REV_G2_RC7.md; not re-derived for the rc8 gear).** With the module rebooked at its real centroid x 2.16 m (G18) the bill CG is full 1.441 m, landing (0.45 kg left) 1.558 m, travel 0.117 m. The six-DOF landing runs at CG 1.573, 1.581 and 1.594 m pass 22 of 24 alike, so rc7 keeps the wing at x<sub>le</sub> 1.6745 m (no W1 or W2 move); takeoff works at 1.40 m with canard +15° and the nose leg +60 mm. The landing CG still sits 0.03 to 0.05 m aft of the neutral point (core 1.544 m, wing-root fairing neutral point 1.556 m on the rc7 value), so the SAS is critical (bench BT-03 bandwidth); the d3h6 fairing adds a nose-up moment at low speed (final dCm +0.0128 at alpha 6° and 126 kt), and the landing is recovered by the elevon reflex (R5) rather than a CG move (43 mm forward alone gave 31 of 48 against 41 of 48 with the reflex); a landing CG recheck with the reflex is not done. The rc6 curve with the real tank shape (fuel concentrated forward) gave full 1.400 m and landing 1.573 m, a 0.173 m travel; the B' layout (tail lengthening) is not booked.

::fig pf:cadasm/g2/figs/fig1_profile.png | Rev G.2 fuselage profile: the grown skin that holds the tank (CAD packaging study; the part-set skin skin_G2_long.json is the rc7 authoritative skin). | Source: cadasm/g2/figs/fig1_profile.png (REPORT_G2_PACKAGING.md)

**History: rc5 and rc2c derivations.** **Booked at rc5 (history).** The Rev G.2 rc5 bill carried a tank of 4.75 kg (rc4 value 4.95 kg; rc5 six-DOF burn 4.19 kg at k 1.0 and 4.27 kg at k 1.1 for the 6 % rating, fuel P90 caveat about 5.05 kg pending the flare retune; docs/revG/REV_G2_RC5.md; earlier basis: six-DOF fuel 4.49 kg at k 1.24 with the 6 % rating and the 20 s burn, +0.15 kg ground idle, +0.30 kg reserve; docs/revG/REV_G2_RC4.md; the k 1.24 fuel is a six-DOF value and the 100-run fuel Monte-Carlo is pending). The paragraph that follows is the rc2c derivation that rc4 replaced, kept for the trail: the rc2c bill carried a tank of **4.9 kg**, built from the six-DOF 20 s-burn fuel (REPORT_REVG_SIXDOF.md, sixdof_g, 2026-12-22): 4.41 kg for the 6 % rating and 4.26 kg for R-lite at a transonic drag factor k of 1.22, so the booked 4.43 kg is the k = 1.24 extrapolation (the tested range stops at 1.22); plus 0.15 kg ground idle and 0.30 kg reserve gives 4.88 kg, booked as 4.9 kg (REV_G2_RC2.md, rc2b, 11:58Z). The six-DOF matrix with a 20 s burn and a 50 % light-off step, hand-typed from that report:

| Case (20 s burn limit, light at Mach 0.9) | k 1.10 | k 1.14 | k 1.22 |
|---|---:|---:|---:|
| 6 % rating: time above Mach 1.02 | 10.0 s | 10.0 s | 9.5 s |
| 6 % rating: reheat time | 12.9 s | 14.0 s | 17.5 s |
| 6 % rating: fuel to end of dash | 2.88 kg | 2.92 kg | 3.05 kg |
| 6 % rating: total burn | 4.23 kg | 4.27 kg | 4.41 kg |
| R-lite: time above Mach 1.02 | 9.5 s | 9.5 s | 10.0 s |
| R-lite: reheat time | 10.9 s | 11.5 s | 13.7 s |
| R-lite: fuel to end of dash | 2.81 kg | 2.84 kg | 2.91 kg |
| R-lite: total burn | 4.18 kg | 4.21 kg | 4.26 kg |

*TBL 15.0 Six-DOF fuel on the Rev G.2 vehicle (sixdof_g/REPORT_REVG_SIXDOF.md).* The earlier 15 s burn limit at k 1.22 gave only 7 s above Mach 1.02 and 5.22 kg, which is what drove the 5.6 kg tank of REV_G2_RC2.md before rc2b; the 20 s limit removes that penalty. Lighting at Mach 0.95 instead of 0.90 costs +0.06 kg; unloaded acceleration (descend 60 or 120 m) gives no fuel gain and is rejected. The six-DOF dash criterion (at least 5 s above Mach 1.02) passes at k 1.10 to 1.22; k 1.24 is just outside the tested range. The 20 s burn itself costs +0.09 kg of reheat fuel and no liner mass (section 6.0). The old 5.5 kg G.1 tank and the 5.0 kg G.2 provisional tank (six-DOF P90 at k = 1 from the chain drag) are history; the 24-run Monte-Carlo behind the 5.0 kg (burn P50/P90/P99 4.24/4.52/4.62 kg, tank 4.7/5.0/5.1 kg) used the earlier guidance and 3 of its 24 runs did not land. The 100-run Monte-Carlo with corrected guidance and the k 1.24 to 1.34 runs are pending (REV_G2_RC2.md).

**Volume (rc2c derivation, history; at rc7 and rc8 the volume is sized for 5.4 kg, see the paragraph above).** The closure rule of 15.1 (0.8 kg/L, 3 % ullage) gives 6.44 L for 5.0 kg (REV_G2_SOURCE_CONFLICTS.md, resolved value) and, by the same rule, about 6.3 L for 4.9 kg (computed here: 4.9 / 0.80 × 1.03). The packaging study (cadasm/g2/REPORT_G2_PACKAGING.md, 2026-12-22) sizes the tank at **6.87 L usable** (geometric annulus 8.48 L, less 0.43 L of boards, 0.39 L dorsal cells and 0.27 L nose-gear pocket, times 0.93 usable); the 5.0 kg basis with layout L therefore needs 6.87 L, and the 4.9 kg booking leaves about 0.5 L of slack, which is not claimed here. The frozen master skin holds only 4.7 L between x 0.08 and 1.28 m even with zero walls, because the P550 duct is small and the 5.5 mm shell bump and the swell are gone, so the skin must grow: an optimised 3 to 15 mm, **uniform equivalent 8.1 mm (0.32 in)** with the engine at its master station and the fuselage lengthened to 2.57 m (about 2 mm of growth per litre, REV_G2F_PREP.md). The tank wall assumed is 2.0 mm outer (0.5 mm skin, 0.25 mm TPU bladder, 1.25 mm clearance), 0.6 mm duct and 0.5 mm inner wall (both ASSUMED); at 3 mm wall the annulus alone is 4.74 L, at 2 mm wall plus a 1.6 to 2.1 mm bump it reaches 6.9 to 7.3 L. A 4.9 kg tank needs about 0.1 L less than 5.0 kg, worth roughly 0.3 mm of growth by the same exchange rate (computed here). The CG moves 0.7 mm forward with the shell growth and tail (0.07 kg) and the nose-wheel load fraction is 17 %. The secondary option (engine 0.07 m forward, 2.50 m body) needs 10.4 mm equivalent and moves the CG 24.8 mm forward.

::fig pf:cadasm/g2/figs/fig1_profile.png | Rev G.2 fuselage profile: frozen master skin against the grown skin that holds the 6.87 L tank (cad study, 2026-12-22). | Source: cadasm/g2/figs/fig1_profile.png (REPORT_G2_PACKAGING.md, draft PR #96; fit study, not a drawing)
::fig pf:cadasm/g2/figs/fig5_growth.png | Shell growth over the frozen master skin against station for the long and forward variants. | Source: cadasm/g2/figs/fig5_growth.png (REPORT_G2_PACKAGING.md, draft PR #96)
::fig pf:cadasm/g2/figs/fig2_sections.png | Radial stack at selected stations: duct, tank annulus, boards, cells and skin. | Source: cadasm/g2/figs/fig2_sections.png (REPORT_G2_PACKAGING.md, draft PR #96)

**Reheat bay thermal load.** Module wall peak with a 20 s burn at 2000 K is 1,314 K in the hot case against the 1,400 K limit (REPORT_ABM_R3.md R3.5); the insulation stack is 4 mm ceramic fibre inside plus 2 mm aerogel outside with the cold face below 450 K for 15 s (outer surface about 705 K, hot case 787 K for fibre alone), carried by a 0.15 kg proposed firewall P06 (booked 0.228 kg) whose loads the CAD thread has not yet supplied. At rc7 and rc8 the aft metal skin outside the shield is estimated at about 300 K in flight (shield outer face 705 K, 5 mm gap; hand screen, REV_G2_RC7.md), and bare petals at 1,500 K 3 mm from the skin give about 590 K quasi-steady; the post-burn ground soak at the nozzle is why the last 0.12 m is IN625. The blanketed outer radius of 75.2 mm sits 0.4 mm inside the 75.6 mm skin on the flat, which is why a build-up of insulation or a shrinking 5 mm gap costs radius directly (section 6.0).

**Source conflicts on fuel.** Fuel load {{g2c.tank}} booked at rc7 and rc8 (rc2c 4.9 kg, rc4 4.95 kg, rc5 4.75 kg, rc6 5.15 kg, all history) against 4.8 kg (MASS_LIST_G2.md lever, six-DOF P50 plus reserve) and 5.0 kg (provisional); mission fuel 4.26 to 4.41 kg total six-DOF burn at k 1.22 (20 s limit) against 3.46 kg to the end of the dash at k 1.23 in the 15 s-limit run of the 11:30Z note in REV_G2F_PREP.md (a different quantity: to end of dash, not whole mission); tank volume need 6.44 L (5.0 kg) against 6.87 L (with layout L) against 7.08 L (G.1, 5.5 kg) against 4.74 L supply at 3 mm wall. The booked number follows REV_G2_RC7.md and REV_G2_RC8_GEAR.md (unchanged); tank volume need for 4.90 kg is 6.1 L in the rc8 file and about 6.3 L here; the others are the sources of the conflict and are kept in the text above.

## 15.1 Theory: fuel flow, reheat fuel, mission fuel and tank volume

Fuel flow is thrust times thrust-specific fuel consumption, or air flow times the fuel-air ratio of section 6.2:

$$ \dot m_f = \mathrm{TSFC}\cdot F = f\,\dot m_a, \qquad m_f = \int_0^{t_f}\dot m_f\,dt $$

The P550 deck (section 6) scales the P1000 deck by 0.5, and the idle flow is 3.65 g/s at sea level (ASSUMED in <code>customengine/decks/README.md</code>; the invention thread quotes a JetCat P550 data-sheet idle of 300 mL/min, hand-typed from REPORT_P550_ROUND3.md). A turbojet holds rpm at idle, so the idle flow falls with the face pressure and the square root of temperature:

$$ \dot m_{f,idle}(h) \approx \dot m_{f,idle,SL}\;\frac{\delta_{t2}}{\sqrt{\theta_{t2}}} $$

(scaling assumed, to be measured at 0.4 bar on the bench; the invention thread tests a factor of 0.6 of the sea-level idle flow at altitude). **Reheat fuel** follows the burner energy balance of section 6.4: with the core flow of {{j:ceng:customengine/out/p550.json#geo.9000.md|x|2}} kg/s, an equivalence ratio of about 0.89 at 2000 K and a burner efficiency of 0.8 the model gives {{j:ceng:customengine/out/p550.json#fuel.mf_ab_g_s|x|1}} g/s ({{j:ceng:customengine/out/p550.json#geo.9000.sfc_wet|x|3}} kg/N/h of wet SFC), so the reheat roughly doubles the instantaneous fuel burn for the 13 to 18 s it is lit. A reheat of 2100 K raises the flow to about 23.5 g/s (customengine G.0 follow-up).

Tank volume. The liquid to be carried is the fuel plus premixed oil (3 to 5 % per the 2024 JetCat table [@JetCat2024], mass carried in the same tank), and the tank needs ullage for thermal expansion and for the bladder:

$$ V_{tank} = \frac{m_f\,(1+x_{oil})}{\rho_f\,(1-u)}, \qquad \rho_f \approx 0.80\ \mathrm{kg/L}, \quad u \approx 0.03 $$

The volume the airframe can supply is the annular space between the duct (outer diameter D<sub>d</sub>) and the skin (inner diameter D<sub>s</sub>) over the usable length L, less the bag wall and the shell on each side:

$$ V_{ann} \approx \frac{\pi}{4}\left[(D_s-2t_w)^2 - D_d^2\right] L\,\eta_{pack} $$

The squared wall term is why the usable volume is so sensitive to wall thickness: a few millimetres of bag and shell take a large share of the gap (the avionics pod also shares it, section 14). The P550 casing diameter is 0.1786 m (REV_G0.md), smaller than the P1000's, and the closure below says the net effect does not give the volume.

## 15.2 Mission fuel for the P550 (invention point-mass model, Rev G.1 basis; G.2 six-DOF fuel in 15.0)

Two mission models disagree. The invention thread's point-mass model (energy-height climb, 8 km, Mach 1.05, 10 s dash, 40 s ground idle, 132 s idle descent) burns {{j:inv:invention/p550/out/fuel_levers.json#baseline.burn|x|2}} kg:

| Phase (invention fuel_levers.json, REPORT_P550_ROUND3.md) | Burn, kg | Time, s |
|---|---:|---:|
| Ground idle | {{j:inv:invention/p550/out/fuel_levers.json#baseline.seg.ground|x|2}} | {{j:inv:invention/p550/out/fuel_levers.json#baseline.t.ground|x|0}} |
| Take-off roll | {{j:inv:invention/p550/out/fuel_levers.json#baseline.seg.roll|x|2}} | {{j:inv:invention/p550/out/fuel_levers.json#baseline.t.roll|x|0}} |
| Climb to 8 km | {{j:inv:invention/p550/out/fuel_levers.json#baseline.seg.climb|x|2}} | {{j:inv:invention/p550/out/fuel_levers.json#baseline.t.climb|x|0}} |
| Accelerate, reheat from Mach 0.975 | {{j:inv:invention/p550/out/fuel_levers.json#baseline.seg.accel|x|2}} | {{j:inv:invention/p550/out/fuel_levers.json#baseline.t.accel|x|0}} |
| Dash, 10 s | {{j:inv:invention/p550/out/fuel_levers.json#baseline.seg.dash|x|2}} | {{j:inv:invention/p550/out/fuel_levers.json#baseline.t.dash|x|0}} |
| Decelerate | {{j:inv:invention/p550/out/fuel_levers.json#baseline.seg.decel|x|2}} | {{j:inv:invention/p550/out/fuel_levers.json#baseline.t.decel|x|0}} |
| Idle descent | {{j:inv:invention/p550/out/fuel_levers.json#baseline.seg.descent|x|2}} | {{j:inv:invention/p550/out/fuel_levers.json#baseline.t.descent|x|0}} |

::gen p550.fuel_phases | Left: point-mass burn by phase (bars) and cumulative burn (line) against the 5.5 kg tank, with the fuel the six-DOF racetrack has burned before the dash starts. Right: MTOW against fuel load, Rev G.1 and Rev F.2. | inv:invention/p550/out/fuel_levers.json; analysis/revG1_mc_sens.json; analysis/revF2_mc_sens.json

The six-DOF racetrack (section 16) uses {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.burn|kg|2}}, the whole tank, with the dash starting after {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.marks.accel.t|x|0}} s of climb. The invention thread reads the gap of about 1.7 kg as unreconciled: the climb guidance, the idle return and the tolerance of the flow model. It adds a six-DOF gap factor (× 1.0 to 1.3), a close-in climbing racetrack (+0.15 to 0.55 kg), reserve and unusable fuel (0.32 kg) and ends at a tank of 4.5 kg at 8 km and 5.1 kg at 9 km (hand-typed from REPORT_P550_VEHICLE.md). **Levers** (invention round 3):

| Lever | Saving, kg | Status |
|---|---:|---|
| Start at threshold, ground idle 40 to 10 s | {{j:inv:invention/p550/out/fuel_levers.json#ground idle 40 -> 10 s (tow/start at threshold).saving|x|2}} | book; rule reading not verified with Boom |
| Dash 10 to 8 s (5 s hold plus 3 s margin) | {{j:inv:invention/p550/out/fuel_levers.json#dash 10 -> 8 s (5 s hold + 3 s).saving|x|2}} | book |
| Landing reserve 60 to 30 s of idle | {{j:inv:invention/p550/out/fuel_levers.json#reserve.saving|x|2}} | book if the owner accepts |
| Idle flow at altitude × 0.6 | {{j:inv:invention/p550/out/fuel_levers.json#idle fuel x0.6 (altitude idle 1.4-2.4 g/s).saving|x|2}} | rig must measure idle at 0.4 bar |
| Energy-height climb (slow climb, accelerate at 8 km) | about 0.42 ideal, 0.30 booked | six-DOF must fly the schedule |
| Shutdown at 8 km, relight at 6 km | {{j:inv:invention/p550/out/fuel_levers.json#shutdown_8to6km.saving|x|2}} | rejected (relight risk for 50 g) |
| 8 km instead of 9 km | 0.3 | book once the six-DOF reconciles |

The mass consequence is direct (analysis/revG1_mc_sens.json, MTOW with the fuel load changed and nothing else; the Rev F.2 row for comparison):

| Fuel load | 4.5 kg | 5.0 kg | 5.4 kg | 5.9 kg |
|---|---:|---:|---:|---:|
| MTOW, Rev G.1 | {{j:base:analysis/revG1_mc_sens.json#fuel_cases.0.mtow_kg|kg|2}} | {{j:base:analysis/revG1_mc_sens.json#fuel_cases.1.mtow_kg|kg|2}} | {{j:base:analysis/revG1_mc_sens.json#fuel_cases.2.mtow_kg|kg|2}} | {{j:base:analysis/revG1_mc_sens.json#fuel_cases.3.mtow_kg|kg|2}} |
| MTOW, Rev F.2 reference | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.0.mtow_kg|kg|2}} | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.1.mtow_kg|kg|2}} | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.2.mtow_kg|kg|2}} | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.3.mtow_kg|kg|2}} |

The customengine reheat-budget study sets the tank against the reheat duty (its own bill, section 6.9): a 20 s reheat is a {{j:ceng:customengine/out/p550.json#alloc.20 s reheat.tank|kg|2}} tank, 45 s is {{j:ceng:customengine/out/p550.json#alloc.45 s reheat.tank|kg|2}}, and two dashes in one flight (90 s) need {{j:ceng:customengine/out/p550.json#alloc.90 s (two dashes in one flight)+ relight + ECU.tank|kg|2}}. The rule needs two reciprocal supersonic flights on one day with refuel and minor repair allowed between them (hand-typed from REPORT_P550_PRELIM.md section 1), so the tank is sized for one dash per flight and the refuel is a ground operation.

**The tank is the biggest mass lever.** The Rev G.1 joint probability (section 12.5, basis F) rises from {{gj.bill.mid}} (booked bill, mid Reynolds) to {{gj.tank50.mid}} with a 5.0 kg tank and {{gj.tank45.mid}} with 4.5 kg, the mass shifts being {{gj.tank50.shift}} and {{gj.tank45.shift}}. A fuel number 1 kg lower than the six-DOF's is worth more than any structural lever, so the mission fuel reconciliation on the 8 km profile is the single most valuable analysis item.

## 15.3 Tank volume closure (Rev G.1 closure, 5.5 kg; G.2 volume in 15.0)

::gen p550.tank | Rev G.1 annulus volume at 0, 3 and 6 mm wall against the volume needed for the booked fuel. | analysis/revG1_closure.json

The closure (<code>analysis/revG1_closure.json</code>) needs {{j:base:analysis/revG1_closure.json#volume.required_L|x|2}} L for {{fuel.tank}} without ullage ({{j:base:analysis/revG1_closure.json#volume.required_L_with_3pct_ullage|x|2}} L with 3 % ullage) and finds the annulus holds {{j:base:analysis/revG1_closure.json#volume.annulus_L_wall_0mm|x|1}} L with no wall, {{j:base:analysis/revG1_closure.json#volume.annulus_L_wall_3mm|x|2}} L at 3 mm and {{j:base:analysis/revG1_closure.json#volume.annulus_L_wall_6mm|x|1}} L at 6 mm. REV_G1.md therefore books the tank at 5.5 kg with the note that it closes only with a shell bump of about 3.7 mm or the +24 mm swell (item GP1, not in the params file). The invention thread costs a 30 mm radial swell at +0.8 to 1.7 % chain drag and suggests a localised bulge in the 0.081 to 0.108 m radius zone, or moving the avionics to the engine bay, instead. Comparison, Rev F.2: the F.2 annulus holds {{j:base:analysis/revF2_closure.json#volume.annulus_L_wall_3mm|x|1}} L at 3 mm against a need of {{j:base:analysis/revF2_closure.json#volume.required_L_with_3pct_ullage|x|2}} L, and the PR #82 propulsion thread (F.1 fuselage, engine face at 1.45 m) puts it at {{j:prop:propulsion/weight/out/weight.json#tank.inputs.annulus_0.3_to_1.3_wall3mm_L|x|1}} L. Its options on that fuselage (hand-typed from the PR #82 markdown): a +2 mm shell bump gives 5.43 L, +4 mm 6.71 L, +6 mm 8.01 L; a wing tank adds only about 0.9 kg and a longer fuselage almost nothing.

::open Source conflict on tank volume. Rev G.1 closure: {{j:base:analysis/revG1_closure.json#volume.annulus_L_wall_3mm|x|2}} L at 3 mm against the figure quoted in REV_G1.md for the same case; PR #82 on the F.1 fuselage: {{j:prop:propulsion/weight/out/weight.json#tank.inputs.annulus_0.3_to_1.3_wall3mm_L|x|1}} L. The geometry behind each differs (annulus length, duct diameter with the P550 casing). CAD must say which is current, with the avionics pod volume taken out of the annulus.
::open Conflict, fuel: 5.5 kg booked (REV_G1.md; six-DOF 07:45Z: 5.0 kg burned to Mach 1.05 at 9 km), 4.5 to 5.1 kg (invention), a point-mass burn of {{j:inv:invention/p550/out/fuel_levers.json#baseline.burn|x|2}} kg, 5.0 to 5.5 kg flown in the six-DOF with no landing (section 16). The bill carries the six-DOF value; a reconciliation on the 8 km profile is not done.
::open Fuel density and the oil premix (3 to 5 %, and whether the vendor flow figures include the oil), the P550 idle flow at 0.4 bar and the reheat pump supply need vendor confirmation or bench measurement (gate A, section 6.9).

## 15.4 Centre of gravity with burn-off

The fuel is a movable mass. If the fuel centroid is at x<sub>f</sub> and the full-fuel CG at x<sub>cg,0</sub> with mass m<sub>0</sub>, then after burning Δm the CG is

$$ x_{cg} = \frac{m_0 x_{cg,0} - \Delta m\,x_f}{m_0-\Delta m}, \qquad \Delta x_{cg} = \frac{\Delta m\,(x_{cg,0}-x_f)}{m_0-\Delta m} $$

so the CG moves aft if the fuel is forward of the CG, and the landing static margin is set by the empty-fuel CG. The Rev G.1 closure file's baseline row (labelled Rev E.1 geometry, so the geometry is not yet the G one) gives {{j:base:analysis/revG1_closure.json#results.0.x_cg_full|m|3}} at full fuel and {{j:base:analysis/revG1_closure.json#results.0.x_cg_dash|m|3}} at the dash. The Rev G.0 definition has the wing leading edge at 1.6745 m with a landing static margin of +0.03 at 15 % fuel and a dash margin of +66 to 75 % (REV_G0.md); the six-DOF vehicle file (Rev G.0 bill) moves the CG from {{j:sixdof:sixdof/vehicle_db_G.json#mass.0.x_cg|m|3}} with no fuel to {{j:sixdof:sixdof/vehicle_db_G.json#mass.6.x_cg|m|3}} full. The stability with the 5.5 kg tank at the CG limits has not been flown (REV_G0.md disputes), and the SAS design depends on it (section 8).

## 15.5 Aerodynamic heating at 8 to 9 km

Skin temperature in supersonic flight follows from the adiabatic-wall (recovery) temperature

$$ T_{aw} = T_0\left(1+r\,\frac{\gamma-1}{2}M^2\right), \qquad r \approx \mathrm{Pr}^{1/3}\approx 0.89\ \text{(turbulent)} $$

[@AnderECS; @Schlichting]. At 8 and 9 km the ambient air is much colder than at the Rev F.2 altitude of 3 to 4 km (the figure below uses ISA [@USStdAtm1976]), so the recovery temperature at Mach 1.05 is a few degrees Celsius at 8 and 9 km against about 45 to 53 °C for the Rev F.2 dash at 3 to 4 km (derived from ISA and the relation above, read from the figure, not from a workstream file). The 40 °C rating of the video unit [@DJIO4] is therefore not limiting from aerodynamic heating at the dash; the sea-level ground run and the hot engine bay are the heat questions. Real skin temperatures are lower than T<sub>aw</sub> because the skin conducts and radiates and the flight is short.

::gen p550.skin | Left: recovery temperature against Mach at 0, 4, 8 and 9 km (ISA) with the avionics 40 °C rating. Right: reheat liner wall temperature against time for a bare 0.8 mm liner and a film-cooled 0.5 mm liner. | ISA; ceng:customengine/out/p550.json (liner)

## 15.6 The reheat bay

The thermal problem is inside, not outside. The reheat module sits in the aft fuselage with 2000 K gas at a burner pressure of about 1.0 to 1.3 bar. The film-cooled 0.5 mm liner of the booked M6 module reaches {{j:ceng:customengine/out/p550.json#liner.0.5 mm + film.T20|x|0}} K at 20 s against the Inconel 625 limit of 1250 K, and a bare 0.8 mm liner {{j:ceng:customengine/out/p550.json#liner.0.8 mm no film.T20|x|0}} K (section 6.10), with the heat-flux model ASSUMED (h = 213 W/m²K, gas emissivity 0.2, film effectiveness 0.4). The insulation and heat shield booked at the module are the 0.25 kg blanket and aft heat shield of the customengine bottom-up list and, in the Rev G.1 conditional rows (hand-typed from REV_G1.md, not in params), a titanium wing-root spar frame at the hot module (+0.08 kg) and a 2 mm aerogel layer (+0.09 kg). The burn timer cut-off at 25 s (for the conditional 0.6 mm liner lever) and the burn-through thermocouple are the thermal safety layer. Heat to the fuel bag is a separate path: the bag wall and the net gap to the duct are part of the tank design, and the fuel temperature and vapour pressure at the dash (the engine relief valve is set at 0.4 bar tank pressure per the JetCat data) are not analysed.

Comparison, Rev F.2: the P1000 dash-only reheat option with a ceramic hot face had a modelled outer titanium skin at {{j:prop:propulsion/reheat/out/thermal.json#with_ceramic.hist.20.skin|x|0}} K at 20 s with the 3 mm ceramic board and the IN625 shell at {{j:prop:propulsion/reheat/out/thermal.json#with_ceramic.hist.20.IN625|x|0}} K (PR #82). The P550 module replaces the ceramic board with film cooling and a thin shell because the weight does not allow the board.

::fig prop:propulsion/reheat/figs/fig_r2_thermal.png | [Rev F.2 reference] Liner wall transient for ceramic and bare shells (P1000 dash-only option, PR #82). | propulsion/reheat (PR #82)

::open Awaiting CFD, CAD and a transient thermal run on the Rev G geometry. The reheat-bay temperatures are a lumped-wall model, not a CAD-based run; the Rev E thermal chapters attached below are flagged stale.
