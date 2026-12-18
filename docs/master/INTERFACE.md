# Master geometry interface (schema v2)

**Source:** `params/ssrc1_revE.json` (design parameters) → `python3 -m ssrc.master.interface` → **`geom/ssrc_master.json`**.
All geometry generators read only `geom/ssrc_master.json`; other workstreams should too (or call `ssrc.master.interface.load_master()`, which refuses a stale file).

Frame: x aft from nose tip, y starboard, z up. SI units in the file (US customary shown by consumers; 1 m = 39.37 in).

| Key | Content |
|---|---|
| `params_hash` | SHA-256 prefix of the parameter file used; stale-file check |
| `design_mach`, `design_altitude_m`, `reference` | M1.1, test altitude, S_ref / c_ref / b_ref (wing) |
| `cg` | dash-state CG x [m] and mass, MTOW |
| `fuselage` | `stations` [[x, r], …] (121 pts, outer mold line incl. engine envelope), wetted area, volume |
| `area_net_closed` | S(x) with inlet capture removed (closed body used for wave drag and CFD) |
| `inlet`, `engine` | capture area, engine face/exit x, diameter, jet radius |
| `surfaces[]` | `wing`, `canard`, `fin`: area, AR, taper, t/c, span, root/tip chord, LE sweep, `x_le_root_m`, `x_le_tip_m`, airfoil (biconvex), incidence, dihedral, `symmetric` (false for fin = vertical, semi-span is height) |

Build and verification notes: BUILD_OPENVSP.md.

Generators (all driven only by the master file): `ssrc.master.gen_vsp` (OpenVSP .vsp3 + VSPAero/wave drag), `gen_freecad` (parametric FCStd), `gen_cfd` (STL for OpenFOAM/DUST), `check_regen` (perturbs params, regenerates, asserts every output changed).
Change a design parameter → edit `params/ssrc1_revE.json` (or run `python3 -m ssrc.reve build`) → `python3 -m ssrc.master.build_all`.

## Schema v2 additions
| Key | Content |
|---|---|
| `overrides` | dotted-key study overrides applied on top of the params, e.g. `python3 -m ssrc.master.interface --diffuser 3.0` sets `inlet.diffuser_half_angle_deg` (also readable from the params file; the OML never moves with it) |
| `inlet.duct`, `inlet.selection` | selected duct profile: constant-area throat to x0 (default 0.05 m, params key `inlet.throat_len_m`) then cone of `inlet.diffuser_half_angle_deg` (default 2.4) to the casing radius (inlet thread, PR #27); free annulus volumes (whole body and fuel bay) |
| `inlet.doors` | blow-in doors from `inlet_nozzle/params_doors.json`: 4 flaps, 0.030 x 0.012 m, hinge x 0.08 m, r 0.052 m, 45/135/225/315 deg, 14.4 cm2, 0.040 kg; flush in the cowl (no OML change); VSP pod markers and FreeCAD thin boxes; add the 0.040 kg to the mass model; drawing note: forward hinge, spring-closed |
| `components.aft_hot_section` | Ti shell 0.8 mm, blanket 4 mm, foil, nozzle type (inlet thread) |
| `inlet.diffuser_options` | `baseline` (2.43 deg), `2.8 deg`, `3.5 deg` profiles and free annulus volumes (fuel thread: 2.8 deg frees volume for the 3.7 kg of fuel) |
| `inlet.duct_wall_stations` | wall thickness profile (duct to OML inner skin) |
| `components.gear` | main legs (root/axle), wheels, mount ring, tipback summary (gear thread) |
| `components.wing_struct` | spar chord fractions, elevon span, hinge/rib stations (wing-structure thread) |
| `components.fuselage_struct` | zone x-ranges and skins (fuselage thread) |
| `components.fuel` | tank x-range, 4 compartments, volume, assumed diffuser angle (fuel thread) |

Other workstreams' geometry is snapshotted into `geom/external/*.json` (with branch, path and commit) by `python3 -m ssrc.master.sync_external`; once their PRs merge, rerun it (or point it at the merged paths). Gear data come from `cad/gear/gear_geometry.json` (there is no `params/gear.json`). The inlet thread has not published geometry yet: the master reads its diffuser angle from `inlet.diffuser_half_angle_deg` in the params file or `--diffuser`.
