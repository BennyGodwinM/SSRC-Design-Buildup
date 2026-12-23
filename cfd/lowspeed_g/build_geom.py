"""Build closed STLs (m, x aft, y right, z up, nose x=0) for the low-speed fairing test.
base = CAD BODY_OML + WING + CANARD + UPFIN (gear-up, inlet closed as blunt nose, no plume/spine/chute: same parts as the M1.05 true-skin runs).
fair = base U MAINGEAR_FAIRING_R/L of the chosen d3h6b/h7b/h8b export. Mesh union with manifold3d (no cadquery)."""
import sys, os, trimesh, numpy as np
D = "/mnt/project-files/cadasm/g2/oml3d"
PARTS = ["BODY_OML", "WING_R", "WING_L", "CANARD_R", "CANARD_L", "UPFIN_R", "UPFIN_L"]
def load(p): m = trimesh.load(p, force="mesh"); m.apply_scale(1e-3); return m
def union(ms):
    r = ms[0]
    for m in ms[1:]: r = trimesh.boolean.union([r, m], engine="manifold")
    return r
def build(outdir, fair="gear_d3h6b_cadskin"):
    os.makedirs(outdir, exist_ok=True)
    base = union([load(f"{D}/{fair}/{p}.stl") for p in PARTS])
    fl = [load(f"{D}/{fair}/MAINGEAR_FAIRING_{s}.stl") for s in "RL"]
    full = union([base] + fl); fo = union(fl)
    for n, m in (("base", base), ("fair", full), ("faironly", fo)):
        m.export(f"{outdir}/{n}.stl"); print(n, m.is_watertight, m.volume.round(5), m.area.round(4), m.bounds.round(3).tolist())
if __name__ == "__main__": build(sys.argv[1], *(sys.argv[2:3]))
