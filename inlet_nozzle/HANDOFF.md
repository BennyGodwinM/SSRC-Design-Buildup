# Inlet and nozzle workstream handoff (2026-12-18)

Branch `claude/project-thread-h70ud3`, stacked on the Rev E branch (PR #12). Everything lives in `inlet_nozzle/`; nothing outside it was edited.

## Run order
`python3 inlet_analysis.py; python3 nozzle_analysis.py; python3 thermal_analysis.py; python3 duct_design.py; python3 thrust_effects.py; python3 doors.py; python3 cad_inlet_nozzle.py; python3 drawings.py; python3 figures.py; python3 build_report.py` (about 1 min). Needs `scipy matplotlib cadquery markdown openpyxl`.
CFD (needs `apt install openfoam`, ephemeral, git-ignored under `cfd/openfoam/`): `X0=0.05 TH=2.8 python3 inlet_cfd.py 1.1 0.35 1.0` (Euler body+duct, ~5 min each at 4 cores), `python3 duct_rans.py <tag> <L0 m> <half_angle> <M> <h_m> <iters>` (viscous duct, slow, needs >=1500 iterations; check mass flow/demand ~1).
Outputs: `results/*.json`, `figs/`, `drawings/`, `cad/` (STEP/STL), `REPORT.html|md`, `SSRC1_RevE_InletNozzle_Workbook.xlsx`, `chapter.json` (deliver/README.md schema).

## Key findings (details in REPORT.md)
1. Pitot inlet stays. Spike gains <=0.11 % recovery at M1.1.
2. Duct loss is 2.0 % (viscous RANS, optimistic) to 4.6 % (1-D, conservative) for Rev E, not the 1.5 % in the engine model: -8 to -49 N, T/D -0.01 to -0.05 at M1.1, 9,840 ft. 2.8 deg half-angle does not separate (RANS, `duct_simple.py`). In the 1-D model a constant-area throat 0.05 m instead of 0.20 m recovers about 21 N with no CFD body-drag penalty (duct interior grows 3 L, not tank volume).
3. Throat chokes at low speed at altitude; blow-in doors ~1.8-2.2 in2 needed.
4. Keep fixed convergent nozzle (NPR 3.4-3.9).
5. Aft skin must be titanium; ground run is the thermal case (skin 620 F with 4 mm blanket and no cooling air). Layers fit 5.9 mm of 6.0 mm aft.
6. Engine casing must taper (envelope radius 3.18 in at engine exit vs casing 4.61 in).

## Caveats
- Duct loss, diffusion effectiveness, hot-wall temperatures, blanket conductivity are assumptions.
- Euler CFD engine-face recovery is not converged (24 ms); only forces and mass-flow ratio are used.
- Head boundary-layer separation screen (`diffuser_bl.py`) gave separation everywhere and is NOT credible; kept for the record only.
- STEP/STL import not tested in FreeCAD.
- Separation at 2.8 deg: none in incompressible RANS (thin layer, no alpha, no distortion). `duct_rans.py` (compressible) did not converge; do not use.
