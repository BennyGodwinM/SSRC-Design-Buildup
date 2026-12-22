"""Wing (torsion box, foam, ribs, spars, pivoting elevon panels), canard, tip fins. Geometry from Ctx (master surfaces + wingstruct layups)."""
import numpy as np, cadquery as cq
from .geo import Part, section_pts, loft_y, web_plate, mirror_y, MATS

TP = 0.125e-3   # CFRP ply, wingstruct/params_ws.json t_ply

def _sec(c, y, xi0, xi1, inset):
    w = c.w; return section_pts(c.wing_c(y), c.wing_xle(y), y, w["tc"], xi0, xi1, inset)

def _loft(c, ya, yb, xi0, xi1, inset):
    return loft_y(_sec(c, ya, xi0, xi1, inset), _sec(c, yb, xi0, xi1, inset), ya, yb)

def wing(c):
    w = c.w; ws = c.ws["layup"]; P = []; A = P.append
    ts = len(ws["skin"])*TP; te = len(ws["elevon_skin"])*TP; tw = len(ws["web"])*TP; tr = len(ws["rib"])*TP
    yb, ys, ye1, ye2 = w["y_b"], w["semi"], w["y_e1"], w["y_e2"]; xf, xr = w["xi_f"], w["xi_r"]
    ym = 0.5*(ye1+ye2); g = 0.0007           # elevon-to-wing gap, split of the two panels
    lay_s = "skin %d plies %s x%.3f mm = %.2f mm per face over Rohacell 71" % (len(ws["skin"]), ws["skin"], TP*1e3, ts*1e3)
    for side, sg in (("R", 1), ("L", -1)):
        tf = (lambda s: s) if sg > 0 else mirror_y
        def sk(pid, nm, ya, yb_, x0, x1, ins, ply, lay, tol, bom="S22"):
            outer = _loft(c, ya, yb_, x0, x1, 0.0); core = _loft(c, ya, yb_, x0, x1, ins)
            skin = outer.cut(core)
            return tf(skin), tf(core)
        # fixed torsion box + fixed TE strips
        segs = [("Box", yb, ys, 0.0, xr), ("TE-in", yb, ye1-g, xr, 1.0), ("TE-out", ye2+g, ys, xr, 1.0)]
        for k, (nm, ya, yb_, x0, x1) in enumerate(segs):
            skin, core = sk("", nm, ya, yb_, x0, x1, ts, 0, "", "")
            if nm == "Box":
                # cut spar webs, ribs out of the foam
                webs = []
                for xi in (xf, xr):
                    p0 = (c.wing_xle(ya)+xi*c.wing_c(ya), ya); p1 = (c.wing_xle(yb_)+xi*c.wing_c(yb_), yb_)
                    h0 = 0.5*4*w["tc"]*c.wing_c(ya)*xi*(1-xi); h1 = 0.5*4*w["tc"]*c.wing_c(yb_)*xi*(1-xi)
                    webs.append(web_plate(p0, p1, h0-ts, h1-ts, tw))
                ribs = []
                for yr in [yb]+[float(v) for v in c.m["components"]["wing_struct"]["hinge_y"]]+[ys]:
                    t = 0.003 if yr == yb else tr
                    pts = section_pts(c.wing_c(yr), c.wing_xle(yr), yr, w["tc"], xf, xr, ts)
                    ribs.append(cq.Workplane("XZ", origin=(0, yr, 0)).polyline(pts).close().extrude(t/2, both=True))
                A(Part("WNG-%d11" % (1 if sg > 0 else 2), "Wing panel %s skins, torsion box (upper+lower)" % side, "WNG", skin, "CFRP", status="DEFINED",
                       source="wingstruct thread (wingstruct/params_ws.json layups, geometry.py planform), re-driven by the Rev E.6 master wing", layup=lay_s, tol="OML +/-0.25 mm, TE thickness >= 0.4 mm, twist +/-0.2 deg", bom="S22"))
                for i, wb in enumerate(webs):
                    nmw = "front" if i == 0 else "rear (hinge)"
                    A(Part("WNG-%d2%d" % (1 if sg > 0 else 2, i+1), "Wing %s %s spar web" % (side, nmw), "WNG", tf(wb), "CFRP", status="DEFINED", source="wingstruct thread spar at xi=%.2f" % (xf if i == 0 else xr),
                           layup="web %d plies %s x %.3f mm = %.2f mm" % (len(ws["web"]), ws["web"], TP*1e3, tw*1e3), tol="+/-0.3 mm location, bonded on 5 mm flanges", bom="S22"))
                for i, rb in enumerate(ribs):
                    A(Part("WNG-%d3%d" % (1 if sg > 0 else 2, i+1), "Wing %s rib %d (y=%.3f m)" % (side, i+1, [yb]+list(map(float, c.m["components"]["wing_struct"]["hinge_y"]))+[ys] and ([yb]+[float(v) for v in c.m["components"]["wing_struct"]["hinge_y"]]+[ys])[i]), "WNG", tf(rb), "CFRP", status="DEFINED",
                           source="wingstruct thread rib stations (root rib 3 mm, others %d plies)" % len(ws["rib"]), layup="root rib 3.0 mm laminate; others %s" % ws["rib"], tol="+/-0.3 mm", bom="S22"))
                for q in ribs+webs: core = core.cut(tf(q) if False else q.mirror("XZ") if sg < 0 else q)
                # foam ahead of the front spar is part of the box foam here (single block, cut by webs/ribs)
                A(Part("WNG-%d41" % (1 if sg > 0 else 2), "Wing %s foam core, torsion box + LE" % side, "WNG", core, "ROHACELL71", status="DEFINED", source="wingstruct thread: Rohacell 71 IG-F (75 kg/m3)", layup="Rohacell 71, hot-wire cut, bonded", tol="+/-0.3 mm", bom="S22"))
            else:
                A(Part("WNG-%d5%d" % (1 if sg > 0 else 2, k), "Wing %s fixed trailing-edge strip (%s)" % (side, nm), "WNG", skin, "CFRP", status="DERIVED", source="wingstruct elevon span eta 0.4-0.9, TE strips inboard/outboard of the panels",
                       layup=lay_s, tol="gap to elevon 0.7 mm", bom="S22"))
                A(Part("WNG-%d6%d" % (1 if sg > 0 else 2, k), "Wing %s TE strip foam (%s)" % (side, nm), "WNG", core, "ROHACELL71", status="DERIVED", source="as skins", layup="Rohacell 71", tol="-", bom="S22"))
        # pivoting elevon panels: 2 per side (4 servos in the bill of mass: PR #43 geometry not in this base)
        for k, (ya, yb_) in enumerate(((ye1+g, ym-g/2), (ym+g/2, ye2-g))):
            skin, core = sk("", "", ya, yb_, xr, 1.0, te, 0, "", "")
            A(Part("WNG-%d7%d" % (1 if sg > 0 else 2, k), "Elevon panel %s %s skins" % (side, "inboard" if k == 0 else "outboard"), "WNG", skin, "CFRP", status="DERIVED",
                   source="wingstruct elevon (25 % chord, eta 0.4-0.9); split into 2 pivoting panels per side per BOM (4 servos, PR #43 geometry NOT in this base)", layup="skin %s x %.3f mm = %.2f mm per face" % (ws["elevon_skin"], TP*1e3, te*1e3), tol="+/-0.25 mm, free rotation +/-10 deg", bom="S22"))
            A(Part("WNG-%d8%d" % (1 if sg > 0 else 2, k), "Elevon panel %s %s foam" % (side, "inboard" if k == 0 else "outboard"), "WNG", core, "ROHACELL71", status="DERIVED", source="as skins", layup="Rohacell 71", tol="-", bom="S22"))
        # hinge pins (steel d 2 mm x 20 mm) at the 3 hinge stations
        for i, yh in enumerate(c.m["components"]["wing_struct"]["hinge_y"]):
            xh = c.wing_xle(yh)+xr*c.wing_c(yh)
            pin = cq.Workplane("XZ", origin=(xh, yh, 0)).circle(w["pin_d"]/2).extrude(0.01, both=True)
            A(Part("WNG-%d9%d" % (1 if sg > 0 else 2, i), "Elevon hinge pin %s %d (steel d%.0f x 20 mm)" % (side, i+1, w["pin_d"]*1e3), "WNG", tf(pin), "STEEL", status="DERIVED", source="wingstruct hinge pin d 2 mm; length 20 mm chosen here", layup="17-4PH, h-6 fit", tol="d +0/-0.01 mm", bom="S30"))
    # root frames in the fuselage (wing carry-through frames)
    for i, xi in enumerate((xf, xr)):
        xx = c.wing_xle(0.0)+xi*c.wing_c(0.0)
        ri = c.r_oml(xx)-0.0015
        pass
    return P

def canard(c):
    cn = c.cn; P = []
    semi = cn["semi_m"]; cr = cn["root_chord_m"]; ct = cn["tip_chord_m"]; x0 = cn["x_le_root_m"]; tc = cn["tc"]; xle_t = cn["x_le_tip_m"]
    y0 = c.r_oml(x0+0.15)+0.002         # exposed panel starts at the OML
    def at(y):
        f = y/semi; return cr+(ct-cr)*f, x0+(xle_t-x0)*f
    ts = 4*TP
    def sec(y, ins):
        ch, xl = at(y); return section_pts(ch, xl, y, tc, 0.0, 1.0, ins)
    for side, sg in (("R", 1), ("L", -1)):
        tf = (lambda s: s) if sg > 0 else mirror_y
        outer = loft_y(sec(y0, 0), sec(semi, 0), y0, semi); core = loft_y(sec(y0, ts), sec(semi, ts), y0, semi)
        P.append(Part("CAN-%d01" % (1 if sg > 0 else 2), "Canard panel %s skins" % side, "CAN", tf(outer.cut(core)), "CFRP", status="DERIVED",
                      source="master canard surface (A1: 0.045 m2, AR 1.8, taper 0.4, 4 % biconvex); skin 4 plies chosen here (mass target 6 kg/m2 in bill S25)", layup="skin [45,-45,0,0] ... 4 plies x 0.125 mm = 0.5 mm per face over foam", tol="OML +/-0.2 mm, incidence +/-0.1 deg", bom="S25"))
        P.append(Part("CAN-%d02" % (1 if sg > 0 else 2), "Canard panel %s foam" % side, "CAN", tf(core), "ROHACELL71", status="DERIVED", source="as skins", layup="Rohacell 71", tol="-", bom="S25"))
        # shaft stub: Al 7075 d 8 mm from inside the fuselage wall to 60 % of the exposed semi-span, at the pivot x
        xp = 0.757
        yy0 = y0-0.012; yy1 = y0+0.6*(semi-y0)
        sh = cq.Workplane("XZ", origin=(xp, yy0, 0)).circle(0.004).extrude(-(yy1-yy0))
        P.append(Part("CAN-%d03" % (1 if sg > 0 else 2), "Canard shaft stub %s (Al 7075, d 8 mm)" % side, "CAN", tf(sh), "AL7075", status="DERIVED",
                      source="canard drive thread PR #35: pivot x=0.757 m; shaft size chosen here. NOTE the shaft cannot cross the inlet duct: stub shafts bearing in the 12 mm annulus (no geometry defined)", layup="7075-T6 bar, anodise", tol="d h6, bearing seats +/-0.01 mm", bom="S25,Y05"))
    return P

def fins(c):
    P = []
    for i, f in enumerate(c.tipfins):
        h = f["height_m"]; cr_ = f["root_chord_m"]; ct_ = f["tip_chord_m"]; xr = f["x_le_root_m"]; sg = f["vertical_sign"]; ysta = f["y_station_m"]; tc = f["tc"]
        xt = xr+np.tan(np.radians(f["sweep_le_deg"]))*h; skin = f["skin_mm"]*1e-3
        z0 = 0.0053
        def poly(ch, xl, ins, zlev):
            xi = np.linspace(0, 1, 13); half = np.maximum(0.5*4*tc*ch*xi*(1-xi)-ins, 0.0001)
            up = [(xl+q*ch, ysta+hh, zlev) for q, hh in zip(xi, half)]; lo = [(xl+q*ch, ysta-hh, zlev) for q, hh in zip(xi[::-1], half[::-1])]
            return up+lo
        def solid(ins):
            fr = z0/h; ch0 = cr_+(ct_-cr_)*fr; xl0 = xr+(xt-xr)*fr
            wa = cq.Wire.makePolygon([cq.Vector(*p) for p in poly(ch0, xl0, ins, sg*z0)], close=True)
            wb = cq.Wire.makePolygon([cq.Vector(*p) for p in poly(ct_, xt, ins, sg*h)], close=True)
            return cq.Workplane("XY").add(cq.Solid.makeLoft([wa, wb], True))
        outer = solid(0.0); core = solid(skin)
        nm = "%s %s" % (f["role"], "L" if f["side"] < 0 else "R"); tag = "FIN-%d%d" % (i+1, 0)
        P.append(Part("FIN-%d01" % (i+1), "Tip fin %s skins" % nm, "FIN", outer.cut(core), "CFRP", status="DEFINED", source="params/ssrc1_revE.json tipfins (variant b, t/c 3.0 %%, area %.4f m2, skin %.1f mm); no rudder (SAS yaw by elevon)" % (f["area_m2"], f["skin_mm"]),
                      layup="skin %.1f mm per face (12 plies x 0.125) over Rohacell; root fitting through the wing (variant-b patch)" % (f["skin_mm"]), tol="OML +/-0.2 mm; toe/cant +/-0.1 deg; root face flatness 0.1 mm", bom="S35-S38"))
        P.append(Part("FIN-%d02" % (i+1), "Tip fin %s foam" % nm, "FIN", core, "ROHACELL71", status="DEFINED", source="as skins", layup="Rohacell 71", tol="-", bom="S35-S38"))
    return P
