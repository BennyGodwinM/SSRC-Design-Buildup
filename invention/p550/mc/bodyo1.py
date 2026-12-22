import sys, json, os, numpy as np, trimesh
sys.path[:0] = ["/home/user/ssrc/invention/p550", "/home/user/ssrc/invention/p550/mc"]
import bodyopt as B, o1, machcut as MC
K = float(os.environ.get("K", 8)); XC = float(os.environ.get("XC", 1.77))
body = trimesh.load(MC.D3+"BODY_OML.stl"); body.apply_scale(1e-3)
fr = [o1.fairing(XC, K, +1), o1.fairing(XC, K, -1)]
xs = np.linspace(XC-0.34+1e-3, XC+0.34-1e-3, 100); Af = []
for x in xs:
    tot = 0.0
    for f in fr:
        u = MC.union([body, f]); a = u.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]); b = body.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
        tot += a.to_2D()[0].area-b.to_2D()[0].area
    Af.append(tot)
Af = np.array(Af); print("O1 pair protruding area max %.1f cm2" % (Af.max()*1e4), flush=True)
orig = B.components
def comp(xg, dL):
    a, b, c = orig(xg, dL); return a+np.interp(xg, xs, Af, left=0, right=0), b, c
B.components = comp
res = B.optimise(0.2, "E", False, B.A_E_DRY, B.VG, f"L2.7 + O1 {K:g}:1 at {XC}"); res["Af_x"] = xs.tolist(); res["Af_cm2"] = (Af*1e4).tolist()
json.dump(res, open("/home/user/ssrc/invention/p550/out/bodyo1_sm%d.json" % B.A.SM, "w"), indent=1)
