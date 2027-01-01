"""Root-rib return flanges for the severed rib WNG-131/231 (structure PR 149 sec 13). Units m (CAD model units).
For each of the two rib pieces: a vertical 0.75 mm return plate at the cut end (8 mm wide outboard of the web) and two 0.75 x 8 x 8 mm tabs on the upper and lower skin inner surfaces running back along the piece (C/L section).
The lower tab lands on the 6-ply rim of the well doubler only if the doubler sits on the skin (it does NOT in the CAD: see REPORT_RC8_CLOSEOUT2.md)."""
import cadquery as cq
T, W = 0.00075, 0.008
def _zext(piece, x):
    box = cq.Workplane("XY").box(0.0004, 1.0, 1.0).translate((x, 0, 0)).val(); r = piece.intersect(box).BoundingBox(); return r.zmin, r.zmax
def flanges(rib, sg, h):
    """the rib is cut by the well above z 0 (to the well edge) and by the wheel notch below z 0 (1 mm beyond the wheel), so the two halves of each piece end at different x: one return plate per half at its own end"""
    out = []; pieces = sorted(rib.val().Solids(), key=lambda s: s.BoundingBox().xmin); hb = lambda up: cq.Workplane("XY").box(4.0, 4.0, 0.5).translate((2.0, 0, 0.25 if up else -0.25)).val()
    for k, (pc, end) in enumerate(((pieces[0], "max"), (pieces[-1], "min"))):
        bb0 = pc.BoundingBox(); sh = None; info = []
        for up in (True, False):
            hp = pc.intersect(hb(up)); bb = hp.BoundingBox(); xc = bb.xmax if end == "max" else bb.xmin; d = -1 if end == "max" else 1
            zlo, zhi = (0.0, bb.zmax) if up else (bb.zmin, 0.0); y0, y1 = (bb0.ymax, bb0.ymax+W) if sg > 0 else (bb0.ymin-W, bb0.ymin)
            box = lambda x0, x1, za, zb: cq.Workplane("XY").box(abs(x1-x0), y1-y0, zb-za).translate((0.5*(x0+x1), 0.5*(y0+y1), 0.5*(za+zb)))
            xr = (xc-T, xc) if end == "max" else (xc, xc+T); xt = (xc-W, xc) if end == "max" else (xc, xc+W)
            part = box(xr[0], xr[1], zlo, zhi).union(box(xt[0], xt[1], (zhi-T) if up else zlo, zhi if up else (zlo+T))); sh = part if sh is None else sh.union(part)
            info.append("%s half end x %.4f z %.4f..%.4f" % ("upper" if up else "lower", xc, zlo, zhi))
        vol = sh.val().Volume(); pid = "WNG-%s3%s%s" % (h, "F" if k == 0 else "A", "R" if sg > 0 else "L")
        out.append((pid, "Root rib %s piece return flanges (C, 6 plies 0.75 mm, 8 mm wide, one per half) %s" % ("forward" if k == 0 else "aft", "R" if sg > 0 else "L"), sh, vol*1550.0, "; ".join(info)))
    return out
