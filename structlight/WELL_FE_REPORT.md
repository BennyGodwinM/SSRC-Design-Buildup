# Gear d3 wing-root wheel well: converged sub-model, verdict (structure thread 4, 2026-12-22)
Code: `structlight/wellfe.py` (run `SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.wellfe <h_mm> <tag> [cases]`, env WF_DBL, WF_RIM, WF_RIB1, WF_YIN, WF_WELL), results `structlight/out/wellfe_*.json`, pivot `pivotfe.py`, `pivot_hand.py`. Needs apt `calculix-ccx libglu1-mesa`, pip `gmsh numpy scipy`.

## Model (what it is, what it assumes)
- gmsh meshes the whole exposed wing box plan form (flank y 0.076 m to tip 0.283 m, LE to rear spar) with every feature as a conforming boundary: rounded-rectangle well (56 x 56 mm, R 8 mm, lower skin only), 12-ply doubler x 2.03-2.14 / y 0.06-0.18 m, 24 mm rim, cap strips, aft-only 16-ply fin patch, fin slot, front/rear spar webs, hinge/slot ribs, tip rib. CalculiX S4/S3 shells (quadratic S6/S8 broke equilibrium at knots in ccx and linear S3 gave mesh-noise stresses, so S4 quads). Refinement changes only the mesh, not the structure (the failure of 10.17).
- Loads rebuilt from the run_static cases: pressure on the skins (also on the 0.076-0.12 m strip, +17 % root load), elevon net force at the hinge line applied as spar forces (rear 1.406 F, front -0.406 F), tip-fin ultimate loads at 28 kPa (0.8 arm, swept-fin yaw moment, up fin only) on the slot-edge nodes, stowed-gear inertia 0.30 kg x ult n on the rim. Clamp at the body flank y 0.076 m (global model clamps at 0.12 m, which is inside the well y 0.087-0.143: 44 mm shorter arm).
- Stress: mean membrane stress per element, area-averaged to nodes within the same laminate (raw quad stresses are noisy), then ply FI of the laminate (same Laminate class, 0.55 knock-down as the global model). FI is judged at >= 2 mm from the well edge (point-stress criterion); the edge value is singular-ish (not converged, see below).
- Not modelled: foam (same as global), bulge shell/door as structure (non-structural fairing, conservative), bond-line peel at the doubler drop-off, buckling.

## Convergence (governing index: lower skin 2-10 mm from the well edge, ultimate)
| h near well | 2.5 mm | 1.6 | 1.0 | 0.7 |
|---|---|---|---|---|
| LC5 ring FI | 0.705 | 0.801 | 0.852 | 0.842 |
| LC2 ring FI | 0.503 | 0.566 | 0.602 | 0.596 |
| FIN+LC3 ring FI | 0.341 | 0.329 | 0.344 | 0.330 |
| LC5 edge (0-10 mm) | 0.927 | 1.007 | 1.238 | 1.361 (not converging) |
Converged to 1-2 % between 1.0 and 0.7 mm. Baseline without well also converges (LC1 0.23/0.25/0.26, LC5 0.89/0.95/0.93 at 10/5/3.5 mm).

## Results, booked doubler (12 plies + 6-ply rim), converged
LC5 (servo stall) 0.85 -> MS +0.18; LC2 0.60 -> +0.67; LC4 0.54, LC8 0.50, LC1 0.17, FIN+LC3 0.33, FIN+LC2 0.25, FIN+LC8 0.17, LC3 0.10. Upper skin over the well (plug) 0.26 at 1.6 mm. Governing case is LC5 (servo stall, load set by the DA 26 peak torque, not by q, so the 28 kPa cap does not relax it).
Failure probability (P(FI x scatter > 1), lognormal): LC5 22 % with sigma 0.21 (the old MC total), 17 % with 17 % load sigma, 0.1 % if the stall load is treated as deterministic (5 %); LC2 0.8 %; every other case < 0.1 %.
Sensitivity (hw 1.6, LC5 ring FI, scale x1.06 for converged): bare well 1.28 (-> 1.36, FAILS), 6 plies 0.94, 12 plies 0.78, 12 + rim 0.80 (rim only lowers the edge FI 1.18 -> 1.01), 18 + rim 0.68, clamp at y 0.060 (softer root) 0.87 (+9 %), rib 1 moved to y 0.15 m 0.79 (no change), rib 1 deleted 0.815 but FIN+LC3 near the root rises 0.50 -> 0.92.
Doubler really needed: 12 plies. 6 plies leaves MS ~0 on LC5; 12 plies +0.18 (about +0.09 with a softer root); 18 plies +0.39. Mass (carbon 0.194 kg/m2 per ply, doubler 8.3e3 mm2 after clipping at the flank): 6 plies 0.0097 kg per side, 12 plies 0.019, 18 plies 0.029, rim 0.005 per side; booked 12 + rim = 0.049 kg both sides (10.17 booked 0.056). Going to 18 plies adds 0.039 kg both sides for +0.2 MS on LC5.

## Rib 1 (CAD clash at y 0.120-0.132 m)
Full-depth rib across the 56 mm well is impossible (wheel). Interrupting it at the well (what the model has) and moving it to y 0.15 m are both fine for the well (ring FI 0.80 vs 0.79). Deleting it is not (FIN+LC3 root-band FI 0.92). Recommend: move rib 1 to y 0.15 m (hinge 1 at 0.132 then rides on the spar bay reinforcement, check with the CAD thread) or keep it at 0.132 notched to the well outline with 6-ply flanges; do not delete.

## Verdict on d3
ACCEPT FOR DESIGN, CONDITIONAL: converged shell sub-model, 12-ply doubler + rim, rib 1 notched or moved to 0.15 m. MS +0.18 on LC5 (the only thin case), +0.67 on LC2, all FIN cases > +1. The edge 0-2 mm FI exceeds 1 (1.36 and rising) as a notch value: the point-stress criterion at 2 mm is the usual allowance for T700 laminates, but it is an assumed characteristic length, so the 3-coupon bending test (125 N.m + 600 N shear, 10.17) stays mandatory before release and must report the strain at 2 mm from the well corner (pass < 0.55 x 7,600 microstrain). If a coupon fails, fall back to variant c, or raise to 18 plies. Caveats: ccx shells, no foam, bulge not credited, no peel at the drop-off, clamp location choice (+/- 9 %), root band (y < 0.096 m) FI 1.15 on LC5 is clamp-adjacent and not a well result (global shell 0.58 at y 0.12; my clamp is 44 mm further in and the strip adds load): the flank joint itself (skin into the fuselage ring) needs its own check.

## Fin zone, disagreement with the global model (NOT resolved)
Fin cases FIN+LC2/LC8: upper skin at x 2.18, y 0.19 (forward of the aft patch, cap strip 8 plies) FI 1.3-1.4 (1.0 mm mesh not converged, noisy) versus 0.62 in the global shell. Before trusting either, rerun finfit_g with the new load set; the CFD note (235 mm straight fin, sideslip 3 deg, root bending 17.1 / 15.9 N.m) is a flight condition, the model uses ultimate 57.7 N.m (old CFD x 28/59 x 0.8), so there is room, but the sideslip design condition (3 deg vs ultimate) is not stated.

## Job 2: pivot x 1.74 m (8 mm Ti hat, 360 deg band), parametric
Hand (`pivot_hand.py`): saddle 60 x 50 mm: bond shear MS +1.2 but peel MS -0.12 (roll 77 N.m plus 578 N x 8 mm) and skin shear at the saddle edge 59 MPa vs 49.5 allowable (MS -0.16, needs one more ply, 0.45 mm). Saddle 100 x 80 mm: peel +2.7, skin shear +1.25, bond +8; 120 x 100: +5.9 / +2.35. So the footprint must be at least 100 x 80 mm (or a 60 x 50 mm hat on a 100 x 80 mm doubler). Shell FE (`pivotfe.py`, 0.4 mm shell R 96.6 mm, band 0.8 x 20 mm 7075 sharing nodes, rigid saddle) is singular at a small rigid patch edge (FI 28-135 with and without band, mesh dependent): a 60 x 50 mm rigid hat on a bare 0.4 mm shell is rejected by FE as well; band stress 3.1 GPa at the patch edge is a point-load artefact, not a margin. Needs: deformable hat model and the 100 x 80 mm footprint rerun. Hat pedestal bending (8 mm, Ti 1 mm wall) and the band as ovalisation stiffener NOT yet checked.
