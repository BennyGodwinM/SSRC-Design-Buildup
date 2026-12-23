# Drag-cut CFD thread: handoff (PR #100, branch claude/project-thread-ha1xui, based on PR #86)

Method: PR #86 pipeline (cfd/converge/run.py) with OpenFOAM v2406 rhoCentralFoam (Euler, not v1912), medium mesh (about 255k cells), M1.05, 8 km (q 27.47 kPa), Sref 0.25 m2. Baseline "g2c" = CAD G.2 long skin (body csv area_curve_G2_long.csv, CAD wing/canard/up fins, plume stand-in) impulsive start 56 ms; variants mapped from it, 36 ms (`--base-cfg g2c fmap <cfg> 1.05 0`). Own database `cfd/converge/results/runs_dragcut.jsonl` (mirrored to /mnt/project-files/cfd_dragcut/). `split_dc.py` splits pressure drag by component and body station.

## Setup in a fresh container
apt repo https://dl.openfoam.com/repos/deb (key https://dl.openfoam.com/pubkey.gpg, noble), `apt-get install openfoam2406 openmpi-bin`; `pip install scipy numpy pyvista trimesh cadquery networkx`; `source /usr/lib/openfoam/openfoam2406/etc/bashrc`. Run from cfd/converge. 4 cores: baseline 80 min, mapped case 45 min. Never run CAD or other heavy work during a case (MPI busy-wait).

## Pitfalls found
- The old g2c plume stand-in was a solid with a flat end cap: it carries +164 N of wake suction. Use airframe-only force (body + canard + wing + fins + annulus) or the cone plumes (plumeC/X/D in ext_geom.py). Deltas in this thread are airframe-only.
- The equivalent body (OML minus inlet capture) starts with a flat 11.2 cm2 face and steep area growth (11 to 70 cm2 in 0.12 m): about 71 N on x<0.12 m, mostly an equivalent-body artefact (pointed nose bound: -14 N, more unresolved).
- split_dc labels: dorsal fin falls under "wing" (|y| small).
- E3 fillet solid (dc_geom.fillet_item) valid in OCC but STL has 36 open edges; config dc_fil20 not yet runnable.

## Results: see results table in cfd/dragcut/RESULTS.md

## State at 21:30Z (update this file as cases land)
- Done: baseline, control, plumes (C/X/D), pointed nose, E1 fin 40/45, 235 mm swept fin, E2 x0.75, E5 dorsal, sideslip 3 deg for baseline, 235 mm swept, dorsal (beta_dc.py). RESULTS.md has the tables.
- Queued unattended (cfd/dragcut_queue8.sh then queue9.sh): dc_fin235s (235 mm straight fin, 18.1 deg) at alpha 0 and beta 3, then dc_gear_d3 (gear_d3 files as of 2026-12-22 21:55Z; gear_d2 was never run, config dc_gear_d2 exists; nose pocket NOT included) and dc_gear_c, all `fmap` from the g2c baseline (`--base-cfg g2c`). Results land in cfd/converge/results/runs_dragcut.jsonl; run `python3 split_dc.py <case> 8000 1.05` and `python3 beta_dc.py <case> 8000 1.05 3 tip|dorsal` for splits; sum body+canard+wing+fin+base for the airframe number; Cm is in the run row (about x 2.0066 m).
- Not done: E3 fillet (dc_geom.fillet_item valid, STL not watertight: fix by building the fillet with a tangent-free arc or different union order, config dc_fil20), E4 fairing A2 vs plain and 2.70 m body (radius tables in /mnt/project-files/invention/p550/bodyopt/), flow-through inlet on G.2 (hollow OML, engine-face outflow, lip refinement; estimated more than 2 h), canard-only 3% (low priority), combined E1+E2.
- Known quirks: run.py arest restores a missing variant mesh and re-converts a binary state; any split/beta script run on a case re-reconstructs its fields in binary, which is why arest removes a stale `.ascii` marker. Do not run CAD builds while a case is running.
- Sideslip: CFD Cn_beta about x 1.55 m is +0.58 baseline, +0.42 swept 235 mm, +0.17 dorsal (Euler, per rad).

## Update 22:50Z
- Straight 235 mm fin done (alpha 0 +2.3 N, sideslip in RESULTS.md). gear_d3 (files of 21:55Z) is running; queue 10 (cfd/dragcut_queue10.sh) then runs dc_gear_d3b (now pointing at oml3d/gear_d3b_cadskin, leg cover 15 mm, per coordinator 23:07Z) and dc_gear_c. All results are on the CFD OML (study2 long body csv area_curve_G2_long.csv), which differs from the CAD part-set skin by +7 mm at x 1.5-1.8 m and -11 to -23 mm at x 2.2-2.4 m: flag this in reports. gear_d2 was never run.
- To read a gear case: `python3 split_dc.py cv_g2c_dc_gear_d3_M105_h8_a0 8000 1.05`; airframe = body + canard + wing + fin + base (gear fairings are labelled wing/body by the radial test, so quote the sum and the delta by part against the baseline split). Cm is in the runs_dragcut.jsonl row / log line.

## Update 23:00Z (coordinator)
- gear_c dropped. Queue 10 runs only dc_gear_d3b after gear_d3 finishes. The CAD part-set skin (skin_G2_long.json) is now authoritative; the CAD thread will export a CFD-ready OML of that skin with gear_d3b. Next case for a successor: jet-on dash drag at M1.05, 8 km, alpha 0 on that OML with the cone plume (item plumeC, M1.05 jet exit radius 47 mm swelling to 55 mm) and compare with the 226 N cone-plume baseline (total, plume included; airframe-only 212.9 N). Steps: copy the CAD export, add a body/CFG entry in ext_geom.py/run.py (pattern: dc_gear_d3 in run.py CFG, CADDIR_GEAR in ext_geom.py), run `abase <cfg> 1.05` (about 80 min) with `--tag g2c --alt 8000`, then split_dc.py.

## Update 23:55Z
- gear_d3 (+75.1 N): by x band on wing-labelled faces, +66 N at x 1.90-2.00 m (front face of the wing-root bulge), cover about +9 N, aft bulge +12 N. split_dc.py now writes wing_label_by_x_N and wing_label_by_y_N for such comparisons.
- d3b was killed at 7 ms (superseded). Queue 12 (cfd/dragcut_queue12.sh) runs dc_gear_d3c (gear_d3c_cadskin, bulge 9.3 mm, 60 mm blends) then dc_gear_d3cT (grown tail, area_curve_G2_long_tail.csv = long body csv + CAD tail growth, peak +23.6 cm2 at x 2.45 m, with d3c fairings; owner needs +3 N resolution, low priority). Owner target: gear case at most +40 N over the 215.7 N baseline.

## Update 01:10Z
- gear_d3c +114.6 N (hot spot x 1.90-2.00 m, |y| 0.08-0.15 m, where the bulge meets the swept wing LE x = 1.6745 + 2.04|y|); gear_d3d (queue 13) running, then dc_gear_d3cT (grown tail, d3c fairings, low priority). Compare each gear case with split_dc.py (wing_label_by_x_N / _y_N) against results/splitdc_cv_g2c_g2c_M105_h8_a0_base.json (airframe = body+canard+wing+fin+base).

## Update 01:35Z: how to run another gear case (recipe for a successor)
1. Check `ls /mnt/project-files/cadasm/g2/oml3d/gear_<x>/` has MAINGEAR_FAIRING_R/L.step (or the single fairing; list the names in CADDIR_GEAR).
2. In cfd/converge/ext_geom.py add `"cad_gear_<x>": ("/mnt/project-files/cadasm/g2/oml3d/gear_<x>", ("MAINGEAR_FAIRING_R", "MAINGEAR_FAIRING_L"))` to CADDIR_GEAR (the import shifts each part by (0.3, 0, 0.4) mm so the union is watertight); in run.py add `"dc_gear_<x>": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_<x>", "plume")` to CFG.
3. Build and check the STL is watertight (trimesh `is_watertight`) with ext_geom.build(...) before queueing; no other CPU work while a case runs.
4. Queue (cfd/dragcut_queue14.sh is the template): `python3 run.py --params params/ssrc1_revG2long.json --tag g2c --alt 8000 --body-csv /mnt/project-files/cadasm/g2/area_curve_G2_long.csv --base-cfg g2c fmap dc_gear_<x> 1.05 0` (about 45 min), then `python3 split_dc.py cv_g2c_dc_gear_<x>_M105_h8_a0 8000 1.05` after the log line shows CD, and compare with results/splitdc_cv_g2c_g2c_M105_h8_a0_base.json (airframe = body+canard+wing+fin+base; bands wing_label_by_x_N and _y_N).
5. After a container restart: `rm -rf cfd/openfoam/<unfinished case>*` and relaunch the queue (environment, OpenFOAM v2406 and pip packages normally survive; otherwise follow Setup above).
- Gear results so far (delta over 215.9 N airframe): d3 +75.1, d3c +114.6, d3d +78.5, d3e running, d3f next, grown tail (dc_gear_d3cT) last. Target for the fairing is now about +20 N total (six-DOF drag cliff).

## Update 02:10Z
- d3e +69.4 N. bands_dc.py (face-group split of the hot band x 1.90-2.00 m, |y| 0.08-0.15 m: fairing / wing LE / wing lower / wing upper): baseline fairing 0, LE 1.9, lower 0.5, upper 0.6 N; d3e fairing +52.9 N on 188 cm2, wing LE 3.2, wing lower 3.1, wing upper 0.2. So the hot band is the fairing's own surfaces (their forward-facing parts), not the wing reacting. Run on d3f the same way: `python3 bands_dc.py cv_g2c_dc_gear_d3f_M105_h8_a0 8000 1.05`. Case solutions are in cfd/openfoam/ on the container disk (git-ignored; lost if the container is reclaimed, rerun with fmap).

## Successor thread (branch claude/project-thread-1kme1h), 2026-12-23
- Fresh container needs the g2c baseline rebuilt (`abase g2c 1.05`, 80 min); rebuilt baseline is bit-identical to the predecessor's (CD 0.0558533, 383.63 N, airframe 215.85 N). IMPORTANT: the container restarts when a turn ends, killing background runs; stay in a foreground wait loop (sleep < 10 min) while a case runs, `setsid nohup` the queue, and `rm -rf openfoam/<unfinished case>*` before relaunching after a restart. The abase/fmap `done()` check uses the DB name, so rename the old row if you want to rerun a case.
- ext_geom.build_cad now unions gear fairings FIRST: with the wing already unioned the OCC boolean dropped the d3g fairing (+3.8 cm3 instead of +789); d3/d3d/d3e/belly cases give identical volumes in either order. Always check the union volume (trimesh volume of the STL minus cfd_cv_g2c_g2c.stl) before queueing.
- CFD body uses S_body_net (inlet capture removed): 6.6-8.6 mm smaller radius than the CAD OML at x 1.5-2.0, so fairings are more exposed in CFD. S_body_oml matches the CAD BODY_OML within 0.2 mm. `profiles/area_curve_G2_long_omlbody.csv` = long csv with the net column replaced by the OML column; tag g2o (`--tag g2o --body-csv profiles/area_curve_G2_long_omlbody.csv`, `--base-cfg g2c`) gives the true-skin set.
- Results (airframe delta over 215.85 N, net body, M1.05 8 km): belly gear_c +40.4 (undersized), c2 +19.6; wing-root d3g +21.3 (does not enclose leg), d3h3 +18.4 (Cm about -0.015 vs baseline); d3e +69.4. d3h3 hot band is the forward-facing step at x 1.85-1.90 (+21.8 N, 73 cm2, cp +0.20).
- Queue scripts: dragcut_queue16..23.sh (23 = current: d3h3, g2o baseline, d3h3/d3e/c2 on g2o, c2b, c3b, tail). face-group script used: /tmp/facegrp.py (copied to cfd/converge/facegrp_dc.py).

## Update 2026-12-23 14:15Z (successor)
- OML-body results (airframe delta over its own baseline 291.7 N airframe / 479.2 N total, M1.05 8 km): d3h3 +16.0, d3h5 +30.5, d3e +52.9, d3h6 +12.6 (total +8.8; dCL -0.031, dCm +0.0062), d3h7b +13.1 (total +8.5; dCL -0.026, dCm +0.0033). Net body: gear_c +40.4, c2 +19.6, d3g +21.3, d3h3 +18.4, d3h4 +46.3, d3h5 +57.8. The OML body (tag g2o, profiles/area_curve_G2_long_omlbody.csv) closes the 50 cm2 inlet face as a solid nose (baseline airframe 291.7 N, nose x<0.12 m 144 N), so only deltas are meaningful.
- STL-only fairings (d3h6/7/8): the exported mesh had back-to-back duplicate cap faces at the knife-end; cfd/converge/fixfair_stl.py repairs it (merge vertices 1e-4, drop duplicate faces; d3h7 needs the CAD b export). My first cut-and-cap repair gave a wrong d3h6 (blunt aft wall: +32.9 N, CL -0.020); discarded. Union with the baseline STL via trimesh boolean engine manifold (pip install manifold3d), pre-write cad/revE/cfd_cv_<tag>_dc_gear_<x>.stl, config entry in run.py CFG is a dummy.
- facegrp_dc.py: face-direction split (forward-/aft-facing, cp) by 0.05 m x band, delta against the baseline case.
- Remaining queue (dragcut_queue28.sh): d3h8b, c2, d3h6b on g2o. Not run: net-body best-of, c2b, c3b, grown tail, flow-through nose, low-speed d3h6 check (needs a new thread: lowspeed_f.py builds the F.1 airframe, not the CAD G.2 skin).

## Final true-skin ranking (2026-12-23 16:50Z, successor thread; PR #128)
Airframe delta over the own baseline (OML body g2o, M1.05, 8 km, alpha 0, medium mesh); total force incl. plume stand-in; dCL/dCm (Sref 0.25 m2, about x 2.0066 m):
| case | airframe N | total N | dCL | dCm |
|---|---|---|---|---|
| belly c2 | +10.6 | +8.2 | +0.0005 | +0.0012 |
| wing-root d3h6 (original STL) | +12.6 | +8.8 | -0.031 | +0.0062 |
| d3h7b | +13.1 | +8.5 | -0.026 | +0.0033 |
| d3h6b | +15.5 | +10.6 | -0.027 | +0.0043 |
| d3h3 | +16.0 | +11.1 | -0.007 | -0.0133 |
| d3h8b | +18.9 | +14.0 | -0.027 | +0.0032 |
| d3h5 | +30.5 | +23.5 | +0.0 | -0.0048 |
| d3e | +52.9 | +49.2 | -0.024 | -0.0079 |
Net-body (inlet capture removed; fairings 7-9 mm more exposed, overstates by 2-27 N): c2 +19.6, d3g +21.3, d3h3 +18.4, gear_c +40.4 (undersized), d3h4 +46.3, d3h5 +57.8, d3e +69.4.
Not run: net-body best-of, c2b, c3b, grown tail, flow-through nose, low-speed check (own thread).
