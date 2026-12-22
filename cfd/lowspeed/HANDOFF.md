# Low-speed canard CFD handoff
- Run: `cd cfd/converge; python3 lowspeed_f.py --params <p> --tag <t> --cfg all [--carea A] [--off] <coarse|medium|fine> <alpha> <canard_deg>`; queues `queue_ls.sh` (F.2), `queue_g.sh` (G.0). Needs apt openfoam (v1912), pip scipy matplotlib cadquery pyvista.
- Pitfalls: scotch is a dummy (decomposition now `simple`); killed runs leave corrupt mesh dirs (delete `cfd/openfoam/cvls_*`); background jobs die when the container restarts, so poll with sleeps inside a turn; run only one case at a time on 4 cores; `src/` was imported from the Rev G branch for the P550RG engine table; SREF stays 0.25 in G runs.
- Reduce: `python3 -I cfd/lowspeed/reduce.py <tag> <nominal canard area> [S rescale 1.25 for G]`.
- Landing set: `queue_g2.sh`..`queue_g5.sh`, `lowspeed_g.py` (ground), `--elev` (use `--elev=-5` for negatives). Open: gear-down CFD, ground with gear legs; fine-mesh G.0; skin friction; G.0 external items re-sized; unsteady check of pitch-up.
