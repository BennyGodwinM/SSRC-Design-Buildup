"""Fuselage shell zones, frames, rings, hatches, duct, engine envelope, aft tube, blanket, fuel bladders. All radii come from Ctx (master OML + duct/envelope profile)."""
import numpy as np, cadquery as cq
from .geo import Part, band, ring_L, rev, MATS

TPLY = 0.14e-3        # cured ply thickness, fuselage thread (120 g/m2 prepreg, 0.14 mm; fuselage/HANDOFF.md)

G2_METAL = {"Z5": (0.0003, "TI64"), "Z6": (0.0003, "TI64"), "Z6b": (0.00025, "IN625")}
def zone_skin(c, zname):
    """(thickness [m], material, rho_eq, layup string) per fuselage zone from fuselage/data/sizing_lean2.json."""
    if getattr(c, "isG2", False) and zname in G2_METAL:   # rc7 gauge: Ti 0.30 mm to x 2.45 m, IN625 0.25 mm on the last 0.12 m (owner thread)
        t, m = G2_METAL[zname]; return t, m, None, "%s sheet %.2f mm (metal hot zone, rc7 gauge)" % (m, t*1e3)
    z = [v for k, v in c.fus["zones"].items() if k.startswith(zname)][0]
    if z["skin"] in ("TI64", "IN625"):
        t = z["t_metal"]; return t, z["skin"], None, "%s sheet %.2f mm (metal hot zone)" % (z["skin"], t*1e3)
    n = z["plies"]; core = z.get("core", 0.0)
    if core:
        t = 2*n*TPLY+core; rho = (2*n*TPLY*MATS["CFRP_QI"][0]+core*MATS["ROHACELL71"][0])/t
        return t, "CFRP_QI", rho, "sandwich: %d x QI ply (0.14 mm) / Rohacell 71 core %.1f mm / %d x QI ply; t = %.2f mm" % (n, core*1e3, n, t*1e3)
    t = n*TPLY; return t, "CFRP_QI", None, "monocoque: %d x QI ply (0.14 mm) = %.2f mm" % (n, t*1e3)

def build(c):
    parts = []; A = parts.append
    zs = c.zones(); L = c.L
    if c.isG2: zs = [z for z in zs if z[0] != "Z6"]+[("Z6", 1.998, 2.45), ("Z6b", 2.45, c.L)]
    skin_t = {}
    # --- hatch boxes (cut from the skin and built as separate panels): belly avionics hatch 0.25 x 0.09 (fuselage thread), 2 engine-bay side hatches
    import json as _j, os as _o
    from .ctx import ROOT as _R
    pod = _j.load(_o.open(_o.path.join(_R, 'cadasm', 'inputs', 'gear_cad_input.json'))) if False else _j.load(open(_o.path.join(_R, 'cadasm', 'inputs', 'gear_cad_input.json')))['pod']
    hb = dict(x0=pod['x_lo'], x1=pod['x_hi'], w=pod['w'])
    if c.isG: d_ = c.swell['door']; hb = dict(x0=d_['x0'], x1=d_['x1'], w=d_['w'])   # G.0: belly cut-out is the 55 x 280 mm nose-gear door in the swell, no pod    # belly pod cut-out replaces the 0.25 x 0.09 m hatch (gear/structure threads)
    xe_mid = 0.5*(c.x_face+c.x_exit); hs = dict(x0=xe_mid-0.14, x1=xe_mid+0.14, w=0.07)   # side hatch size: ASSUMED (joints PR #41 hatch geometry not in the Rev E base)
    def hatch_cut(h, side):
        # box through the shell wall at the hatch location: side = 'belly' (-z) or '+y'/'-y'
        dx = h["x1"]-h["x0"]
        if side == "belly":
            return cq.Workplane("XY").box(dx, h["w"], 0.5, centered=(False, True, False)).translate((h["x0"], 0, -0.5))
        sgn = 1 if side == "+y" else -1
        return cq.Workplane("XY").box(dx, 0.5, h["w"], centered=(False, False, True)).translate((h["x0"], 0 if sgn > 0 else -0.5, 0))
    hatches = [("belly", hb, "Z2"), ("+y", hs, "Z4"), ("-y", hs, "Z4")]
    for k, (zn, x0, x1) in enumerate(zs):
        t, mat, rho, lay = zone_skin(c, zn); skin_t[zn] = t
        sh = band(x0, x1, lambda x, t=t: c.r_oml(x)-t, lambda x: c.r_oml(x))
        for side, h, hz in hatches:
            if hz == zn: sh = sh.cut(hatch_cut(h, side))
        st = "DEFINED"
        A(Part("FUS-1%02d" % (k+1), "Fuselage shell %s x %.2f-%.2f m" % (zn, x0, x1), "FUS", sh, mat, rho_eq=rho, status=st,
               source="fuselage thread (fuselage/data/sizing_lean2.json zone %s); zone limits re-derived from the Rev E.6 engine position" % zn, layup=lay,
               tol="OML +/-0.5 mm; wall +/-10 % (mold-controlled outer surface); skin cut-outs per hatch drawing", bom="S01-S14"))
    # --- hatch panels
    for k, (side, h, hz) in enumerate(hatches):
        if side == "belly": continue          # the pod cut-out is open (pod fairing + rim caps close it)
        zn = hz; t = skin_t[zn]; mat = "CFRP_QI"
        hp = band(h["x0"], h["x1"], lambda x: c.r_oml(x)-t, lambda x: c.r_oml(x)).intersect(hatch_cut(h, side))
        A(Part("FUS-2%02d" % (k+1), "Hatch panel %s (%.0f x %.0f mm)" % (side, (h["x1"]-h["x0"])*1e3, h["w"]*1e3), "FUS", hp, mat, status="DERIVED" if side == "belly" else "ENVELOPE",
               source="belly hatch 0.25 x 0.09 m: fuselage thread notes; side hatches: size ASSUMED, local 2-3 ply face patches from joints PR #41 (not in this base)", layup="skin laminate + 1.5 mm local doubler (2-3 plies)", tol="gap to shell 0.5 mm, flush +/-0.3 mm", bom="T04,J01-J03"))
    # --- belly-pod cut-out reinforcement (structure PR #76): CFRP rim caps 16 x 4 mm around the cut-out, end frames at its ends
    if not c.isG2:   # layout L has no pod: rim caps and pod end frames FUS-401..403 deleted for G.2 (owner rc7)
        import numpy as _np
        capw, capt = 0.016, 0.004; tz = skin_t["Z2"]
        outer = band(hb["x0"]-capw, hb["x1"]+capw, lambda x: c.r_oml(x)-tz-capt, lambda x: c.r_oml(x)-tz).intersect(cq.Workplane("XY").box(hb["x1"]-hb["x0"]+2*capw, hb["w"]+2*capw, 0.5).translate((0.5*(hb["x0"]+hb["x1"]), 0, -0.25)))
        A(Part("FUS-401", "Belly-pod cut-out rim cap (CFRP 16 x 4 mm, bonded inside the skin)", "FUS", outer.cut(hatch_cut(hb, "belly")), "CFRP_QI", status="DERIVED",
               source="structure thread PR #76 (structlight): rim caps 16 x 4 mm around the pod cut-out x %.2f-%.2f m; modelled as a rectangular frame inside the skin" % (hb["x0"], hb["x1"]), layup="UD CFRP strip 16 x 4 mm (about 32 plies), co-bonded", tol="+/-0.3 mm", bom="J01-J03"))
        for k, xe_ in enumerate((hb["x0"]-capw-0.004, hb["x1"]+capw+0.004)):
            A(Part("FUS-40%d" % (k+2), "Pod end frame %d x=%.2f m (CFRP L-section)" % (k+1, xe_), "FUS", ring_L(xe_, c.r_oml(xe_)-tz, 0.016, 0.0065, 0.002), "CFRP_QI", status="DERIVED",
                   source="structure thread PR #76: end frames at the pod cut-out; section chosen here (16 mm flange, 6.5 mm web, 2 mm)", layup="12 plies QI", tol="+/-0.3 mm", bom="J01-J03"))
    # --- ring frames (L section) per zone at the fuselage-thread pitch, h clipped to the free annulus
    fid = 0
    for zn, x0, x1 in zs:
        z = [v for k, v in c.fus["zones"].items() if k.startswith(zn[:2])][0]
        pitch = z["pitch"]; b, h, t, mat = z["fr"]; mat = {"CFRP_QI": "CFRP_QI"}.get(mat, mat)
        xs = [x0+pitch*k for k in range(1, 100) if x0+pitch*k < x1-0.02]
        for x in xs:
            gap = c.r_oml(x)-skin_t[zn]-c.r_env(x)
            blank = 0.004+0.0005 if zn in ("Z4", "Z5", "Z6") else 0.0
            if 0.30 < x < c.x_face-0.15: continue            # fuel bay: tank bulkheads are the frames
            hh = min(h, gap-blank-0.0005); hh = hh if hh > t*1.01 else t
            fid += 1
            A(Part("FUS-3%02d" % fid, "Ring frame %s x=%.2f m" % (zn, x), "FUS", ring_L(x, c.r_oml(x)-skin_t[zn], b, hh, t), mat, status="DERIVED",
                   source="fuselage thread frame section %.0f x %.0f x %.1f mm at pitch %.2f m; depth clipped to the free annulus (%.1f mm)" % (b*1e3, h*1e3, t*1e3, pitch, hh*1e3),
                   layup="L-section: web %.1f mm + inward flange %.0f mm; 2 plies QI" % (t*1e3, b*1e3), tol="+/-0.3 mm on radius, bonded to skin", bom="S15-S20"))
    # --- lip ring Al7075 (knife edge) x<0.15, between gas path and OML
    if getattr(c, "isG2", False):   # rc7: T08 is a 1.0-1.2 mm CNC shell (bill 0.040 kg), not a solid 4 mm wall: gas-path wall 1.2 mm, 50 mm long, bonded under the OML skin
        lip = band(0.0, 0.05, lambda x: c.r_env(x), lambda x: c.r_env(x)+0.0012)
    else: lip = band(0.0, 0.05, lambda x: c.r_env(x), lambda x: c.r_oml(x)-0.0003)
    A(Part("INL-101", "Inlet lip ring, Al 7075 (CNC knife edge, 50 mm)", "INL", lip, "AL7075", status="DERIVED", source="fuselage thread zone 1 note (Al7075 knife-edge lip ring x<0.15 m, sharp-lip 1 mm bevel per Design.r_min)" + ("; rc7 gauge: 1.2 mm CNC shell (bill T08 0.040 kg)" if getattr(c, "isG2", False) else ""),
           layup="CNC from 7075-T6 bar; wall = OML - gas path" if not getattr(c, "isG2", False) else "CNC from 7075-T6 bar, 1.2 mm wall, outside relieved to a 1.0 mm skin-bond land", tol="lip edge radius 0.05 mm max, +/-0.05 mm on gas-path radius", bom="T08"))
    # --- duct liner CFRP 0.3 mm (BOM S21), gas path radius from the master duct profile, up to 0.05 m ahead of the engine face
    xd1 = c.x_face-0.05
    if getattr(c, "isG2", False):   # MR1 (duct = tank inner wall): 2-ply shell, fuel-side coat, omega rings; see cadasm/g2/mr1.py and sheet D-G2-MR1-01
        from .g2 import mr1 as _mr1
        d = _mr1.design(c); c.mr1 = d; ts = _mr1.T_SHELL
        A(Part("INL-102", "Inlet duct liner = tank inner wall (MR1 integrated shell, 2 plies 0.14 mm)", "INL", band(0.15, xd1, lambda x: c.r_env(x), lambda x: c.r_env(x)+ts), "CFRP", status="DERIVED",
               source="MR1 (technical report lever, -0.25 kg booked on S21); inlet thread PR #27 duct stations; collapse check Windenburg, knock-down 0.8, 1.5 x fuel head at 5 g (cadasm/g2/mr1.py)",
               layup="[0/90 weave 0.14 mm] x 2 = 0.28 mm on the inlet mandrel, fuel-side epoxy skim 0.05 mm (INL-103)", tol="gas-path radius +/-0.1 mm (CMM on mandrel)", bom="S21"))
        A(Part("INL-103", "MR1 fuel-side sealing skim 0.05 mm (epoxy, brushed on the duct outside)", "INL", band(0.15, xd1, lambda x: c.r_env(x)+ts, lambda x: c.r_env(x)+ts+_mr1.T_COAT), "CFRP", mass_kg=d["m_coat"], status="DERIVED",
               source="MR1: weave is not fuel-tight on its own; 0.05 mm at 1100 kg/m3 (ASSUMED, needs the leak coupon)", layup="epoxy skim 0.05 mm, cure 60 C", tol="-", bom="S21"))
        hh, t_ = _mr1.RING["h"], _mr1.RING["t"]
        for k, xr in enumerate(d["rings"]):
            r0 = c.r_env(xr)+ts
            pth = [(xr-0.015, r0), (xr-0.007, r0), (xr-0.004, r0+hh), (xr+0.004, r0+hh), (xr+0.007, r0), (xr+0.015, r0)]
            A(Part("INL-1%02d" % (4+k), "MR1 duct omega ring %d at x=%.3f m (2-ply hat 8 mm flanges, 3 mm high, slotted for fuel crossover)" % (k+1, xr), "INL", rev(pth+[(a, b+t_) for a, b in pth[::-1]]), "CFRP", status="DERIVED",
                   source="MR1: supports for the collapse check (bay p_cr >= 1.5 x fuel head at 5 g); notches for fuel crossover not modelled", layup="2 plies 0.14 mm 0/90 over a foam mandrel, co-bonded", tol="+/-0.2 mm", bom="T10"))
    else:
        A(Part("INL-102", "Inlet duct liner (throat + diffuser, integrated shell)", "INL", band(0.15, xd1, lambda x: c.r_env(x), lambda x: c.r_env(x)+0.0003), "CFRP", status="DERIVED",
               source="master inlet.duct stations (inlet thread PR #27, throat 0.05 m + 2.4 deg diffuser); wall 0.3 mm from BOM S21 (fuel thread assumed 0.6 mm: DISAGREEMENT)",
               layup="[0/90 weave] x 2 = 0.28 mm; stiffener rings at 0.2 m pitch (T10)", tol="gas-path radius +/-0.1 mm (CMM on mandrel)", bom="S21,T10"))
    # --- engine casing envelope + mounts
    xf, xe = c.x_face, c.x_exit
    eng = band(xf, xe, lambda x: 0.0, lambda x: c.r_env(x), n=int((xe-xf)/0.02)+2)
    A(Part("PRP-101", "JetCat %s turbojet (envelope; mass per vendor)" % ("P550-PRO-GH" if c.isG else "P1000-PRO"), "PRP", eng, "VENDOR", mass_kg=5.40 if c.isG else 11.35, status="ENVELOPE",
           source="JetCat P1000-PRO data sheet V1.2 (dia 234 mm, 11 kg). Casing taper to the tail cone follows the master envelope: NO VENDOR DRAWING (needed for the tail-cone profile)",
           layup="vendor part", tol="mount holes per vendor drawing (not available)", bom="P01"))
    if getattr(c, "isG2", False):   # round 3: Ti hat rings at the P550 datasheet strap stations (148 and 238 mm from the front), 0.8 mm sheet, crown 12 mm, flanges bonded inside the skin
        for k, st in enumerate((0.148, 0.238)):
            xr = xf+st; r0 = c.r_oml(xr)-skin_t["Z4"]; hh = r0-(c.r_env(xr)+0.0046); t_ = 0.0008
            pth = [(xr-0.012, r0), (xr-0.006, r0), (xr-0.006, r0-hh), (xr+0.006, r0-hh), (xr+0.006, r0), (xr+0.012, r0)]
            A(Part("PRP-10%d" % (k+2), "Engine mount hat ring %d at strap station x=%.3f m (Ti-6Al-4V 0.8 mm, depth %.1f mm)" % (k+1, xr, hh*1e3), "PRP", rev(pth+[(a_, b_-t_) for a_, b_ in pth[::-1]]), "TI64", status="DERIVED",
                   source="JetCat P550-PRO datasheet V1.1: mount straps 12 mm wide at 148 and 238 mm from the front (read by eye); hat ring sized to the free annulus (sheet D-G2-ENG-01)", layup="Ti-6Al-4V sheet 0.8 mm formed, flanges bonded inside the skin", tol="+/-0.1 mm bore", bom="T02,T03"))
    else:
      for k, xr in enumerate((xf+0.06, xf+0.30)):
        ro = c.r_oml(xr)-skin_t["Z4"]
        A(Part("PRP-10%d" % (k+2), "Engine mount ring %d (Ti-6Al-4V, 2 mm web)" % (k+1), "PRP", band(xr-0.001, xr+0.001, lambda x: c.r_env(xr)+0.0045, lambda x: ro), "TI64", status="DERIVED",
               source="fuselage thread MR1/MR2 (Ti mount rings), web thickness chosen here to fit the 8 mm engine-bay annulus; mount flexure tabs not defined", layup="Ti-6Al-4V sheet 2.0 mm, chem-milled lightening", tol="+/-0.1 mm bore", bom="T02,T03"))
    # --- thermal blanket and foil on the casing, tail pipe, aft blanket
    A(Part("PRP-111", "Casing blanket 4 mm + Ti foil 0.1 mm", "PRP", band(xf, xe, lambda x: c.r_env(x), lambda x: c.r_env(x)+0.0041), "BLANKET", status="DERIVED",
           source="inlet thread cad_dims.json (blanket 4 mm, foil 0.1 mm, 190 kg/m3); foil lumped into the blanket density", layup="aerogel/ceramic blanket 4 mm, Ti foil 0.1 mm wrap", tol="-", bom="T09"))
    if not c.isG: A(Part("PRP-112", "Gas pipe, IN625 0.3 mm (nozzle exit to aft end)", "PRP", band(xe, L, lambda x: c.r_env(x)-0.0003, lambda x: c.r_env(x)), "IN625", status="DERIVED",
           source="propulsion thread (2026-12-22): hot section is two parts, a 0.3 mm IN625 gas pipe inside the 0.4 mm outer skin (Z5/Z6) with a 4 mm blanket between", layup="Inconel 625 sheet 0.3 mm rolled, laser-welded blank", tol="+/-0.2 mm", bom="P07"))
    if not c.isG: A(Part("PRP-113", "Tail pipe blanket sleeve 4 mm (option A)", "PRP", band(xe, L, lambda x: c.r_env(x), lambda x: c.r_env(x)+0.004), "BLANKET", status="DERIVED",
           source="fuel/thermal thread PR #25 (aft shell option A, 10 mm blanket sleeve) / inlet thread 4 mm blanket", layup="blanket 4 mm", tol="-", bom="T91"))
    # --- firewall
    xfw = xe-0.01
    A(Part("PRP-121", "Firewall / heat shield (Ti + ceramic)", "PRP", band(xfw-0.001, xfw+0.001, lambda x: c.r_env(xfw)+0.0041, lambda x: c.r_oml(xfw)-skin_t["Z4"]), "TI64", status="ENVELOPE",
           source="bill of mass P06 0.30 kg: geometry not defined by any thread; 2 mm Ti ring placeholder", layup="Ti 2 mm + ceramic felt (not modelled)", tol="-", bom="P06"))
    # --- fuel bladders: 4 compartments between duct and skin, bulkheads 3 mm
    X0, X1 = (0.08, xf-0.08) if c.isG2 else (0.30, xf-0.15); edges = np.linspace(X0, X1, 5); bw = 0.003; tduct = 0.0003; cl = 0.0005
    tsk = skin_t["Z3"]
    def r_in(x): return c.r_env(x)+(0.0006+0.0005 if c.isG2 else tduct+cl)
    def r_out(x): return c.r_oml(x)-(0.0020 if c.isG2 else (skin_t["Z2"] if x < 1.0 else skin_t["Z3"])+cl)
    for i in range(4):
        a = edges[i]+(bw if i == 0 else bw/2); b = edges[i+1]-(bw if i == 3 else bw/2)
        A(Part("FUL-10%d" % (i+1), "Fuel bladder compartment %d (0.20 mm TPU film)" % (i+1), "FUL", band(a, b, r_in, r_out), "TPU", mass_kg=(0.442-(c.mr1["m_inner_film_saved"] if getattr(c, "mr1", None) else 0.0))/4, status="DERIVED",
               source="fuel thread PR #25 (ft_cad.py): annulus between duct and skin, 4 compartments, 3 mm bulkheads; bag film mass from bottom-up F01 (0.442 kg / 4); fuel not included",
               layup="TPU film 0.20 mm welded seams; zero-ullage", tol="bag-to-shell clearance 0.5 mm", bom="F01"))
    for i, xb in enumerate(edges):
        xb = float(np.clip(xb, X0+bw/2, X1-bw/2))
        A(Part("FUL-11%d" % i, "Compartment bulkhead / frame %d (CFRP 0.4 mm)" % i, "FUL", band(xb-bw/2, xb+bw/2, lambda x: c.r_env(x)+tduct, lambda x: c.r_oml(x)-(skin_t["Z2"] if x < 1.0 else skin_t["Z3"])), "CFRP", status="DERIVED",
               source="fuel thread bulkheads (3 mm slot, CFRP 0.4 mm skins over foam); modelled as solid slot ring with equivalent density", rho_eq=1550*0.4e-3*2/bw+75*(bw-0.8e-3)/bw, layup="0.4 mm CFRP both faces over 2.2 mm foam", tol="+/-0.3 mm", bom="F06"))
    c.dims = dict(skin_t=skin_t, hatches=dict(belly=hb, side=hs), fuel_x=(X0, X1), fuel_edges=[float(e) for e in edges])
    return parts
