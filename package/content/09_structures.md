---
id: structures
num: 9
title: Structures, joints and FEA
group: Structures
status: draft
blurb: Wing, canard, fuselage, tip fins, engine mount and joints; margins, weight levers and amateur-workshop review.
chapters: [structures_wing, fuselage_structure, joints_fittings, canard, fin, fin_baseline, fin_tips]
links: [mass, aeroelastics, manufacturing]
reqs: [R4, R7]
---
::key Minimum flutter ratio | {{flutter.min}}
::key Fuselage structure | {{j:base:analysis/revF_budget.json#groups.2.kg|kg|2}}
::key Wing, canard, fins | {{j:base:analysis/revF_budget.json#groups.3.kg|kg|2}}
::status Structural levers reached about 0.93 kg of proven saving (finite-element reruns for the wing patch and the fuselage). Several levers need FEA at the new gauges and bench confirmation; the amateur-workshop review adds back about 0.3 kg.

## 9.1 Theory

The primary wing is sized as a thin-walled box (or sandwich skin) in bending and torsion. The root bending stress from a limit load factor <i>n</i> and the skin thickness follow from beam theory,

$$ \sigma = \frac{M\,c}{I}, \qquad M = n\,W\,\bar y_{cp}, \qquad MS = \frac{\sigma_{allow}}{FS\cdot\sigma} - 1 $$

Using the margin of safety form <i>MS</i> = σ<sub>allow</sub>/(FS·σ) − 1 [@Niu]. A factor of safety <i>FS</i> of 1.5 is taken on limit load. The skin and spar are checked for buckling with the plate formula

$$ \sigma_{cr} = k\,\frac{\pi^2 E}{12\,(1-\nu^2)}\left(\frac{t}{b}\right)^2 $$

[@Niu; @Raymer]. The finite-element models (shell elements, solved in CalculiX) provide stresses, mode shapes and the local joint checks, and are compared with these hand checks.

## 9.2 Weight levers

::gen mass.levers | Structural and systems levers adopted in the Rev F bill (from the Monte-Carlo input). | analysis/revF_mc_sens.json

The amateur-workshop review (hand layup, vacuum bag, hot-wire foam, hobby CNC, no autoclave) carries an allowance of about 0.3 kg for face cloth, an aft tube and bladders, and up to 0.8 kg in the worst case.

::fig base:wingstruct/figs/fig1_layout.png | [Rev E] Delta wing structural layout. | wingstruct/ (stale)
::fig base:wingstruct/figs/fig5_margins.png | [Rev E] Wing margins of safety. | wingstruct/ (stale)
::fig base:wingstruct/figs/fig3_fields.png | [Rev E] FEA stress and displacement fields. | wingstruct/ (stale)
::fig base:fuselage/figures/margins.png | [Rev E] Fuselage margins of safety by zone. | fuselage/ (stale)
::fig base:fuselage/figures/fea_zones.png | [Rev E] FEA zones. | fuselage/ (stale)
::fig base:joints/figs/fig_hatch_map.png | [Rev E] Hatch and joint FEA map. | joints/ (stale)
::fig base:fin/figs/hinge_layup.png | [Rev E] Fin hinge layup. | fin/ (stale)

::open Rerun wing, fuselage and joint FEA at the Rev F.1 gauges and mass.
::open Bench-test the 0.6 mm titanium mount ring and the HV70 servo fitting before counting the saving.
