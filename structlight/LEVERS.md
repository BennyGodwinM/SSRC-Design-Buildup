# Structural mass levers (running list; FE reruns on Rev F.1 2026-12-22)

Basis: merged Rev E.6 bill (`src/ssrc/massprops/bom.py`, 28.36 kg incl. 4.5 kg fuel) and the workstream data in `wingstruct/`, `fuselage/data/sizing_lean2.json`, `fin/results/final_b*.json`, `canard/REPORT.md`, `aeroelastics/dlm/REPORT_DLM.md`. First pass is bookkeeping plus hand checks; FEA proof follows. Units: kg (lb).

Context: structure is already lean. Fuselage skin is single 0.14 mm faces (MS +5 to +14, min gauge). Wing skin is 6 plies (MS +0.17, flutter/frequency-separation limited). So most of the gain is double counts and over-allocations.

| # | Lever | kg saved | Risk | Proof | Status |
|---|---|---|---|---|---|
| W1 | Tip-fin root patch (8 extra 0-deg plies) starts at 34 % chord (fin attach 34-62 %) instead of 10 %: patch 0.121 -> 0.059 kg per half. FE min MS (FIN+LC2) +0.11 vs +0.12 baseline, non-fin cases +1.35; wing modes 165.6/185.7/222.5 Hz vs 166.3/185.7/222.7 | 0.124 | low | CalculiX, `structlight/wing_trials.py` (trial w6), `out/wing_trials*.json`, `out/wing_modal_patch.json`; `params_ws.json` patch xi0 = 0.34 | PROVEN (FE) |
| 1 | Tip-fin local wing doubler counted twice: `fin/tipfin_struct.py:20` puts a constant 0.04 kg `wing_local_doubler` in every fin `mass_kg` (x4 = 0.16), while `wingstruct/analysis.py:71` already adds `2 x wing_doubler_kg` (0.12) for the same attachment doublers, and the wing FE (patch + 1.625 mm doubler) carries the fin loads without the fin-side doubler | 0.12 | low | code reading | confirmed in code |
| 2 | Canard S25 6 kg/m2 rule (0.27) vs canard thread bottom-up (panels 0.041 + shaft 0.034 + bearings 0.010 + housings 0.060 at 0.035 m2; panels scaled to 0.045 m2 = 0.157); Y05 also lists canard bearings | 0.11 | low-med | `canard/REPORT.md` 3.6 | bookkeeping |
| 3 | Gear mount ring G10 4 -> 2.5 mm (FE sweep Mises 63 -> about 125 MPa vs 400 allowable, lug deflection 0.25 -> about 1 mm; t=2 mm gives 179 MPa, 1.7 mm). Retractable gear only. Merging into the wing-root frame is NOT possible: the frame is at MS +0.47 by hand (7075 band, 90 N.m per frame) | 0.083 | low | `analysis/gear/fea.json` ring_sweep (gear thread FE, interpolated) | PROVEN (FE, interpolated) |
| 4 | Tip-fin hardware 0.060 -> 0.035 kg per fin (constant in `tipfin_struct.py:20`; 8 M3 bolts, nut plates, 2 Al angles) and rudder horn 0.015 per up fin deleted (no rudder) | 0.13 | low | bottom-up estimate | ASSUMED |
| 5 | Aft tube: Ti Z5 0.4 -> 0.3 mm, Inconel Z6 0.4 -> 0.25 mm. FE rerun: thermal von Mises 146.9 vs 148.8 MPa (Z5), compressive -24 MPa vs knocked-down critical 70 MPa (Ti 0.3 mm), LC1 buckling factor 14.6 (was 17.4) | 0.11 | med | CalculiX, `structlight/fus_trials.py`, `out/fus_fea_Z5_0.3_Z6_0.25.json` | PROVEN (FE) |
| 6 | Engine mount ring wall 0.9 -> 0.6 mm (MS cold +1.39, hot +1.03, b/t 20); longeron caps 8x2 -> 6x1.8 mm (MS +20 -> +24, hatch stiffness to recheck) | 0.10 | low-med | hand checks `structlight/handchecks.py` | hand check |
| 7 | Paint and fastener allowance S32 0.35 (ASSUMED) -> clear coat outside the hot zone | 0.10 | low | 80 g/m2 x about 1.7 m2 | ASSUMED |
| 8 | Up-fin skin 1.5 -> 1.2 mm | 0.06 | med | FE-coupled DLM margin 2.56 (need 1.53), TN 4197 screen 1.02, MS +0.43 (`fin/results/final_b_skin.json`); only valid to M0.95, GVT is the proof | from fin thread |
| - | Total | about 0.93 (0.85 on skid, no lever 3) | | | |
| 9 | Delete the two down tip fins (0.272 kg, about 37 N drag) | 0.27 | high (aero) | Cl_beta and Cn_beta loss: Rev F SAS/stability decision | out of structures scope |

| 10 | Option: delete the two engine-bay side hatches (J02 0.12 kg local plies plus about 0.05 kg of T04); engine-bay access then by splitting the x=1.75/2.5 m joints | about 0.15 | med (operations, not strength) | joints PR #41 hatch FE showed the open hatches needed local plies; without them the shell is continuous | NOT proven, decision for Benny/mfg |

Checked and rejected: wing-root frames (7075 band MS +0.47 by hand, no spare capacity), ring frames and frame pitch (0.118 kg total, MS not governing but too small to matter), 6 -> 5 skin plies (flutter screen 0.95, MS +0.13 with fin).
Not levers: wing skin (6 plies, wing 1B must stay 1.1x the pivot-panel mode), fuselage skin (min gauge), fuselage frames.

## Basis and limits
- FEA reruns done for W1 (wing static + modal) and 5 (fuselage buckle + thermal); lever 3 uses the gear thread's thickness sweep; others are hand checks from the fuselage thread's analytic functions at the new gauges, ` `structlight/handchecks.py` (`FUS_VARIANT=lean2 PYTHONPATH=src python3 -m structlight.handchecks`, output `structlight/out/handchecks.json`).
- Levers 1, 2, 4, 7 are bookkeeping or ASSUMED-row corrections: they need the owning thread (fin, canard, wing) to confirm there is no real hardware behind the removed mass.
- Lever 8 trades flutter margin the TN 4197 screen (knock-down 0.8) does not like; FE-coupled DLM is only valid to M0.95, so GVT is the proof.
- Contingency C01 is 3 % of dry (0.695 kg) and is applied to every row, including bottom-up CALC rows; Rev F may justify a lower factor.

## Amateur-workshop effect (see DFM.md)
Levers 5 and 6 assume an outsourced welded Ti/Inconel blank and machined Ti rings; built in-house they lose 0.11 kg and 0.03 kg. The shell lever set assumes 120 g/m2 face cloth that has not been quoted: at 150 g/m2 add 0.14 kg. Recommended amateur-proof path costs about +0.3 kg against the totals above (worst case +0.8 kg).

## Running list: further weight ideas as the design matures (not proven)
- Rev F compact airframe (2.5 m, 0.20 m2 wing): shell area -11 % and wing mass about x0.8 should come from scaling, about -0.35 kg; rerun `wing_trials.py` and `fus_trials.py` on the new params.
- Fuselage core Rohacell 51 -> 31 in Z2/Z3 (core 1.0-1.2 mm, MS crush and wrinkling +5): about -0.03 kg, check wrinkling.
- Hatch frame and longeron caps merged into the hatch local plies (J01-J03 + T01): about -0.05 kg, needs hatch FE.
- Bolt count at the x=1.0 and 1.75 m joints (bearing MS +0.6 at x=1.0, so no reduction there; x=0.35 has +1.4, 24 -> 16 bolts is about -0.01 kg).
- Down-fin deletion (-0.27 kg) and side-hatch deletion (-0.15 kg): decisions, see table rows 9 and 10.

## Rev F.1 rerun status (2026-12-22)
- Wing FE rerun on F.1 geometry/mass (SSRC_REV=F): S1 patch trim holds (FIN MS +0.11 vs +0.12 with the old patch, non-fin +1.36). A stale fin-load reference point was found and fixed in `wingstruct/fem.py` (fin loads were applied at the E.6 absolute x; now follow the wing LE; without the fix F.1 showed a false -0.31). See MC_SENSITIVITY.md for gauge/load sensitivities and the Monte-Carlo: P(MS<0) 33 %, driven by fin side-load uncertainty.
- Fuselage: hand checks shifted to the 2.5 m zones pass with larger margins than E.6; `fus_fea` fails on the 2.5 m mesh (degenerate tail shell), so no new FE for the hot section. Gap flagged.
- COTS-first options are in DFM.md; none beats the current plan on mass except gear tubes and plates already planned.

## F.1 fuselage FE (2026-12-22, `structlight/fus_f1.py`, `out/fus_f1_*.json`)
Mesher fixed (`fus_fea.Mesh` dropped sliver stations; 2.5 m runs). New load cases: wing-root shear and flange couple at the spar frames, one-wheel gear landing at x 1.72 m (gear thread numbers), belly pod cut-out x 0.40-0.92 m (half-angle 40 deg ASSUMED, closed by the pod's own structure).
- Pod cut-out with no rim: Z2 face stress 904 MPa at the corner (pull-up), 1142 MPa (gear), allowable 350 MPa: FAILS. With CFRP rim caps 16 x 4 mm along both edges (+0.058 kg, assumed 12 x 3 mm gives 341 MPa, MS +0.03) and end frames (about 0.06 kg): Z2 318 MPa (pull-up), 306 (engine), 157 (gear): MS +0.10 on the corner of a coarse mesh. New mass for the pod rim about +0.12 kg unless the pod structure carries it.
- Wing-root frames: with only the zone frames the engine-bay shell reaches 853 MPa; two 7075 rings 3 x 14 mm give 323 MPa (MS +0.08), 3 x 20 mm give 287 MPa (MS +0.22) at 0.21 kg, i.e. the S33 0.22 kg line is right: no saving.
- Pull-up, engine, gear: other zones below 125 MPa; buckling factor 8.7 (LC1 at limit); thermal von Mises Z5 127 MPa with Ti 0.3 mm / Inconel 0.25 mm.
- Shell bump +5 mm for fuel: radius +5 % raises buckling and bending margins, mass +about 0.01 kg (not meshed).
- Main gear into the wing-root frames is within the frame margins above (gear case 123 MPa in the engine bay zone; gear ring 2.5 mm lever 3 stands as the gear lugs now sit on the wing frames: G10 may be deleted by gear thread PR #81).
