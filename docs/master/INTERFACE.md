# Master geometry interface (schema v1)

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
