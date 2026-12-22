# Structural mass levers, first pass (2026-12-22)

Basis: merged Rev E.6 bill (`src/ssrc/massprops/bom.py`, 28.36 kg incl. 4.5 kg fuel) and the workstream data in `wingstruct/`, `fuselage/data/sizing_lean2.json`, `fin/results/final_b*.json`, `canard/REPORT.md`, `aeroelastics/dlm/REPORT_DLM.md`. First pass is bookkeeping plus hand checks; FEA proof follows. Units: kg (lb).

Context: structure is already lean. Fuselage skin is single 0.14 mm faces (MS +5 to +14, min gauge). Wing skin is 6 plies (MS +0.17, flutter/frequency-separation limited). So most of the gain is double counts and over-allocations.

| # | Lever | kg saved | Risk | Backing | Status |
|---|---|---|---|---|---|
| 1 | Tip-fin local wing doubler counted twice (fin `wing_local_doubler` 0.04 x4 and wing S24 `2 x wing_doubler_kg` 0.06 for the same attachment) | 0.12 (0.26 lb) | low | bookkeeping: `fin/tipfin_struct.py`, `wingstruct/analysis.py:71` | to verify |
| 2 | Canard S25 6 kg/m2 rule vs bottom-up (panels 0.041 + shaft 0.034 + bearings 0.010 + housings 0.060 at 0.035 m2, panels scaled to 0.045 m2 = 0.16 kg); Y05 also lists canard bearings | 0.11 | low-med | `canard/REPORT.md` 3.6 | to verify |
| 3 | Merge gear mount ring G10 (0.222) into wing-root frame S33 (0.22), same station (x 2.12 vs 2.16), different load cases | 0.15 | med | envelope sizing; retractable gear only | hand check pending |
| 4 | Tip-fin hardware 0.060 kg per fin ASSUMED -> 0.035 (8 M3 Ti bolts, nut plates, fitting); rudder horn 0.015 per up fin deleted (no rudder) | 0.13 | low | `fin/results/final_b_chosen.json` | to verify |
| 5 | Aft Ti/Inconel tube 0.4 -> 0.3 mm (MS +171 / +684; centre-fin root load gone) | 0.09 | med | thermal buckling and slip joint check pending | pending |
| 6 | Longeron caps (MS +16/+22) and engine mount rings (MS +2.3) trimmed | 0.10 | low-med | `sizing_lean2.json` | pending |
| 7 | Paint and fastener allowance S32 0.35 (ASSUMED) -> clear coat outside hot zone | 0.10 | low | estimate 80 g/m2 x about 1.7 m2 | ASSUMED |
| 8 | Up-fin skin 1.5 -> 1.2 mm (to 1.0 mm: 0.10) | 0.06 | med | FE-coupled DLM margin 2.56 (need 1.53), TN 4197 screen 1.02, MS +0.43 | from `fin/results/final_b_skin.json` |
| - | Total 1-8 | about 0.86 | | | |
| 9 | Delete the two down tip fins (0.272 kg, about 37 N drag) | 0.27 | high (aero) | Cl_beta and Cn_beta loss: stability thread decision | out of structures scope |

Not levers: wing skin (6 plies, wing 1B must stay 1.1x the pivot-panel mode), fuselage skin (min gauge), fuselage frames.
