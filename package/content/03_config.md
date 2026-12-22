---
id: config
num: 3
title: Configuration and parametric source
group: Vehicle
status: draft
basis: F2
blurb: One parametric geometry file drives CAD, OpenVSP, FreeCAD and the analysis chain; geometry, derived quantities and the Rev F.2 changes.
chapters: [config]
links: [cad, aero]
---
::key Wing area | {{f2.geom.wing_area}}
::key Span | {{f2.geom.span}}
::key Aspect ratio | {{f2.geom.ar}}
::key Canard area | {{f2.geom.canard}}
::key Tip-fin area (four panels) | {{j:base:params/ssrc1_revF2.json#tipfins.total_fin_area_m2|m2|3}}
::key Fuselage length | {{j:base:params/revF2_spec.json#length_m|m|2}}
::status The geometry is a single-turbojet canard-delta: a {{f2.geom.ar}} aspect-ratio delta wing, a canard of {{f2.geom.canard}} (enlarged for Rev F.2), two tip-fin pairs in place of the centre fin, and a {{j:base:params/revF2_spec.json#length_m|m|1}} fuselage. The parameter file still carries the name 'Rev E', and the evaluation file still lists a centre-fin area; both are flagged in the conflict list.

## 3.1 One source of truth

All geometry and numerical inputs are read from <code>params/ssrc1_revF2.json</code> (with the lever list and overrides in <code>params/revF2_spec.json</code>), resolved into <code>geom/ssrc_master.json</code> for CAD and OpenVSP. The workflow is that no downstream model carries its own copy of a dimension: the mass model, the aero model, the CFD STL generators and the CAD scripts all rebuild from the file, and a regeneration check perturbs three areas and a canard position and confirms that every model follows [@Vandenbrande]. Changing a parameter regenerates the chain (<code>tools/regen.py</code>), which is why the package builder never edits numbers by hand: every dimension in this section is read from the JSON at build time.

## 3.2 Wing definition and derived quantities

The delta wing is defined by area <i>S</i>, aspect ratio <i>A\!R</i> and taper ratio λ. Span, root chord and tip chord follow from

$$ b = \sqrt{A\!R\cdot S}, \qquad c_r = \frac{2S}{b\,(1+\lambda)}, \qquad c_t = \lambda c_r $$

and the mean aerodynamic chord, which is the reference length for every moment coefficient, and the leading-edge sweep are

$$ \bar c = \frac{2}{3}\,c_r\,\frac{1+\lambda+\lambda^2}{1+\lambda}, \qquad \tan\Lambda_{LE} = \frac{c_r - c_t}{b/2} $$

With <i>S</i> = {{f2.geom.wing_area}}, <i>A\!R</i> = {{f2.geom.ar}} the span is {{f2.geom.span}} and the root chord is {{j:base:analysis/revF2_eval.json#geom.cr|m|2}}. The trailing edge is straight (unswept) so the leading edge carries all of the sweep, about 64° (derived, printed on the planform figure), which puts the wing in the slender regime where the Jones and Polhamus theories of Section 4 apply [@Jones; @Polhamus]. The wing apex sits at {{j:base:analysis/revF2_eval.json#wing_x_le|m|2}} from the nose, and the wing loading at the evaluation mass is {{j:base:analysis/revF2_eval.json#geom.wing_load_psf|x|1}} lb/ft² (the file stores it in that unit already).

::gen aero.planform | Planform from the parameter file with the full-fuel CG and the model neutral points at M0.3 and M1.1. | params/ssrc1_revF2.json; analysis/revF2_eval.json

| Quantity | Wing | Canard | Tip fins (four panels) |
|---|---|---|---|
| Area | {{f2.geom.wing_area}} | {{f2.geom.canard}} | {{j:base:params/ssrc1_revF2.json#tipfins.total_fin_area_m2|m2|3}} |
| Aspect ratio | {{f2.geom.ar}} | {{j:base:analysis/revF2_eval.json#geom.canard.ar|x|1}} | per-panel height {{j:base:params/ssrc1_revF2.json#tipfins.fins.0.height_m|m|2}} (up), {{j:base:params/ssrc1_revF2.json#tipfins.fins.2.height_m|m|2}} (down) |
| Taper | {{j:base:params/ssrc1_revF2.json#wing.taper|x|2}} | {{j:base:analysis/revF2_eval.json#geom.canard.taper|x|2}} | {{j:base:params/ssrc1_revF2.json#tipfins.fins.0.root_chord_m|m|2}} root chord |
| Thickness ratio | {{j:base:params/ssrc1_revF2.json#wing.tc|pct|1}} | {{j:base:analysis/revF2_eval.json#geom.canard.tc|pct|1}} | {{j:base:params/ssrc1_revF2.json#tipfins.fins.0.tc|pct|1}} |
| LE station | {{j:base:analysis/revF2_eval.json#wing_x_le|m|2}} | {{j:base:analysis/revF2_eval.json#geom.canard.x_le|m|2}} | {{j:base:params/ssrc1_revF2.json#tipfins.fins.0.x_le_root_m|m|2}} |

The canard planform follows the same relations with its own area, aspect ratio ({{j:base:analysis/revF2_eval.json#geom.canard.ar|x|1}} in the parameter file) and taper. The tip fins are a modelled replacement for the centre fin: the lateral stability (<i>C<sub>nβ</sub></i>) they supply was matched to the centre-fin value, and a hardpoint is kept for a dorsal stub if CFD shows the tip-fin lift slope falling well below the model (30 % in the file's own note, <code>tipfins.centre_fin</code> in the file). The tip-fin panels give a total fin area of {{j:base:params/ssrc1_revF2.json#tipfins.total_fin_area_m2|m2|3}}; the evaluation file still carries the old centre-fin area of {{f2.geom.fin}} (a conflict listed on the status page).

## 3.3 Fuselage and the aft body

The fuselage is defined by a table of axial stations (fractions of the length) and radii. The nose is a smooth ogive-like run from a small tip radius to the maximum radius at about 62 % of the length. The aft stations are set to zero radius in the file by design: the engine envelope (duct, casing and an 8 mm wall) fully defines the aft body, with a linear tailpipe fairing over the tail gap. The parameter file records the Rev D result of this design choice as axisymmetric CFD, the drag of the aft body falling from {{j:base:analysis/aft_study.json#base_M1.1_f0.35.body|N|0}} (baseline aft shape) to {{j:base:analysis/aft_study.json#w4_tg30_M1.1_f0.35.body|N|0}} (Rev D aft shape with 8 mm wall and 0.3 m tail gap) of body pressure drag at M1.1, 3 km (analysis/aft_study.json; Rev D axisymmetric CFD, not recomputed for Rev F.2). The ogive, the inlet and the duct geometry are in the parameter file and the CAD sections (17).

## 3.4 What changed from Rev E to Rev F.2

| Item | Rev E | Rev F.2 | Why |
|---|---|---|---|
| Canard | {{j:base:params/ssrc1_revF2.json#cfd_pitch_cal.canard_ref_m2|m2|3}} (CFD reference) | {{f2.geom.canard}} | Six-DOF liftoff speed too high with the smaller canard; deflection limit about 4.4° above 50 kPa (source quote, params/revF2_spec.json) |
| Fuel | {{j:sixdof:sixdof/vehicle_db_F.json#fuel_full|kg|1}} (six-DOF F.1 database) | {{j:base:params/revF2_spec.json#REVE.fuel_kg|kg|1}} | Six-DOF range need of 5.0 to 5.4 kg |
| Main-gear station | not defined | {{j:base:params/revF2_spec.json#main_x_m|m|2}} | Gear workstream (Section 13) |
| Centre fin | {{f2.geom.fin}} | deleted; tip fins | Rev E.5 CFD winner |
| Wing | same area and aspect ratio | unchanged | |

(Source: params/revF2_spec.json note and levers list; the Rev E column is the Rev E.5 parameter file.) The F.2 revision mass is {{f2.mass.total}} (the bill of Section 11).

::fig base:models/master/fig_areaRule.png | Area distribution along the fuselage from the master model. | models/master
::open params/ssrc1_revF2.json still carries the name 'SSRC-1 Rev E (canard-delta)'; the owner must update it.
::open analysis/revF2_eval.json lists fin_area {{f2.geom.fin}} (centre fin) while the tip-fin set sums to {{j:base:params/ssrc1_revF2.json#tipfins.total_fin_area_m2|m2|3}}; the S&C chain should be rerun with the tip-fin area.
::open Rev F.2 pod and fairing geometry are not in the parameter file.
