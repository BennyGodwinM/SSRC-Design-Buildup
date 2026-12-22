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
