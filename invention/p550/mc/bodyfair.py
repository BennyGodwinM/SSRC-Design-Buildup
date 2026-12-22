"""Axisymmetric optimiser (bodyopt) with the main-gear fairings (5:1 ramps, plateau 0.10 m aft) added to the area curve: how much of the fairing penalty can body reshaping take back?"""
import sys, json, os, numpy as np, trimesh
sys.path[:0] = ["/home/user/ssrc/invention/p550", "/home/user/ssrc/invention/p550/mc"]
import bodyopt as B
def ramps(g, k, xc=(1.35, 1.72)):
    g = g.copy(); v = g.vertices.copy(); x = v[:, 0]; v[:, 0] = np.where(x < xc[0], xc[0]-(xc[0]-x)*k, np.where(x > xc[1], xc[1]+(x-xc[1])*k, x)); g.vertices = v; return g
m = trimesh.load("/mnt/project-files/cadasm/g2/oml3d/long/MAINGEAR_FAIRING_R.stl"); m.apply_scale(1e-3); m = ramps(m, 2.2); m.apply_translation([0.10, 0, 0])
xs = np.linspace(m.bounds[0][0]+1e-3, m.bounds[1][0]-1e-3, 120); Af = []
for x in xs:
    s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]); Af.append(0.0 if s is None else s.to_2D()[0].area)
Af = 2*np.array(Af)*float(os.environ.get("FAIRFRAC", 0.9)); print("fairing pair area max %.1f cm2, x %.2f-%.2f" % (Af.max()*1e4, xs[0], xs[-1]), flush=True)
orig = B.components
def comp(xg, dL):
    a, b, c = orig(xg, dL); return a+np.interp(xg, xs, Af, left=0, right=0), b, c
B.components = comp
tag = "L2.7 + gear fairings 5:1"; res = B.optimise(0.2, "E", False, B.A_E_DRY, B.VG, tag)
json.dump(res, open("/home/user/ssrc/invention/p550/out/bodyfair_sm%d.json" % B.A.SM, "w"), indent=1)
