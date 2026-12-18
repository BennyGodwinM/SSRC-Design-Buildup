# Fuel system and thermal management handoff (2026-12-18)
Branch claude/project-thread-comtdd, stacked on Rev E (PR #12 branch). Own files only under `fuel_thermal/`, plus one backward-compatible edit in `src/ssrc/design.py` (optional `inlet.diffuser_half_angle_deg`).

Run (from `fuel_thermal/`, needs scipy matplotlib cadquery): `python3 ft_fuel.py; python3 ft_thermal.py; python3 ft_cad.py; python3 ft_figs.py; python3 ft_report.py` (< 2 min). Outputs: `analysis/{fuel,thermal,cad}.json`, `cad/*.step|stl`, `figs/`, `SSRC1_RevE_Fuel_Thermal.html`, `chapter.json` (id `fuel_thermal`, for the deliverables pipeline).

## Findings
- Fuel did not fit: 3.7 kg = 5.13 L bag required, baseline annulus 3.97 L (2-3 L with realistic shell). Fix: duct diffuser half-angle 2.4 -> 2.8 deg, OML unchanged: 6.8 L, recovery -1.2 % (screening correlation). Adopt by setting `params/ssrc1_revE.json` `inlet.diffuser_half_angle_deg = 2.8` (NOT yet set in the params file: inlet thread must verify with CFD first). Fallback: +3 mm OML radius over x 0.3-1.8 m, about +9 N drag.
- No transfer pump: fuel centroid fixes CG travel (6.2 in for the 40 in centroid, 1.4 in at 71 in); volume forces centroid near 41 in. Wing re-placement belongs to the Rev E integration thread.
- Feed: collapsible bag, 4 compartments, 0.25 L collector sector at aft low point; dissolved-air release on climb is the top feed risk.
- Fuel system bottom-up 0.75 kg vs 0.35 kg allocated.
- Thermal: hot-day skin 178 F (81 C) from aero heating; engine bay needs foil shield + duct-fed purge slot (0.5 cm2, 12.7 g/s at M1.1) + starter cool-down; thin Ti aft tube reaches 700-840 F bare (630 C EGT), so it does NOT meet 600 F without a ceramic sleeve or Inconel for the last 4-6 in.
- ASSUMED: casing temperature profile (nominal 266 F face to 896 F turbine), diffuser loss coefficients, air solubility, avionics 15 W, jet-entrainment ground purge pressure, all flagged in `ftcommon.py`/report Sec. 5.
## Open
Inlet CFD of 2.8 deg duct; fuel centroid and wing placement (Rev E thread); vendor casing map; altitude air-release and 2.7 g expulsion tests; avionics/parachute volume has no home; mass over budget.

## Rev E.3 re-check (2026-12-18, `FT_CFG=e3 python3 ft_fuel.py; FT_CFG=e3 python3 ft_thermal.py` -> analysis/*_e3.json)
Engine 0.2 m forward (tail gap 0.5 m, aft taper 45 %), throat 0.05 m at 2.4 deg, no diffuser change. Whole annulus 0.3-1.6 m holds 3.58 L (centroid 1.02 m) vs 5.13 L required: needs +2.25 mm radius over 0.3-1.6 m (+6 N), or +1.6 mm to 1.7 m (centroid 1.075 m). A 1.11 m centroid is not reachable (bag must stop 0.15 m ahead of the engine face at 1.75 m). Bay concept unchanged (foil + 10 g/s purge + cool-down: ground steady 96 C at the turbine zone, flight 91 C); tailpipe is 0.5 m long: Ti bare 622-842 F, with 10 mm sleeve 466-678 F; aft-shell option A +0.12 kg, Ti +0.74 kg.
