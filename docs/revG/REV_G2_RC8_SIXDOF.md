# SSRC-1 Rev G.2 rc8 six-DOF rerun (units: US customary, SI in parentheses)
Thread "Rerun flight simulation on rc8", successor of "Rerun flight simulation on rc6". Code and data: branch claude/project-thread-va7l79 (from PR #80 branch 6a53528), `src/ssrc/sixdof/rc8_scen.py`, `analysis/sixdof/rc8_mc_*.json`, `rc8_curve.py/.txt`. Sim: rc7 CG/mass curve (dry 18.233 kg, 40.2 lb), tank 4.90 kg (10.8 lb) unless stated, 8 km (26,247 ft) dash, M1.05, 24 paired draws per point (same uncertainty/engine/turbulence/wind draws in every set; light or no turbulence), success = M1.02 held 5 s and landed. 1 lbf = 4.448 N.

## 1 Why the two dash models disagree (answer)
The rc5 "break-even k 1.31" came from the dash matrix (`revg_dash_matrix*.json`) flown with reheat lit at **M0.90** and a **20 s** reheat limit. The rc7 fuel Monte-Carlo (BEST autopilot) lights reheat only above **M0.975**. In the sim the drag climbs from 149 N (33 lbf) at M0.95 to 247 N at M0.975 and 354 N at M1.0, while dry thrust at 8 km is 297-303 N; dry margin at M0.975 is only +56 N (12.6 lbf). Any extra drag above about +50 N (11 lbf) stalls the aircraft at M0.96-0.97 on dry thrust, reheat never lights, and the tank burns dry: in the rc7 sets all 5 failures at +50 N and 12 of 15 at +85 N had reheat_s = 0 (max M 0.96-0.975). So the six-DOF "cliff" was an autopilot light-off setting, not a thrust limit at the dash; the rc5 model describes the aircraft with early light-off and is right for it, the six-DOF fit (r* = 0.873 + 0.00257 g) is right only for light-off at M0.975. The steady reheat margin at M1.02 is +115 N (26 lbf) at 8 km (T/D 1.29-1.32), which matches rc5's k 1.31.

## 2 Light-off Mach: operationally sound?
ABM report R3 section C (customengine/abm): the module is already designed for light-off at about M0.9: flame hold P 0.83-0.87 with the 6 % rating at M0.9, 8 km (0.90 at M1.05, 9 km), spark light-off at about 50 % fuel for 1 s then full, 20 s burn = 0.39 kg at 8 km. The owner's flame prior 0.85 is that M0.9 number. Fuel before the dash: reheat seconds P50/P90/max 10/13/18 s at +25 N. Scan at +85 N (hold and land of 24): M0.975 9, M0.95 18, M0.93 17, M0.90 17. Recommendation: light at **M0.95** (same result as M0.90, better flame hold than M0.90 by interpolation, ASSUMED); M0.975 is not acceptable above +40 N.

## 3 Dash probability against extra drag (light-off M0.90, 20 s limit enforced)
DRAGN = extra drag on the sim chain at M1.05, 8 km (the owner's g = DRAGN minus 10 on the old convention).
    tag | +N | light-off | hold>=5s | hold&land (95% CI) | reheat s P50/P90/max | burn P50/P90 kg | tank-dry
    d25_rh90L | 25 | M0.90 | 24/24 | 24/24 (86-100 %) | 10.3/13.2/17.6 | 4.02/4.36 | 0
    d28_rh90L | 28 | M0.90 | 24/24 | 24/24 (86-100 %) | 10.5/13.5/18.7 | 4.03/4.37 | 0
    d35g3g_rh90L | 35 | M0.90 d3g CL/Cm | 24/24 | 24/24 (86-100 %) | 11.2/15.0/20.0 | 4.05/4.43 | 0
    d40_rh90L | 40 | M0.90 | 24/24 | 23/24 (80-99 %) | 11.7/15.9/20.0 | 4.06/4.47 | 1
    d69_rh90L | 69 | M0.90 | 22/24 | 19/24 (60-91 %) | 14.7/20.0/20.0 | 4.18/4.90 | 5
    d85_rh90L | 85 | M0.90 | 19/24 | 17/24 (51-85 %) | 16.9/20.0/20.0 | 4.26/4.90 | 7
    d100_rh90L | 100 | M0.90 | 16/24 | 13/24 (35-72 %) | 20.0/20.0/20.0 | 4.57/4.90 | 11
    d120_rh90L | 120 | M0.90 | 8/24 | 7/24 (15-49 %) | 20.0/20.0/20.0 | 4.90/4.90 | 17
    d40_base | 40 | M0.975 (rc7 autopilot) | 20/24 | 20/24 (64-93 %) | 8.7/10.9/13.7 | 4.12/4.90 | 4
    d85_rh95L | 85 | M0.95 | 19/24 | 18/24 (55-88 %) | 15.6/20.0/20.0 | 4.29/4.90 | 7
    d85_rh93L | 85 | M0.93 | 19/24 | 17/24 (51-85 %) | 16.4/20.0/20.0 | 4.30/4.90 | 7
    d85_dive300 | 85 | M0.90 + 300 m dive | 19/24 | 18/24 (55-88 %) | 15.0/20.0/20.0 | 4.21/4.90 | 7
    d85_h9km | 85 | M0.90, 9 km | 20/24 | 8/24 (18-53 %) | 15.6/20.0/20.0 | 4.90/4.90 | 20

Reading: flat (96-100 %) to +40 N (9 lbf); 79 % at +69 N; 71 % at +85 N; 54 % at +100 N; 29 % at +120 N (95 % intervals in the table, 24 draws is wide). Failures above +40 N are tank-dry because the reheat limit (20 s) expires before M1.02 is held; they are thrust-limited draws (k_thrust/k_cd 0.92-0.98), not fuel-volume limited: 5.15 and 5.4 kg do not change the counts (below).
Enclosing wing-root fairing d3h4 (CFD +46 N, CL -0.0223 against -0.0095, Cm +0.0008 against +0.0030): run at DRAGN 56 (46 plus the owner's 10 N offset, conservative) with dCL -0.0128, dCm -0.0022 about x 2.0066 m (assumed same reference as d3g), ramped over M0.80-0.95, plant only (SAS trim model unaware):
| Tank | hold 5 s | hold and land | reheat s P50/P90/max | burn P50/P90 kg |
|---|---|---|---|---|
| 4.90 kg (10.8 lb) | 23/24 | 22/24 | 12.9/18.8/20 | 4.12/4.61 |
| 5.15 kg (11.4 lb) | 23/24 | 22/24 | 13.0/19.4/20 | 4.14/4.67 |
| 5.40 kg (11.9 lb) | 23/24 | 23/24 | 13.0/19.1/20 | 4.17/4.76 |
The two misses are the two lowest-thrust draws (ratio 0.93 reaches only M1.012, 0.98 only M1.041); the tank adds one landing at 5.4 kg. +69 N (d3e): 19/24 at 4.90 kg, 19/24 at 5.15 kg, 19/24 at 5.4 kg. Fuel mass buys at most one run in 24; it does not trade usefully against the 25 kg cap.
d3g (+35 N, dCL -0.0092, dCm -0.0155): 24/24, canard trim +0.8 deg more than without the increment (median 2.8 to 3.6 deg of about 8 deg authority at q 27 kPa), elevon trim unchanged, peak sideslip 0.34 deg, q max 28.1 kPa. The nose-down increment is absorbed by the canard; no SAS change needed. d3h4 median canard 2.5-2.65 deg.

## 4 Can flying differently move the cliff? (+85 N, light-off M0.90)
300 m shallow unloaded dive through the transonic rise: 18/24 (vs 17), burn P50 4.21 vs 4.26 kg: no real gain. Dash altitude 9 km: 20 hold, 8/24 land (longer climb empties the tank): worse. Earlier light-off is the only lever that mattered (9/24 to 17-18/24). Not tried: climb schedule, reheat-limit 25 s (ABM: only after Gate A petal test).

## 5 Engine failure at the dash (belly +40 N basis, 8 draws, failure 2 s into the dash)
- Reheat flameout: with the rc7 autopilot (keeps dry full power 38 s) 1/8 land (tank dry). With an abort-to-idle rule at failure detection: 8/8 land, sink 0.5-0.8 m/s, fuel left 0.6-1.4 kg, touchdown |y| up to 18 m on 3 of 8 (limit 12 m, not retuned). Dry thrust at M1.02 is 52 N below drag, so the dash is lost, the aircraft is not.
- Core engine dead: 0/8 land with the current guidance, also with V_glide 85-95 m/s, orbit bank 30-45 deg, orbit radius 1.8 km. Glide: 8 km to ground in about 400 s at 75 m/s TAS, L/D about 3.5-4, 11 km out; range is ample (about 30 km). The loss is at the end: after the descent orbit the final turn at 500-1,000 m bleeds V from 75 to 49 m/s and stalls 2.5-6 km short (alpha 11 deg). Needs a purpose-built dead-stick pattern (high key, lower bank at low altitude, no pull-up below profile); not attempted. Open flight-code item, windmill drag model ASSUMED.

## 6 Takeoff and landing on belly stations: NOT rerun
Per the coordinator the belly work is low priority until stowage is decided. The rc6 takeoff runs already used axle x 1.67 m with half track 0.24 m (0.48 m track), the same as the belly stations; the landing runs use the gear file stations and were not checked against 1.67 m. Treat both as unverified for belly.

## Open
Mapping DRAGN to the owner's g (10 N offset); d3h4 Cm reference point; abort rule and dead-stick pattern in flight code; reheat limit expiry without M1.02 should abort the dash and return (would save the landing in the 2 low-thrust draws); lateral SAS still not redesigned; moderate turbulence not included in these sets.

## 7 Gear fairing d3h6 (added 13:40Z; +12.6 N, dCL -0.031, dCm +0.0062 about x 2.0066 m, M1.05 CFD)
Dash (DRAGN 30 = 12.6 N plus the booked +20 N total with trim drag, increments ramped over M0.80-0.95, plant only, light-off M0.90, 20 s limit, 4.90 kg, 24 draws): **24/24 hold M1.02 for 5 s and land**; reheat s P50/P90/max 10.8/14.2/19.2; burn P50/P90 4.03/4.40 kg (4.05/4.43 for d3g at +35 N). Trim at M above 1.0 (deg, all 24 draws): alpha 0.75-1.51 (median 1.17; 0.6 without the increment), canard 0.0-2.7 (median 1.6; 2.8 without), elevon -1.7 to +1.7 (median 0.0), against canard authority about 8 deg at q 27 kPa. So the nose-up increment (about +0.038 about the CG after moving the moment from x 2.0066 m) takes canard load off and leaves 5 deg of travel; no SAS issue, peak sideslip 0.33 deg, q max 28.1 kPa. Trim drag (analytic from the sim's CD(CL) table at M1.05, 8 km, 20 kg): the wing must carry CL 0.036 + 0.031 = 0.067 instead of 0.036: **+5.6 N (1.3 lbf)** on top of the 12.6 N, i.e. the owner's 5 N booking is right; down-force 170 N (38 lbf) at q 27.5 kPa and S 0.20 m2 (the thread note's 210 N would need a different reference area). Alpha doubles but stays about 1 deg.
Low-speed sanity (ASSUMPTION: the M1.05 coefficients applied unchanged at all speeds with gear down, canard +15 deg, nose leg +60 mm, 16 takeoffs / 24 landings, same draws): takeoff liftoff 119/122/124 kt P50/P90/P99 (roll 305/330 ft) against 122/126/126 kt (317/350 ft) without: the nose-up moment helps rotation, down-force costs little at q about 2.6 kPa; no tail strike. Landing (140 kt concept, light turbulence, wind to 10 m/s, 1.0 kg): 14/24 inside limits with the increments against 17/24 without (this baseline is below the 22/24 of the rc6 sets, different CG table and draws); sink P50/P90 0.95/2.78 against 0.76/1.06 m/s, 4 against 2 sink above 2.13 m/s. Weak signal at 24 draws, but the P90 sink shift says the flare needs retuning if the fairing carries this CL at low speed; the real low-speed increment is not known (CFD M1.05 only; stowed-gear fairing at low speed with the wheel down is a different shape).

## 8 d3h6 low-speed increments: takeoff, landing, trim, retune (15:15Z request)
Increments (interim CFD, 126 kt, Sref 0.25 m2, Cm about x 2.0066 m): alpha 6 deg dCL -0.0305, dCm +0.0145; alpha 10 deg -0.0363, +0.0223; linear in alpha, converted to the sim reference (S 0.20 m2, cbar 0.4324 m: x1.25 on CL, x1.3975 on Cm) and moved to the CG (GEAR_LSAL=1 in aero.py). The final fine-mesh values (alpha 6: -0.0279, +0.0128; alpha 10: -0.0308, +0.0195; range dCL -0.026 to -0.036, dCm +0.013 to +0.022) are 8-15 % smaller, so the interim set used here is the conservative end; not rerun at the lower values.
**Trim and margin at 126 kt (sea level, gear down, no turbulence, static solve with the sim's forces):**
| Case | alpha deg | canard deg | Cm_alpha per rad | static margin (fraction of chord) |
|---|---|---|---|---|
| landing 1.0 kg, no fairing | 8.7 | +0.6 | +0.04 | -0.015 (unstable) |
| landing 1.0 kg, with | 11.2 | -4.5 | +0.31 | -0.119 |
| landing 0.45 kg, no fairing | 9.1 | -1.4 | +0.28 | -0.104 |
| landing 0.45 kg, with | 11.7 | -6.9 | +0.54 | -0.209 |
| rotation 4.9 kg (CG 1.404 m), no fairing | 8.6 | +6.7 | -0.79 | +0.292 |
| rotation 4.9 kg, with | 10.7 | +2.8 | -0.49 | +0.188 |
Reading: the fairing shifts the neutral point forward by about 0.10 chord (about 43 mm, 1.7 in) at low speed, lifts the trim alpha by about 2.5 deg to 11.2-11.7 deg against the 12 deg alpha limiter used by the flare law, and needs 5 deg more nose-down canard (authority is not the limit: 20 deg available at low q; the limit is the alpha cap and the extra instability). At rotation the nose-up moment helps.
**Takeoff** (16 draws, canard +15 deg, nose leg +60 mm): liftoff 118/121/122 kt P50/P90/P99, roll 302/325 ft, no tail strike (without: 122/126/126 kt, 317/350 ft).
**Landing (140 kt concept, light turbulence, wind to 10 m/s, 1.0 kg at start; 48 draws each, same draws; inside limits / go-arounds / sink P50/P90 m/s / roll P50/P90 ft):**
| Case | ok | go-arounds | sink | roll |
|---|---|---|---|---|
| no fairing | 35/48 | 5 | 0.78/1.40 | 425/501 |
| fairing, as is | 30/48 | 11 | 1.06/2.17 | 452/517 |
| + V_app 76 m/s (148 kt) | 19/48 | 13 | 1.04/4.56 | 462/551 |
| + V_app 80 m/s (156 kt) | 17/48 | 24 | 1.14/2.63 | 467/540 |
| + flare gain 1.4 | 26/48 | 12 | 1.66/2.79 | 451/551 |
| + flare height 20 m | 26/48 | 13 | 1.21/2.78 | 448/569 |
| CG 43 mm forward (restores margin) | 31/48 | 6 | 0.97/3.80 | 444/563 |
Making the SAS trim model aware of the fairing changes nothing (identical to 'as is'). The go-arounds are sink above 7.5 m/s at the 46 ft decision (up to 30 m/s with the fairing): the approach sits at 11-12 deg alpha on the limiter with no pitch-up margin. **No retune recovered the no-fairing level (35/48 ok, sink P90 1.40 m/s); the best is 31/48 (CG forward) or 30/48 (as is).** Faster approach and a stronger or earlier flare make it worse; strip length is not the issue (roll about 450-570 ft with chute).
Conclusion for the owner: if d3h6 really carries dCL -0.03 and dCm +0.013-0.02 at 126 kt (gear-up fairing shape only; with the wheel down the shape differs), landing costs about 5 of 48 inside-limit landings (10 points) and doubles P90 sink, and a fix needs the airframe, not the flare law: more nose-down authority at alpha 11-12 deg (canard or elevon reflex schedule, a_lim raised after checking the 15.4 deg tail-scrape), or a fairing with less low-speed nose-up moment (dCm below about +0.005), or the CG about 40-45 mm forward plus an alpha-limiter and flare re-derivation (tried CG alone: 31/48). Not tried: raising a_lim, nose-down canard bias schedule in the approach, flap-like elevon reflex.
