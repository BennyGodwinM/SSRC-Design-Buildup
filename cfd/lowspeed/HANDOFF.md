# Low-speed canard CFD handoff
- Run: `cd cfd/converge; python3 lowspeed_f.py --params <p> --tag <t> --cfg all [--carea A] [--off] <coarse|medium|fine> <alpha> <canard_deg>`; queues `queue_ls.sh` (F.2), `queue_g.sh` (G.0). Needs apt openfoam (v1912), pip scipy matplotlib cadquery pyvista.
- Pitfalls: scotch is a dummy (decomposition now `simple`); killed runs leave corrupt mesh dirs (delete `cfd/openfoam/cvls_*`); background jobs die when the container restarts, so poll with sleeps inside a turn; run only one case at a time on 4 cores; `src/` was imported from the Rev G branch for the P550RG engine table; SREF stays 0.25 in G runs.
- Reduce: `python3 -I cfd/lowspeed/reduce.py <tag> <nominal canard area> [S rescale 1.25 for G]`.
- Landing set: `queue_g2.sh`..`queue_g5.sh`, `lowspeed_g.py` (ground), `--elev` (use `--elev=-5` for negatives). Open: gear-down CFD, ground with gear legs; fine-mesh G.0; skin friction; G.0 external items re-sized; unsteady check of pitch-up.

## G.2 long / gear fairing work (2026-12-22, later)
- Geometry: `build_g2.py <out.stl> [wing_shift_mm] [core|fair|spk]`, env `G2_SRC` = oml3d folder (long, gear_a..d). STLs in `cad/g2/` (g2long, _core, _fair, _spk, _w60, g2gear_a..d). Run any STL: `lowspeed_f.py --stl <file> --tag <t> --cfg all medium <alpha> 0` (queues `queue_g2long.sh`, `queue_g2core.sh`, `queue_g2iso.sh`, `queue_gear.sh`; ground point: `lowspeed_g.py --stl ... --xmain 1.67`). NP: `python3 -I npcalc.py <tag> ...`.
- Results: G.2 long NP 1.29-1.38 m; core (no blisters) 1.54-1.57 m (same as G.0 1.50-1.52); gear fairings alone cause the whole shift (spine, nose pocket none); wing +0.06 m gives +0.026 m mean. Fairings give almost no lift but a large nose-up couple (Cm +0.14 at alpha 8, +0.24 at alpha 12).
- Solver now stores `bins` (lift and Cm by 0.1 m x-bin and |y| class: body <0.09, root 0.09-0.20, outer >0.20 m) for new runs; use to separate fairing lift from inboard-wing lift loss (core vs full at alpha 12).
- Gear variant NP runs (a, d, c, b) queued; check `results/queue_gear.log`.
