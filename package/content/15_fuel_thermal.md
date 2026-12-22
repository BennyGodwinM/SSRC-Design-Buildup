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
::key Tank fuel in the Rev G.1 bill | {{fuel.tank}}
::key Tank fuel in the Rev F.2 bill (comparison) | {{f2.fuel.tank}}
::key Volume needed for the bill fuel with 3 % ullage, Rev G.1 closure | {{j:base:analysis/revG1_closure.json#volume.required_L_with_3pct_ullage|x|2}} L
::key Annulus volume at 3 mm wall, Rev G.1 closure | {{j:base:analysis/revG1_closure.json#volume.annulus_L_wall_3mm|x|2}} L
::key Reheat fuel flow at 9 km (model) | {{j:ceng:customengine/out/p550.json#fuel.mf_ab_g_s|x|1}} g/s
::status The Rev G.1 bill carries {{fuel.tank}} of fuel for one dash, and the tank does not fit: the closure study needs {{j:base:analysis/revG1_closure.json#volume.required_L_with_3pct_ullage|x|2}} L and the annulus between duct and skin holds {{j:base:analysis/revG1_closure.json#volume.annulus_L_wall_3mm|x|2}} L at a 3 mm wall, so it closes only with a shell bump of about 3.7 mm or a 24 mm swell (hand-typed from REV_G1.md; not in params). The mission fuel is itself disputed: the invention thread's point-mass mission burns {{j:inv:invention/p550/out/fuel_levers.json#baseline.burn|x|2}} kg, while the six-DOF racetrack flies the whole 5.5 kg tank and is not landed (section 16). The reheat adds a second fuel circuit with its own pump: {{j:ceng:customengine/out/p550.json#fuel.flow_L_min|x|1}} L/min for the reheat flow, about {{j:ceng:customengine/out/p550.json#fuel.flow_20s_kg|x|2}} kg for 20 s. Each 0.5 kg of fuel is 0.5 kg of MTOW on an aircraft whose margin after growth is {{mass.margin}}.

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

## 15.2 Mission fuel for the P550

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

## 15.3 Tank volume closure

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
