# Rev F retractable gear (thread "Choose lightest compliant gear and launch", 2026-12-22)
Branch claude/project-thread-uekx92, base claude/project-thread-u3c10t. Everything in `gear_f/`; bom.py and other workstreams untouched.
Run from repo root: `pip install scipy matplotlib cadquery aerosandbox openpyxl; PYTHONPATH=src python3 gear_f/src/geom_f.py; ... mass_f.py; ... build_f.py` (reuses ssrc.gear from PR #22).
Outputs: SSRC1_RevF_Gear_Report.html, SSRC1_RevF_Gear_Workbook.xlsx, figs/, out/*.json.
## Decision (Benny 2026-12-22): retractable gear required; skid/dolly/rail options dropped.
## Results
- Boom 3.1/3.6 (web fetch, verify raw page): wheeled or belly landing allowed; retractable wheels compliant.
- E.3 stations fail on Rev E.6 CG: nose load 18-28 % (limit 20 %) and nose bay overlaps avionics pod (PR #78, x 0.40-0.92). Rev F: nose x 0.30 m forward-retracting (bay 0.04-0.34), mains x 2.08 m, y 0.24, H 0.28 m. Scrape 16.8/16.6 deg (body/down-fin tips). Mains sit ahead of the delta LE: external blisters, mount to wing-root frames (E.3 ring crossed the engine casing).
- Mass (kg lo/nom/hi): B custom 90 mm 0.98/1.37/2.06, MC P50 1.47 (P10-P90 1.37-1.58); C 70 mm 0.92/1.27/1.94; A commercial-class 1.76/2.49/3.37; E.3 1.12/1.69/2.51. PLAN ON 1.47 kg, not 1.12. Brake rotor heat sink (32 kJ no-chute stop) is the largest line.
- Drag at M1.1, 3 km: E.3 73 N, B 63 N, C 45 N. T/D with B 1.02/1.07/1.11 at 3/4/5 km (no pod drag). Fixed nose + retract mains: +409 N, rejected.
## Caveats
All vendor masses ASSUMED except anchors (Multiplex GP-14 0.49 kg/unit; JP Hobby 8 kg set 0.622 kg). Ground-roll sim differs from E.6 mission numbers (122 kt touchdown, 1,482 ft no chute here vs 110 kt, 1,035 ft). Nose blister sits in the inlet lip shock zone: needs CFD. Hardpoint mass 0.14 kg unverified by FEA.
## Open
Weigh parts; CFD nose blister + pod; FEA hardpoints; rotor thermal/reflight; reconcile roll model; update bom.py G-rows (Rev F mass thread owns it).

## Update 2026-12-22 (COTS-first, amateur-buildable, Benny standing rules)
- Recommended concept H (COTS hybrid): 3x JP Hobby ER-150 retract (JPH-ER-150-15mmL(O)85, 144 g, rated 20 kg: confirm at 22.9 kg), JP controller/brake module (ER-150JP, 50 g), 82.5 mm brake wheels, custom CFRP legs, mount brackets, doors, steel rotor. Mass see out/mass_f.json (nominal ~1.5 kg, P50 ~1.6). All-COTS JP ER-200 set (JPH-EROLEB-200-SKY-PC21-2.28, 2,445 g, 30 kg) = ~2.9 kg with doors and mount. All-custom floor B 1.37 kg.
- Landing-roll reconciliation (param_f.py): E.6 1,035 ft is ~5 % low under its own inputs (110 kt, mu 0.35 -> 1,086 ft); with 0.5 s brake delay 1,141 ft; 137 kt compact airframe ~1,730 ft, 36 kJ.
- Mount check (mount_f.py, analytic): bearing MS +1.7 on 1.5 mm CFRP doubler (allowable ASSUMED). FEA of root frame and pull-through open.
- Parametric: param_f.gear_mass(m_to, x_cg, x_main, x_nose, V_td_kt, ...). Weight-reduction list in report sec. 8.
- Rotation (6-DOF follow-up, rotation_f.py/station_f.py): sim canard authority calibrated to 165 kt at xm 2.08. Rotation V^2 ~ 81,600(a+0.004), a = CG-to-main arm at full fuel. Thrust/gear height do not matter. Tipback at light-fuel CG limits xm >= 1.96 m: best 133 kt (liftoff 160). 110-115 kt needs ~1.4x canard authority or a tail bumper plus xm 1.91-1.93 (124 kt at 1.93). Chute: no-chute roll 1,450-2,200 ft, with 0.4 m2 chute 630-730 ft, brake energy 30-36 -> 6-13 kJ; keep chute if strip < ~2,500 ft.
- Rev F.1 re-run (SSRC_REV=F, merged PR #74 a7795f5; geom_f.py now reads params/ssrc1_revF.json; out/station_fF.json): CG 1.530 (full) / 1.641 (light) m, L 2.5 m, down-fin tip x 2.352. Feasible stations (nose x 0.30, tipback>=15 deg at light fuel, nose load<=20 %, scrape>=14): xm 1.72-1.83. Recommended xm 1.72 m, H 0.30-0.32 m: rotation ~137 kt (same canard calibration as E.6; no F.1 6-DOF baseline), tipback 15-16 deg, nose load 6-14 %, scrape 14.2-15.9 deg. xm 1.80 gives ~162 kt. Landing at 112 kt touchdown, 22.9 kg: 1,180-1,530 ft no chute (mu 0.35/0.25, 0.5-1.5 s delay), 21-25 kJ; with 0.4 m2 chute ~330 ft/6 kJ.
