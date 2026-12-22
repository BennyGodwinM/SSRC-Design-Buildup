"""3-D lever experiments on the G.2 long OML with the Mach-cut tool (relative deltas only). Run: python3 levers.py"""
import sys, json, time, numpy as np, trimesh
sys.path[:0] = ["/home/user/ssrc/invention/p550/mc", "/home/user/ssrc/invention/p550"]
import machcut as MC
from run_cuts import D_of
thetas = np.radians([0, 22.5, 45, 67.5, 90, 112.5, 135, 157.5, 180]); XF = 1.364
def get(n): 
    m = trimesh.load(MC.D3+n+".stl"); m.apply_scale(1e-3); return m
def shifted(m, dx=0, dy=0, dz=0):
    m = m.copy(); m.apply_translation([dx, dy, dz]); return m
def scaled(m, sx=1, sy=1, sz=1, about=(0, 0, 0)):
    m = m.copy(); v = m.vertices-np.array(about); v *= np.array([sx, sy, sz]); m.vertices = v+np.array(about); return m
def evaluate(parts, L, tag, res):
    t = time.time(); u = MC.union(parts); Xs, cuts = MC.cut_areas(u, 1.05, nX=300, x0=-0.02, x1=L+0.35, thetas=thetas)
    out = {f"SM{sm}": round(D_of(Xs, cuts, XF, L, sm, thetas)[0], 1) for sm in (10, 25)}; res[tag] = out; print(f"{tag:58s} {out}  vol {u.volume*1e3:.2f} L  ({time.time()-t:.0f}s)", flush=True)
res = {}
body = get("BODY_OML"); wR, wL = get("WING_R"), get("WING_L"); cR, cL = get("CANARD_R"), get("CANARD_L"); fR, fL = get("UPFIN_R"), get("UPFIN_L")
spine = get("SPINE"); gR, gL = get("MAINGEAR_FAIRING_R"), get("MAINGEAR_FAIRING_L")
L0 = 2.57
base = [body, wR, wL, cR, cL, fR, fL, spine, gR, gL]
evaluate([body], L0, "0 body alone", res)
evaluate([body, wR, wL, cR, cL, fR, fL], L0, "1 clean (body, wing, canard, up fins)", res)
evaluate(base, L0, "2 BASE = clean + spine + main-gear fairings", res)
evaluate([body, wR, wL, cR, cL, fR, fL, spine], L0, "3 base without main-gear fairings", res)
evaluate([body, wR, wL, cR, cL, spine, gR, gL], L0, "4 base without up fins", res)
evaluate([body, wR, wL, cR, cL, spine, fR, fL, gR, gL][:0] + [body, wR, wL, cR, cL, shifted(fR, dy=-0.10), shifted(fL, dy=0.10), spine, gR, gL], L0, "5 up fins 100 mm inboard", res)
dors = scaled(fR, 1.41, 1.0, 1.41, about=(fR.bounds[0][0], 0, 0)); dors = shifted(dors, dy=-fR.bounds[:, 1].mean())
evaluate([body, wR, wL, cR, cL, dors, spine, gR, gL], L0, "6 single dorsal fin on centreline (same area)", res)
for dx in (0.10, 0.20):
    evaluate([body, shifted(wR, dx), shifted(wL, dx), cR, cL, fR, fL, spine, shifted(gR, dx), shifted(gL, dx)], L0, f"7 wing + gear fairings {dx*1e3:.0f} mm aft", res)
evaluate([body, shifted(wR, -0.10), shifted(wL, -0.10), cR, cL, fR, fL, spine, shifted(gR, -0.10), shifted(gL, -0.10)], L0, "7b wing + gear fairings 100 mm forward", res)
evaluate([body, scaled(wR, sz=0.75), scaled(wL, sz=0.75), scaled(cR, sz=0.75), scaled(cL, sz=0.75), scaled(fR, sy=0.75), scaled(fL, sy=0.75), spine, gR, gL], L0, "8 thickness x0.75 (wing 3 %, canard 3 %, fins 2.25 %)", res)
evaluate([body, wR, wL, cR, cL, fR, fL, spine, scaled(gR, sz=0.7), scaled(gL, sz=0.7)], L0, "9 gear fairings 30 % lower (stow flatter)", res)
evaluate([body, wR, wL, cR, cL, shifted(fR, 0.0), shifted(fL, 0.0), spine, gR, gL][:0] + [body, wR, wL, cR, cL, spine, gR, gL, shifted(fR, dx=-0.15), shifted(fL, dx=-0.15)], L0, "10 up fins 150 mm forward", res)
# stretch body aft of x=1.90 by 0.13 m (tail, nozzle fairing), fins move with the tail
def stretch(m, x0, dL):
    m = m.copy(); v = m.vertices.copy(); v[:, 0] = np.where(v[:, 0] > x0, x0+(v[:, 0]-x0)*(L0+dL-x0)/(L0-x0), v[:, 0]); m.vertices = v; return m
evaluate([stretch(body, 1.9, 0.13), wR, wL, cR, cL, shifted(fR, 0.13), shifted(fL, 0.13), spine, gR, gL], L0+0.13, "11 body +0.13 m (tail stretched, fins aft)", res)
json.dump(res, open("/home/user/ssrc/invention/p550/out/machcut_levers.json", "w"), indent=1)
