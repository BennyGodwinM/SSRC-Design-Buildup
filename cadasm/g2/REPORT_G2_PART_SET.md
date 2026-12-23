# Rev G.2 rc6 part set and drawing set (job b), 2026-12-22
Build: `SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json python3 -m cadasm.build` (about 14 min incl. interference; `python3 -m cadasm.redraw` rebuilds drawings only). Outputs in cadasm/out_g2/ (STEP per part and assembly in step/, 141 sheets, bookmarked SSRC1_RevE_Drawing_Set.pdf (file name unchanged from the F.2 tooling; the content is G.2), model.json, cots_register.csv, drawing_index.json) and copied to /mnt/project-files/cadasm/g2/part_set/. Inputs: params/ssrc1_revG2E.json (rc6, 2.57 m body), the study2 growth skin, gear_d3 parts from cadasm/g2/out/oml3d/gear_d3/mech.
**170 parts** (FUS 15, WNG 48, CAN 6, FIN 8, INL 6, PRP 14, FUL 9, GER 42, AVN 22); 761 pairs tested; mass table and COTS register regenerated; 141 sheets.

## What changed against G.0 (rc6 list)
- Side fairings and register rows dropped; wing-root gear gear_d3 in the stowed pose: 17 mechanism parts per side (MG-101..117, belt band once) with the gear review and structure changes, plus the 12.3 mm root bulge/leg cover (GER-511/512).
- Nose leg +60 mm, nose pocket / door to x 0.765 m (door 320 x 56 mm).
- 235 mm straight up fins (zero LE sweep, same area 0.0327 m2), down fins deleted, rudders split off (FIN-x03/x04, aft 32 %), aft-only 16-ply patch under each fin root from y 0.15 m (WNG-511/521).
- Elevon servos KST X10 Pro (30 x 10 x 33.5 mm) at x 2.20 m, behind the 62 % spar; foil heat shield; foam pockets for them in the pivoting panels.
- Layout L avionics: six flat boards in the annulus x 0.26-0.43 m (all with at least 14.8 mm margin to the skin), ten 21700 cells end to end in a 28 mm dorsal spine (packs A/B/engine), spine fairing, FPV blister, VTX.
- Chute option A: 70 x 18 x 220 mm flat pack at x 1.04-1.26 m, 9.8 mm proud blister, Ti tail hardpoint (G.0 position kept).
- Fuel bags re-cut for the G.2 tank (x 0.08 to face - 0.08, 2.0 mm outer wall): geometric 8.39 L, 7.89 L after the board, cell, pocket and nose-bay cuts. **CAD full-bag centroid x 0.669 m** (job c model: 0.69 m): the rc6 forward centroid is confirmed by the solid model.
- ABM-1 module (RHT-101..142) from the G.0 builder, placed from the engine exit plane (tail gap 0.72 m); P550 envelope.

## Mass
CAD solid mass 13.25 kg modelled (bill 15.02 kg for the same groups); with 3.27 kg of bill items not drawn (fasteners, harness, hoppers, joints) 16.52 kg at x 1.531 m against the bill dry 18.29 kg at 1.664 m. The 1.8 kg gap is bill items that are allowances or have no geometry (blanket/nozzle group 1.83 vs 3.40 kg bill, fuselage shells +0.6 kg over the bill, gear +0.29). Not a bill update.

## Interference (228 overlaps, 34 at or above 1 cm3 outside the gear mechanism; the rest intended nesting)
Intended nesting (not defects): gear mechanism parts that sit inside each other (tube/rod/internals/bushings/fairing, 34 pairs >= 1 cm3); cells protruding into the spine; boards and packs overlapping the 0.4 mm skin shells by under 7 cm3 (skin modelled solid at the spine and board bay); chute pack sinking into the tank (85 cm3 of tank lost, matches the 0.13-0.17 L study); elevon pockets (6 undecided boolean timeouts on wing rib vs foam, as in F.2).
REAL conflicts still open (for the owners):
1. **Gear pivot ring against the hot engine**: engine envelope and 4 mm blanket overlap MG-106 strut (5.5 cm3), MG-105 drive housing (3.7 + 2.3 cm3), MG-114 doubler (2.0), MG-110 saddle (1.1), MG-101 tube (1.6 vs blanket). The x 1.74 m ring has only about 8 mm between skin and casing; the servo housing was lowered 8.5 mm outside the skin (leg cover) but the strut, doubler and saddle still touch the envelope. The pivot ring needs an engine-casing relief or the pivot moved forward of the casing (face at 1.434 m, flange 1.85 m) -> gear thread / structure.
2. **MG-104 wheel and MG-103 knuckle vs wing foam and rib 1** (5.9, 1.3 and 1.4 cm3): the stowed wheel needs a foam pocket in the wing core at y 0.09-0.14 (the 56 mm well) and rib 1 at y 0.120 m passes through the well: rib 1 must move to y 0.15 or be notched (structure said no spar notch; rib not addressed).
3. **FPV vs chute pack**: moved the FPV blister from x 1.10 to 0.99 m to clear the chute pack (x 1.04-1.26); camera view and the harness lengths (stations x 1.10 in G2_AVIONICS_FIRM) change -> avionics thread must accept or move the chute pack. VTX moved to x 0.955 m to clear the engine pack.
4. Chute pack pierces fuselage shell Z3/Z4 (20.6 and 2.8 cm3): a hatch cut-out in the shell is implied by option A and not yet a drawn hatch part.
5. Nose gear: retract unit overlaps the belly door by 3.2 cm3 and strut vs wheel 2.0 cm3 (envelopes, ER-150 size assumed).
6. Elevon servo: it sits inside the pivoting panel volume at x 2.20 (62 % spar at x about 2.17): needs a fixed servo bay and panel cut-out for +/-5 deg elevon travel; modelled as a foam pocket only.

## Not done / caveats
Servo, board and cell sizes ASSUMED as before; chute canopy part not modelled; hatch for the chute; rib 1 move; gear drawings D-G2-GEAR-01/02/03 remain separate sets (cadasm/g2/out/oml3d/gear_d3/); the G.2 skin comes from the study2 axisymmetric growth (not lofted); benny-brand styling of the sheets not re-applied (existing layout); IBM Plex font not installed (DejaVu); sheets not reviewed visually beyond a spot check. OpenVSP not regenerated.
