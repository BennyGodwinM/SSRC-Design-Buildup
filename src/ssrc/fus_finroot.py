"""Fin-root rotational stiffness of the fuselage aft tube (CalculiX). Unit roll moment applied by the fin couple at frames x=2.62/2.72 m, reacted by the wing-frame couple at x=2.39/2.62 (as LC2).
Rotation of the fin root = difference of side-node vertical displacements across the ring / (2 r), averaged over the two fin frames, relative to the wing reaction frame (twist of the tube).
python3 -m ssrc.fus_finroot  (FUS_VARIANT=lean2)"""
import os, json, re, sys, numpy as np
from . import fus_fea as F
from .fus_fea import *
def disp(path, nodes):
    txt = open(path.replace(".inp", ".dat")).read(); blk = txt.split("displacements")[1].split("stresses")[0]; d = {}
    for ln in blk.splitlines():
        t = ln.split()
        if len(t) == 4:
            try: d[int(t[0])] = tuple(map(float, t[1:]))
            except ValueError: pass
    return d
def run(fr=None, tag="finroot", Mx=100.0):
    G = FusGeom(); M = Mesh(G, extra_x=(2.39, 2.62, 2.72)); loads = []
    def spread(x, th, d, f):
        for dth in (-45, -30, -15, 0, 15, 30, 45): loads.append((M.node_at(x, th+dth), d, f/7))
    r = float(G.rad(2.67)); T = Mx/(2*r)
    for x in (2.62, 2.72): spread(x, 90, 3, -T/2); spread(x, 270, 3, T/2)
    r2 = float(G.rad(2.505)); T2 = Mx/(2*r2)
    spread(2.39, 90, 3, T2/2); spread(2.39, 270, 3, -T2/2); spread(2.62, 90, 3, T2/2); spread(2.62, 270, 3, -T2/2)
    loads = balance(M, G, loads)
    pn = [M.node_at(x, th) for x in (2.39, 2.62, 2.72) for th in (90, 270)]
    p, mi = write_deck(M, tag, loads, bc=1.0, extra_frames=[(2.62, fr), (2.72, fr)] if fr else None, print_nodes=pn)
    res = run_ccx(p, M); d = disp(p, pn)
    def rot(x): 
        a, b = M.node_at(x, 90), M.node_at(x, 270); rr = float(G.rad(x)); return (d[a][2]-d[b][2])/(2*rr)
    th_fin = 0.5*(rot(2.62)+rot(2.72)); th_ref = rot(2.39)
    # the applied unit moment appears as +Mx on fin frames; stiffness = Mx / (rotation of fin frames - rotation of wing frame)
    K = Mx/abs(th_fin-th_ref) if abs(th_fin-th_ref) > 0 else float("nan")
    return dict(K_kNm_rad=K/1e3, th_fin=th_fin, th_ref=th_ref, vm=res.get("zone_vm_MPa"))
if __name__ == "__main__":
    out = {}
    out["no_extra_frames"] = run(None, "finroot_a")
    for nm, fr in {"Ti 8x12x1.0": (0.008, 0.012, 0.0010, "TI64"), "Ti 10x16x1.5": (0.010, 0.016, 0.0015, "TI64"), "Ti 12x20x2.0": (0.012, 0.020, 0.0020, "TI64")}.items(): out[nm] = run(fr, "finroot_b")
    for k, v in out.items(): print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items() if a != "vm"})
    json.dump(out, open(os.path.join(F.OUT, "finroot_%s.json" % F.VARIANT), "w"), indent=1, default=float)
