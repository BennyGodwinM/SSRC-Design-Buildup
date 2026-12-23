# gear_d3h5_cadskin: d3h4 method rebuilt for the structure sizes (PR #124, coordinator 09:04Z)
Units mm, x aft, y right, z up. Build: `G3_VARIANT=h5 python3 -m cadasm.g2.oml_cad` (cadasm/g2/geard3h4.py, PAR round=1). Method as d3h4 (README there): convex hull of hardware offset by 2.6 mm + 3 deg roof guide + body anchors, growth over x 1.28-1.67.
Hardware changed vs d3h4: leg = round 7075 tube 16 mm to s 0.13 m, 15 mm beyond (replaces 22x14 oval); saddle pedestal 50 x 50 mm, top 13 mm over the skin (lug ears); housing MG-105 40x36x12 as before.
Fit script margins (mm, target 1.7): see commit message / REPORT; min over leg 2.3, rod 6.3, hub 2.5, wheel 2.6, wheel door 2.4, pedestal 2.0, housing 3.3.
Forward area (pair, N slope-weighted proxy, not CFD): d3h4 58 -> d3h5 66 (nose x<1.7 21 -> 23, 1.80-1.90 5.5 -> 5.0, x>=2.0 16.8 -> 17.8). Projected area pair cm2 all bands 36.6 -> 39.2 (body shrink 4 mm).
NOT done: saddle band 1.2x25 mm 10:1 ramp not modelled; wheel front at x 2.0-2.1 unchanged (same weakness as d3h4); swing clearance leg vs body (3.9 mm) not rechecked; pedestal tangent edges vs cover only via the fit script; no CFD.
