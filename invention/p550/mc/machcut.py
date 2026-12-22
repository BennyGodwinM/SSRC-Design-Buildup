"""Mach-cut (Ward/Hayes) equivalent-body wave drag of the G.2 3-D OML, linear theory at M (default 1.05).
Union of body, wings, canard, fins, spine, fairings (trimesh+manifold); oblique planes at Mach angle; cut area projected on the x-normal plane; A_theta(X) -> Von Karman drag per roll angle, averaged over roll.
Net area: capture area A0 removed for x<xface, ramped to dry exit area behind (same as areaRule.py). Smoothing SM grid points as in areaRule.vk (calibration)."""
import sys, os, json, time
import numpy as np, trimesh
sys.path[:0] = ["/home/user/ssrc/invention/p550"]
import areaRule as A
D3 = "/mnt/project-files/cadasm/g2/oml3d/long/"
def load(names, scale=1e-3):
    ms = []
    for n in names:
        m = trimesh.load(D3+n+".stl"); m.apply_scale(scale); ms.append(m)
    return ms
def union(ms):
    return trimesh.boolean.union(ms, engine="manifold")
def cut_areas(mesh, M, nX=260, thetas=np.radians([0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5, 180]), x0=-0.05, x1=2.9):
    mu = np.arcsin(1/M); g = np.pi/2-mu          # plane normal is tilted g from the axis
    Xs = np.linspace(x0, x1, nX); out = np.zeros((len(thetas), nX))
    for i, th in enumerate(thetas):
        n = np.array([np.cos(g), np.sin(g)*np.cos(th), np.sin(g)*np.sin(th)])
        for j, X in enumerate(Xs):
            s = mesh.section(plane_origin=[X, 0, 0], plane_normal=n)
            if s is None: continue
            try:
                p2, _ = s.to_2D(); out[i, j] = p2.area*np.cos(g)           # projected on x-normal plane
            except Exception: pass
    return Xs, out
def drag_from(Xs, S, Aflow, SM, q=23700.0, L=None):
    x = np.linspace(Xs[0], Xs[-1], 1401); Sg = np.interp(x, Xs, S)
    old = A.SM; A.SM = SM; D = A.vk(x, Sg)*q; A.SM = old
    return D
if __name__ == "__main__":
    t = time.time(); ms = load(["BODY_OML", "WING_R", "WING_L", "CANARD_R", "CANARD_L", "UPFIN_R", "UPFIN_L"])
    u = union(ms); print("union", u.is_watertight, u.volume, time.time()-t, flush=True)
    t = time.time(); s = u.section(plane_origin=[1.0, 0, 0], plane_normal=[1, 0, 0]); p2, _ = s.to_2D(); print("normal cut area at x=1.0", p2.area, "t", time.time()-t)
