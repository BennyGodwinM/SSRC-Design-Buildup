---
id: cad
num: 17
title: CAD assembly and drawing set
group: Program
status: draft
blurb: Parametric CAD of every part, assembly, STEP files and drawings, driven by the master geometry.
links: [config, manufacturing]
---
::status CAD is still moving (PR #77, Rev E drawing set with Rev F updates pending). The drawing sheets shown are from the Rev E set and are flagged stale until the thread publishes the Rev F set.

## 17.1 Method

The assembly is generated from <code>geom/ssrc_master.json</code> by scripts (CadQuery) so that a parameter change regenerates the parts, the assembly, the STEP exports and the drawings. Drawings follow ASME-style third-angle projection with a title block, material and finish notes and a revision column. Interference and mass properties are computed from the model and compared with the bill of mass.

::fig cad:cadasm/out/drawings/D-000.pdf | Drawing D-000 (first sheet of the set). | cadasm/ (PR #77)
::fig cad:cadasm/out/drawings/D-001.pdf | Drawing D-001. | cadasm/ (PR #77)
::fig cad:cadasm/out/drawings/D-110.pdf | Drawing D-110. | cadasm/ (PR #77)
::fig base:inlet_nozzle/drawings/IN-01_general_arrangement.png | [Rev E] Inlet and nozzle general arrangement. | inlet_nozzle/ (stale)

::open Publish the Rev F CAD set; check part masses against the bill.
::open Verify FreeCAD and OpenVSP files open in the target versions (never verified without the binaries).
