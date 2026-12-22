---
id: config
num: 3
title: Configuration and parametric source
group: Vehicle
status: draft
blurb: Single parametric geometry file driving CAD, OpenVSP, FreeCAD and the analysis chain.
chapters: [config]
links: [cad, aero]
---
::key Wing area | {{geom.wing_area}}
::key Span | {{geom.span}}
::key Aspect ratio | {{geom.ar}}
::key Fin area | {{geom.fin}}

## 3.1 One source of truth

All geometry and numerical inputs are read from <code>params/ssrc1_revF.json</code>, resolved into <code>geom/ssrc_master.json</code> for CAD and OpenVSP. The delta wing aspect ratio and area set the span through

$$ b = \sqrt{A\!R\cdot S}, \qquad c_r = \frac{2S}{b\,(1+\lambda)} $$

with taper ratio λ. With <i>S</i> = {{geom.wing_area}} and <i>AR</i> = {{geom.ar}} the span is {{geom.span}}. Changing a parameter regenerates the chain (<code>tools/regen.py</code>), which is why the package builder never edits numbers by hand.

::fig base:models/master/fig_areaRule.png | Area distribution along the fuselage from the master model. | models/master
::open params/ssrc1_revF.json still carries the name 'SSRC-1 Rev E (canard-delta)'; the owner must update it.
