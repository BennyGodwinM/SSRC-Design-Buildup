"""Markdown for Revision B (2026-12-11): mass closure, fin redesign, CFD refinement. Numbers come from analysis/*.json and params."""
import json, os
from .design import ROOT, load
def J(n): return json.load(open(os.path.join(ROOT, "analysis", n)))
def section(fig):
    r = J("revB_results.json"); ff = J("fin_flutter.json"); P = load(); perf = r["performance"]; alt = perf["by_altitude"]
    mr = P["mass_reductions"]; tot = sum(m["kg"] for m in mr)
    rows = "\n".join(f"| {m['id']} | {m['text']} | {m['kg']:.2f} | {m['risk']} |" for m in mr)
    sc = ff["screen"]["cases"]; sh = ff["shell"]
    alt_rows = "\n".join(f"| {int(h)/1000:.0f} | {a['TD']['1.02']:.3f} | {a['TD']['1.1']:.3f} | {a['TD']['1.2']:.3f} | {a['maxM']:.2f} | {a['maxM_m15']:.2f} |" for h, a in alt.items())
    b5_rows = "\n".join(f"| {int(h)/1000:.0f} | {a['TD']['1.02']:.3f} | {a['TD']['1.1']:.3f} | {a['TD']['1.2']:.3f} | {a['maxM']:.2f} |" for h, a in r["rev_b5"]["alt"].items())
    B5 = f"""
### B5. Three-dimensional CFD: wing, tail and fin drag (2026-12-12) - this reverses part of B4

A second-order 3-D Euler run (rhoCentralFoam, 254 thousand cells, 12.5 mm surface cells, M1.1, 3 km; sharp closed body with the area-rule area distribution plus wing, tail and fin) settled to {r['rev_b5']['F3d_N']:.0f} N pressure drag (changes under 0.1 percent over the last 0.5 ms). The axisymmetric run of the same body alone gives {r['rev_b5']['F_axi_N']:.0f} N, so wings, tails, fin and interference add **{r['rev_b5']['increment_N']:.0f} N**, against 27 N from the area-rule model. A hand check with the swept-wing normal-Mach rule supports the size: the wing (mid-chord sweep 51 degrees) and tail (42 degrees) have subsonic normal Mach number at M1.1 and add almost nothing, but the **fin (14 degrees mid-chord sweep, 5.5 percent thick) gives about 320 N** from a biconvex section. The fin is therefore the dominant lifting-surface drag, and its thickness increase in B2 costs about 100 N at M1.1, not the "less than 1 N" the old model said.

`aero.py` now takes this increment from the CFD (`cfd_wing_tail` in params, scaled with 1/beta). Result with the same mass and engine:

| Altitude [km] | T/D M1.02 | T/D M1.1 | T/D M1.2 | Max level Mach |
|---|---|---|---|---|
{b5_rows}

**This means the present SSRC-1 cannot reach M1.02 below about 6 km.** Caveats: the mesh is coarse (tips of the 4 percent wing are under-resolved, so some of the increment may be numerical dissipation; a refinement study is the first check), and only M1.1 was run. The cause is understood and fixable in the design: sweep the fin so that its normal Mach number is subsonic (mid-chord sweep above about 25 degrees at M1.1, 34 degrees at M1.2) and re-check thickness for flutter; a fin with 55 degrees leading-edge sweep and a similar area removes most of the 320 N in linear theory. This needs a Cn_beta and flutter re-sizing, so it is not yet in the baseline. The Monte-Carlo (analysis/montecarlo.json, 3 to 5 km, 73 to 93 percent prize success) was run before this correction and is stale again.
"""
    return f"""
## Revision B: closure of the mass, fin and CFD items (2026-12-11)

Revision B supersedes the corresponding numbers elsewhere in this report where they differ. It records three results: the mass cap is met, the fin has a flutter margin, and the CFD refinement found and corrected a large error in the area-rule drag model that changes the performance conclusion.

### B1. Mass reduction (cap met, margin small)

The six reductions from the previous workbook are now applied in `params/ssrc1.json` (`mass_reductions`) and flow through `mass.py`, the workbook and the stability model. Total removed {tot:.2f} kg. The fin gained 0.05 kg (spar caps), and fuel rose to {P['mass_kg']['fuel']:.2f} kg because the closed mission fuel changed with the drag correction (B3). Result: **{r['mass']['after']:.2f} kg against the 24.9 kg cap, margin {24.9-r['mass']['after']:.2f} kg** (previously 25.55 kg, 0.65 kg over). The 3 percent contingency is thin for an unbuilt airframe; the margin is therefore a statement about the model, not about a weighed aircraft.

| ID | Reduction | kg | Main risk |
|---|---|---|---|
{rows}

The wing skin pair was thinned from 0.90 to 0.66 mm per face (MR4); re-run FEA gives a first bending mode of 327 Hz (336 Hz before), still far above the flutter-critical range.

### B2. Fin redesign and flutter screen

Method: a CalculiX S8R composite-shell model of the fin (CFRP skins, foam core, spar-cap strip, root clamped; `flutter.py`) for frequencies and static deflection, plus the NACA TN 4197 flutter criterion [R(21)] with an effective shear modulus derived from the sandwich torsion constant and a 0.8 knock-down for root compliance. Acceptance: flutter Mach at least 1.15 times the dive Mach (1.3 at 3 km, 1.2 at sea level). The shell model reproduces the earlier solid-equivalent model (87.7 Hz and 57.6 mm tip deflection against 82 Hz and 57 mm), which supports both.

| Case | Thickness | Spar cap | First bending | Tip deflection at ultimate side load | Flutter Mach / design Mach (sea level) | Root skin stress at ultimate |
|---|---|---|---|---|---|---|
| Baseline | 4.5 % | none | 87.7 Hz | 57.6 mm | 1.18 | 298 MPa |
| **Revised (adopted)** | **5.5 %** | **0.6 mm over 25 to 45 % chord** | **{sh['freq_Hz'][0]:.0f} Hz** | **{abs(sh['tip_static_mm'][1]):.0f} mm** | **{sc['sea level']['ratio']:.2f}** | **{ff['root_skin_stress_MPa']:.0f} MPa** |

Fin mass {ff['mass']['total']:.3f} kg. At 3 km the ratio is {sc['3 km']['ratio']:.2f}. The thickness increase costs less than 1 N of drag in the engineering model. The root skin stress is a beam estimate and is the next number to check against a laminate allowable. **Limit of this evidence:** TN 4197 is a screening rule; the transonic dip, control-surface and root joint effects need a ground vibration test and an unsteady (doublet-lattice or CFD-coupled) flutter analysis in Phase 4. No flutter-margin claim should be read as a clearance.

### B3. CFD refinement: the discrepancy is explained, and it was an error in the area-rule model

{fig("cfd_axi.png", "Figure B1. Axisymmetric Euler CFD at M1.2, 3 km (second-order, vanLeer). Left: pressure ratio around the revised body. Centre: wall pressure. Right: cumulative axial pressure force on the outer wall for the previous and revised aft bodies.")}

**Solver verification.** A 10 degree half-angle cone at M1.2 gives a surface pressure of {r['cone']['TM_pc_over_pinf']:.4f} p_inf from Taylor-Maccoll theory (shock angle {r['cone']['TM_beta_deg']:.1f} degrees); the second-order rhoCentralFoam wedge model gives a cone pressure force of {r['cone']['cfd']['f1']:.0f} N (13 thousand cells) and {r['cone']['cfd']['f0.5']:.0f} N (3 thousand cells) against {r['cone']['D_TM_N']:.0f} N from theory, a difference of 2 percent.

**Open-inlet body.** The CFD geometry is now the real body of revolution: sharp cowl lip (1 mm edge blending to the full wall over 0.15 m, a design change in `design.py`), the diffusing duct bore, an engine-face outlet carrying the engine mass flow, a closed aft body with the nozzle jet imposed at the design thrust (exit pressure 1.6 p_inf, 630 m/s), on a five-degree wedge mesh with 0.5 mm cells at the lip. Mesh levels: 6.7, 13 and 28 thousand cells (f = 0.35, 0.5, 0.75).

| Body | Mesh f=0.35 | f=0.5 | f=0.75 | Area-rule model |
|---|---|---|---|---|
| Previous aft body (bulge 0.147 m radius, taper starting at 45 % of the engine length), lip + outer wall [N] | {r['old_body']['lip']['f0.35']+r['old_body']['body']['f0.35']:.0f} | {r['old_body']['lip']['f0.5']+r['old_body']['body']['f0.5']:.0f} | {r['old_body']['lip']['f0.75']+r['old_body']['body']['f0.75']:.0f} | {r['equiv_closed']['arearule_N']:.0f} |
| Closed equivalent body with exactly the area-rule area distribution [N] | | {r['equiv_closed']['cfd_N']:.0f} | | {r['equiv_closed']['arearule_N']:.0f} |
| **Revised aft body** (no bulge, taper from 20 % of engine length), lip + outer wall [N] | {r['new_body']['lip']['f0.35']+r['new_body']['body']['f0.35']:.0f} | {r['new_body']['lip']['f0.5']+r['new_body']['body']['f0.5']:.0f} | {r['new_body']['lip']['f0.75']+r['new_body']['body']['f0.75']:.0f} | |

The three meshes agree to 2 percent on the revised body (extrapolated about 495 N). Force bookkeeping excludes the base (a few newtons, carried separately by the engineering model) and does not include additive (spillage) drag, which the momentum balance puts at 0 to -170 N and is not converged; this is an uncertainty of about 15 percent of the fuselage figure.

**What happened.** The closed equivalent body with exactly the area-rule area distribution gives {r['equiv_closed']['cfd_N']:.0f} N in CFD against {r['equiv_closed']['arearule_N']:.0f} N from the area-rule solver, so the earlier 6 to 1 discrepancy was not mainly the blunt nose, the first-order scheme or the coarse mesh. The cause is the truncated 14-term Fourier series in the Ward/Lighthill solver. It was validated only on the Sears-Haack body, whose area curve ends with zero slope. A body whose area falls to zero at the tail with a finite slope has a logarithmically divergent series, and a direct quadrature of the same area curve gives D/q = {r['area_rule_direct_M1_DoQ']:.3f} m2 against {r['area_rule_module_DoQ']:.4f} m2 from the module. The fuselage shape had also been tuned against that solver (`opt.py`): its 0.147 m radius bulge at 82 % of the length ended in a 10 degree boat-tail whose expansion fan accounts for about {r['old_body']['body']['f0.5']-60:.0f} N. Removing the bulge and starting the tail taper earlier (axisymmetric scan at f=0.35: {r['aft_variants_f035']['old knots, taper 0.45']:.0f} N, {r['aft_variants_f035']['no bulge, taper 0.45']:.0f} N, {r['aft_variants_f035']['no bulge, taper 0.20']:.0f} N) halves the fuselage pressure drag and removes the dependence on the solver that was wrong.

**Model change.** `aero.py` now takes the fuselage pressure drag from the CFD table in `params/ssrc1.json` (`cfd_fuselage`: D/q = {r['new_body']['DoQ']['1.1']:.5f}, {r['new_body']['DoQ']['1.2']:.5f}, {r['new_body']['DoQ']['1.3']:.5f} m2 at M1.1, 1.2, 1.3) and only the wing and tail increment from the area rule. That increment is still unverified by CFD (a three-dimensional second-order run is the next item) and is the main remaining aerodynamic uncertainty. The revised aft body assumes the engine tail cone fits a 6 degree taper; the vendor drawing must confirm this (test plan Q4).

### B4. Consequence for performance (this changes the Mach recommendation)

Thrust-to-drag with the corrected fuselage drag, mass {r['mass']['after']:.2f} kg, mid-mission mass:

| Altitude [km] | T/D at M1.02 | T/D at M1.1 | T/D at M1.2 | Max level Mach | Max level Mach with 15 % thrust margin |
|---|---|---|---|---|---|
{alt_rows}

At 3 km the earlier figures (T/D 1.24 at M1.1, 1.12 at M1.2, maximum Mach 1.32) fall to {perf['new']['TD11']:.3f}, {perf['new']['TD12']:.3f} and {perf['new']['maxM3']:.2f}. **M1.2 is not reachable at 3 km and needs about 5 km** (T/D 1.03 there, still no margin). M1.1 is a bare pass at 3 km (1.8 percent) and comfortable only from about 5 km. The prize threshold (M1.02 indicated) has a 9 percent excess thrust margin at 3 km and 19 percent at 5 km. **Recommendation: commit to the prize threshold with a 15 percent thrust margin by testing at 4 to 5 km altitude, treat M1.1 as the design point and M1.2 as out of reach for this engine unless the wing and tail drag, the aft body and the engine thrust (rig test) all come in better than modelled.** The mission fuel is now sized for M1.1.

{B5}
**Open items after Revision B:** three-dimensional second-order CFD for wing, tail and interference drag; additive-drag bookkeeping with a converged duct; engine tail-cone envelope; thrust-rig test (docs/thrust_rig_test_plan.md); ground vibration test and unsteady flutter analysis; Benny's decisions on Mach commitment, Boom query and test range remain open.
"""
