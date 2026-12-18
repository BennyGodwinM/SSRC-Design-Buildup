# Fuselage structure workstream handoff (2026-12-18)
Branch claude/project-thread-6fyw4l, stacked on Rev E branch claude/project-thread-7fbkyc (PR #12). Files only under `fuselage/` and `src/ssrc/fus_*.py`.

Run order (from `src/`): `python3 -m ssrc.fus_core; fus_thermal; fus_size; fus_fea; fus_cad; fus_report`. Needs scipy, matplotlib, openpyxl, cadquery, `apt install calculix-ccx`. Whole chain < 1 min.
- `fus_core.py` geometry/materials/load envelopes (6 g, canard, landing); `fus_thermal.py` shield options + soak; `fus_size.py` DESIGN dict (zones, plies, frame pitch) + analytic margins + mass + bending frequency; `fus_fea.py` CalculiX S4/B31 model (LC1 pull-up, LC2 fin+roll, LC3 engine, buckling, thermal); `fus_cad.py` STEP; `fus_report.py` figures, xlsx, HTML, `fuselage/chapter.json`.
- Key results: see `fuselage/SSRC1_Fuselage_Structure_Report.html` Sec. 1. Structure 3.09 kg vs 1.05 kg allocation (decision for integration thread). Thermal is the driver; aft 10 in must be Inconel; rigid hot/cold joint at x=2.55 m is NOT acceptable (use slip flange).
- ASSUMED: casing temperature profile, 120 g/m2 ply 0.14 mm, knock-downs, landing/chute loads, Z5 300 C. Duct tube not in FEA. FreeCAD not verified.
- Next: local hatch/root-frame/slip-joint FEA, vendor casing drawing, pseudo-test panel, mass-closure decision.

## Fin-root stiffness (2026-12-18, fin PR #28 request: >= 9.6 kN·m/rad, target 13)
`FUS_VARIANT=lean2 python3 -m ssrc.fus_finroot` -> fuselage/data/finroot_lean2.json. CalculiX: unit roll couple at the fin frames (x 2.62, 2.72 m) reacted at the wing frames; K = M / (twist between fin and wing frames) = **54 kN·m/rad** with no extra frame, 63 to 71 with Ti frames of 0.04 to 0.07 in depth (solid sections modelled). Four times the 13 target, so the 0.10 kg row is for local load introduction, not stiffness. Assumes rigid wing roll reaction and ideal bonded/bolted joints; slip joint and bolt flexibility not modelled (knock down by 2 for the fin thread's check).
