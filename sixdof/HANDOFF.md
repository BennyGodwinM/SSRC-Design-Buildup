# Six-DOF sim handoff (Rev F) — thread "Build six-DOF flight simulation", PR #80

Run from `src/` with `PYTHONPATH=.`. Code `src/ssrc/sixdof/` (vehicle, aero, env, sim, ctrl, mission, analysis, latdesign, scenarios, report), tests `tests/test_sixdof.py` (8 pass).
Regenerate: delete `sixdof/vehicle_db.json` if params OR gear_f/out/geom_f.json change (gear is NOT in the hash; ~80 s), `python3 -m ssrc.sixdof.latdesign 0.16 0.19 0.25 0.35 0.45 0.6 0.8 0.95 1.1 1.2`, `python3 -m ssrc.sixdof.scenarios mission margins response fuel failures mc field` (~25 min), `python3 -m ssrc.sixdof.report`.
Outputs: analysis/sixdof/*.json, sixdof/SSRC1_RevF_SixDOF_Report.html (+figs/).

## Findings that do not close
1. 4.5 kg tank cannot fly the full mission: best landed burn 5.39 kg (5.9 kg with 0.10 kg + 60 s idle reserve). Idle time on the 180 deg return/approach (~230 s) is the gap to the mission thread's 3.94 kg.
2. Liftoff is pitch-authority limited: ~160-170 kt, 500-700 ft, vs 112 kt / 143 ft in gear PR. Mains 0.36 m behind CG, canard torque-limited.
3. Landing roll no chute with brakes 2,400 ft at 125 kt approach; slower approach hits alpha limiter/tail scrape.
4. T/D ~1.0 at M1.1 3 km at 26.6 kg; MC P(>=5 s above M1.02) 64/75/100 % at 3/4/5 km.
5. SAS plant canard Cm_delta 8x below CFD (sim uses CFD). Old lateral gains invalid at approach.
6. Yaw (Kr) term destabilises the nonlinear loop above M0.4 -> off there (lat_design.json redesigned incl. 1.35x fuel what-if). Dash DR zeta only 0.14-0.2 open loop.
7. Failures: pitch gyro loss, frozen alpha vane (approach), flameout at approach/dash start, roll gyro loss at dash, elevon hardover at dash all depart; no FDI modelled.
8. Landing MC: only 29 % inside limits (sink ok 81 %, offset 33 %): autopilot has no wind drift correction. Moderate turbulence + 20 kt wind lands at 7 m/s sink.

## Open / assumed
Servo bandwidth 100 rad/s, spool lags, sensor noise, Cl/Cn at M>1.1, alpha table fade M0.3-0.9 are ASSUMED. Autopilot is a harness. The 1.35x fuel runs extrapolate mass/CG linearly (what-if only).

## Rev F.1 follow-up (merged a7795f5; run with `SSRC_REV=F`)
- `SSRC_REV=F` selects params/ssrc1_revF.json, analysis/revF_perf.json, sixdof/vehicle_db_F.json, sixdof/lat_design_F.json. F.1 gear override in vehicle.py: mains x 1.72 m, H 0.31 m, nose 0.30 m (gear thread). Study 2 (analysis/sixdof/study2.json) was run on Rev E.6 geometry; takeoff study F.1 in analysis/sixdof/takeoff_study_F1.json (script was /tmp/toff.py; knobs: canard servo limit override, k_md canard moment scale, gp tail-scrape, xm).
- F.1 takeoff: liftoff 152 kt, 397 ft (base). Pitch (canard) authority is the lever: canard limit 12->20 deg 138 kt; +canard moment x1.5 125 kt (x2 122 kt); mains to 1.60 m: 136 kt alone, 125 kt with limit 20 and x1.5; wing area (+20% lift) and tail-scrape 20 deg do nothing alone.
- F.1 mission at 4.5 kg: runs out of fuel at final (touchdown 14 m/s sink). Needs ~1.1x-1.2x tank (about 5.0-5.4 kg incl. reserve) at 4 km, 6 s dash, IAF 2,500 m. Landing flare on F.1 gives 7 m/s sink even with fuel (touchdown theta 3 deg vs 8 on E.6; canard x1.5 and V_app 64-72 do not fix): flare law/alpha limiter needs retuning on F.1 — OPEN.
- Lateral gains for F redesigned (Kr off above M0.4); dash DR zeta 0.14-0.19.
- Landing retune (F.1): flare target sink -(0.5 h + 0.25), flare gain 1.4, h_fl 10 m (was 0.3, 0.9, 9 m: approach alpha 8 deg left no flare authority); final flown on ground track (wind-drift correction). Landing MC N=48 (light/moderate turbulence, wind 0-10 m/s, 15-40 % fuel): 71 % inside limits (sink 81 %, offset 90 %; 88/100/40 % for no/light/moderate turbulence). Roll-out from touchdown with brakes mu 0.45: P50 1,190 ft, P90 2,590 ft, max 3,320 ft, 62 % within 1,500 ft; with 0.4 m2 chute P50 374 ft, P90 464 ft, max 513 ft, 100 % within 1,500 ft (analysis/sixdof/mc_land_chute.json).

## Rev F.2 (b0fae18; `SSRC_REV=F2`) and PR #82 engine module
- F2: canard 0.068 m2 (CFD canard anchor scaled by area), canard limit min(20 deg, 3.7 deg*59.4 kPa/q), pitch gains x0.70, mains 1.72 m, lateral gains redesigned (lat_design_F2.json). Margins: pitch PM 57-86 deg, GM 7-18 dB; approach GM only 4.5-5.2 dB (below the 6 dB target).
- Rotation: V_R 25 m/s (49 kt) hold ~8 deg: liftoff P50 119 kt, P90 147 kt, P99 176 kt, 267 ft P50 / 384 ft P90 (F2 canard 0.068); F.1 canard 0.045: 139 / 160 / 193 kt, 343 ft P50. No tail strike in 96 draws each (canard effectiveness lognormal 30 %, CG +-2 cm, timing +-1 s, scrape 15+-1 deg, wind 0-8 m/s). analysis/sixdof/takeoff_mc_F2.json / _F.json.
- Dash MC now uses engine_uncertainty (propulsion/weight, PR #82) thrust multiplier: P(>=5 s above M1.02) 15 / 34 / 61 % at 3 / 4 / 5 km (96 runs; the module's thrust multiplier P50 is 0.85-0.89 of the deck).
- Landing MC (final approach only, 192 runs): sink P50 0.84, P90 1.91, P99 5.4 m/s; 93 % under 2.13 m/s, 97 % inside 12 m; roll-out ft no chute P50 1,150, P90 2,760 (64 % within 1,500 ft, 33 % over 1,900 ft); chute P50 392, P99 552.
- OPEN: the full-mission landing arrives at final at 200 m/s / 1,400 m (unstabilised) and touches down at 75 m/s with 4.5-5 m/s sink; the final-entry gate needs a stabilised-approach condition.

## High-altitude dash and glide (OPT-A, F.2 airframe; analysis/sixdof/highalt_F2.json, script was /tmp/hi.py)
Autopilot options added: `shutdown` (engine off at start of decel, windmill drag), `V_glide` (glide speed hold). Dash at 7/8/9 km with 4.1 kg: reaches M 1.22/1.39/1.52, 26/36/44 s above M1.02, 29-37 km from the start, 145-280 s above 18,000 ft. Dead-stick return does NOT yet land cleanly: the glide guidance (no energy management, no S-turns) arrives high/fast or stalls (one 3.7 kg run touched down at 37 m/s, 13 m/s sink). The powered 8 km return with 4.1 kg also runs dry. OPT-B (twin TJ40) and OPT-C (P550 with reheat) not flown: no engine decks in the sim yet.

## OPT-C (P550 + 2000 K reheat, 6 % rating; analysis/sixdof/optC_F2.json, ssrc/sixdof/deckengine.py reading /mnt/project-files/customengine/p550/decks)
F.2 aerodynamics, mass set to 23.7 kg by a -3.6 kg delta (inertia/CG unchanged), 5.0 kg tank, straight climb (no racetrack), reheat on from M0.75 in accel/dash, M_dash 1.05, 5 s dash. Full-Re-loss deck: 9 km reaches only M1.05 (8 s above M1.02), reheat 13 s, climb 97 s / 25.7 km downrange, burn 5.0 kg (tank empty at touchdown, no reserve), 37 km from start; 8 km: M1.06, 11 s reheat, 4.91 kg burned, 0.09 kg left, 34 km; no-loss deck at 9 km: M1.09, 8 s reheat, 4.97 kg. Liftoff 128 kt on the lighter aircraft. Landing sink 1.9-15 m/s: the unstabilised-approach problem remains.
Dash MC (P1000 on F.2 with PR #82 prior, 48 runs per altitude, analysis/sixdof/mc_dash_highalt.json): P(>=5 s above M1.02) 98 % / 100 % / 100 % at 7 / 8 / 9 km.
