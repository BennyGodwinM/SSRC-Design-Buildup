"""rc8 retract drive link with lost motion (PR 154 sec 7 option 6: the drive must not move the leg until the unlock has pulled the cable through 21 deg; lost motion = 25 deg of leg rotation). Units mm.
Literal requirement (PR 159): slot 41 mm at s 100. Parts: BRC-601 leg pickup collar + 4 mm pin at s 100 (leg-attached), BRC-602 slotted drive link 3 x 8 mm 7075 with a 4.2 x 45.2 mm slot, ball end for an M2 ball link at the servo crank.
Checks: (a) slot length vs pickup radius, (b) pin and collar swept through f 0..1 against the fixed hardware and the shell inner volume (1 mm grid of brace_grid), (c) link at f 0 (lost-motion rest, pin at the far slot end) and f 1 (pushed, pin at the near slot end), (d) kinematic reach: crank radius needed for the
pin-to-shaft distance change over the stroke. usage: SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json G3_DIR=gear_rc8 HORN_OFF=1.8 HORN_R=6 PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.drive_link"""
import os, json, numpy as np, cadquery as cq
from .. import shell as S, brace as B
from . import unlock_rc8 as U
from .brace3_export import V, OUTB, fuse
P = np.array(S.P); kk = np.array(S.kk); Th = float(S.Th); le = (np.array(S.We)-P); le /= np.linalg.norm(le)
S_PICK, PIN_D, SLOT_LOST_DEG = float(os.environ.get("S_PICK", "100")), 4.0, 25.0
def rot(v, ang): return v*np.cos(ang)+np.cross(kk, v)*np.sin(ang)+kk*(kk@v)*(1-np.cos(ang))
def at(p, f): return P+rot(p-P, f*Th)
def sample_box(c, u, v, w, hx, hy, hz, h=1.0):
    g = np.mgrid[-hx:hx+1e-9:h, -hy:hy+1e-9:h, -hz:hz+1e-9:h].reshape(3, -1).T; return c+g[:, 0:1]*u+g[:, 1:2]*v+g[:, 2:3]*w
def main():
    dz, ax, ctr, nax, face = U.setup(); g = B.grid(); out = {}
    w = ctr-(P+le*S_PICK); w -= (w@le)*le; w /= np.linalg.norm(w)
    L0 = P+le*S_PICK+w*float(os.environ.get("W_OFF", "10")); r_pick = float(np.linalg.norm(np.cross(kk, L0-P)))
    out["pickup_radius_mm"] = round(r_pick, 1); out["slot_for_25deg_mm"] = round(2*r_pick*np.sin(np.radians(SLOT_LOST_DEG/2)), 1)
    out["equiv_slot_for_25deg_by_arm_radius_mm"] = {str(r): round(2*r*np.sin(np.radians(SLOT_LOST_DEG/2)), 1) for r in (15, 25, 40, 60, 95)}
    # reach: distance pin-to-servo-face over the stroke (a crank of radius rc can only change it by 2 rc)
    dist = [float(np.linalg.norm(at(L0, f)-face)) for f in (0, .25, .5, .75, 1)]; out["pin_to_shaft_mm_f0_to_f1"] = [round(d, 1) for d in dist]; out["crank_radius_for_direct_link_mm"] = round((max(dist)-min(dist))/2+41.0/2, 1)
    # sweep of the pin + collar (leg-attached), as sample points at poses
    res = []
    for f in (0, .25, .5, .75, 1):
        pts = np.vstack([sample_box(at(L0, f), *(lambda a, b, c_: (a, b, c_))(*(lambda n, m: (n, m, np.cross(n, m)))(kk, np.cross(kk, le)/np.linalg.norm(np.cross(kk, le)))), 2.0, 2.0, 7.0, 1.0)])     # 4 mm pin, 14 mm long along kk
        col = np.array([at(P+le*S_PICK+np.cos(a)*(np.cross(kk, le)/np.linalg.norm(np.cross(kk, le)))*11.0+np.sin(a)*np.cross(le, np.cross(kk, le)/np.linalg.norm(np.cross(kk, le)))*11.0 + le*d, f) for a in np.linspace(0, 2*np.pi, 24, endpoint=False) for d in np.linspace(-4, 4, 5)])
        allp = np.vstack([pts, col]); sF = B.look(g, "sF", allp); sI = B.look(g, "sI", allp)
        res.append(dict(f=f, fixed_min=round(float(sF.min()), 2), shell_min=round(float(sI.min()), 2) if f == 1 else None))
    out["pin_collar_sweep"] = res
    # link: from the crank end T0 (12 mm from the shaft toward the pin) to the far slot end
    u = L0-face; u -= (u@nax)*nax; u /= np.linalg.norm(u); T0 = face+u*12.0
    ends = {}
    for tag, f, slot_end in (("f0_rest", 0.0, "far"), ("f1_pushed", 1.0, "near")):
        Lp = at(L0, f); d = Lp-T0 if f == 0 else Lp-(T0+ (Lp-T0)/np.linalg.norm(Lp-T0)*41.0*0)  # static picture; the crank end at f 1 is undefined (sec kinematics)
        d = Lp-T0; d /= np.linalg.norm(d); a = T0 if f == 0 else Lp-d*45.2
        pl = np.cross(kk, d); pl /= np.linalg.norm(pl); cc = (a+Lp+d*2.1)/2 if f == 0 else (a+Lp)/2
        ln = float(np.linalg.norm(Lp+d*2.1-a)); p = sample_box(cc, d, pl, np.cross(d, pl), ln/2, 4.0, 1.5, 1.0)
        sF = B.look(g, "sF", p); sI = B.look(g, "sI", p); ends[tag] = dict(length_mm=round(ln, 1), fixed_min=round(float(sF.min()), 2), outside_shell_pts=int((sI < 0).sum()), n=len(p), shell_min_if_inside=round(float(sI.min()), 2))
    out["link"] = ends
    # solids (stowed pose, RH): collar + pin on the leg, link pushed (slot engaged at the near end)
    pn = np.cross(kk, le); pn /= np.linalg.norm(pn); Lc = P+le*S_PICK
    collar = cq.Solid.makeCylinder(11.0, 8.0, V(Lc-le*4.0), V(le)).cut(cq.Solid.makeCylinder(8.0, 8.0, V(Lc-le*4.0), V(le)))
    lug = cq.Solid.makeBox(8.0, 6.0, 6.0).moved(cq.Location(cq.Plane(origin=V(Lc+w*7.0-le*3.0-kk*3.0), xDir=V(w), normal=V(kk)))) if False else cq.Solid.makeCylinder(3.5, 6.0, V(L0-kk*3.0), V(kk))
    pin = cq.Solid.makeCylinder(PIN_D/2, 14.0, V(L0-kk*7.0), V(kk))
    sol601 = fuse(collar, lug, pin).rotate(V(P), V(P+kk), float(np.degrees(Th)))      # leg-attached: stowed pose
    d = (at(L0, 1.0)-(T0)); d /= np.linalg.norm(d); Lp1 = at(L0, 1.0); a = Lp1-d*45.2; pl = np.cross(kk, d); pl /= np.linalg.norm(pl)
    bar = cq.Solid.makeBox(float(np.linalg.norm(Lp1+d*6.1-a)), 8.0, 3.0).moved(cq.Location(cq.Plane(origin=V(a-pl*4.0-kk*4.5), xDir=V(d), normal=V(np.cross(d, pl)))))
    slot = cq.Solid.makeBox(45.2, 4.2, 6.0).moved(cq.Location(cq.Plane(origin=V(a+d*2.1-pl*2.1-kk*4.5-np.cross(d, pl)*1.5), xDir=V(d), normal=V(np.cross(d, pl)))))
    sol602 = bar.cut(slot)
    for code, sh in (("BRC-601", sol601), ("BRC-602", sol602)):
        cq.exporters.export(cq.Workplane("XY").add(sh), os.path.join(OUTB, "%s_stowed_R.step" % code.replace("BRC-", "DRV-"))); out[code+"_vol_mm3"] = round(sh.Volume(), 1)
    out["mass_kg_pair"] = round(2*(sol601.Volume()*2.81e-6+sol602.Volume()*2.81e-6+0.0008), 4)
    json.dump(out, open("cadasm/g2/rc8/lock/drive_link.json", "w"), indent=1); print(json.dumps(out, indent=1))
if __name__ == "__main__": main()
