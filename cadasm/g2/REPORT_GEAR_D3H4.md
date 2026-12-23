# gear_d3h4 report (2026-12-23, successor CAD thread)

Units mm, x aft, y right, z up. CAD skin skin_G2_long.json. Build: `SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json G3_VARIANT=h4 python3 -m cadasm.g2.oml_cad` (cadasm/g2/geard3h4.py, params `PAR`), branch claude/project-thread-9eenx7. Same file set as d3h3 (BODY_OML, WING, CANARD, UPFIN, SPINE, NOSEGEAR_POCKET unchanged; MAINGEAR_FAIRING_R/L new).
Diagnosis (measured on the d3h3 STL, REPORT_GEAR_D3H4.md): each d3h3 section hangs below a flat top plane at the centre-path height zc(x); outboard of the body (y > R(x), R = 84 mm at x 1.85) that plane is an exposed roof that rises up to 6.4 deg aft (z -26.3 at x 1.78, -19.9 at 1.85, -14.1 at 1.90, y 120-138 mm), 14-20 mm below the wing at the leading-edge crossing (LE x = 1.6745 + 2.04|y|, y 0.089-0.115 at x 1.857-1.909), and the flat top covers the pedestal and housing corners only on the centre line.
d3h4: each section is the convex hull of (a) the stowed hardware offset by 2.2 mm (1.7 mm margin + 0.5 mm chord allowance): oval tube 22 x 14 (long axis horizontal) to s 0.265 m, rod 12, hub block r 12 (front ramped r 7 -> 12 mm over 85 mm), wheel disc 50 x 20 + 1.6 door (lateral lead-in 60 mm), drive housing MG-105 40 x 36 x 12 (part set: centre r_oml + 8.4 mm, x 1.68-1.72, all four corners), saddle pedestal 40 x 40 x 9.5 mm over the skin (footprint ASSUMED, see below); (b) a roof guide that rises at a constant 3.0 deg from x 1.50 (z -29.9 mm) and runs into the wing lower surface near x 1.975, 16 mm outboard of the leg line; (c) two anchor points on the body surface 14 mm above/below the envelope so the fairing runs into the body tangentially. Growth: heights over the skin scaled by a smoothstep over x 1.28-1.67 (peak slope about 3 deg); aft of the wheel the section squeezes onto the wing lower surface over x 2.11-2.40. Nothing is held above the wing upper surface. 95 stations, ruled loft, valid solid, 694 cm3 incl. the part inside the body.
Fit check (analysis/gear_d3g/fit_check_h.py logic on these STLs, margin to the outer surface, mm; target 1.7): oval tube by x 1.74 2.5 | 1.76 2.1 | 1.78 1.7 | 1.80 1.9 | 1.82 2.1 | 1.84 2.0 | 1.86 1.9 | 1.88 2.0 | 1.90 2.1 | 1.92 1.9 | 1.94 2.0 | 1.96 2.2 | 1.98 2.3 | 2.00 2.4; rod 5.8; hub block 2.3; wheel disc 2.2; wheel bottom + 1.6 door 1.9; saddle pedestal top corners 1.9-9.3 (min 1.9); drive housing outer face 2.6-6.3 (min 2.6). d3h3 was: oval -1.5 at x 2.00, rod -0.8, hub -0.7, pedestal -11.0, housing -12.0.
Forward-facing exposed area, both sides, cm2 unprojected (projected), faces steeper than 1.5 deg outside body+wing, body shrunk 0/4 mm: d3h3 x 1.80-1.85 53.8 (5.3) / 58.0 (5.7), 1.85-1.90 70.0 (7.4) / 74.2 (7.9) [reproduces CFD's 73 cm2]; d3h4 1.80-1.85 50.6 (2.5) / 56.8 (2.8), 1.85-1.90 59.5 (2.9) / 63.1 (3.1). Totals x 1.5-2.5: d3h3 586 (47) / 626 (51); d3h4 469 (29) / 587 (37). The raw count falls only 15-20 % because a 3 deg ramp still counts as forward-facing; projected area falls 40-60 % at x 1.6-2.0. Slope-weighted proxy (cp = 2 sin(theta)/0.32 capped at 1, q 27.5 kPa, pair): d3h3 85 N total (1.80-1.90 24.8, 1.55-1.70 35.1, >= 2.0 3.4); d3h4 58 N (1.80-1.90 5.5, 1.55-1.70 7.0, >= 2.0 16.8). The proxy is not CFD: it ranks, it does not predict newtons.
NOT VERIFIED / worse: x >= 2.0 gets more forward area (wheel front, 2.0-2.1 projected 6.9 vs 1.7 cm2 pair): the hull hugs the hardware, so the lateral growth to the 54 mm wide wheel happens in 60 mm instead of being spread early as in d3h3's wide lens. Pedestal footprint 40 x 40 and its 9.5 mm height are the fit check's assumption (mass 0.004 kg implies about 20-25 mm); a smaller pedestal would not change the shape (the housing and tube govern). Door gaps, wheel-well/door seams, wing root structure under the fairing, CFD, and Cm effect not checked. Fairing is wider/deeper than the tube near x 1.7-1.8 only by the margin, so check structure/manufacturing of the 2.2 mm margin skin.

## Forward-facing band tables (pair, cm2 unprojected (projected))
```
unprojected exposed fwd-facing area >1.5deg, BOTH sides, cm2, body shrink 0 mm; (projected in brackets)
band(m)   d3h3            d3h4
1.50-1.60    42.9 ( 3.5)     82.6 ( 5.1)
1.60-1.70    76.3 (11.5)     36.1 ( 1.7)
1.70-1.80    84.4 ( 4.4)     83.0 ( 4.2)
1.80-1.90   123.8 (12.7)    110.1 ( 5.3)
1.90-2.00   183.0 (11.5)    109.2 ( 6.0)
2.00-2.10    29.1 ( 1.7)     44.5 ( 6.9)
2.10-2.20    10.2 ( 0.3)      0.0 ( 0.0)
2.20-2.30    33.1 ( 1.4)      0.1 ( 0.0)
2.30-2.40     3.3 ( 0.2)      3.1 ( 0.1)
2.40-2.50     0.0 ( 0.0)      0.0 ( 0.0)
total      586.2 (47.3)    468.8 (29.4)
unprojected exposed fwd-facing area >1.5deg, BOTH sides, cm2, body shrink 4 mm; (projected in brackets)
band(m)   d3h3            d3h4
1.50-1.60    52.1 ( 4.3)     86.9 ( 5.2)
1.60-1.70    82.7 (12.4)     97.1 ( 5.3)
1.70-1.80    92.5 ( 4.9)    115.5 ( 6.4)
1.80-1.90   132.2 (13.6)    119.8 ( 5.9)
1.90-2.00   190.0 (12.0)    118.4 ( 6.7)
2.00-2.10    29.1 ( 1.7)     45.6 ( 7.1)
2.10-2.20    10.2 ( 0.3)      0.0 ( 0.0)
2.20-2.30    33.1 ( 1.4)      0.1 ( 0.0)
2.30-2.40     3.4 ( 0.3)      3.2 ( 0.1)
2.40-2.50     0.0 ( 0.0)      0.0 ( 0.0)
total      625.5 (50.7)    586.6 (36.6)
d3h3 slope-weighted proxy (pair, N, cp=2*nx/0.32 capped 1) shrink 0 total 78.5 1.80-1.90 23.2 1.55-1.70 32.0 >=2.0 3.4
d3h3 slope-weighted proxy (pair, N, cp=2*nx/0.32 capped 1) shrink 4 total 84.7 1.80-1.90 24.8 1.55-1.70 35.1 >=2.0 3.4
d3h4 slope-weighted proxy (pair, N, cp=2*nx/0.32 capped 1) shrink 0 total 49.4 1.80-1.90 5.0 1.55-1.70 3.0 >=2.0 16.5
d3h4 slope-weighted proxy (pair, N, cp=2*nx/0.32 capped 1) shrink 4 total 58.1 1.80-1.90 5.5 1.55-1.70 7.0 >=2.0 16.8
```
