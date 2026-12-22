# SSRC-1 Rev G.2 PROVISIONAL (2026-12-22 08:55Z): frozen reference until clean-CFD drag and the fuel Monte-Carlo land
Run `SSRC_REV=G2` (params/revG2_spec.json -> params/ssrc1_revG2.json; levers G9-G11 in massprops/revf.py; name fields now read "Rev G2"). MC and joint: `revG2/g2_mc.py` -> revG2/out/g2_mc.json; basis in MASS_BASIS.md; lever list LEVER_TRACKER.md.
Definition: G.1 + ABM-1 127 mm + O6 module (P08 3.025 kg), structure net -0.12 kg (hatches and down fins out, 24-ply up-fin patch, Ti frames, shell-as-structure -0.07), tail placeholder +0.05 kg, tank 5.0 kg, 28 kPa dynamic-pressure operating cap, SAS sideslip/fin-load limiter required.
**Bill 23.82 kg (52.5 lb); margin after growth -0.04 kg** (cap 24.9; policy growth 1.67 kg). MC basis F (lumpy growth, recommended): MTOW P50 24.85, P80 25.83 kg, **P(<=25 kg) 55 %**; basis D (smooth policy growth) 53 %; basis A (old flat 0.77 kg) 92 %.
Dash at M1.05, 8 km (down fins out, tail +10 N placeholder: 86.5/82.9/73.3 % none/mid/full Reynolds). **Joint (basis F): mass x dash 48/46/41 %; with flame holds 0.94, wall 0.99, efficiency gate 0.92: 41/39/35 %** (D: 40/38/33; A: 68/65/58).

## Placeholders (replace when the owner reports)
Every row below is a PLACEHOLDER: an assumption standing in for a measurement or an owner's result. None of these values is a result; the G.2 numbers above that depend on them (dash, joint, tank, mass) are provisional until they are replaced.
| Item | Placeholder (NOT a result) | Owner / what replaces it |
|---|---|---|
| Tail drag for ABM-1 fuller tail or engine 0.07 m forward | +10 N (about 2.5 %), -8 dash points; +0.05 kg | CFD (base drag), CAD/stability (CG) |
| Clean G.0 drag, resize credit -8.5 % (chain only) | chain drag, sigma 6 % | CFD clean G.0 vs F.2 (about 10:00Z) |
| Tank 5.0 kg | nominal six-DOF 4.8 kg + 0.2 | six-DOF fuel Monte-Carlo (size at P90, state policy) |
| Flame holds 0.94, wall 0.99, efficiency 0.92 | afterburner thread priors (log-uniform wake factor, assumed spray size) | rig stability map, throttled-inlet bench |
| Module 3.025 kg | 2.79 + ECU 0.075 + O6 0.12 + insulation 0.04 | afterburner thread; blanket +0.25 only if wall test needs it |
| Structure net -0.12 kg, shell-as-structure -0.07 conditional | structure thread 08:46Z | module shell design; sideslip CFD (24 -> 16 plies = -0.04) |
| Swell trimmed from +30 mm | not applied in params | CAD (11.2 L usable vs 6.9 L needed), CFD |
| Reynolds thrust loss 7.6 % at 8 km | assumed exponent n=0.2 | rig / literature |
| Dash P chain from G.1 run (not rerun on G.2 params) | revg_mc.py needs G.2 rerun after the chain finishes | integration thread |

## Fuel policy (six-DOF fuel Monte-Carlo, 08:54Z, 24 runs per altitude, G.0, 8 km racetrack)
Burn P5/P50/P90/P99 3.96/4.24/4.52/4.62 kg at 8 km (9 km: 3.98/4.32/4.73/4.84). Tank needed with 0.15 ground idle and 0.30 reserve: 8 km P50 4.7, P90 5.0, P99 5.1 kg (9 km 4.8/5.2/5.3). **Policy: tank sized at the 8 km P90, 5.0 kg**; 5.1 kg is the P99 sensitivity. Caveats: 3 of 24 runs did not land (autopilot, no go-around logic), about half the landings exceed 2.13 m/s sink in wind; no reheat cut-off at M1.05 applied (max Mach P50 1.14), so fuel and q are conservative. 23 of 24 hold 5 s above M1.02. The 5.0 kg placeholder is now evidence-based.
