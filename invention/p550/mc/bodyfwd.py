"""Consolidated G.2 body: CAD frame (engine face 1.364, wing LE 1.6745, fins root 2.175 at nose-plug dL=0), forward-fold gear fairing in the area curve.
Env: SM, DL (nose plug, m: 0 -> L 2.57, 0.13 -> 2.70), FAIR=tag"""
import sys, json, os, numpy as np, trimesh
os.environ["CADFRAME"] = "1"
sys.path[:0] = ["/home/user/ssrc/invention/p550", "/home/user/ssrc/invention/p550/mc"]
import bodyopt as B, o1, machcut as MC
DL = float(os.environ.get("DL", 0.0)); FAIR = os.environ.get("FAIR", "F2")
cfg = {"none": None, "F0": (1.13, 1.22, 1.62, 1.78, 0.0168), "F2": (1.13, 1.22, 1.62, 1.96, 0.0168), "F4": (1.13, 1.22, 1.62, 1.96, 0.0097), "A2": (1.205, 1.30, 1.72, 2.10, 0.0192), "A3": (1.255, 1.35, 1.77, 1.96, 0.0192), "A8": (1.255, 1.35, 1.77, 1.96, 0.0128)}[FAIR]
Af = None; xs = None
if cfg:
    body = trimesh.load(MC.D3+"BODY_OML.stl"); body.apply_scale(1e-3); fr = [o1.fairing2(*cfg[:4], s, h=cfg[4]) for s in (+1, -1)]
    xs = np.linspace(cfg[0]+1e-3, cfg[3]-1e-3, 100); Af = []
    for x in xs:
        tot = 0.0
        for f in fr:
            u = MC.union([body, f]); tot += u.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]).to_2D()[0].area-body.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0]).to_2D()[0].area
        Af.append(tot)
    Af = np.array(Af); print("fairing %s pair protruding area max %.1f cm2" % (FAIR, Af.max()*1e4), flush=True)
orig = B.components
def comp(xg, dL):
    a, b, c = orig(xg, dL)
    if Af is not None: a = a+np.interp(xg-dL, xs, Af, left=0, right=0)       # fairing moves with the wing (everything aft of the plug)
    return a, b, c
B.components = comp
tag = f"CAD frame, plug {DL:.2f} m (L {2.57+DL:.2f}), fairing {FAIR}"
res = B.optimise(DL, "E", False, B.A_E_DRY, B.VG, tag)
if Af is not None: res["Af_x"] = (xs+DL).tolist(); res["Af_cm2"] = (Af*1e4).tolist()
json.dump(res, open("/home/user/ssrc/invention/p550/out/bodyfwd_%s_dl%03d_sm%d.json" % (FAIR, round(DL*100), B.A.SM), "w"), indent=1)
