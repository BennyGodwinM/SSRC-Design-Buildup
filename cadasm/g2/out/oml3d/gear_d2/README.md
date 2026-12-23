# G.2 long, gear_d2 (modified wing-root main gear). Units mm, x aft from nose tip, y right, z up. Script cadasm/g2/geard2.py.
Replaces MAINGEAR_FAIRING_R/L (old 95 x 40 mm sponsons) and lengthens NOSEGEAR_POCKET to x 0.765 m plateau (volume 500 vs 448 cm3). All other bodies identical to ../long.
Each side is one ruled ellipse loft along the leg path:
- x 1.59-1.66 ramp (5:1), half-round leg cover r 14 mm x 1.66-1.82 lying on the body side (y 0.09, tangent to the skin), outside the engine-bay skin;
- x 1.82-1.96 blend onto the wing lower surface (y 0.115);
- wing-root bulge 10 mm below the wing lower surface (local root about 23.7 mm), 68 mm wide, plateau x 1.96-2.04 over the 55 mm well (x 1.972-2.028), aft ramp to x 2.26 (22:1).
Frontal area 5.3 cm2 each (10.7 pair, bulge-limited; cover 3.1 each) vs 64 cm2 for the G.0 sponsons. Shell skin 0.65 kg/m2: 0.042 kg pair vs 0.122 kg old. Wetted 0.032 m2 each. Wing-root bulge and cover are outside the tank; only the nose pocket lengthening takes fuel volume (about 0.05 L at the nose).
