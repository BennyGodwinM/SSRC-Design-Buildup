# Program cost and schedule handoff (2026-12-22, cost/)
Branch `claude/project-thread-5oum2l`, stacked on baseline PR #75 (`claude/project-thread-u3c10t`). Everything is in `cost/`; no other file edited.

Run from repo root (needs numpy, matplotlib, openpyxl; about 45 s for 3,000 runs per option):
`python3 cost/build_cost.py 3000` then `python3 cost/build_report.py`.
Files: `data.py` (84-line BOM with vendor, part number, source URL, date, lead time, COTS flag, status; work packages/tasks; distributions), `model.py` (cost evaluator, resource-levelled weekly scheduler, Monte-Carlo, tornado), `build_xlsx.py` (workbook with live formulas), `build_report.py` (figures, HTML chapter, chapter.json).
Outputs: `SSRC1_RevF_Cost_Schedule.html`, `SSRC1_RevF_Cost_Schedule_Workbook.xlsx`, `chapter.json` (id `cost_schedule`), `figs/`, `out/results.json`, `out/schedule.json` (Gantt feed: per option tasks with start, finish P10/P50/P80, deterministic dates, dependencies, criticality; milestones), `out/mc_*.npz`.

## Results (option D-F, dry engine, full test, 3 people x 20 h/week)
Cost P50 $208k, P80 $223k (D-F). See report Sec. 10 for shortening plans (best: lean test, one airframe, COTS assemblies, outsourcing: about $180k P50, Aug 2028 P50). Sourced share of core bill by value 14 % (18 of 86 lines).
Schedule is crew-limited (hours per week drives the date, rho -0.70); at 40 h/week each D-F finishes 2028-04. Cost drivers: CLASS price level, flight-day cost, range fee, legal fee, ASSUMED lines, engine.

## Caveats
- Only 14 % of the core bill by value is SOURCED; about 48 % ASSUMED (flight operations, engine, Volz servos, rig air supply, oven). Engine $16k is an anchor-scaled guess (P300-PRO engine only $6,842).
- Prices fetched through a cache: some stamps are 1-2 days old; several sourced items showed sold out or last items.
- Labour hours, learning factor, crash/engine-loss probabilities, usable flight days per week, lead times, and airspace/range cost are judgement. Distribution shapes are triangular.
- Rev F.1 mass is 26.60 kg vs the 25.0 kg rule; redesign time is not in the schedule. No authorization route for supersonic flight at 4-5 km AGL; T08 models agreement lead 12-60 wk but cannot model a failed route.
- Deterministic Gantt is a single expected run; read the whiskers for spread. Task start in schedule.json is the median ready time.
- Quantities (prepreg, foam) use scaled areas (Inputs sheet); rerun after PR #74/#76 params change. Workbook formula totals use modal prices and differ from MC P50 by design (Cost_Summary note).
## Next
Replace CLASS/ASSUMED rows with quotes (engine, Volz DA 15, hot tubes, air supply, range, counsel); feed `out/schedule.json` to the Gantt; add chapter to the integrated report.

## Update: Rev F.2 and flight-test campaign (2026-12-22)
- BOM updated to Rev F.2 (b0fae18): ER-200 retracts + custom 90 mm oleos, drag chute (Fruity Chutes bundle SOURCED), larger canard with 2 HV70, Volz 3/4 ASSUMED. Avionics group > PR #78 $4,063 because it also prices HIL bench, loggers, telemetry, spares.
- Flight test now uses the PR #89 campaign logic (S0-S8) inside model.py; options are (engine, test level, airframe sets A). Baseline D-F = 2 airframes.
- New: sheet Airframes_Trade (A=1..5, P(success), cost, cost per success), sheet Shortening (plans P0-P7), report Sec. 10 and 11.
- P(attempt flown) modal 24/54/73% for A=1/2/3 (matches PR #89); with rate uncertainty 19/44/63%. All per-flight rates ASSUMED. No common-cause failures modelled.
- Sourced share (core, full level): 18 of 77 lines, 13.2% of value SOURCED; 38.1% CLASS; 48.7% ASSUMED (engine, flight ops, Volz, rig air supply).
- Rebuild: `python3 cost/build_cost.py 3000` (~3.5 min, run in background) then `python3 cost/build_report.py`. results.json currently has modal_success injected by a one-off; a full rerun makes it native.

## Update: Rev G.0 rebuild (2026-12-22)
- Baseline is now Rev G.0 (6e808b9): one JetCat P550 + custom dash reheat, M1.05 at 8-9 km, wing 0.20 m2, ER-150 gear. Deliverables renamed SSRC1_RevG_Cost_Schedule.html / _Workbook.xlsx. Rev F.2 results kept in cost/out/results_F2.json (used for the comparison); the F.2 HTML/xlsx stay in /mnt/project-files/cost/.
- Options now G-L (lean, 1 airframe), G-L2, G-F (full, 2 airframes, baseline), G-F3. Reheat is baseline (AB lines are core). Phase B ram-air rig dropped (throttled-inlet bench AB12 replaces it).
- New BOM lines: P01b bench P550, P01c sacrificial P550 (used), AB12-AB15 (bench, burst shield, controller, bleed/nozzle), AV21-23 (long-range link, antenna tracker, beacons), F08 high-altitude ops, F04/F05 raised for 30,000 ft. P550 price $14k ASSUMED (dealer pages say price on request; P400-PRO-LN EUR 10,748 anchor).
- New tasks: T24 reheat module build, T25 GATE A (burner bench), T26 own controller, T27 GATE B (rating test). Airframe build T30-T32 wait for T25; T40 waits for T27.
- Gates are Bernoulli branches in model.sample_p / derive(): A go .45 / amber .35 / stop .20; B 6% .45 / 4% .30 / 0% .25; controller incompatibility .25. Base dash chance 0.76 (revg_mc), x0.9 amber, x0.93 4%, x0.45 0%. Dash capability is drawn once per campaign run (3 failed dash flights end it). Stop branch: program ends at T25 finish, cost = STOP_FRAC of group spend + overhead. ALL gate odds ASSUMED.
- Results (G-F, 3000 runs): cost P50 $282k / P80 $316k; program over 2030-07 P50 / 2031-04 P80; P(attempt flown) 23%; P(stop at gate A) 20%. F.2 same model: $218k/$240k, 2030-03, 47%. Gate A P50 2028-03, gate B 2028-07.
- Airframe trade (full): P(success) 10/22/31/38/41% for 1-5 sets (modal given gate A passed 15/34/44/52/56%); cost P50 $250k/$282k/$308k/$331k/$352k.
- Shortening scenarios (scenarios.py) were NOT rerun for G.0; module is F.2-only. Rerun: python3 cost/build_cost.py 3000 (~6 min, background) then python3 cost/build_report.py.
- Sourced share (all lines, full level): 19 of 98 lines, 10% of value SOURCED, 29% CLASS, 61% ASSUMED.

## Update: Rev G.2 provisional rerun (2026-12-22, e540b34)
- Deliverables renamed SSRC1_RevG2_Cost_Schedule.html / _Workbook.xlsx. Previous G.0 results kept in cost/out/results_G0.json (G.0 files remain in /mnt/project-files/cost/).
- Gate A odds now analysed (afterburner thread, PR #92): efficiency pass .92, flame holding .94, wall .99 (events g_eff .08, g_flame .06, g_wall .01; any fail = program ends, 14.4%). Dash chance 0.83 (G.2 mid-Reynolds). Gate B (rating 6/4/0% = .45/.30/.25), dash multipliers x0.93 / x0.45 and controller incompatibility .25 are still ASSUMED. Mass P(<=25 kg) 55% is a compliance row (joint with success = success x 0.55).
- Bill unchanged from G.0 (geometry quantities not updated for G.2). Afterburner module+bench+2 engines in this BOM vs the thread's $43k / 14 months (thread uses $6k engines, unsourced).
- Results G-F (3000 runs): cost P50 $285k / P80 $316k, program over 2030-07 P50 / 2031-03 P80, P(attempt flown) 28%, P(stop at gate A) ~16%. Gate A P50 2028-02, gate B 2028-05. Airframes 1-5 (full): 12/27/38/45/52% uncertainty, 17/37/51/59/63% modal given gate A passed.
- Shortening (scenarios.py rerun for G.2, includes early-airframe lever): P6 (lean, 2 airframes, COTS gear, outsourcing, early airframe) $325k P50, 2029-10, 30%; P7 (1 airframe) $279k, 2029-03, 11%. Starting airframe before gate A saves no time (crew-limited).
- Gate order study (scenarios.gate_orders, no-go = gate A fail or rating 0%): Parallel decides soonest (P50 2028-03-22) and cheapest (mean spend $138k), B-first 2028-03-30, A-first 2028-05-09 ($144k). Differences small; rating odds assumed.
- Rerun: python3 cost/build_cost.py 3000 (~12 min, background), python3 cost/build_report.py.

## Update: Rev G.2 rc5 (2026-12-22 16:13Z, 7965e52, SSRC_REV=G2D)
- Changes vs the provisional run: flame-holding prior 0.85 (fail 15%; was 0.94), efficiency 0.92, wall 0.99 (gate A pass 0.77, any fail ends the program); dash chance 0.98 (k 1.1, 6% rating); mass P(<=25 kg) 55% policy / 80% audited as compliance rows; AB16 added so the afterburner module parts reach ~$33k (PR #92). Tank 4.75 kg and nose leg +60 mm do not change the bill. Previous provisional results in cost/out/results_G2p.json.
- Results G-F (3000 runs): cost P50 $288k / P80 $322k, program over 2030-05 P50 / 2031-03 P80, P(attempt flown) 30%, P(stop at gate A) ~23%; flown and under 25 kg 17% (policy) / 24% (audited), independence assumed. Gate A P50 2028-02, gate B 2028-05. Airframes 1-5 (full): 13/31/40/48/54% (modal given gate A passed 20/45/60/69/75%), cost P50 $255k/$289k/$314k/$337k/$358k.
- Still ASSUMED: gate B rating odds (6/4/0% = .45/.30/.25) and dash multipliers (x.93, x.45), controller incompatibility .25, per-flight loss/repeat rates, P550 prices, range/legal lines. Gate A priors are rc5 analysis, not measurements.
- Shortening and gate order rerun: P6 $329k 2029-09 29%; P7 $281k 2029-03 12%; Parallel gates decide soonest (2028-03-19, mean spend $136k), A-first 2028-05-04 ($145k).

## Update: Rev G.2 rc6 (2026-12-22 21:42Z, 07e3ac5, SSRC_REV=G2E)
- New development items: custom skew-axis main retract with knuckle (G08 $1.6k, G09 KST X10 Pro servos, T35 now 300/400 h), wheel spin test to 36,800 rpm (X11, T38), wheel-well root coupon (X12, T38), 235 mm fins with rudder yaw damper (AV05 +1 servo, T36 +40 h). ER-150 retract (G01) qty 0. COTS-gear scenario drops G08/G09.
- Mass: bill 24.00 kg, P(<=25) 49% policy / 76% audited. Modelled as a weigh-in task T41b: event g_mass 0.51 (policy) gives 8 weeks (4-16) delay and +150% task effort, not an attempt. P(flown and under 25 kg) assumes the fix succeeds 70% (ASSUMED): 23% policy / 25% audited.
- Fuel-short flights at stage S7/S8 are reflown aborts: P_FUEL_SHORT 0.20 (adequacy 0.80 at the P80 load, ASSUMED independent of dash). Flyable-day rate cut to 0.15/0.30/0.50 for the new limits (light turbulence, wind to 10 m/s, 5 m/s first flights, 2,900 ft strip) - ASSUMED.
- Results G-F (3000 runs): cost P50 $299k / P80 $336k, over 2030-11 P50 / 2031-11 P80, P(attempt flown) 27%, P(stop gate A) ~23%. Gate A 2028-02, gate B 2028-06, ground tests complete 2029-10. Airframes 1-5 (full): 11/27/40/48/51%, cost P50 $264k/$299k/$328k/$352k/$374k.
- Previous rc5 results in cost/out/results_rc5.json. Still ASSUMED: gate B rating odds, rating dash multipliers, controller incompatibility, loss/repeat rates, prices (P550, retract, range, legal), weigh-in fix rate, fuel-short rate.

## Update: Rev G.2 rc7 (2026-12-22 22:57Z, e1de741, PR #114, SSRC_REV=G2G)
- Only input change: mass P(<=25 kg) 71% policy / 91% audited, so the weigh-in delay event g_mass is 0.29 (was 0.51); bill 23.36 kg. Engine weight and aft-skin re-gauge change no cost line. rc6 results in cost/out/results_rc6.json.
- Results G-F: cost P50 $299k / P80 $336k, over 2030-11 P50 / 2031-10 P80, P(attempt flown) 27%, flown and under 25 kg 24% policy / 26% audited (weigh-in fix rate 70% ASSUMED). Gate A 2028-02, gate B 2028-06. Airframes 1-5: 11/27/40/48/51%.
- Mass barely moves the answer because it is modelled as a delay; the 27% is set by gate A (77% pass), the flame prior, and the campaign (loss rates, fuel-short aborts).

## Update: rc7 refresh (f0333e1, 23:10Z)
- Bill 23.13 kg, fuel 4.90 kg, P(<=25 kg) 77/94% (g_mass 0.23), fuel-short abort 0.10 (adequacy 0.90 in light air). G-F: $299k P50 / $336k P80, over 2030-11 / 2031-10, P(flown) 29%, flown and under 25 kg 27% policy / 28% audited. Airframes 1-5: 12/28/40/49/51%. Previous in cost/out/results_rc7a.json.

## Update: Rev G.2 rc8 (2026-12-23 ~15:00Z, PR #121 final d3h6, SSRC_REV=G2H; branch claude/project-thread-hmjfym on the PR #84 branch)
- Inputs changed: new BOM G10 (d3h6 fairing shells, mold plates, hinges, $420/set CLASS), G11 (reconciled leg set, MG-105/106/110, Ti rod, $1,500/set ASSUMED), X13 (830 N leg proof fixture, $600/$900 ASSUMED). Hours: T26 +20, T35 300/400 -> 380/500, T36 360/420 -> 490/580 (PR #134 flight code, seven-point six-DOF validation), T38 70/90 -> 110/140, new T39 low-speed fairing CFD + flare retune 50/70 h (T43 waits for it). New event g_flare 0.50 (fairing lift loss at low speed, delay d_flare 3-5-10 wk, 60 % rework): ASSUMED. Mass 77/94 % and dash 0.98 unchanged (rc8 per-attempt odds 53/65 % = rc7).
- Fix: model.py run_mc nogo branch now uses fin.get(i, 1e18) (KeyError T51n at seed 45 after the task change).
- Results G-F (3000 runs): $305k P50 / $340k P80 (rc7 $299k / $336k), over 2031-01-16 P50 / 2032-01-09 P80 (rc7 2030-11-01 / 2031-10-03, +11 / +14 wk), P(attempt flown) 29 %, flown and <= 25 kg 27 / 28 %. Gate A 2028-03-01, gate B 2028-06-22. Hours P50 7,270 (+550).
- Decomposition (cost/ablate_rc8.py, 2,000 runs): extra hours +$0.6k and +9.8 wk (crew-limited, the main date driver); new BOM lines +$6.2k; flare event +$22 and +0.2 wk (off the critical path). rc7 results kept in cost/out/results_rc7.json; delta in out/rc8_delta.json. Report Sec. 12A.
- Needs matplotlib (pip install matplotlib) for build_report.py. Rerun: python3 cost/build_cost.py 3000 (about 9 min, background), python3 cost/ablate_rc8.py 2000, python3 cost/build_report.py.
- Not priced: GL engine (+0.305 kg), MR1 leak coupon, engine-out at dash (dead core lands 0/8), servo back-drive test, second fairing iteration. Gear fairing drag uncertainty is carried by the dash chance, not by cost.
