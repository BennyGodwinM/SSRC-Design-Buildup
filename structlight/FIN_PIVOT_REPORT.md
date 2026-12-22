# Fin-zone skin and gear pivot structure, Rev G.2 rc7 (structure thread 5, 2026-12-22)
Code: `structlight/wellfe.py` (new env WF_SWEEP, WF_FINBAND, WF_FINEDGE, fin-zone profile output), `finfit_g.py` (new env FF_ARM, FF_PYA0, FF_CAPN, near-spot output), `pivotfe2.py` (new deformable pivot model). Results: `structlight/out/finfit_bondrc7*`, `wellfe_R*/P*/B*`, `pivotfe2_*`. Run set-up and cleanup as in HANDOFF.md.
Baseline: rc7 (e1de741) with the CAD part-set skin; 235 mm straight tip fin, 28 kPa cap, aft-only 16-ply patch (xi 0.34, y 0.15-0.25 m), 8-ply cap strips, fin moment x0.80 arm.

## Job 1: which model is right for the upper skin at x 2.18 m (85.8 in), y 0.19 m (7.5 in)?
| Model | FI at or near the spot (ultimate) |
|---|---|
| Global shell (wingstruct, 28 kPa, 235 mm fin, rc7 layup), core window | 0.58 (LC2), 0.47 (LC3), 0.60 (LC8); outside the window 0.46-0.57 |
| Solid sub-model with the real fitting (finfit_g, C3D8I, block + angles + double ribs, boundary displacements from the global shell) | patch skin 0.15-0.24 in y 0.17-0.21 m; block 0.13-0.15, angle 0.13-0.14, rib 0.08-0.09 |
| Conforming shell model wellfe, fin load as min-norm nodal forces on the slot-edge skin nodes (WF_SWEEP=0) | 1.34 (slot mesh 4 mm), 1.18 (2 mm); spreading the load over a 0.4-0.8 in (10-20 mm) bonded flange: 1.03-1.05; with the booked swept-fin yaw term 1.40 (FIN+LC2) |
The wellfe value is not converged and is set by how the load is introduced. Its FI profile rises steeply toward the slot (U skin, FIN+LC2: 0.51 at y 0.15, 0.71 at 0.17, 1.10 at 0.18, 1.68 at 0.19, 3.0 at 0.20, 7.1 at 0.21 m), so the 1.0 contour moves with the mesh and the load spreading, i.e. it is the tail of the nodal-load singularity, not a far-field stress. The solid model carries the same load through block, angles and ribs (the real path) and gives 0.15-0.24 for the skin at the same place; the global shell excludes a 1.2 in (30 mm) band around the slot for the same reason.
**Verdict:** the global shell plus solid fitting stands as the design basis (skin MS about +0.7 or better, hardware MS > +5); wellfe's 1.3-1.4 is a load-introduction artefact of pushing the fin couple into skin nodes and is NOT a reason to add plies. Residual doubt, honestly: the two shell models differ by 2x outside the singular band, so the fin-root bending proof (below) is mandatory, not optional.
Solid-model hot spot at x 2.27 m, y 0.254 m (FI 1.15-1.23) is unchanged with zero fin load (FF_NOLOAD): boundary artefact at the patch edge, as in F.2; not a fin result.
**Flight-load check.** CFD fin root bending at M1.05, 3 deg sideslip, q about 28 kPa: 17.1 N.m windward (12.6 lbf.ft), 15.9 leeward. The ultimate used here is 56 N.m (41 lbf.ft) (old CFD x 28/59 x 0.8 arm). Limit = 37.3 N.m, i.e. 2.2x the 3 deg value; linear scaling (not verified, tip-fin stall and wing interference ignored) puts it at beta about 6.5 deg at limit. Required: the SAS sideslip limiter must hold beta below about 4 deg at the 28 kPa cap (that leaves 1.6 on ultimate at linear scaling). Add to the test plan: root-bending proof of the fitting at 56 N.m on a wing-root coupon (also covers the shell disagreement).
**What to add: nothing in mass.** Mass delta from Job 1 = 0.

## Job 2: gear pivot x 1.74 m (pivot 0.0893 m, -0.0390 m; standoff 8 mm)
Loads (ultimate): Fz 578 N (130 lbf), Fx 289 N, Fy 258 N, My 127 N.m (94 lbf.ft), Mx 77 N.m (57 lbf.ft).
Model (`pivotfe2.py`): 0.375 mm [45,-45,0] shell R 96.6 mm, bonded doubler (6 plies tapered to 3 over the outer 8 mm), Ti saddle plate on the same nodes, 1 mm Ti box pedestal (beam) to a rigid footprint, 360-deg 7075 band. The old rigid 60 x 50 mm patch was singular; here the saddle and doubler deform.
| Case (h 3 mm / 2 mm) | skin edge FI | doubler FI | Ti saddle MPa | band MPa (7075 Fty 455) |
|---|---|---|---|---|
| saddle 100x80, Ti 1.5 mm, pedestal 50x40, band 0.8x20 | 1.3 / 1.9 | 0.27-0.33 | 303 | 513 (fails) |
| same, band 1.2 x 25 mm | 0.92 / 1.14 | 0.25-0.27 | 219 / 284 | 386 / 369 |
| same, band 1.6 x 25 mm (0.063 in x 0.98 in) | 0.80 / 0.99 | 0.22-0.24 | 206 / 275 | 277 / 262 |
| Ti 1.0 mm saddle, band 1.2 x 25 | 0.73 / 1.9 | 0.69-0.75 | 310-339 | 283 / 273 |
| no band | 2.4 | 0.33 | 252 | none |
Findings: (1) the 100 x 80 mm saddle in Ti 1.5 mm with a 50 x 40 mm pedestal base and a tapered 6-ply doubler is adequate (Ti MS > +2.0 on Ftu 950 MPa; doubler MS > +1.0). (2) The band booked at 0.8 x 20 mm fails (513 MPa against 455 yield) and must grow to at least 1.2 x 25 mm; 1.6 x 25 mm gives MS about +0.7 on yield. (3) The thin-skin corner at the saddle edge sits at FI 0.8-1.1, rises with refinement (a corner singularity of the abrupt saddle edge), and is NOT proven: require feathered saddle flange, 0.6 in (15 mm) corner radii and a 3-ply doubler extension ring 0.5 in (12 mm) beyond the saddle, and the 3-coupon pivot bend test. (4) Pedestal hat by hand: 50 x 40 x 1 mm box, bending 54 + 29 MPa from the couples, axial 3 MPa, wall buckling 179 MPa against 54: MS > +2; a 30 x 24 mm pedestal also passes by hand but its small footprint makes the saddle fail (Ti 1665 MPa, FI 3), so footprint 50 x 40 mm is the minimum. Flange-feathering FE variant did not converge (not used).
Mass vs booked (MG-110 hat 0.004 kg/side, MG-114 doubler 0.010, MG-115 band 0.045 kg): saddle Ti 1.5 mm feathered about 0.045 kg per side, pedestal hat 0.006, doubler extension +0.004, band 1.2 x 25 mm 0.084 kg per airframe (+0.039, scaled from the CAD figure). Net about +0.16 kg per airframe against the booked pivot items (estimate; CAD thread to confirm MG-110 mass).
**Is the servo-stall load deterministic?** Not fully. LC5 (FI 0.85, MS +0.18, well sub-model) is set by the DA 26 peak torque 5 N.m (not by q), but (a) the 5 N.m is a datasheet peak that varies with supply (7.4 vs 8.4 V) and unit; (b) at the +-5 deg, M1.1, 4 km condition the aerodynamic hinge moment is 7.3 N.m with the CP shift (BUILD_STRUCTURE 8.W), above stall, so the servo is back-driven and the real cap is its holding torque, not its stall rating. FI scales with torque: x1.15 gives FI 0.98, x1.3 gives 1.1. P(fail) = P(FI x scatter > 1), lognormal:
| 12-ply doubler (FI 0.85) | P(fail) | 18 plies (FI 0.68) |
|---|---|---|
| torque sigma 5 %, no strength scatter (fully deterministic) | 0.06 % | 0 |
| torque 5 %, strength 8 % | 4.3 % | 0 |
| torque 5 %, strength 12 % | 10.6 % | 0.15 % |
| torque 10 %, strength 12 % | 15 % | 0.7 % |
| old combined sigma 0.21 | 22 % | 3.3 % |
The 0.55 knock-down already sits inside FI, so the strength rows are upper bounds. Recommendation: bench-measure the DA 26 back-drive holding torque (ground test, extend BT list) and book 18 plies (+0.039 kg both sides) unless the measured holding torque is <= 5.5 N.m.

## Job 3: hinge 1 (y 0.132 m) if rib 1 moves to y 0.15 m
Pivot beam depth at hinge 1: 0.44 in (11.2 mm) at 0.75 c. Without the rib the bearing needs a bonded lug plate (7075 2 mm, 0.35 in x 0.8 in = 9 x 20 mm, bonded to both web faces and the skins): bond area 360 mm2 for R 435 N (98 lbf) ultimate: shear 1.2 MPa vs 7.7 MPa, MS +5; 2 mm pin bearing 109 MPa vs 350 MPa, MS +2.2. Mass about 0.002 kg per wing. The well FE shows rib 1 at y 0.15 changes nothing for the well (ring FI 0.79 vs 0.80); deleting it is not acceptable (FIN+LC3 root-band FI 0.92). Verdict: move rib 1 to y 0.15 m (6-ply flanges), add the lug plate. Hand check only, no FE.

## Mass deltas for the owner thread (kg, both sides unless stated)
Fin zone 0; pivot saddle/pedestal/band about +0.16 per airframe vs booked (band alone +0.039); well doubler: 12 + rim 0.049 vs booked 0.056 (-0.007); lug plates +0.004; optional 18-ply doubler +0.039 (pending servo holding-torque test).

## Open
Saddle corner FI (singular), flange feathering FE, band bond/peel, solid model of the pivot, torque holding test, fin root-bending coupon, flutter on G, fin MC wing-load term.
