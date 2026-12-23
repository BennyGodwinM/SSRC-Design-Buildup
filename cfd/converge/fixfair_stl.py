"""Repair CAD gear fairing STLs (gear_d3h6..h8): the knife-edge end at the largest x has degenerate cap faces and duplicate vertices.
Remove the degenerate cap faces that sit on non-manifold edges, weld vertices (0.01 mm), orient outward. Result is a watertight volume (metres via scale)."""
import trimesh, numpy as np, collections
def fix(path):
    f = trimesh.load(path); f.merge_vertices(digits_vertex=4)
    key = np.sort(f.faces, axis=1); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    f.update_faces(cnt[inv.ravel()] == 1)            # drop back-to-back duplicate (zero-volume) cap faces
    f.update_faces(f.area_faces > 1e-9); f.remove_unreferenced_vertices()
    for _ in range(4):                                  # leftover 4-face edges at the knife end: drop the end-plane faces on them
        E = {}
        for i, t in enumerate(f.faces):
            for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault(tuple(sorted((t[a], t[b]))), []).append(i)
        bad = [v for v in E.values() if len(v) > 2]
        if not bad: break
        xm = f.vertices[:, 0].max(); rm = {i for v in bad for i in v if np.isclose(f.vertices[f.faces[i]][:, 0], xm, atol=1e-3).all()}
        keep = np.ones(len(f.faces), bool); keep[list(rm)] = False; f.update_faces(keep); f.remove_unreferenced_vertices()
    trimesh.repair.fix_normals(f)
    if f.volume < 0: f.invert()
    return f
if __name__ == "__main__":
    for x in ("d3h6", "d3h7", "d3h8"):
        for s in "RL":
            g = fix(f"/mnt/project-files/cadasm/g2/oml3d/gear_{x}_cadskin/MAINGEAR_FAIRING_{s}.stl"); print(x, s, g.is_watertight, g.is_volume, round(g.volume / 1e3, 1))
