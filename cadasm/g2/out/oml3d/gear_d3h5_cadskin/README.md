# gear_d3h5_cadskin: d3h4 method rebuilt for the final structure sizes (PR #124 s7, coordinator 09:09Z)
Units mm, x aft, y right, z up. Build `G3_VARIANT=h5 python3 -m cadasm.g2.oml_cad` (cadasm/g2/geard3h4.py, PAR round=1, M 2.6 mm). Method as d3h4: convex hull of hardware offset 2.6 mm + 3 deg roof guide + body anchors, growth over x 1.28-1.67.
Hardware: round 16 mm tube constant to the wheel (no boss, no rod step), wheel disc 50x20 + 1.6 door, housing MG-105 40x36x12, pedestal 50x50 with lug ears 13 mm over the skin.
Fit script margins (mm, target 1.7): tube 2.3 (1.7 on an earlier sampling), wheel disc 2.6, door 2.4, pedestal 2.0, housing 3.3. File fit_check_d3h5.txt.
Forward area, slope-weighted proxy (pair, not CFD): d3h4 58 N -> d3h5 67 N (nose 21 -> 23, 1.80-1.90 5.5 -> 5.1, x >= 2.0 16.8 -> 20.0); projected area pair 36.6 -> 39.4 cm2.
NOT done: saddle band 1.2x25 mm 10:1 ramp; wheel-front x 2.0-2.1 unchanged; swing clearance leg vs body (3.9 mm) and slot door width not rechecked; no CFD.
