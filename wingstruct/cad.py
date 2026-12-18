"""Parametric CAD of the exposed Rev E wing panel from WingGeom (same source as the FEA): OML, foam core, spars, ribs, elevon, hinge line.
python3 -m wingstruct.cad -> wingstruct/cad/*.step, wing_geometry.json (read by freecad/WingStructure.FCMacro)."""
import os, json, numpy as np
import cadquery as cq
from .geometry import WingGeom, HERE

def section_wire_pts(g, y, n=24):
    c = g.chord(y); x0 = g.xle(y); xi = np.linspace(0, 1, n); th = g.th(y, xi)
    up = [(x0+x*c, t/2) for x, t in zip(xi, th)]; lo = [(x0+x*c, -t/2) for x, t in zip(xi[::-1], th[::-1])]
    return up+lo[1:-1]

def oml(g, y0, y1):
    ys = list(np.linspace(y0, y1, 6)); wires = []
    for y in ys:
        pts = section_wire_pts(g, y); wires.append(cq.Workplane("XZ", origin=(0, y, 0)).polyline(pts).close().val())   # XZ normal is -Y; origin sets y
    s = cq.Solid.makeLoft(wires, True); return cq.Workplane("XY").add(s)

def slab_x(g, xi, t, y0, y1, ztop=0.05):       # chordwise-fraction spar slab (swept line x = xle + xi c), t wide
    pts = [(g.pt(y0, xi)[0]-t/2, y0), (g.pt(y0, xi)[0]+t/2, y0), (g.pt(y1, xi)[0]+t/2, y1), (g.pt(y1, xi)[0]-t/2, y1)]
    return cq.Workplane("XY").workplane(offset=-ztop).polyline(pts).close().extrude(2*ztop)

def build(g=None):
    g = g or WingGeom(); ws = g.ws; y0, y1 = g.y_b, g.semi; body = oml(g, y0, y1); parts = {}
    xi_h = g.xi_h; ev_y0, ev_y1 = g.y_e1, g.y_e2
    # elevon = OML aft of the hinge line between ev_y0 and ev_y1 ; wing = rest
    xs_ = g.xi_s
    def zone(y0_, y1_): return cq.Workplane("XY").workplane(offset=-0.05).polyline([(g.pt(y0_, xs_)[0], y0_), (g.pt(y1_, xs_)[0], y1_), (3.2, y1_), (3.2, y0_)]).close().extrude(0.1)
    wing = body.cut(zone(ev_y0, ev_y1))                       # box ends at the slot-front spar (62 % c); the slot region aft of it is open for the panels and the tip-fin root
    pan = [body.intersect(zone(a_, b_)) for a_, b_ in g.panels]
    tw = ws["layup"]["web"].__len__()*ws["materials"]["cfrp_ud"]["t_ply"]; tr = len(ws["layup"]["rib"])*ws["materials"]["cfrp_ud"]["t_ply"]
    parts["wing_box_oml"] = wing
    for k_, pp in enumerate(pan): parts[f"elevon_panel_{k_}"] = pp
    parts["spar_front"] = body.intersect(slab_x(g, g.xi_f, max(tw, 1.2e-3), y0, y1)); parts["spar_rear"] = body.intersect(slab_x(g, g.xi_r, max(tw, 1.2e-3), y0, y1))
    for k, y in enumerate(g.rib_stations()):
        pl = cq.Workplane("XY").workplane(offset=-0.05).rect(0.001, 0.001).extrude(0.1)
        slab = cq.Workplane("XY").workplane(offset=-0.05).polyline([(g.xle(y)-0.01, y-0.0006), (g.xle(y)+g.chord(y)+0.01, y-0.0006), (g.xle(y)+g.chord(y)+0.01, y+0.0006), (g.xle(y)-0.01, y+0.0006)]).close().extrude(0.1)
        parts[f"rib_{k}"] = body.intersect(slab)
    for k, y in enumerate(g.y_hinge):
        x, _ = g.pt(y, xi_h); z = -g.th(y, xi_h)/2; d = ws["structure"]["elevon"]["hinge_pin_d_mm"]*1e-3
        parts[f"hinge_pin_{k}"] = cq.Workplane("XZ", origin=(x, y-0.006, z)).circle(d/2).extrude(-0.012)
    return g, parts

def export(out=os.path.join(HERE, "cad")):
    os.makedirs(out, exist_ok=True); g, parts = build(); asm = cq.Assembly(name="SSRC1_RevE_wing_panel")
    cols = dict(spar_front=(0.18, 0.44, 0.92), spar_rear=(0.85, 0.29, 0.18), elevon_panel_0=(0.88, 0.56, 0.04), elevon_panel_1=(0.88, 0.56, 0.04), wing_box_oml=(0.8, 0.82, 0.86))
    info = {}
    for k, w in parts.items():
        c = cols.get(k.split("_pin")[0] if "pin" in k else k, (0.4, 0.4, 0.45)); asm.add(w, name=k, color=cq.Color(*c)); vol = w.val().Volume() if hasattr(w.val(), "Volume") else 0.0
        info[k] = dict(volume_m3=vol, bbox=[round(v, 4) for v in (lambda b: (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))(w.val().BoundingBox())])
        cq.exporters.export(w, os.path.join(out, k+".step"))
    asm.save(os.path.join(out, "SSRC1_RevE_wing_panel_assembly.step")); 
    geom = dict(semi=g.semi, cr=g.cr, ct=g.ct, x0=g.x0, tc=g.tc, tanL=g.tanL, y_b=g.y_b, xi_f=g.xi_f, xi_r=g.xi_r, y_e1=g.y_e1, y_e2=g.y_e2, y_hinge=g.y_hinge, ribs=g.rib_stations(), pin_d=g.ws["structure"]["elevon"]["hinge_pin_d_mm"]*1e-3)
    json.dump(dict(geometry=geom, parts=info), open(os.path.join(out, "wing_geometry.json"), "w"), indent=1); return info
if __name__ == "__main__":
    for k, v in export().items(): print(k, v)
