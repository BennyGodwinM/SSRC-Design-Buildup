# Structural mass levers, first pass (2026-12-22)

Basis: merged Rev E.6 bill (`src/ssrc/massprops/bom.py`, 28.36 kg incl. 4.5 kg fuel) and the workstream data in `wingstruct/`, `fuselage/data/sizing_lean2.json`, `fin/results/final_b*.json`, `canard/REPORT.md`, `aeroelastics/dlm/REPORT_DLM.md`. First pass is bookkeeping plus hand checks; FEA proof follows. Units: kg (lb).

Context: structure is already lean. Fuselage skin is single 0.14 mm faces (MS +5 to +14, min gauge). Wing skin is 6 plies (MS +0.17, flutter/frequency-separation limited). So most of the gain is double counts and over-allocations.

| # | Lever | kg saved | Risk | Backing | Status |
|---|---|---|---|---|---|
| 1 | Tip-fin local wing doubler counted twice (fin `wing_local_doubler` 0.04 x4 and wing S24 `2 x wing_doubler_kg` 0.06 for the same attachment) | 0.12 (0.26 lb) | low | bookkeeping: `fin/tipfin_struct.py`, `wingstruct/analysis.py:71` | to verify |
| 2 | Canard S25 6 kg/m2 rule vs bottom-up (panels 0.041 + shaft 0.034 + bearings 0.010 + housings 0.060 at 0.035 m2, panels scaled to 0.045 m2 = 0.16 kg); Y05 also lists canard bearings | 0.11 | low-med | `canard/REPORT.md` 3.6 | to verify |
| 3 | Gear mount ring G10 (0.222): FE Mises 63 MPa vs 400 allowable (MS +5.3, 4 mm ring, `analysis/gear/fea.json`) -> 2 mm ring (126 MPa, MS +2.2). Retractable gear only. Stronger variant: delete G10 and hang the lugs on the wing-root frame (flange load 4.9 kN vs gear 1.1 kN) = 0.20 but moves axle 0.1-0.2 m | 0.11 (0.20) | low (0.20: med) | gear FE; ring buckling at 2 mm not yet checked | hand check partial |
| 4 | Tip-fin hardware 0.060 kg per fin ASSUMED -> 0.035 (8 M3 Ti bolts, nut plates, fitting); rudder horn 0.015 per up fin deleted (no rudder) | 0.13 | low | `fin/results/final_b_chosen.json` | to verify |
| 5 | Aft tube: Ti Z5 0.4 -> 0.3 mm, Inconel Z6 0.4 -> 0.25 mm (MS strength +126 / +650, buckling +14 / +340 at 0.3 mm; thermal compressive stress 23 / 7 MPa vs knocked-down critical 70 / 106 MPa) | 0.11 | med | `structlight/handchecks.py`; thermal stress from `fuselage/data/fea_results_lean2.json` (not rerun at the new gauge; thermal stress does not scale with t) | hand check done |
| 6 | Engine mount ring wall 0.9 -> 0.6 mm (MS cold +1.39, hot +1.03, b/t 20): 0.067; longeron caps 8x2 -> 6x1.8 mm (MS +20 -> +24; hatch stiffness recovery to recheck): 0.03 | 0.10 | low-med | `structlight/handchecks.py` | hand check done |
| 7 | Paint and fastener allowance S32 0.35 (ASSUMED) -> clear coat outside hot zone | 0.10 | low | estimate 80 g/m2 x about 1.7 m2 | ASSUMED |
| 8 | Up-fin skin 1.5 -> 1.2 mm (to 1.0 mm: 0.10) | 0.06 | med | FE-coupled DLM margin 2.56 (need 1.53), TN 4197 screen 1.02, MS +0.43 | from `fin/results/final_b_skin.json` |
| - | Total 1-8 | about 0.84 (0.93 with the G10 merge) | | | |
| 9 | Delete the two down tip fins (0.272 kg, about 37 N drag) | 0.27 | high (aero) | Cl_beta and Cn_beta loss: stability thread decision | out of structures scope |

Not levers: wing skin (6 plies, wing 1B must stay 1.1x the pivot-panel mode), fuselage skin (min gauge), fuselage frames.

## Basis and limits
- No FEA was rerun in this first pass: margins come from the existing FE results (wing, fin, gear, fuselage thermal) and the fuselage thread's analytic functions, rerun at the new gauges by `structlight/handchecks.py` (`FUS_VARIANT=lean2 PYTHONPATH=src python3 -m structlight.handchecks`, output `structlight/out/handchecks.json`).
- Levers 1, 2, 4, 7 are bookkeeping or ASSUMED-row corrections: they need the owning thread (fin, canard, wing) to confirm there is no real hardware behind the removed mass.
- Lever 8 trades flutter margin the TN 4197 screen (knock-down 0.8) does not like; FE-coupled DLM is only valid to M0.95, so GVT is the proof.
- Contingency C01 is 3 % of dry (0.695 kg) and is applied to every row, including bottom-up CALC rows; Rev F may justify a lower factor.
