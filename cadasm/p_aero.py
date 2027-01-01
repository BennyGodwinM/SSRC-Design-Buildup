"""Wing (torsion box, foam, ribs, spars, pivoting elevon panels), canard, tip fins. Geometry from Ctx (master surfaces + wingstruct layups)."""
import os
import numpy as np, cadquery as cq
from .geo import Part, section_pts, loft_y, web_plate, mirror_y, MATS

TP = 0.125e-3   # CFRP ply, wingstruct/params_ws.json t_ply

def _sec(c, y, xi0, xi1, inset):
    w = c.w; return section_pts(c.wing_c(y), c.wing_xle(y), y, w["tc"], xi0, xi1, inset)

def _loft(c, ya, yb, xi0, xi1, inset):
    return loft_y(_sec(c, ya, xi0, xi1, inset), _sec(c, yb, xi0, xi1, inset), ya, yb)

def wing(c):
    """Rev E.3+ wing (wingstruct rework): torsion box xi 0..0.62 (front spar 0.30, rear spar 0.62), two pivoting 38 % panels per side split by the tip-fin slot,
    pivot line at 75 % chord, 4 pins per side, 8 ribs per side."""
    w = c.w; ws = c.ws["layup"]; P = []; A = P.append
    ts = len(ws["skin"])*TP; te = len(ws["elevon_skin"])*TP; twf = len(ws["web"])*TP; twr = len(ws["web_rear"])*TP; tr = len(ws["rib"])*TP
    yb, ys = w["y_b"], w["semi"]; xf, xr, xp = w["xi_f"], w["xi_r"], w["xi_piv"]; g = 0.0007
    lay_s = "skin %d plies %s x%.3f mm = %.2f mm per face over Rohacell 71" % (len(ws["skin"]), ws["skin"], TP*1e3, ts*1e3)
    for side, sg in (("R", 1),):
        tf = (lambda s_: s_); h = 1
        def skcore(ya, yb_, x0, x1, ins):
            return _loft(c, ya, yb_, x0, x1, 0.0).cut(_loft(c, ya, yb_, x0, x1, ins)), _loft(c, ya, yb_, x0, x1, ins)
        skin, core = skcore(yb, ys, 0.0, xr, ts)
        webs = []
        for xi, tw in ((xf, twf), (xr, twr)):
            p0 = (c.wing_xle(yb)+xi*c.wing_c(yb), yb); p1 = (c.wing_xle(ys)+xi*c.wing_c(ys), ys)
            h0 = 0.5*4*w["tc"]*c.wing_c(yb)*xi*(1-xi); h1 = 0.5*4*w["tc"]*c.wing_c(ys)*xi*(1-xi)
            webs.append(web_plate(p0, p1, h0-ts, h1-ts, tw))
        ribs = []
        for yr in w["ribs"]:
            t = 0.003 if yr == yb else tr
            pts = section_pts(c.wing_c(yr), c.wing_xle(yr), yr, w["tc"], xf, xr, ts)
            ribs.append((yr, cq.Workplane("XZ", origin=(0, yr, 0)).polyline(pts).close().extrude(t/2, both=True)))
        cs = core.val()
        tl = [q.val() for q in webs]+[r.val() for _, r in ribs]; tool = tl[0].fuse(*tl[1:]); cs = cs.cut(tool)
        core = cq.Workplane("XY").add(cs)
        A(Part("WNG-%d11" % h, "Wing panel %s skins, torsion box (upper+lower)" % side, "WNG", tf(skin), "CFRP", status="DEFINED", source="wingstruct thread rework (wingstruct/params_ws.json layups; box 0-62 % chord), driven by the Rev E.6 master wing",
               layup=lay_s, tol="OML +/-0.25 mm, TE thickness >= 0.4 mm, twist +/-0.2 deg", bom="S22"))
        if getattr(c, "isG2", False) and os.environ.get("G3_RC8") == "1" and os.environ.get("G3_STRIP", "1") == "1":
            # rc8 CAD (structure PR 149 sec 14.3): the lower skin between the body flank (y 0.071) and the root rib (y_b 0.12) was never modelled; the well (y 0.087-0.143) and its 12-ply doubler stand on it. Lower half only (z < 0), box xi 0-0.62, same 3-ply skin.
            y_in = float(os.environ.get("G3_STRIP_Y0", 0.071)); sk_s, _c = skcore(y_in, yb, 0.0, xr, ts)
            sk_s = sk_s.intersect(cq.Workplane("XY").box(4.0, 1.0, 0.2).translate((1.0, 0.5, -0.1)))
            A(Part("WNG-%d12" % h, "Wing %s lower skin root strip y %.3f-%.3f m (under the gear well)" % (side, y_in, yb), "WNG", tf(sk_s), "CFRP", status="DEFINED", source="structure PR 149 sec 14.3: continuous lower skin under the well doubler; CAD gap of PR 160 sec 2",
                   layup=lay_s+" (lower face only)", tol="OML +/-0.25 mm", bom="S22"))
        for i, (wb, tw, pl) in enumerate(zip(webs, (twf, twr), (ws["web"], ws["web_rear"]))):
            A(Part("WNG-%d2%d" % (h, i+1), "Wing %s %s spar web" % (side, "front (30 %c)" if i == 0 else "rear / panel-nose (62 %c)"), "WNG", tf(wb), "CFRP", status="DEFINED", source="wingstruct thread spar at xi=%.2f" % (xf if i == 0 else xr),
                   layup="web %d plies %s x %.3f mm = %.2f mm" % (len(pl), pl, TP*1e3, tw*1e3), tol="+/-0.3 mm location, 5 mm bond flanges", bom="S22"))
        for i, (yr, rb) in enumerate(ribs):
            A(Part("WNG-%d3%d" % (h, i+1), "Wing %s rib %d (y=%.3f m)" % (side, i+1, yr), "WNG", tf(rb), "CFRP", status="DEFINED", source="wingstruct thread rib stations (root rib 3 mm)",
                   layup="root rib 3.0 mm laminate; others %s = %.2f mm" % (ws["rib"], tr*1e3), tol="+/-0.3 mm", bom="S22"))
        A(Part("WNG-%d41" % h, "Wing %s foam core, torsion box + LE" % side, "WNG", tf(core), "ROHACELL71", status="DEFINED", source="wingstruct thread: Rohacell 71 IG-F (75 kg/m3)", layup="Rohacell 71, hot-wire cut, bonded", tol="+/-0.3 mm", bom="S22"))
        # fixed tip cap aft of the box outboard of the last panel
        if w["y_e2"]+g < ys-0.002:
            sk2, co2 = skcore(w["y_e2"]+g, ys, xr, 1.0, ts)
            A(Part("WNG-%d51" % h, "Wing %s tip trailing-edge cap" % side, "WNG", tf(sk2), "CFRP", status="DERIVED", source="wingstruct: panel ends at eta 0.97", layup=lay_s, tol="gap to panel 0.7 mm", bom="S22"))
            A(Part("WNG-%d52" % h, "Wing %s tip cap foam" % side, "WNG", tf(co2), "ROHACELL71", status="DERIVED", source="as skins", layup="Rohacell 71", tol="-", bom="S22"))
        for k, (ya, yb_) in enumerate(w["panels"]):
            sk2, co2 = skcore(ya+g/2, yb_-g/2, xr+g/c.wing_c(ya), 1.0, te)
            nm = "inboard" if k == 0 else "outboard"
            A(Part("WNG-%d7%d" % (h, k), "Pivoting elevon panel %s %s skins (38 %% chord)" % (side, nm), "WNG", tf(sk2), "CFRP", status="DEFINED", source="wingstruct rework: balanced pivoting panel, pivot at 75 %% chord, +/-5 deg; panels split by tip-fin slot %.3f-%.3f m" % tuple(w["slot"]),
                   layup="skin %s x %.3f mm = %.2f mm per face over Rohacell 71 + bonded pivot-line spar" % (ws["elevon_skin"], TP*1e3, te*1e3), tol="OML +/-0.25 mm, free rotation +/-10 deg, play < 0.1 deg", bom="S22"))
            A(Part("WNG-%d8%d" % (h, k), "Pivoting elevon panel %s %s foam" % (side, nm), "WNG", tf(co2), "ROHACELL71", status="DEFINED", source="as skins", layup="Rohacell 71", tol="-", bom="S22"))
        for i, yh in enumerate(w["y_hinge"]):
            xh = c.wing_xle(yh)+xp*c.wing_c(yh)
            pin = cq.Workplane("XZ", origin=(xh, yh-0.006, 0)).circle(w["pin_d"]/2).extrude(-0.012)
            A(Part("WNG-%d9%d" % (h, i), "Panel pivot pin %s %d (steel d%.0f x 12 mm)" % (side, i+1, w["pin_d"]*1e3), "WNG", tf(pin), "STEEL", status="DEFINED", source="wingstruct rework hinge pins (n=2 per panel, d 2 mm, 12 mm)", layup="17-4PH, h6 fit", tol="d +0/-0.01 mm", bom="S30"))
        if getattr(c, "isG2", False):   # structure PR #117: hinge 1 needs lug plates (8-ply CFRP, 25 x 12 x 1.0 mm, one each face of the hinge rib, pin through both)
            yh = w["y_hinge"][0]; xh = c.wing_xle(yh)+xp*c.wing_c(yh)
            for k, sgn in enumerate((-1, 1)):
                pl = cq.Workplane("XY").box(0.025, 0.0010, 0.012).translate((xh, yh+sgn*(tr/2+0.0005), 0))
                A(Part("WNG-%d9%d" % (h, 5+k), "Hinge 1 lug plate %s %d (8 ply CFRP, 25 x 12 x 1.0 mm, bonded to the hinge rib)" % (side, k+1), "WNG", tf(pl), "CFRP_QI", mass_kg=0.0005, status="DEFINED", source="structure PR #117 FIN_PIVOT_REPORT: hinge 1 lug plates", layup="8 plies QI 0.125 mm", tol="+/-0.2 mm", bom="S22"))
    import copy
    for q in list(P):
        m = copy.copy(q); m.pid = q.pid.replace("WNG-1", "WNG-2", 1); m.name = q.name.replace(" R ", " L ", 1).replace("panel R", "panel L"); m.shape = mirror_y(q.shape); P.append(m)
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
        import json, os
        from .ctx import ROOT
        xp = x0+json.load(open(os.path.join(ROOT, "cadasm", "stations.json")))["canard_pivot_frac_root_chord"]*cr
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
