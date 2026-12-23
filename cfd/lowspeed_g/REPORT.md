# Low-speed lift and pitch increment of the rc8 gear fairing d3h6b (Rev G.2 rc8)

Thread "Check gear fairing lift at landing". Answers the open item in REPORT_RC8_SIXDOF.md section 7: does the M1.05 increment (dCL -0.031, dCm +0.0062 about x 2.0066 m) hold at landing and takeoff speeds?

## Answer
| Item | M1.05 (transonic thread) | Low speed, 126 kt, fine mesh (medium in brackets) |
|---|---|---|
| dCL, alpha 6 deg | -0.031 | **-0.028** (-0.031) |
| dCL, alpha 10 deg | n/a | **-0.031** (-0.036) |
| dCm about x 2.0066 m, alpha 6 deg | +0.0062 | **+0.0128** (+0.0145) |
| dCm, alpha 10 deg | n/a | **+0.0195** (+0.0223) |
| dCD at constant CL (estimate) | +12.6 N | **+0.0056 to +0.0035 = +3.7 to +2.3 N (0.8 to 0.5 lbf) at 126 kt** |

- **The lift loss carries over.** About -0.028 to -0.031 on Sref 0.25 m2 (2.69 ft2), the same size as at M1.05. At 140 kt landing (q 3.17 kPa, 66 psf) and alpha about 7.5 deg: dCL about -0.029 = **-23 N (-5.2 lbf)**, roughly 12% of a 19 kg landing weight. The six-DOF landing case that used -0.031 (14/24 inside limits) is representative for lift.
- **The nose-up moment does not carry over.** It is 2 to 3 times the M1.05 value: +0.0128 to +0.0195 about x 2.0066 m, i.e. about +5.9 N m (+4.4 lbf ft) at 140 kt, alpha 7.5 deg, and +5.3 N m (+3.9 lbf ft) at 120 kt, alpha 10 deg. Same sign, so the six-DOF low-speed case should be rerun with these values (the previous run used 0.0062). The take-off rotation helped by the nose-up moment is slightly stronger than reported; the landing flare needs the extra canard authority to cancel it (canard sizing is for the six-DOF thread).
- Pressure drag change is negative (-0.0023 to -0.0052) only because the wing carries less lift and induced drag falls; at constant CL the fairing costs +2 to +4 N at 126 kt plus about +0.4 N friction (flat-plate Cf 0.0043 on the +0.034 m2 extra wetted area, ASSUMED form factor 1.1). Not a landing issue.

## Method
- Geometry (build_geom.py): CAD BODY_OML, WING_R/L, CANARD_R/L, UPFIN_R/L from /mnt/project-files/cadasm/g2/oml3d/gear_d3h6b_cadskin, mesh-unioned with manifold3d; fairing case adds MAINGEAR_FAIRING_R/L. All three STLs watertight. Body inlet closed (blunt nose, as in the true-skin M1.05 baseline), no spine, chute blister, plume or nose pocket.
- Solver: OpenFOAM v2406 simpleFoam, k-omega SST, wall functions (no prism layers, y+ not resolved), incompressible, 126 kt (64.8 m/s, M0.19) sea level ISA, nu 1.46e-5 m2/s, Re_L about 1.1e7 on the 2.57 m body. Pipeline from cfd/revE_sweep/lowspeed.py and cfd/converge/lowspeed_f.py (PR #86/#95); only the geometry path is new (ls_g.py). Pressure forces only (viscous stress is not available in this build), averaged over the last 5 writes. Moments about x 2.0066 m.
- Each pair has its own baseline on the same mesh settings, with a distance-refinement region around the fairing (0.02 m at level +1, 0.06 m at base level) in both baseline and fairing meshes. Residual p about 1e-6 to 1e-7, last-5-write spread 0.0000 on CL, CD, Cm.
- Meshes: coarse 117k cells (base cell 0.14 m, surface cell 17.5 mm), medium 289k/282k, fine 769k/747k. Medium and coarse fairing meshes have 2 highly skewed faces (max skewness 4.4, checkMesh flags it); the fine mesh passes checkMesh.

## Mesh sensitivity (alpha 6 deg)
| mesh | dCL | dCm | dCD |
|---|---|---|---|
| coarse | -0.0263 | +0.0139 | -0.0023 |
| medium | -0.0306 | +0.0145 | -0.0028 |
| fine | -0.0279 | +0.0128 | -0.0023 |
Spread across the three levels about +-8% on dCL and +-6% on dCm, not monotonic (no clean grid-convergence order; GCI not computed). At alpha 10, medium to fine changes dCL by 15% (-0.0363 to -0.0308) and dCm by 12%; the fine values are quoted as best estimates, and the full range is the uncertainty: dCL -0.026 to -0.036, dCm +0.013 to +0.022.

## What is and is not modelled
- Fairing is the gear-up (stowed) shape. Gear-down legs, wheels, doors, nose gear and the retract linkage are NOT modelled. With the wheel and leg deployed under the fairing the lift and moment will differ; the fairing here is the best-case baseline.
- Canard deflection 0 deg, elevons 0 deg (landing trim has canard +15 deg at takeoff: not included), no ground effect, no sideslip, no jet. Alpha 6 deg and 10 deg bracket the approach (about 7 to 9 deg at 140 to 126 kt, 19 kg) and rotation (10 to 12 deg at 120 kt) conditions; they were chosen from CL needed for weight with the CFD baseline lift slope, not read from a six-DOF trim table (the report gives only the 12 deg alpha limiter and 72 m/s approach).
- Speed: 126 kt as asked; the six-DOF landing is 140 kt. Coefficients are incompressible, so the shift is Reynolds number only (about 10%).
- Reference area 0.25 m2 as in the M1.05 CFD; the six-DOF wing S is 0.20 m2 in places, so convert by force (N at q), not by coefficient, when comparing.
- Pressure-only forces, wall functions: separation near the wing root at alpha 10 deg is not resolved well; the mesh scatter is largest there.

## Files
build_geom.py, ls_g.py, analyze.py, queue1.sh, results/runs_lowspeed_g.jsonl (all ten runs). Raw cases are in cfd/openfoam (git-ignored). Copy: /mnt/project-files/lowspeed_g/.
