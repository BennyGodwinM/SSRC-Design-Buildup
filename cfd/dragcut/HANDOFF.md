# Drag-cut CFD thread: handoff (PR #100, branch claude/project-thread-ha1xui, based on PR #86)

Method: PR #86 pipeline (cfd/converge/run.py) with OpenFOAM v2406 rhoCentralFoam (Euler, not v1912), medium mesh (about 255k cells), M1.05, 8 km (q 27.47 kPa), Sref 0.25 m2. Baseline "g2c" = CAD G.2 long skin (body csv area_curve_G2_long.csv, CAD wing/canard/up fins, plume stand-in) impulsive start 56 ms; variants mapped from it, 36 ms (`--base-cfg g2c fmap <cfg> 1.05 0`). Own database `cfd/converge/results/runs_dragcut.jsonl` (mirrored to /mnt/project-files/cfd_dragcut/). `split_dc.py` splits pressure drag by component and body station.

## Setup in a fresh container
apt repo https://dl.openfoam.com/repos/deb (key https://dl.openfoam.com/pubkey.gpg, noble), `apt-get install openfoam2406 openmpi-bin`; `pip install scipy numpy pyvista trimesh cadquery networkx`; `source /usr/lib/openfoam/openfoam2406/etc/bashrc`. Run from cfd/converge. 4 cores: baseline 80 min, mapped case 45 min. Never run CAD or other heavy work during a case (MPI busy-wait).

## Pitfalls found
- The old g2c plume stand-in was a solid with a flat end cap: it carries +164 N of wake suction. Use airframe-only force (body + canard + wing + fins + annulus) or the cone plumes (plumeC/X/D in ext_geom.py). Deltas in this thread are airframe-only.
- The equivalent body (OML minus inlet capture) starts with a flat 11.2 cm2 face and steep area growth (11 to 70 cm2 in 0.12 m): about 71 N on x<0.12 m, mostly an equivalent-body artefact (pointed nose bound: -14 N, more unresolved).
- split_dc labels: dorsal fin falls under "wing" (|y| small).
- E3 fillet solid (dc_geom.fillet_item) valid in OCC but STL has 36 open edges; config dc_fil20 not yet runnable.

## Results: see results table in cfd/dragcut/RESULTS.md
