# SSRC-1 Rev F mass budget

Source: `src/ssrc/massprops/bom.py` with the `revF` block of `params/ssrc1_revF.json` (levers in `massprops/revf.py`). Rule: Boom 3.1, 25.0 kg (55.1 lb) MTOW including fuel and gear.

| Subsystem | kg | lb | rows |
|---|---:|---:|---:|
| Engine and installation | 12.34 | 27.20 | 10 |
| Fuel system and fuel | 6.02 | 13.27 | 7 |
| Fuselage structure | 1.88 | 4.15 | 29 |
| Wing, canard, tip fins | 1.97 | 4.34 | 10 |
| Landing gear | 1.60 | 3.53 | 17 |
| Avionics, servos, power, harness | 2.00 | 4.42 | 24 |
| Recovery parachute | 0.26 | 0.57 | 2 |
| Joints and local patches | 0.27 | 0.59 | 7 |
| Contingency | 0.64 | 1.42 | 1 |
| Other | 0.30 | 0.66 | 1 |
| **Total** | **27.28** | **60.15** | |

Growth allowance over the flat contingency: 0.74 kg. Margin to the 25.0 kg rule after growth: **-3.03 kg (-6.7 lb)**; target at least +1.0 kg.
