"""Mesh helpers for the rc8 gear fairing shell (units mm). trimesh <-> manifold3d, repair of the d3h6 STL (knife-edge end, inverted L)."""
import numpy as np, trimesh, manifold3d as m3
D = "/mnt/project-files/cadasm/g2/oml3d/"
def to_man(t):
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def from_man(m):
    me = m.to_mesh(); return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3].astype(float), np.asarray(me.tri_verts), process=True)
def load_fair(folder="gear_d3h6_cadskin", side="R", xcut=2309.9):
    """right-hand fairing as a closed mesh. d3h6 STL has a knife-edge end at x 2310 (two zero-thickness edges): cut at xcut and cap. L = mirror of R (the L STL has inverted winding)."""
    t = trimesh.load(D+folder+"/MAINGEAR_FAIRING_R.stl", process=True)
    e = t.edges_sorted; u, c = np.unique(e, axis=0, return_counts=True)
    if (c != 2).any():     # knife-edge end: drop the zero-thickness end faces and close the single boundary loop with a fan (volume there is nil)
        import networkx as nx
        V = t.vertices[t.faces]; t.update_faces(~(V[:, :, 0].min(1) > xcut)); t.remove_unreferenced_vertices()
        e = t.edges_sorted; u, c = np.unique(e, axis=0, return_counts=True); G = nx.Graph(); G.add_edges_from(map(tuple, u[c == 1]))
        cyc = nx.cycle_basis(G); assert len(cyc) == 1 and not (c > 2).any(), "unexpected fairing defects"
        loop = cyc[0]; ctr = t.vertices[loop].mean(0); n0 = len(t.vertices)
        fan = [[loop[i], loop[(i+1) % len(loop)], n0] for i in range(len(loop))]
        t = trimesh.Trimesh(np.vstack([t.vertices, ctr]), np.vstack([t.faces, fan]), process=False); trimesh.repair.fix_winding(t)
    if t.volume < 0: t.invert()
    assert t.is_watertight, "fairing not watertight after repair"
    if side == "L":
        t = trimesh.Trimesh(t.vertices*[1, -1, 1], t.faces[:, ::-1], process=True)
    return t
def load_solid(name, folder="gear_d3h6_cadskin"):
    t = trimesh.load(D+folder+"/"+name+".stl", process=True)
    if t.volume < 0: t.invert()
    return t
def sphere(r, n=16):
    return m3.Manifold.sphere(r, n)
