"""Data for the Rev E flight-test and Boom-compliance plan.
Single source for the HTML, XLSX and Markdown outputs (build.py).
Tags: [derived] = our own arithmetic, [assumed] = engineering judgement, [src] = cited source.
"""
DATE = "2026-12-18"
SRC = {
 "R1": ("Boom Supersonic, Boom Prize rules (Sec. 2, 3.1-3.8, 4, 7, 8)", "https://boomsupersonic.com/prize"),
 "R2": ("DroneXL, Boom Prize fine print, 2026-07-18", "https://dronexl.co/2026/07/18/boom-prize-first-amateur-supersonic-rc-airplane/"),
 "R3": ("14 CFR 91.817, Civil aircraft sonic boom (LII)", "https://www.law.cornell.edu/cfr/text/14/91.817"),
 "R4": ("14 CFR 91.818, Special flight authorization to exceed Mach 1 (LII)", "https://www.law.cornell.edu/cfr/text/14/91.818"),
 "R5": ("FAA, Special Flight Authorization to operate at supersonic speeds", "https://www.faa.gov/about/office_org/headquarters_offices/apl/aee/env_policy/sfa_supersonic"),
 "R6": ("FAA NPRM, Enabling Supersonic Overland Flight, Docket FAA-2026-6935 (0.11 psf interim limit)", "https://www.faa.gov/newsroom/ARM-260115-001_Supersonic_NPRM_06-10-26.pdf"),
 "R7": ("49 U.S.C. 44809, Exception for limited recreational operations of UAS", "https://www.law.cornell.edu/uscode/text/49/44809"),
 "R8": ("FAA, Recreational flyers (400 ft, VLOS, CBO, registration, Remote ID)", "https://www.faa.gov/uas/recreational_fliers"),
 "R9": ("Whitham, G.B., The flow pattern of a supersonic projectile, Comm. Pure Appl. Math. 5(3), 1952", ""),
 "R10": ("SSRC-1 Rev E handoff, analysis/revE_perf.json, revE_mc.json, revE_sas_sim.json", "docs/HANDOFF.md"),
 "R11": ("SSRC-1 thrust-rig test plan", "docs/thrust_rig_test_plan.md"),
 "R12": ("Boom Prize research note (PR #2)", "docs/research/boom-prize-requirements-and-references.md"),
}

# status: MET, AT RISK, OPEN, GAP
COMPLIANCE = [
 ("E1","Sec. 2","Every team member is a U.S. person (citizen, LPR or asylee); no corporate entities.","Team fact, not a design item.","I","OPEN","Benny to confirm each member; keep a roster.","R1"),
 ("E2","Sec. 2","Funding from personal money or private donations only. No VC, corporate, institutional or government money. Airspace or export-control partnerships do not count as sponsorship.","Not assessed.","I","OPEN","Keep a ledger of funding sources; check any range-access agreement against the sponsorship wording.","R1"),
 ("E3","Sec. 2","Majority of the airframe built by the team. Commercial engines, servos and avionics are excluded from the count.","Airframe is original (3-D print, composite, CNC). Engine, servos, avionics bought.","I","MET (design)","Keep a build log with photos and part-origin list.","R1"),
 ("E4","Sec. 2","No complete kits or derivatives of target drones or missiles.","Original canard-delta design.","I","MET","None.","R1"),
 ("E5","Sec. 2","Team registers with Boom (free) before attempting.","Not done. Decision reserved for Benny (standing order: do not contact Boom).","I","OPEN","Benny decides when to register.","R1"),
 ("A1","3.1","Fixed wing, MTOW <= 25 kg (55 lb) including fuel and landing gear.","24.60 kg (54.2 lb). Cap used is 24.9 kg (54.9 lb). Margin 0.30 kg (0.66 lb, 1.2 %).","T","AT RISK","Margin is thinner than the unbudgeted items (M&V payload, heat shield, hot tailpipe, extra GNSS). Weigh on a certified scale at full fuel before every flight; hold a mass-growth register.","R10"),
 ("A2","3.1","Same airframe flies both flights and lands both times.","Design intent. Fin flutter ratio 1.30, wing 2.55 (screen only). Thermal cycle twice in one day.","I, T","AT RISK","Post-flight inspection card (T-card G4). Flutter margin must be demonstrated in flight, Sec. 7.","R10"),
 ("A3","3.1","Only fuel may be shed. Nothing jettisoned or separated. No expendable vehicle.","Baseline launch Option B (belly skid + ground cradle) is 'stay on ground'. Boom has not confirmed it. Parachute is in the mass budget (0.4 kg) as an emergency device only.","I","OPEN","Do not rely on Option B for a prize attempt. Keep a wheeled-gear fallback (Option A, 1.6 kg vs 0.35 kg, +1.25 kg) as a compliance-safe path; this does not fit the 0.30 kg margin without other cuts. Decision for Benny. Parachute deployment must not count as a flight; use only as range termination.","R10"),
 ("P1","3.2","Air-breathing propulsion only. No rocket, oxidizer, stored high-pressure gas or steam. Liquid fuel or gaseous hydrogen.","Single P1000-class turbojet on kerosene. No reheat in Rev E.","I","MET (design)","Check the engine's start system. A propane or other gas start system could be read as 'stored gas'. Use an electric or kerosene start variant, or keep start gas ground-side.","R1"),
 ("C1","3.3","Remote human pilot in real time with continuous command and immediate abort. Autopilot and stability augmentation allowed.","SAS is mandatory (dash static margin about -4 %). Pilot command path and abort not yet specified.","D","AT RISK","Dual-link telemetry (primary long-range link plus independent backup), pilot-commanded abort (throttle cut plus recover mode), link-loss action. Demonstrate abort authority in every flight card.","R10"),
 ("F1","3.4","True Mach >= 1.0 for >= 5 continuous seconds on each of two flights. Protocol nominally 1.02 indicated; Mach must exceed 1.0 net of uncertainty.","Design point M1.1. T/D 1.06 / 1.10 / 1.15 at 3 / 4 / 5 km (M1.1). Monte-Carlo P(M>1.02 for 5 s) = 0.575 / 0.675 / 0.775 at 3 / 4 / 5 km. Both flights, if independent: 0.33 / 0.46 / 0.60 [derived]. Real flights are correlated (same airframe, same engine), so the true value lies between these and the single-flight value.","A, T","AT RISK","Fly the highest allowed altitude. Thrust rig first (EGT 842 C model vs 750 C limit). Close pitch-model uncertainty (CFD alpha=3 deg showed neutral point 0.32 m forward of the model).","R10"),
 ("F2","3.4","From first exceeding M0.8 until the end of the supersonic segment: no more than 10 m below the highest altitude reached, no net loss. Acceleration from thrust in level or climbing flight. Dives disqualify.","Altitude-hold autopilot assumed in simulation. Transonic static-port error corrupts barometric altitude.","T","AT RISK","Use GNSS/INS altitude as the primary reference (barometric as a cross-check). Command a shallow climb (0.5 to 1 deg) through the transonic phase so the 10 m window is not the limiting case. Log at >= 50 Hz.","R1"),
 ("F3","3.5","The two supersonic segments flown on headings 180 +/- 10 deg apart.","No range chosen yet.","D","OPEN","Straight track length and turn radius set the range box (Sec. 2.4). Plan a straight track of 12 to 16 km.","R1"),
 ("F4","3.6","Controlled landing in the designated area; refly the same day. Refuel, recharge and minor repairs allowed. Replacing wing or primary wing structure, fuselage, empennage, engine or flight computer not allowed. Judges inspect between flights.","Turnaround not planned.","D","OPEN","Turnaround card G6 (target <= 2 h). Landing speed about 80 kt (41 m/s) at full-fuel mass with CLmax 0.9 [assumed]; runway and arrestment design pending.","R1"),
 ("F5","3.8","Two qualifying flights between local sunrise and sunset of one day, witnessed in person.","Not scheduled.","D","OPEN","Schedule with 3 h of spare daylight and weather limits (Sec. 7.4). Boom requires >= 30 days' notice for date and venue.","R1"),
 ("V1","3.7","Calibrated pitot-static air data or GNSS plus atmospheric data. Raw data and analysis go to the panel after each flight.","Avionics not yet specified in the parameter file (1.1 kg budget).","A, T","OPEN","M&V plan, Sec. 8: two independent air-data chains, GNSS ground-speed with reciprocal-leg wind cancellation, atmospheric sounding.","R1"),
 ("S1","3.8, 7","Before approval, show regulatory compliance and due care for personnel and range. Entrant bears sole responsibility for safety and legal compliance.","See Sec. 2: no authorization path identified yet that allows supersonic flight at 13,000 to 16,000 ft AGL.","A","GAP","Largest unresolved item. Legal and FAA engagement needed (Sec. 2.3).","R1"),
]

AIRSPACE = [
 ("14 CFR 91.817(a)","No person may operate a civil aircraft in the U.S. at true Mach > 1 except under an authorization issued under 91.818.","Applies to civil unmanned aircraft on our reading (14 CFR 1.1 defines aircraft broadly). Legal confirmation needed.","R3"),
 ("14 CFR 91.818","Special flight authorization (SFA) to exceed Mach 1. Issuing one is a federal action needing NEPA review (FAA Order 1050.1G). The FAA page lists only aircraft companies (Boom XB-1, Hermeus). Lead time is not stated.","No known individual or RC precedent. NEPA review of a one-day, 55 lb test is a large burden; ask whether a categorical exclusion exists.","R4, R5"),
 ("FAA NPRM FAA-2026-6935 (2026)","Would repeal the 91.817 ban and allow supersonic flight if boom overpressure at the surface <= 0.11 psf with an FAA finding. SFAs under 91.818 stay for test operations in controlled areas.","Our boom estimate (Sec. 3) is 10 to 20 times that limit, so the NPRM route does not help. Treat as background; the SFA remains the path.","R6"),
 ("49 U.S.C. 44809 (recreational)","Recreational flight needs a CBO's safety guidelines, visual line of sight, Class G flight at <= 400 ft AGL, registration, knowledge test. Aircraft of 55 lb or more additionally need CBO-approved standards and a designated fixed site (c)(3).","Rev E (54.2 lb) is below 55 lb, but a 4 to 5 km altitude is far above 400 ft and at speed the aircraft is not visible. A prize attempt is a competition for a cash prize; whether it is 'strictly recreational' is a legal question. Do not assume the exception applies.","R7, R8"),
 ("14 CFR Part 107 (small UAS)","Default for sub-55 lb non-recreational operations: 400 ft AGL, VLOS, a ground-speed limit (about 87 kt), registration, Remote ID.","Each of altitude, VLOS and speed needs a waiver. Waivers for supersonic speed have no precedent. [verify the waivable-section list with the FAA before relying on it]","R8"),
 ("Special-use airspace","Operating inside a restricted area, warning area or military range (e.g. R-2515 at Edwards, White Sands, Spaceport America) puts airspace control with the range owner, who may issue its own authorization.","Most credible path: a range owner who hosts the flight, plus an SFA for the boom. Candidates from search listings only (Mojave/Edwards, Spaceport America, White Sands); none verified for UAS use. A civil operation may still require 91.818.","R5"),
]

BOOM_EST = {  # filled by build.py (computed), documented here
 "assumptions": [
  "Volume-equivalent Sears-Haack body, L = 2.8 m, R = 0.11 m (Rev E maximum fuselage radius 0.108 m at 22 % L). Wing and canard volume neglected (adds area); lift neglected (about 3 % of body area-equivalent at M1.1, 4 km).",
  "Whitham F-function, dp/p = gamma M^2 F(y) / sqrt(2 beta r), r = altitude (nadir), ISA, no turbulence, ground reflection factor 1.9 (rigid ground).",
  "Result is an order-of-magnitude estimate only. Real bodies with inlets, wings, jet and atmospheric turbulence differ by a factor of two or more; focusing during acceleration or turns can add 2 to 5 times.",
 ],
}

# FMEA: id, function, failure mode, effect, cause, S, O, D, mitigation, test
FMEA = [
 ("F01","Engine","Flame-out at high speed","Loss of thrust at M>1, glide to land. Cannot reach landing area if far downrange.","Fuel starvation, FOD, inlet distortion, shock-induced unstart","9","4","5","Fuel header tank and unported pickup in 2 g pull; inlet CFD; relight logic; bounded track so a glide always reaches the range","Bench B6/B7 [R11]; G3; envelope ladder"),
 ("F02","Engine","Over-temperature (EGT) at 100 % ram thrust","Turbine damage or fire; thrust loss","Model EGT 842 C vs 750 C datasheet limit [R10]","9","6","4","Thrust rig with ram plenum before purchase of flight spares; EGT limiter in ECU; run time limit at max","Rig B2 to B5 [R11]"),
 ("F03","Engine","Surge or stall in ram inlet","Thrust loss, possible flame-out","Normal-shock inlet recovery 0.993 assumed (unverified), distortion","8","5","5","Rig Phase C; flight at slow Mach steps with dynamic p sensor on engine face","Rig C; envelope steps M0.9 to 1.05"),
 ("F04","Engine","Fire in bay","Loss of aircraft","Fuel leak near hot casing; 8 mm shell clearance","10","3","4","Firewall, fire detection, fuel-line sleeves, heat shield; bay thermocouples","G1 static runs; G2 bay thermal"),
 ("F05","Fuel","Fuel exhaustion before landing","Deadstick landing at high wing loading","Fuel-flow error, leaks, headwind, aborted run","8","4","3","Fuel-flow totalizer plus tank level, hard 'return' threshold at 25 % fuel","G3 fuel-system test"),
 ("F06","Structure","Fin flutter","Loss of control or fin","Flutter ratio 1.30 on screen (NACA TN 4197 with 0.8 knock-down) is thin; not validated","10","3","6","Ground vibration test; flutter flight test with excitation and damping trend; limit dive speed 15 % below flutter","G5 GVT; F-ladder flutter points"),
 ("F07","Structure","Wing or canard flutter or buckling of 0.55 mm skin","Loss of aircraft","MR7 thin skin; wing buckling check open","10","3","6","Skin buckling analysis, coupon test, static load test to 1.5 x limit; wing flutter GVT","G5 load test; GVT"),
 ("F08","Structure","Control-surface flutter / servo freeplay","Divergent oscillation","Hinge and linkage slop, servo bandwidth","9","4","5","Freeplay limit < 0.1 deg at surface, mass balance, stiff linkages, servo >= 100 to 150 rad/s [R10]","G5 freeplay and bode test"),
 ("F09","Structure","Inlet or duct collapse / shell delamination at thermal soak","Engine ingestion, flame-out","8 mm shell near hot engine","8","3","5","High-temp resin, thermal cycling coupon, post-flight tap test","G2; G4"),
 ("F10","Flight controls","SAS failure (sensor or compute)","Unstable pitch (dash SM about -4 %) leads to departure in under 1 s","Single IMU, software fault, power dip","10","3","4","Dual IMUs, triple-redundant voting or at least two plus watchdog, independent power, hardware fail-safe to surface neutral","G7 HIL; fault-injection"),
 ("F11","Flight controls","Servo rate saturation at M1.1","SAS loses authority","Short-period ~50 rad/s [R10]","9","4","5","Servo selection on bandwidth, rate-limit tests under hinge load","G5; HIL"),
 ("F12","Flight controls","Pitch-model error (CFD vs VLM neutral point 0.32 m)","Unstable or over-stable at M1.0 to 1.1","Single-point CFD calibration, Euler only","9","5","6","CG-forward first flights, then step aft only after measured trim and short-period data","F-ladder CG steps"),
 ("F13","Link","Command link loss","Loss of control","Range up to 10+ km, shadowing, interference","9","4","4","Two links on different bands; failsafe: throttle idle, SAS wings-level, glide or parachute termination as range rules","G8 range test; F-ladder"),
 ("F14","Air data","Pitot or static blockage or error (icing, shock)","Wrong Mach, M&V invalid or SAS gains wrong","Transonic position error, heating","6","5","4","Two pitots plus GNSS speed; heated tube; calibration against GNSS reciprocal runs","G9 air-data; F-ladder"),
 ("F15","Navigation","GNSS loss or jam","Lose position and M&V","Jamming, antenna shadow at high alpha","6","3","4","Dual receivers, IMU dead reckoning, geofence on IMU","G7"),
 ("F16","Power","Avionics brown-out","Loss of control","Servo surge current, regulator","10","3","4","Dual battery, separate rails for servos, brown-out test with load","G7"),
 ("F17","Ground","Takeoff or launch failure (skid, cradle, gear)","Aircraft loss","Cradle release, gear collapse, runway length","8","4","4","Launch rehearsal at low thrust, abort decision speed, cradle load test","G10 launch"),
 ("F18","Landing","Hard landing (about 80 kt, high wing loading)","Structure damage, fire, cannot refly same day","No flaps, low-aspect delta, SM negative at 15 % fuel","8","5","4","Landing-weight CG check, SAS landing mode, long paved runway, arrestment or belly-skid pad, spare parts kit","F-ladder low-speed passes; G4"),
 ("F19","Thermal","Aerodynamic heating at M1.1","Skin temperature rise (stagnation T ~ 20 C above ambient at 4 km; modest)","Insufficient for most materials; adhesives, PETG creep","5","2","5","Bondline temperature check, no PETG near engine","G2"),
 ("F20","Safety","Boom damage or injury to third parties","Claims, range ban","Boom about 1 to 2 psf [derived]; focusing; turns","7","5","5","Remote range, exclusion ground track, no turns in supersonic phase, acceleration kept away from populated areas","Sec. 3; range survey"),
 ("F21","Safety","Debris or crash on a populated area","Injury","Out-of-control aircraft, engine uncontained failure","10","2","4","Remote range, geofenced flight termination (throttle cut plus parachute), flight-termination test","G8; G11"),
 ("F22","Mass","Weight above 25 kg at takeoff","Disqualifies the attempt","Margin 0.30 kg (1.2 %)","9","5","1","Weigh every flight, mass growth register, remove margin-consuming options","Before each flight"),
 ("F23","Operations","Turnaround not done in daylight","Lose prize attempt","Repairs, engine inspection, data upload","7","5","4","Rehearsed turnaround <= 2 h, spare engine not allowed (same engine rule), fuel and data teams","G6 rehearsal"),
 ("F24","Data","Insufficient M&V data to prove Mach","Run not credited","Single air-data chain, logger fault","8","4","3","Redundant loggers (>= 50 Hz), independent ground radar/tracker if range provides","G9; M&V plan"),
]

# risk register: id, title, category, L(1-5), C(1-5), owner, mitigation, trigger/review
RISKS = [
 ("R01","No legal path to supersonic flight at 4 to 5 km AGL (91.817, 91.818, 107, 44809)","Regulatory",4,5,"Benny, counsel","Identify a hosting range and SFA route (Sec. 2.3). Parallel: legal opinion on 'civil aircraft' and 'recreational' status.","Review before any funds committed to venue"),
 ("R02","Thrust margin at M1.1 too thin (T/D 1.06 at 3 km)","Performance",4,5,"Propulsion","Thrust rig; fly at 5 km; check installed-thrust loss and EGT.","After rig phase B"),
 ("R03","Engine EGT exceeds limit at ram conditions (842 C vs 750 C)","Propulsion",4,5,"Propulsion","Rig B2 to B5; T4 reduction if needed (costs M1.1 margin).","Rig result"),
 ("R04","Pitch stability in dash is uncertain (NP differs 0.32 m between models, SM about -4 %)","S&C",4,4,"S&C","CFD refinement and viscous/RANS check; forward-CG ladder; SAS design margins >= 6 dB.","Each CG step"),
 ("R05","Fin and wing flutter margin small (fin 1.30 screen only)","Structures",3,5,"Structures","GVT, flutter flight test with excitation, structural redesign if damping trend bad.","GVT"),
 ("R06","Mass at cap with margin 0.30 kg","Mass",4,4,"Integration","Mass-growth register; drop parachute only if range allows; skin and tailpipe weights measured.","Monthly"),
 ("R07","Launch Option B (cradle) may be ruled non-compliant (3.1 'nothing separated')","Compliance",3,4,"Benny","Treat wheeled gear as the compliance-safe fallback; Boom query is reserved for Benny's decision.","Before gear freeze"),
 ("R08","Altitude-hold window (10 m) breached at transonic or by baro error","Compliance",3,4,"S&C","GNSS/INS altitude; shallow climb command; sim to bound.","Sim rerun"),
 ("R09","Link range and pilot situational awareness at 10 km and M1.1","Operations",3,4,"Avionics","Long-range link plus telemetry HUD; dual receivers; practise on subsonic runs.","F-ladder"),
 ("R10","Range access, scheduling and cost for a 22 x 8 km box (Sec. 2.4)","Programme",4,4,"Benny","Contact hosts (Benny to approve); consider ranges with existing UAS programmes.","Gate G0"),
 ("R11","Boom and ground effects (1 to 2 psf, focusing) cause third-party complaints","Safety",3,3,"Safety","Site selection, exclusion plan, boom model with focusing check.","Site survey"),
 ("R12","Landing at about 80 kt with an unstable airframe at low fuel","Operations",3,4,"S&C","Landing mode, ballast CG forward, long runway, arrestment.","Low-speed passes"),
 ("R13","Same-day refly turnaround overruns daylight","Operations",3,3,"Operations","Turnaround drill, spares, second pit crew.","G6 drill"),
 ("R14","Boom M&V protocol not public; indicated 1.02 may not be the final criterion","Compliance",3,3,"Benny","Plan to exceed 1.05 indicated; keep raw data; no query until Benny decides.","On receipt of protocol"),
 ("R15","Inlet distortion or surge at M1.0 to 1.1","Propulsion",3,4,"Propulsion","Rig Phase C, inlet CFD, flight pressure-rake data.","Rig C"),
 ("R16","Thermal damage of the 8 mm aft shell","Structures",3,3,"Structures","Bay thermal test; heat shield mass.","G2"),
 ("R17","Insufficient flight-test budget or schedule for 25+ flights","Programme",3,4,"Benny","Budget is a variable; plan variants (Sec. 7.5).","Programme review"),
 ("R18","Single-point failure in avionics (IMU, power)","Reliability",3,5,"Avionics","Redundancy; HIL fault injection.","G7"),
]

GROUND = [
 ("G1","Static engine run in airframe","Thrust, EGT, bay and shell temperatures, fuel flow, FOD, noise","Airframe tied to a load-cell cradle on a blast pad; step to 100 %; 3 runs of 30 s; 15 m exclusion radius","Thrust within 5 % of rig value; EGT below limit - 20 K; shell bondline < resin Tg - 30 K","F02, F04, R03"),
 ("G2","Bay thermal soak","Heat shield and 8 mm shell temperature after 3 consecutive runs","Thermocouples on shell, firewall, fuel lines; repeat two flights' worth of duty cycles","No part above 80 % of its rated temperature; no resin softening","F09, F19, R16"),
 ("G3","Fuel system attitude and g test","Pickup and flow at 0 to 2 g and +/-20 deg","Tilt rig plus centrifuge-style slosh table (or truck bump test); flow meter calibration","No unport; flow within 2 % of commanded; totaliser within 3 %","F05"),
 ("G4","Structural proof and inspection method","Wing, canard, fin root loads and buckling of 0.55 mm skin","Static load to 1.5 x limit load (limit load factor to be set by S&C; +6 g / -2 g [assumed]); tap-test and photo baseline","No permanent set, no skin buckle before 1.5 x limit; baseline signatures recorded","F07, F09"),
 ("G5","Ground vibration and surface freeplay","Wing, canard, fin, fuselage modes; hinge slop; servo bandwidth","Shaker/impact test; compare to FEA (wing 275 Hz, fin 82 Hz); servo bode under hinge load","Frequencies within 10 % of FEA; freeplay < 0.1 deg; servo >= 100 rad/s [R10]","F06, F07, F08, F11"),
 ("G6","Turnaround rehearsal","Same-day refly within allowed repairs","Time a refuel, data download, inspection, battery swap, engine inspection; no major component swap","<= 2 h with a crew of 4","F23, R13"),
 ("G7","Avionics HIL and fault injection","SAS, autopilot, failsafe, redundancy","6-DOF model in loop; inject IMU, servo, link, power and GNSS faults","No loss of control for any single fault; recoveries within 0.5 s","F10, F15, F16, R18"),
 ("G8","Range, link and termination test","Control link range, failsafe action, geofence, flight termination","Walking and car range test to 12 km; link margin >= 12 dB; test parachute trigger on a rig","Link margin met; failsafe within 1 s; termination reliable","F13, F21"),
 ("G9","Air-data calibration","Pitot-static and GNSS chain","Wind-tunnel or towed test to 0.3 to 0.5 M if possible; flight calibration against GNSS reciprocal runs","Mach error < 0.01 subsonic; transonic correction table made","F14, F24"),
 ("G10","Launch and taxi rehearsal","Launch cradle or gear; runway rolling; rotation","Taxi at 40 %, 70 % of takeoff speed; cradle release timed; abort drill","Cradle or gear load-tested at 1.5 x; abort stops in the runway","F17"),
 ("G11","Range safety review","Hazard acceptance by range owner","Review of FMEA, flight termination, boom plan, emergency plan","Signed range approval","F20, F21, R01"),
]

LADDER = [
 # step, Mach, CG, flights, objective, exit gate
 ("F1","0.2-0.3","Forward (SM +20 % [assumed], ballast)","2","Handling, SAS functional, landing practice, engine ops","Pilot rating acceptable; SAS stable gains; landing logged"),
 ("F2","0.4-0.6","Forward","2","Trim data, gain scheduling, air-data calibration passes","Trim map matches model within 20 %; Mach error < 0.01"),
 ("F3","0.7","Forward","2","Flutter point 1 (surface doublets), inlet pressure data","Damping zeta >= 0.03, no downward trend; extrapolated flutter speed >= 1.15 x next step"),
 ("F4","0.8","Forward","2","Transonic onset; practise altitude-hold rule (10 m window)","Altitude held within 5 m for 20 s"),
 ("F5","0.85-0.9","Forward then +2 % MAC steps","3","Pitch trim change, buffet, engine face dynamics, flutter point 2","SAS margin >= 6 dB; no surge"),
 ("F6","0.95","Step aft in 2 % MAC increments","3","CG-aft progression; transonic pitch model check","Measured neutral point within 0.1 m of model"),
 ("F7","0.98 then 1.0 for 2 s","Mid","2","Thrust-minus-drag at the transonic rise; first Mach 1.0 touch","Measured T/D >= 1.02; EGT inside limit"),
 ("F8","1.02 for 5 s","Mid","2","First supersonic dash; M&V chain verification","Mach 1.02 indicated and GNSS agree within 0.015"),
 ("F9","1.05-1.1 for 10 s","Dash CG (60 % fuel)","3","Expanded supersonic envelope, flutter point 3, dynamic stability","No flutter or departure; SAS margin >= 6 dB; altitude held"),
 ("F10","Full profile, two flights","Final","2 (same day)","Rehearse reciprocal headings, same-day turnaround, M&V package","Both runs meet every Boom criterion in Sec. 1; turnaround within daylight"),
]

LIMITS = [
 ("Flutter","Do not step to the next Mach until measured damping zeta >= 0.03 and the extrapolated flutter speed >= 1.15 x next-step speed [assumed practice]."),
 ("Altitude","Hard floor: 10 m below the highest point reached from M0.8 onward on prize-profile steps (F7 onward)."),
 ("Stability","Stop and revisit if measured neutral point is more than 0.1 m from the model at any step, or SAS gain margin < 6 dB."),
 ("Engine","Stop if EGT > limit - 20 K, rpm > 105 %, surge indication, or thrust more than 5 % below the prediction."),
 ("Link","Abort and recover if link margin < 6 dB or a link-loss failsafe triggers."),
 ("Weather","Surface wind <= 10 kt, no turbulence reports, no cloud on the track, 3 h of spare daylight, temperature within the rig-tested band."),
 ("Mass","Weigh before every flight: refuse takeoff above 24.9 kg (54.9 lb)."),
 ("Go/no-go","Every flight has a signed briefing card. Any open abort-item stops the flight."),
]

MV = [
 ("Air-data chain 1","Heated pitot-static probe with a transonic position-error table (G9). Mach from Rayleigh pitot relation behind the normal shock above M1.","Static-port error near M1; icing"),
 ("Air-data chain 2","Second probe on the other side of the nose, independent sensors and logger.","Shared sensor mount"),
 ("GNSS chain","Dual-band GNSS, 10 Hz or faster, plus IMU; ground speed vector. Reciprocal flights cancel steady wind in the mean of the two ground speeds.","Antenna shadow; ionosphere"),
 ("Atmosphere","On-board temperature plus local balloon or weather-station sounding for speed of sound. a = 20.05 sqrt(T) (m/s, T in K); dT of 3 K gives 0.5 % in a.","Temperature gradient aloft"),
 ("Uncertainty budget [derived]","RSS: GNSS speed 0.1 m/s; wind residual 5 m/s (single run) or ~2 m/s (reciprocal mean); temperature 3 K = 0.5 % in a (0.005 in M); probe 0.01. Total about 0.02 in Mach with reciprocal cancellation. Aim for >= 1.05 indicated to clear M1.0 net of uncertainty.","Boom's protocol (indicated 1.02) is not public; keep raw data"),
 ("Logging","Two independent loggers, >= 50 Hz, GPS time stamped, SD plus telemetry copy; raw files hashed after each flight.","Logger fault"),
]
