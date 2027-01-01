"""Clearance to the fairing inner surface (mm, stowed) and overlap with body/wing for the close-out parts (fork on MG-101S, Bowden sleeve, tab, clamps, detent spring, stub sleeve). negative = outside the inner volume.
usage: SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json G3_DIR=gear_rc8 G3_RC8=1 G3_SO=0.007 PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.closeout_checks"""
import os, json, numpy as np, trimesh, cadquery as cq
from trimesh.proximity import signed_distance
from .. import shell as S
from ..meshutil import *
from ..pose import stow
def mesh(sh):
    vs, tr = sh.tessellate(0.03, 0.2); m = trimesh.Trimesh(np.array([[v.x, v.y, v.z] for v in vs]), np.array(tr), process=True)
    if m.volume < 0: m.invert()
    return m
def main():
    R = S.run("R", with_ribs=False); It = from_man(R["I"]); body, wing = from_man(R["body"]), from_man(R["wing"]); OB = os.path.join(S.OUT, "brace3"); out = {}
    items = {"MG-101S (fork + stub + sleeve)": stow(cq.importers.importStep(os.path.join(S.OUT, "mech", "MG-101S.step")).val(), "MG-101", "R")}
    for code in ("BRC-402", "BRC-405", "BRC-406", "BRC-407", "BRC-304E"): items[code] = cq.importers.importStep(os.path.join(OB, code+"_stowed_R.step")).val()
    for code in ("BRC-601", "BRC-602"):
        if os.path.exists(os.path.join(OB, code.replace("BRC-", "DRV-")+"_stowed_R.step")): items[code] = cq.importers.importStep(os.path.join(OB, code.replace("BRC-", "DRV-")+"_stowed_R.step")).val()
    items["BRC-403 (horn + pin)"] = cq.importers.importStep(os.path.join(OB, "BRC-403_R.step")).val()
    for k, sh in items.items():
        m = mesh(sh); pts, _ = trimesh.sample.sample_surface_even(m, max(300, int(m.area/1.0))); keep = ~(body.contains(pts) | wing.contains(pts))
        sd = signed_distance(It, pts[keep]); out[k] = dict(min_clear_mm=round(float(sd.min()), 2), n_pts=int(keep.sum()), pts_under_0_mm=int((sd < 0).sum()), pts_under_1_mm=int((sd < 1.0).sum()))
        if (sd < 1.0).any(): out[k]["worst_at"] = pts[keep][sd.argmin()].round(1).tolist()
        print(k, out[k], flush=True)
    json.dump(out, open(os.path.join(OB, "closeout_clearance.json"), "w"), indent=1)
if __name__ == "__main__": main()
