---
id: config
num: 3
title: Configuration and parametric source
group: Vehicle
status: draft
blurb: One parametric geometry file drives CAD, OpenVSP, FreeCAD and the analysis chain; geometry, derived quantities, the Rev G.2 rc7 dimensions (fuselage 2.57 m, wing 0.20 m2; parameter file ssrc1_revG2G.json) and the history from Rev E and F.2.
chapters: [config]
links: [cad, aero]
---
::key Wing area (rc7, params/ssrc1_revG2G.json) | {{j:base:params/ssrc1_revG2G.json#wing.area|m2|2}}
::key Span (derived from S and AR; G.2R evaluation file, same S and AR) | {{j:base:analysis/revG2R_eval.json#geom.span|m|2}}
::key Aspect ratio | {{j:base:params/ssrc1_revG2G.json#wing.aspect_ratio|x|1}}
::key Canard area | {{j:base:params/ssrc1_revG2G.json#layout.canard.area|m2|3}}
::key Tip-fin area (four panels) | {{j:base:params/ssrc1_revG2G.json#tipfins.total_fin_area_m2|m2|3}}
::key Fuselage length | {{j:base:params/ssrc1_revG2G.json#fuselage.length|m|2}}
::key Tank (fuel in the parameter file) | {{j:base:params/ssrc1_revG2G.json#mass_kg.fuel|kg|1}}
::status The active geometry is <b>Rev G.2 rc7</b> (<code>params/ssrc1_revG2G.json</code>, SSRC_REV=G2G; geometry values are identical to the G2C file, only the fuel load 4.90 kg, the fuel centroid fractions and the lever list differ): a single JetCat P550 (model P550RG in the file), a {{j:base:params/ssrc1_revG2G.json#wing.aspect_ratio|x|1}} aspect-ratio delta wing of {{j:base:params/ssrc1_revG2G.json#wing.area|m2|2}} (down from 0.25 m&sup2; on F.2), the {{j:base:params/ssrc1_revG2G.json#layout.canard.area|m2|3}} canard of F.2, two tip-fin pairs ({{j:base:params/ssrc1_revG2G.json#tipfins.total_fin_area_m2|m2|3}} in all) and a {{j:base:params/ssrc1_revG2G.json#fuselage.length|m|2}} fuselage (F.2 was 2.50 m; the 0.07 m of tail carries the ABM-1 module, CAD packaging report cadasm/g2, 2026-12-22). Mass bill {{rc5.bill_c01}} incl. C01 ({{mass.total}} ex-C01). Dimensions in this section are read from <code>params/ssrc1_revG2G.json</code>; derived quantities that the file does not store (span, root chord, wing apex) come from <code>analysis/revG2R_eval.json</code>, which has the same S and AR but is an earlier G.2 evaluation (24.07 kg), and are marked. The parameter file name field reads 'Rev G2C' but its mission block still says Mach 1.1 and 3 km (the F.2 design point; rc2c dash is Mach 1.05 at 8 km) and the tip-fin stations are still the F.2 values; both are in the open items.

## Rev G.2 rc7 dimensions at a glance

| Item | Rev G.2 rc7 | Rev F.2 (reference) |
|---|---|---|
| Fuselage length | {{j:base:params/ssrc1_revG2G.json#fuselage.length|m|2}} (mass model scales fuselage rows with 2.5 m: spec key mass_length_m) | {{j:base:params/revF2_spec.json#length_m|m|2}} |
| Wing area / aspect ratio / taper | {{j:base:params/ssrc1_revG2G.json#wing.area|m2|2}} / {{j:base:params/ssrc1_revG2G.json#wing.aspect_ratio|x|1}} / {{j:base:params/ssrc1_revG2G.json#wing.taper|x|2}} | {{f2.geom.wing_area}} / {{f2.geom.ar}} / {{j:base:params/ssrc1_revF2.json#wing.taper|x|2}} |
| Span, root chord (derived) | {{j:base:analysis/revG2R_eval.json#geom.span|m|2}}, {{j:base:analysis/revG2R_eval.json#geom.cr|m|2}} | {{f2.geom.span}}, {{j:base:analysis/revF2_eval.json#geom.cr|m|2}} |
| Canard | {{j:base:params/ssrc1_revG2G.json#layout.canard.area|m2|3}}, AR {{j:base:params/ssrc1_revG2G.json#layout.canard.ar|x|1}}, x_LE {{j:base:params/ssrc1_revG2G.json#layout.canard.x_le|m|2}} | {{f2.geom.canard}} |
| Tip fins, up / down panel height | {{j:base:params/ssrc1_revG2G.json#tipfins.fins.0.height_m|m|2}} / {{j:base:params/ssrc1_revG2G.json#tipfins.fins.2.height_m|m|2}} | {{j:base:params/ssrc1_revF2.json#tipfins.fins.0.height_m|m|2}} / {{j:base:params/ssrc1_revF2.json#tipfins.fins.2.height_m|m|2}} |
| Engine | one P550RG (JetCat P550 with the 6 % deck-law rating), ABM-1 reheat module {{g2c.module}} | one P1000 |
| Tank | {{g2c.tank}} | {{j:base:params/revF2_spec.json#REVE.fuel_kg|kg|1}} |
| Gear plus chute | {{g2c.gear_chute}} (booked) | see section 13 (F.2) |
| Transonic increment scale (CFD calibration) | x{{g2c.drag_scale}} (cfd_inc_scale, rc2c to rc4 chain basis; the rc7 headline books {{rc5.drag8}} at 8 km, section 5) | not applied |
| Bill (ex-C01; incl. C01 {{rc5.bill_c01}}) | {{mass.total}} | {{f2.mass.total}} |

## 3.1 One source of truth

All geometry and numerical inputs are read from <code>params/ssrc1_revG2G.json</code> (with the lever list and overrides in <code>params/revG2G_spec.json</code>; the rc7 run is <code>SSRC_REV=G2G</code>; the rc2c to rc6 runs used the G2C to G2F files), resolved into <code>geom/ssrc_master.json</code> for CAD and OpenVSP. The workflow is that no downstream model carries its own copy of a dimension: the mass model, the aero model, the CFD STL generators and the CAD scripts all rebuild from the file, and a regeneration check perturbs three areas and a canard position and confirms that every model follows [@Vandenbrande]. Changing a parameter regenerates the chain (<code>tools/regen.py</code>), which is why the package builder never edits numbers by hand: every dimension in this section is read from the JSON at build time. Two places still carry values the file does not own: the mass model scales fuselage rows with a 2.5 m body (<code>mass_length_m</code> in the spec) while the geometry is {{j:base:params/ssrc1_revG2G.json#fuselage.length|m|2}}, and CAD packaging (cadasm/g2) was cut on the earlier G.2 provisional file; neither changes the dimensions quoted here.

## 3.2 Wing definition and derived quantities (Rev G.2 rc7)

The delta wing is defined by area <i>S</i>, aspect ratio <i>A\!R</i> and taper ratio λ. Span, root chord and tip chord follow from

$$ b = \sqrt{A\!R\cdot S}, \qquad c_r = \frac{2S}{b\,(1+\lambda)}, \qquad c_t = \lambda c_r $$

and the mean aerodynamic chord, which is the reference length for every moment coefficient, and the leading-edge sweep are

$$ \bar c = \frac{2}{3}\,c_r\,\frac{1+\lambda+\lambda^2}{1+\lambda}, \qquad \tan\Lambda_{LE} = \frac{c_r - c_t}{b/2} $$

With <i>S</i> = {{j:base:params/ssrc1_revG2G.json#wing.area|m2|2}}, <i>A\!R</i> = {{j:base:params/ssrc1_revG2G.json#wing.aspect_ratio|x|1}} and λ = {{j:base:params/ssrc1_revG2G.json#wing.taper|x|2}} the span is {{j:base:analysis/revG2R_eval.json#geom.span|m|2}} and the root chord is {{j:base:analysis/revG2R_eval.json#geom.cr|m|2}} (derived values from the G.2R evaluation file, same S and AR). The trailing edge is straight (unswept) so the leading edge carries all of the sweep, about 64° (derived, unchanged from F.2 because AR and taper are unchanged), which puts the wing in the slender regime where the Jones and Polhamus theories of Section 4 apply [@Jones; @Polhamus]. The wing apex sits at {{j:base:analysis/revG2R_eval.json#wing_x_le|m|2}} from the nose. The G.2 wing is 20 % smaller than F.2's 0.25 m&sup2; (set at Rev G.0, docs/revG/REV_G0.md); the price is landing speed, see 3.5.

::gen aero.planform | Planform from the parameter file with the full-fuel CG and the model neutral points at M0.3 and M1.1 (generator reads the F.2 parameter set; shown as the F.2 reference until it is re-pointed at the G.2C file). | params/ssrc1_revF2.json; analysis/revF2_eval.json (Rev F.2 reference)

| Quantity | Wing | Canard | Tip fins (four panels) |
|---|---|---|---|
| Area | {{j:base:params/ssrc1_revG2G.json#wing.area|m2|2}} | {{j:base:params/ssrc1_revG2G.json#layout.canard.area|m2|3}} | {{j:base:params/ssrc1_revG2G.json#tipfins.total_fin_area_m2|m2|3}} |
| Aspect ratio | {{j:base:params/ssrc1_revG2G.json#wing.aspect_ratio|x|1}} | {{j:base:params/ssrc1_revG2G.json#layout.canard.ar|x|1}} | per-panel height {{j:base:params/ssrc1_revG2G.json#tipfins.fins.0.height_m|m|2}} (up), {{j:base:params/ssrc1_revG2G.json#tipfins.fins.2.height_m|m|2}} (down) |
| Taper | {{j:base:params/ssrc1_revG2G.json#wing.taper|x|2}} | {{j:base:params/ssrc1_revG2G.json#layout.canard.taper|x|2}} | {{j:base:params/ssrc1_revG2G.json#tipfins.fins.0.root_chord_m|m|2}} root chord |
| Thickness ratio | {{j:base:params/ssrc1_revG2G.json#wing.tc|pct|1}} | {{j:base:params/ssrc1_revG2G.json#layout.canard.tc|pct|1}} | {{j:base:params/ssrc1_revG2G.json#tipfins.fins.0.tc|pct|1}} |
| LE station | {{j:base:analysis/revG2R_eval.json#wing_x_le|m|2}} | {{j:base:params/ssrc1_revG2G.json#layout.canard.x_le|m|2}} | {{j:base:params/ssrc1_revG2G.json#tipfins.fins.0.x_le_root_m|m|2}} |

The canard planform follows the same relations with its own area, aspect ratio ({{j:base:params/ssrc1_revG2G.json#layout.canard.ar|x|1}}) and taper. The tip fins are a modelled replacement for the centre fin: the lateral stability (<i>C<sub>nβ</sub></i>) they supply was matched to the centre-fin value, and a hardpoint is kept for a dorsal stub if CFD shows the tip-fin lift slope falling well below the model (30 % in the file's own note, <code>tipfins.centre_fin</code>). The up-fin panels are {{j:base:params/ssrc1_revG2G.json#tipfins.fins.0.area_m2|m2|3}} each and the down panels {{j:base:params/ssrc1_revG2G.json#tipfins.fins.2.area_m2|m2|3}} each, {{j:base:params/ssrc1_revG2G.json#tipfins.total_fin_area_m2|m2|3}} in all; the G.2R evaluation file still lists an old centre-fin area of {{j:base:analysis/revG2R_eval.json#fin_area|m2|2}} (a conflict listed on the status page). The up fins carry the rudders (cf {{j:base:params/ssrc1_revG2G.json#tipfins.rudders.cf|x|2}} in the file's rudder block).

## 3.3 Fuselage and the aft body

The fuselage is defined by a table of axial stations (fractions of the length) and radii. The nose is a smooth ogive-like run from a small tip radius to the maximum radius at about 62 % of the length. The aft stations are set to zero radius in the file by design: the engine envelope (duct, casing and an 8 mm wall) fully defines the aft body, and CAD cuts the outer mould line there. On Rev G.2 the aft body is the <b>ABM-1 tail</b>: the module (diffuser, 127 mm burner, convergent nozzle) ends at 2.57 m, and the skin falls from 75.6 mm radius over x 2.05 to 2.30 m to 59.8 mm at 2.57 m (cadasm/g2 REPORT_G2_PACKAGING.md and the actual OML table, 2026-12-22, hand-typed). The untapered burner has zero clearance on the flat (customengine/abm REPORT_ABM_R3.md R3.3 and R3.4), so the fuselage length and the tail cut are coupled to the module layout (diffuser 0.15 m, burner 0.40 m, nozzle 0.17 m). The tank, {{g2c.tank}} (rc5), needs about 6.4 to 6.9 L and the frozen skin cannot hold it without a local growth of 3 to 15 mm (8.1 mm uniform equivalent in that report, on the earlier 5.0 kg tank); the rc2c tank of {{g2c.tank}} fits the 5.0 kg volume without further growth (REV_G2_RC2.md rc2b). The Rev D axisymmetric CFD of the F.2-era aft shape is kept as history: the drag of the aft body fell from {{j:base:analysis/aft_study.json#base_M1.1_f0.35.body|N|0}} (baseline aft shape) to {{j:base:analysis/aft_study.json#w4_tg30_M1.1_f0.35.body|N|0}} (Rev D aft shape with 8 mm wall and 0.3 m tail gap) of body pressure drag at M1.1, 3 km (analysis/aft_study.json; Rev D, not recomputed for G.2).

::fig pf:cadasm/g2/figs/fig1_profile.png | Rev G.2 fuselage profile from the packaging study: engine, tank annulus, ABM-1 module and the skin growth over the frozen master (cadasm/g2, earlier G.2 provisional file). | cadasm/g2 (2026-12-22)
::fig pf:cadasm/g2/figs/fig2_sections.png | Body sections at the stations that bind (tank, engine bay, ABM-1 blanketed radius against the skin). | cadasm/g2
::fig pf:cadasm/g2/figs/fig3_area.png | Cross-section area distribution of the G.2 body (screening, Ward/Hayes area rule). | cadasm/g2
::fig pf:customengine/abm/figG1_g2_tail.png | G.2 tail drawing: ABM-1 liner, nozzle and skin against the exit plane at 1.85 m. | customengine/abm (R3.2 to R3.4)

## 3.4 What changed

| Item | Rev E | Rev F.2 | Rev G.2 rc7 | Why |
|---|---|---|---|---|
| Engine | P1000 (Rev E.5) | P1000, dry | one P550RG plus ABM-1 (R-lite) | The 25 kg rule: the F.2 bill is {{f2.mass.total}} (sections 11, 11B) |
| Wing area | 0.25 m&sup2; | {{f2.geom.wing_area}} | {{j:base:params/ssrc1_revG2G.json#wing.area|m2|2}} | Mass and drag; landing binds the lower limit (3.5) |
| Canard | {{j:base:params/ssrc1_revF2.json#cfd_pitch_cal.canard_ref_m2|m2|3}} (CFD reference) | {{f2.geom.canard}} | {{j:base:params/ssrc1_revG2G.json#layout.canard.area|m2|3}} | Six-DOF liftoff speed with the smaller canard; deflection limit about 4.4° above 50 kPa (source quote, params/revF2_spec.json) |
| Fuselage | not set | {{j:base:params/revF2_spec.json#length_m|m|2}} | {{j:base:params/ssrc1_revG2G.json#fuselage.length|m|2}} | ABM-1 tail and fuel volume |
| Fuel | {{j:sixdof:sixdof/vehicle_db_F.json#fuel_full|kg|1}} (six-DOF F.1 database) | {{j:base:params/revF2_spec.json#REVE.fuel_kg|kg|1}} | {{g2c.tank}} | Six-DOF mission fuel load: light-air P90 burn 4.31 kg + 0.45 kg reserve, +3 % unusable (REV_G2_RC7.md); parameter file mass_kg.fuel 4.9 kg, fuel_x fractions 0.4222 (G2C file: 4.95 kg, 0.364) |
| Main-gear station | not defined | {{j:base:params/revF2_spec.json#main_x_m|m|2}} | {{j:base:params/ssrc1_revG2G.json#revF.main_x_m|m|2}} (aft-folding mains) | Gear workstream (Section 13) |
| Centre fin | {{f2.geom.fin}} | deleted; tip fins | deleted; tip fins | Rev E.5 CFD winner |

(Source: params/revF2_spec.json, params/ssrc1_revG2G.json and params/revG2G_spec.json; the Rev E column is the Rev E.5 parameter file.) The F.2 revision mass is {{f2.mass.total}} and the rc7 bill {{mass.total}} ex-C01 ({{rc5.bill_c01}} with the {{g2c.c01}} C01 contingency held).

## 3.5 Landing and the wing-area trade (Rev G.2 six-DOF and chain, REV_G2F_PREP.md 11:50Z)

The wing area was traded from 0.20 to 0.25 m&sup2; once landing became the binding case (chain builds with the wing-area variants, wing rows scaling with S/0.25; hand-typed from REV_G2F_PREP.md, an earlier G.2 revision of the chain): each +0.01 m&sup2; costs about +0.065 kg and +2.8 N of drag at 9 km (chain) and lowers touchdown speed by about 3.6 kt; +0.05 m&sup2; would cost about 0.32 kg and 14 to 18 N of drag and cut the 12 degree-limiter touchdown from 143 to 128 kt. The recommendation of that note, and the rc2c baseline, is to keep 0.20 m&sup2; and solve landing with the alpha limiter (a 14 degree limiter may give about 128 kt), a chute of about 0.40 m&sup2; and brake and tyre ratings. The fuselage is 2.57 m for the tail and fuel volume, not for drag: the shaping study (invention/p550, PROPOSAL_G2_SHAPING.md) found that a 2.7 m body with a 0.13 m plug would gain 10 to 14 N on the Euler basis, at +0.05 to +0.08 kg and a CAD reflow, and rc2c books no credit for it.

::fig pf:cadasm/g2/figs/fig4_trade.png | Fuel-volume and skin-growth trade of the G.2 packaging study (cadasm/g2). | cadasm/g2

::fig base:models/master/fig_areaRule.png | Area distribution along the fuselage from the master model (earlier master model; F.2-era reference). | models/master
::open Fin size: the rc6 cost items name 235 mm fins with a rudder yaw damper (cost HANDOFF rc6, AV05 and T36), while params/ssrc1_revG2G.json still holds up-fin height {{j:base:params/ssrc1_revG2G.json#tipfins.fins.0.height_m|m|3}} and total fin area {{j:base:params/ssrc1_revG2G.json#tipfins.total_fin_area_m2|m2|3}}. No G2G evaluation file exists, so the parameter file and the rc6 fin decision are not reconciled; the geometry here is the parameter file.
::open params/ssrc1_revG2G.json carries the name 'SSRC-1 Rev G2G (canard-delta)', but its mission block still reads Mach 1.1, 3 km and 10 s (the F.2 design point; the rc7 dash is Mach 1.05 at 8 km) and the tip-fin station <code>y_station</code> ({{j:base:params/ssrc1_revG2G.json#tipfins.fins.0.y_station_m|m|3}}) and <code>wing_semi_m</code> ({{j:base:params/ssrc1_revG2G.json#tipfins.wing_semi_m|m|3}}) are still the F.2 values (0.7 of the F.2 half-span of 0.316 m); the G.2 half-span is half of the derived span quoted above, about 0.28 m, so 0.7 of it would be about 0.20 m and the fins were not re-sited. The owner must update the mission block and either confirm or re-site the fins.
::open analysis/revG2R_eval.json (the G.2 evaluation file used for the derived span and root chord) lists fin_area {{j:base:analysis/revG2R_eval.json#fin_area|m2|2}} (a centre-fin value) while the tip-fin set sums to {{j:base:params/ssrc1_revG2G.json#tipfins.total_fin_area_m2|m2|3}}; there is no revG2C evaluation file yet, so the derived geometry (span, chord, wing apex) is from the earlier G.2R file with the same S and AR.
::open The mass model uses a 2.5 m fuselage length (mass_length_m) against the {{j:base:params/ssrc1_revG2G.json#fuselage.length|m|2}} geometry (REV_G2F_PREP.md item 8); the 0.07 m tail is carried only by the structure thread's +0.015 kg.
::open The planform figure generator (figs_gen/aero.py) reads the F.2 parameter and evaluation files; it must be re-pointed at params/ssrc1_revG2G.json to show the G.2 planform. Pod and fairing geometry (gear fairing x 1.205 to 1.815 m, 32 cm&sup2; per pair) are not in the parameter file.
