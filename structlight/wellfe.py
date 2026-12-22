"""Conforming-mesh sub-model of the whole exposed wing root + box with the gear d3 wheel well (Rev G.2 rc6), CalculiX quadratic shells (S6 skins, S8 webs/ribs).

Why not the old station-grid shell: it could not place the well edges, spars and slot on mesh lines, and refining it added ribs. Here gmsh meshes the plan form with every feature
(spar lines, cap strips, fin patch, doubler, rim, slot, rounded-rectangle well) as a conforming boundary, so refinement changes only the mesh. Foam is neglected, as in the global model.
Clamp at the body flank y = Y_IN (root rib line); loads are rebuilt from the same load cases as wingstruct.run_static (pressure, elevon force at hinge line, fin ultimate loads, 28 kPa fin scaling).
Run: SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.wellfe <hw_mm> [tag]   (env WF_* switches, see CFG)
"""
import os, sys, json, math, re, subprocess, time
import numpy as np
import gmsh
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct.laminate import Laminate
from wingstruct.loads import vn_diagram, build_cases, spanwise_loading, shape_mix
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); FEA = os.path.join(HERE, "fea", "wellfe"); os.makedirs(OUT, exist_ok=True); os.makedirs(FEA, exist_ok=True)

E = os.environ.get
CFG = dict(
    Y_IN=float(E("WF_YIN", 0.076)),            # clamp (body flank at x 2.0-2.1: r = 76 mm, OML table G2 long)
    CAPN=int(E("WF_CAPN", 8)), PATCH=int(E("WF_PATCH", 16)), PATCH_XI0=0.34, PATCH_Y0=0.15, PATCH_Y1=0.25,
    WELL=int(E("WF_WELL", 1)),                 # 1 = well cut in lower skin
    WELL_X=(2.057, 2.113), WELL_Y=(0.087, 0.143), WELL_R=0.008,
    DBL_PLIES=int(E("WF_DBL", 12)), RIM_PLIES=int(E("WF_RIM", 6)), RIM_W=0.024, DBL_X=(2.03, 2.14), DBL_Y=(0.06, 0.18),
    H_FAR=float(E("WF_HFAR", 0.010)), H_SLOT=float(E("WF_HSLOT", 0.004)),
    STRIP_LOAD=int(E("WF_STRIP", 1)),          # lift on the strip y_in..y_b (outside the global model) 1 = apply
    GEAR_KG=float(E("WF_GEARKG", 0.30)),       # stowed leg+wheel+brake+servo mass per side
    KFIN=float(E("WF_KFIN", 1.0)),
)
ULT_DEFAULT = 1.5
RIB1 = E("WF_RIB1")   # None: rib at hinge station 0.132; number: move rib 1 to that y; 'none': delete rib 1
def rib_list(g):
    h = list(g.y_hinge)
    if RIB1 is not None:
        h = h[1:] if RIB1 == 'none' else [float(RIB1)]+h[1:]
    return h
ORD = int(E("WF_ORDER", 1)); QUAD = int(E("WF_QUAD", 1))

def setup_geom():
    g0 = WingGeom(); ws = g0.ws
    ws["layup"]["patch_extra"] = [0]*CFG["PATCH"]; ws["layup"]["skin_cap_extra"] = [0]*CFG["CAPN"]
    tf = ws["structure"]["tipfin"]; tf["patch"].update(xi0=CFG["PATCH_XI0"], y0=CFG["PATCH_Y0"], y1=CFG["PATCH_Y1"])
    K0 = 28/59*CFG["KFIN"]; tf["up"]["F"] = [x*K0 for x in tf["up"]["F"]]; tf["up"]["M"] = [x*K0*0.80 for x in tf["up"]["M"]]; tf["up"]["M"][2] += float(E("WF_SWEEP", 0.055))*tf["up"]["F"][1]*0.80
    tf["down"].update(F=[0, 0, 0], M=[0, 0, 0], mass_kg=0.0)
    return WingGeom(ws=ws)

# ---------------------------------------------------------------- plan-form regions (all functions of x, y)
class Reg:
    def __init__(s, g):
        s.g = g; w = g.ws["structure"]; s.tf = w["tipfin"]; s.slot = g.slot; s.xi_f, s.xi_r = g.xi_f, g.xi_r
        s.yin = CFG["Y_IN"]; s.semi = g.semi; s.xi_lo, s.xi_hi = s.tf["xi_lo"], s.tf["xi_hi"]
        s.caps = [(0.24, 0.375), (0.535, 0.62)]
    def xi(s, x, y): return (x-s.g.xle(y))/s.g.chord(y)
    def th(s, x, y): return s.g.th(y, min(max(s.xi(x, y), 0.0), 1.0))
    def in_slot(s, x, y): xi = s.xi(x, y); return s.slot[0] < y < s.slot[1] and s.xi_lo < xi < s.xi_hi
    def in_patch(s, x, y): xi = s.xi(x, y); p = s.tf["patch"]; return xi >= p["xi0"] and p["y0"] <= y <= p["y1"]
    def in_cap(s, x, y): xi = s.xi(x, y); return any(a <= xi <= b for a, b in s.caps)
    def rr_dist(s, x, y, X, Y, r):    # signed distance to a rounded rectangle (negative inside)
        cx, cy = 0.5*(X[0]+X[1]), 0.5*(Y[0]+Y[1]); hx, hy = 0.5*(X[1]-X[0])-r, 0.5*(Y[1]-Y[0])-r
        qx, qy = abs(x-cx)-hx, abs(y-cy)-hy
        return math.hypot(max(qx, 0), max(qy, 0))+min(max(qx, qy), 0)-r
    def in_well(s, x, y): return CFG["WELL"] and s.rr_dist(x, y, CFG["WELL_X"], CFG["WELL_Y"], CFG["WELL_R"]) < 0
    def d_well(s, x, y): return s.rr_dist(x, y, CFG["WELL_X"], CFG["WELL_Y"], CFG["WELL_R"])
    def in_dbl(s, x, y): X, Y = CFG["DBL_X"], CFG["DBL_Y"]; return CFG["DBL_PLIES"] > 0 and X[0] <= x <= X[1] and max(Y[0], s.yin) <= y <= Y[1]
    def in_rim(s, x, y): return CFG["RIM_PLIES"] > 0 and 0 <= s.d_well(x, y) <= CFG["RIM_W"]

# ---------------------------------------------------------------- gmsh footprint
def footprint(g, R, hw):
    gmsh.initialize(["-nopopup"]); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("fp"); oc = gmsh.model.occ
    XI_R = g.xi_r; yin, semi = CFG["Y_IN"], g.semi
    def P(xi, y): return oc.addPoint(g.xle(y)+xi*g.chord(y), y, 0)
    def poly(pts):
        ids = [oc.addPoint(x, y, 0) for x, y in pts]; ls = [oc.addLine(ids[i], ids[(i+1) % len(ids)]) for i in range(len(ids))]; return oc.addPlaneSurface([oc.addCurveLoop(ls)])
    def xy(xi, y): return (g.xle(y)+xi*g.chord(y), y)
    base = poly([xy(0, yin), xy(XI_R, yin), xy(XI_R, semi), xy(0, semi)])
    tools = []; curves = []
    def rrect(X, Y, r):
        x0, x1, y0, y1 = X[0], X[1], Y[0], Y[1]; c = [(x1-r, y0+r), (x1-r, y1-r), (x0+r, y1-r), (x0+r, y0+r)]
        pts = [(x0+r, y0), (x1-r, y0), (x1, y0+r), (x1, y1-r), (x1-r, y1), (x0+r, y1), (x0, y1-r), (x0, y0+r)]
        pid = [oc.addPoint(p[0], p[1], 0) for p in pts]; cid = [oc.addPoint(p[0], p[1], 0) for p in c]; ls = []
        for k in range(4):
            ls.append(oc.addLine(pid[2*k], pid[2*k+1])); ls.append(oc.addCircleArc(pid[2*k+1], cid[k], pid[(2*k+2) % 8]))
        return oc.addPlaneSurface([oc.addCurveLoop(ls)])
    # features (surfaces so that fragment splits the base)
    feats = {}
    if CFG["WELL"]: feats["well"] = rrect(CFG["WELL_X"], CFG["WELL_Y"], CFG["WELL_R"])
    if CFG["DBL_PLIES"] > 0:
        X, Y = CFG["DBL_X"], (max(CFG["DBL_Y"][0], yin), CFG["DBL_Y"][1]); feats["dbl"] = poly([(X[0], Y[0]), (X[1], Y[0]), (X[1], Y[1]), (X[0], Y[1])])
    if CFG["RIM_PLIES"] > 0 and CFG["WELL"]:
        X = (CFG["WELL_X"][0]-CFG["RIM_W"], CFG["WELL_X"][1]+CFG["RIM_W"]); Y = (CFG["WELL_Y"][0]-CFG["RIM_W"], CFG["WELL_Y"][1]+CFG["RIM_W"]); feats["rim"] = rrect(X, Y, CFG["WELL_R"]+CFG["RIM_W"])
        bcopy = poly([xy(0, yin), xy(XI_R, yin), xy(XI_R, semi), xy(0, semi)]); r2, _ = oc.intersect([(2, feats["rim"])], [(2, bcopy)], removeObject=True, removeTool=True); feats["rim"] = r2[0][1]
    sl = g.slot; xl, xh = R.xi_lo, R.xi_hi
    feats["slot"] = poly([xy(xl, sl[0]), xy(xh, sl[0]), xy(xh, sl[1]), xy(xl, sl[1])])
    p = R.tf["patch"]; feats["patch"] = poly([xy(p["xi0"], p["y0"]), xy(XI_R, p["y0"]), xy(XI_R, p["y1"]), xy(p["xi0"], p["y1"])])
    for k, (a, b) in enumerate(R.caps): feats[f"cap{k}"] = poly([xy(a, yin), xy(b, yin), xy(b, semi), xy(a, semi)])
    # lines: front spar, ribs at hinge stations and slot edges (between the spars), elevon panel breaks
    L = []
    def line(a, b): pa = oc.addPoint(*a, 0); pb = oc.addPoint(*b, 0); return oc.addLine(pa, pb)
    L.append(line(xy(g.xi_f, yin), xy(g.xi_f, semi)))
    ribs_y = sorted(set([round(v, 6) for v in rib_list(g)]+list(sl)+[g.y_e1, g.y_e2]))
    for y in ribs_y:
        if y >= semi-1e-6: continue
        L.append(line(xy(g.xi_f, y), xy(XI_R, y)))
    # point loads/BC are applied on nodes found by search; hinge-station ribs only (bearing ribs) -- elevon line break at y_e1/y_e2 on the rear spar
    ents = [(2, base)]+[(2, v) for v in feats.values()]+[(1, l) for l in L]
    res, mp = oc.fragment([(2, base)], ents[1:]); oc.synchronize()
    # size fields
    dim2 = [t for d, t in gmsh.model.getEntities(2)]; fields = []
    cb = []   # boundary curves of the well and rim, slot
    for d, t in gmsh.model.getEntities(2):
        x, y, z = gmsh.model.occ.getCenterOfMass(2, t)
        if CFG["WELL"] and R.in_well(x, y): cb += [c for _, c in gmsh.model.getBoundary([(2, t)], oriented=False)]
    cs = []
    for d, t in gmsh.model.getEntities(2):
        x, y, z = gmsh.model.occ.getCenterOfMass(2, t)
        if R.in_slot(x, y): cs += [c for _, c in gmsh.model.getBoundary([(2, t)], oriented=False)]
    f = gmsh.model.mesh.field
    allf = []
    if cb:
        f.add("Distance", 1); f.setNumbers(1, "CurvesList", cb); f.setNumber(1, "Sampling", 40)
        f.add("Threshold", 2); f.setNumber(2, "InField", 1); f.setNumber(2, "SizeMin", hw); f.setNumber(2, "SizeMax", CFG["H_FAR"]); f.setNumber(2, "DistMin", 0.004); f.setNumber(2, "DistMax", 0.075); allf.append(2)
    if cs:
        f.add("Distance", 3); f.setNumbers(3, "CurvesList", cs); f.setNumber(3, "Sampling", 20)
        f.add("Threshold", 4); f.setNumber(4, "InField", 3); f.setNumber(4, "SizeMin", CFG["H_SLOT"]); f.setNumber(4, "SizeMax", CFG["H_FAR"]); f.setNumber(4, "DistMin", 0.004); f.setNumber(4, "DistMax", 0.04); allf.append(4)
    f.add("Min", 9); f.setNumbers(9, "FieldsList", allf); f.setAsBackgroundMesh(9)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0); gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMax", CFG["H_FAR"]); gmsh.option.setNumber("Mesh.ElementOrder", ORD); gmsh.option.setNumber("Mesh.HighOrderOptimize", 0); gmsh.option.setNumber("Mesh.Algorithm", 8 if QUAD else 6)
    if QUAD: gmsh.option.setNumber("Mesh.RecombineAll", 1); gmsh.option.setNumber("Mesh.RecombinationAlgorithm", 3); gmsh.option.setNumber("Mesh.RecombineOptimizeTopology", 5)
    gmsh.model.mesh.generate(2)
    nt, nc, _ = gmsh.model.mesh.getNodes(); coords = np.array(nc).reshape(-1, 3); idx = {int(t): i for i, t in enumerate(nt)}
    tris = []; lines = []
    for d, t in gmsh.model.getEntities(2):
        et, eid, en = gmsh.model.mesh.getElements(2, t)
        for typ, ids, nn in zip(et, eid, en):
            if typ == 2: tris += [[idx[int(v)] for v in row] for row in np.array(nn).reshape(-1, 3)]
            if typ == 3: tris += [[idx[int(v)] for v in row] for row in np.array(nn).reshape(-1, 4)]
    for d, t in gmsh.model.getEntities(1):
        et, eid, en = gmsh.model.mesh.getElements(1, t)
        for typ, ids, nn in zip(et, eid, en):
            if typ == (8 if ORD == 2 else 1): lines += [[idx[int(v)] for v in row] for row in np.array(nn).reshape(-1, 1+ORD)]
    gmsh.finalize()
    return coords[:, :2], tris, np.array(lines)

# ---------------------------------------------------------------- model
class Model:
    def __init__(s, hw):
        s.g = setup_geom(); s.R = Reg(s.g); g = s.g; s.hw = hw
        m = g.ws["materials"]["cfrp_ud"]; lay = g.ws["layup"]; s.m = m; s.lay = lay
        s.xy, s.tri, s.lines = footprint(g, s.R, hw)
        s.build()
    def lam(s, key):
        if key not in s.laminates:
            base = s.lay["skin"]; ang = list(base)
            for tok in key.split("+")[1:]:
                n, a = tok.split("x"); ang += [int(a)]*int(n)
            s.laminates[key] = Laminate(s.m, ang, key)
        return s.laminates[key]
    def skin_key(s, x, y, lower):
        R = s.R; extra = []
        if R.in_patch(x, y): extra.append((CFG["PATCH"], 0))
        elif R.in_cap(x, y): extra.append((CFG["CAPN"], 0))
        if lower and (R.in_dbl(x, y) or R.in_rim(x, y)) and not R.in_well(x, y):
            if R.in_dbl(x, y): extra.append((CFG["DBL_PLIES"]*2//3, 0)); extra.append((CFG["DBL_PLIES"]//6, 45)); extra.append((CFG["DBL_PLIES"]//6, -45))
            if R.in_rim(x, y): extra.append((CFG["RIM_PLIES"], 0))
        return "s"+"".join(f"+{n}x{a}" for n, a in extra if n > 0)
    def build(s):
        g, R = s.g, s.R; s.laminates = {}
        xy, tri = s.xy, s.tri; nN = len(xy); X, Y = xy[:, 0], xy[:, 1]
        s.xi = (X-g.xle(Y))/g.chord(Y); th = np.array([g.th(y, min(max(x_, 0), 1)) for y, x_ in zip(Y, s.xi)])
        s.nodes = {}   # key (kind, i) -> id ; kind U, L, W (mid-height web nodes)
        s.xyz = {}; nid = 0
        def mk(key, p):
            nonlocal nid; nid += 1; s.nodes[key] = nid; s.xyz[nid] = p; return nid
        s.le = set(np.where(np.abs(s.xi) < 1e-9)[0])
        # classify triangles
        cen = np.array([xy[t].mean(axis=0) for t in tri]); s.tri_info = []
        used_U = set(); used_L = set(); s.U_el = []; s.L_el = []; s.hole_tris = []
        for k, t in enumerate(tri):
            cx, cy = cen[k]
            if R.in_slot(cx, cy): continue
            well = R.in_well(cx, cy)
            s.U_el.append((k, np.array(t), s.skin_key(cx, cy, False)))
            if well: s.hole_tris.append(k)
            else: s.L_el.append((k, np.array(t), s.skin_key(cx, cy, True)))
        for k, t, key in s.U_el: used_U.update(t.tolist())
        for k, t, key in s.L_el: used_L.update(t.tolist())
        for i in sorted(used_U | used_L):
            z = th[i]/2
            if i in s.le: n = mk(("U", i), (X[i], Y[i], 0.0)); s.nodes[("L", i)] = n
            else:
                if i in used_U: mk(("U", i), (X[i], Y[i], z))
                if i in used_L: mk(("L", i), (X[i], Y[i], -z))
        # webs: front spar (xi_f), rear spar (xi_r), ribs between spars at stations
        s.webs = []   # (kind, [i_a, i_b, i_mid])
        for ln in s.lines:
            a, b = ln[0], ln[1]; m_ = ln[2] if ORD == 2 else None; pa, pb = xy[a], xy[b]; xa, xb = s.xi[a], s.xi[b]; ya, yb = pa[1], pb[1]
            kind = None
            if abs(xa-g.xi_f) < 1e-6 and abs(xb-g.xi_f) < 1e-6: kind = "WF"
            elif abs(xa-g.xi_r) < 1e-6 and abs(xb-g.xi_r) < 1e-6: kind = "WR"
            elif abs(ya-yb) < 1e-9 and g.xi_f-1e-6 <= min(xa, xb) and max(xa, xb) <= g.xi_r+1e-6:
                yy = ya
                if any(abs(yy-v) < 1e-6 for v in rib_list(g)+list(g.slot)+[g.semi]): kind = "RB"
            if kind and all(("U", q) in s.nodes and ("L", q) in s.nodes for q in ((a, b, m_) if ORD == 2 else (a, b))): s.webs.append((kind, [a, b, m_]))
        # root rib and tip rib
        s.root_nodes = [nn for (kd, i), nn in s.nodes.items() if abs(xy[i][1]-CFG["Y_IN"]) < 1e-9]
        s.root_i = sorted({i for (kd, i) in s.nodes if abs(xy[i][1]-CFG["Y_IN"]) < 1e-9})
        s.wn = {}
        for kind, (a, b, m_) in s.webs:
            for q in (a, b, m_):
                pass
        s.nid = nid
    def wnode(s, i):   # mid-height web node at footprint node i (shared by webs along the same line, per kind)
        return None

def region_name(key): return "M_"+re.sub(r"[+\-]", lambda m: "P" if m.group() == "+" else "N", key)
def skey(key): return region_name(key)[2:]

def write_deck(M, path, case):
    g = M.g; xy = M.xy; nodes = M.nodes; out = ["*NODE"]
    wid = {}; nid = M.nid
    out0 = [(n, p) for n, p in sorted(M.xyz.items())]
    # web mid-height nodes
    mid = {}
    for kind, (a, b, m_) in M.webs:
        for q in ((a, b) if ORD == 2 else ()):
            key = q
            if key not in mid:
                nid += 1; mid[key] = nid; zu = M.xyz[nodes[("U", q)]][2]; zl = M.xyz[nodes[("L", q)]][2]; out0.append((nid, (xy[q][0], xy[q][1], 0.5*(zu+zl))))
    out += [f"{n},{p[0]:.7f},{p[1]:.7f},{p[2]:.7f}" for n, p in out0]
    eid = 0; els = {}
    def add(setname, typ, conn):
        nonlocal eid; eid += 1; els.setdefault((setname, typ), []).append((eid, conn)); return eid
    emap = {}
    WS = "S8" if ORD == 2 else "S4"; TSf = lambda t: ("S3" if len(t) == 3 else "S4")
    for k, t, key in M.U_el: emap[add("U_"+skey(key), TSf(t), [nodes[("U", int(i))] for i in t])] = ("U", k, key)
    for k, t, key in M.L_el: emap[add("L_"+skey(key), TSf(t), [nodes[("L", int(i))] for i in t])] = ("L", k, key)
    for kind, (a, b, m_) in M.webs:
        # S8: corners Ua, Ub, Lb, La ; mids: Uab, (b mid), Lab, (a mid)
        conn = [nodes[("U", a)], nodes[("U", b)], nodes[("L", b)], nodes[("L", a)]]
        if ORD == 2: conn += [nodes[("U", m_)], mid[b], nodes[("L", m_)], mid[a]]
        emap[add(kind, WS, conn)] = (kind, None, kind)
    for (setn, typ), lst in els.items(): out += [f"*ELEMENT, TYPE={typ}, ELSET={setn}"]+[f"{e}, "+", ".join(map(str, c)) for e, c in lst]
    # materials: skins/laminates
    keys = sorted({v[2] for v in emap.values() if v[0] in ("U", "L")}); L = {}
    for key in keys: L[key] = M.lam(key)
    lw = {"WF": Laminate(M.m, M.lay["web"], "wf"), "WR": Laminate(M.m, M.lay["web_rear"], "wr"), "RB": Laminate(M.m, M.lay["rib"], "rb")}
    def mat(name, lam): return [f"*MATERIAL, NAME={name}", "*ELASTIC, TYPE=ENGINEERING CONSTANTS", f"{lam.E1:.5e},{lam.E2:.5e},{lam.E2:.5e},{lam.nu12:.4f},{lam.nu12:.4f},{lam.nu12:.4f},{lam.G12:.5e},{lam.G12:.5e},", f"{lam.G12:.5e}"]
    out += ["*ORIENTATION, NAME=OSK, SYSTEM=RECTANGULAR", "0,1,0, 1,0,0", "*ORIENTATION, NAME=OWB, SYSTEM=RECTANGULAR", "0,1,0, 0,0,1", "*ORIENTATION, NAME=ORB, SYSTEM=RECTANGULAR", "1,0,0, 0,0,1"]
    for key, lam in L.items(): out += mat(region_name(key), lam)
    for k2, lam in lw.items(): out += mat("M_"+k2, lam)
    for setn in sorted({k[0] for k in els}):
        if setn in lw: out += [f"*SHELL SECTION, ELSET={setn}, MATERIAL=M_{setn}, ORIENTATION={'ORB' if setn=='RB' else 'OWB'}", f"{lw[setn].t:.6e}"]
        else:
            kk = [k for k in L if skey(k) == setn[2:]][0]; out += [f"*SHELL SECTION, ELSET={setn}, MATERIAL={region_name(kk)}, ORIENTATION=OSK", f"{L[kk].t:.6e}"]
    # clamp: all nodes on the root line (skins) + web mid nodes at the root
    clamp = set(M.root_nodes) | {mid[q] for q in mid if abs(xy[q][1]-CFG["Y_IN"]) < 1e-9}
    out += ["*NSET, NSET=ROOT"]+[", ".join(map(str, sorted(clamp)[i:i+10])) for i in range(0, len(clamp), 10)]+["*BOUNDARY", "ROOT, 1, 6"]
    cl = case["cloads"]
    out += ["*STEP", "*STATIC", "*CLOAD"]
    for n, f in cl.items():
        for d in (1, 2, 3):
            if abs(f[d-1]) > 1e-12: out.append(f"{n}, {d}, {f[d-1]:.6e}")
    out += ["*NODE PRINT, NSET=ROOT", "RF", "*NODE PRINT, NSET=NALL", "U", "*EL PRINT, ELSET=EALL", "S", "*END STEP"]
    # all-element set
    allids = sorted(emap)
    es = ["*ELSET, ELSET=EALL"]+[", ".join(map(str, allids[i:i+12])) for i in range(0, len(allids), 12)]
    # insert the element set before the step
    i0 = out.index("*STEP"); out = out[:i0]+es+["*NSET, NSET=NALL, GENERATE", f"1,{max(M.xyz)}"]+out[i0:]
    open(path, "w").write("\n".join(out)+"\n"); M.emap = emap; M.mid = mid; M.lw = lw; M.Lk = L
    return path

# ---------------------------------------------------------------- loads
def tri_area(xy, t):
    p = xy[list(t)]; x, y = p[:, 0], p[:, 1]; return 0.5*abs(np.dot(x, np.roll(y, -1))-np.dot(y, np.roll(x, -1)))

def build_load_cases(M):
    g, R, ws = M.g, M.R, M.g.ws; W = g.w["W_N"]; ult = ws["loads"]["ult"]
    gg = WingGeom(ws=ws); fem = WingFEM(gg); vn = vn_diagram(W, g.w["area"], 3.0, ws, 0.0); cases = build_cases(g, W, ws, vn)
    xy = M.xy; cases_out = []; nodes = M.nodes
    # global pressure normalisation per case
    for c in cases:
        F = fem.pressure_forces(c["cp"]); S0 = sum(F.values()); sc = ult*c["F_exposed_limit"]/S0
        se = 0.0
        if c["elevon"]:
            Fe = fem.elevon_forces(1.0); Se = sum(Fe.values()); se = ult*c["elevon"]["N"]/Se
        # elevon panel net forces from the global cells
        panF = {0: 0.0, 1: 0.0}
        for cu, cl_, A, e, xic, yc, i, j in fem.cells:
            if e:
                lam = float(spanwise_loading(g, np.array([yc]))[0]); p = lam*float(shape_mix(np.array([xic]), c["cp"])[0])/g.chord(yc)
                pan = 0 if yc < g.slot[0] else 1; panF[pan] += sc*p*A+se*A
        c["_sc"], c["_se"], c["_panF"] = sc, se, panF
    return cases, fem

def case_loads(M, c, fin_sign, gear_sign=0.0, strip=True):
    g, R, ws = M.g, M.R, M.g.ws; xy = M.xy; nodes = M.nodes; tf = ws["structure"]["tipfin"]
    F = {}
    def addf(n, d, v): F.setdefault(n, [0.0, 0.0, 0.0]); F[n][d] += v
    sc = c["_sc"]; hole_load = 0.0
    # (a) wing pressure on the box skins (plan area x p), half on each skin; quadratic tri: midside nodes carry A/3 each
    Uset = {k: (t, key) for k, t, key in M.U_el}; Lset = {k: (t, key) for k, t, key in M.L_el}
    for k, (t, key) in Uset.items():
        a = xy[t]; cx, cy = a.mean(axis=0); xi = R.xi(cx, cy)
        if cy < g.y_b and not CFG["STRIP_LOAD"]: continue
        lam = float(spanwise_loading(g, np.array([cy]))[0]); p = lam*float(shape_mix(np.array([xi]), c["cp"])[0])/g.chord(cy); f = sc*p*tri_area(xy, t)
        inL = k in Lset
        fu = 0.5*f
        mids = t; nq = len(t)
        for q in mids: addf(nodes[("U", int(q))], 2, fu/nq)
        if inL:
            for q in mids: addf(nodes[("L", int(q))], 2, 0.5*f/nq)
        else: hole_load += 0.5*f
    # door/hole share of the lower pressure goes to the rim through the door fittings (uniform on rim nodes) + stowed gear inertia
    rim = hole_rim_nodes(M)
    gear = -gear_sign*CFG["GEAR_KG"]*9.80665*ws["loads"]["ult"]*abs(ws["loads"]["n_pos"] if gear_sign > 0 else ws["loads"]["n_neg"])
    if rim:
        for n in rim: addf(n, 2, (hole_load+gear)/len(rim))
    # (b) elevon + hinge: net panel force applied to spars (rear +1.406 F, front -0.406 F) uniformly along y of the panel
    dxD = (g.xi_h-g.xi_r)/(g.xi_r-g.xi_f)
    for pan, (a, b) in enumerate(g.panels):
        Fp = c["_panF"][pan]; ylen = b-a
        for kind, fr in (("WR", 1+dxD), ("WF", -dxD)):
            for (kd, (ia, ib, im)) in M.webs:  # im None for order 1
                if kd != kind: continue
                ya, yb = xy[ia][1], xy[ib][1]
                lo, hi = max(min(ya, yb), a), min(max(ya, yb), b)
                if hi-lo < 1e-9 or not (a-1e-9 <= min(ya, yb) and max(ya, yb) <= b+1e-9): continue
                seg = abs(yb-ya); w = Fp*fr/ylen*seg
                for q, wt in (((ia, 1/6), (ib, 1/6), (im, 4/6)) if ORD == 2 else ((ia, 0.5), (ib, 0.5))): addf(nodes[("L", int(q))], 2, w*wt)
    # (c) tip-fin ultimate loads at the slot edge skin nodes (min-norm statically equivalent set)
    F_ = np.array(tf["up"]["F"])+np.array(tf["down"]["F"]); M_ = np.array(tf["up"]["M"])+np.array(tf["down"]["M"]); F_, M_ = fin_sign*F_, fin_sign*M_
    if fin_sign != 0.0:
        sn = slot_nodes(M); ref = np.array([tf["x_ref_m"]+(g.x0-tf.get("x_wing_ref_m", g.x0)), tf["y_m"], 0.0]); A = np.zeros((6, 3*len(sn)))
        for k, nn in enumerate(sn):
            r = np.array(M.xyz[nn])-ref
            for d in range(3): A[d, 3*k+d] = 1.0
            A[3, 3*k+1] = -r[2]; A[3, 3*k+2] = r[1]; A[4, 3*k+0] = r[2]; A[4, 3*k+2] = -r[0]; A[5, 3*k+0] = -r[1]; A[5, 3*k+1] = r[0]
        f = np.linalg.lstsq(A, np.r_[F_, M_], rcond=None)[0]
        for k, nn in enumerate(sn):
            for d in range(3): addf(nn, d, float(f[3*k+d]))
    return F

def hole_rim_nodes(M):
    out = set()
    if not CFG["WELL"]: return []
    tris = {k for k in M.hole_tris}; hn = set()
    for k in tris: hn.update(list(M.tri[k]))
    for k, t, key in M.L_el:
        for q in t.tolist():
            if q in hn: out.add(M.nodes[("L", q)])
    return sorted(out)

def slot_nodes(M):
    R, g = M.R, M.g; out = []
    for (kd, i), n in M.nodes.items():
        x, y = M.xy[i]
        if kd in ("U", "L") and any(abs(y-v) < 1e-9 for v in g.slot) and R.xi_lo-1e-6 <= R.xi(x, y) <= R.xi_hi+1e-6: out.append(n)
    bd = float(E("WF_FINBAND", 0.0))
    if bd > 0:   # bonded angle flange: spread the fin load over skin nodes within bd of the slot edges (outside the slot)
        out = []
        for (kd, i), n in M.nodes.items():
            x, y = M.xy[i]
            if kd in ("U", "L") and min(abs(y-v) for v in g.slot) <= bd+1e-9 and not (g.slot[0]+1e-9 < y < g.slot[1]-1e-9) and R.xi_lo-1e-6 <= R.xi(x, y) <= R.xi_hi+1e-6: out.append(n)
    ed = float(E("WF_FINEDGE", 0.0))
    if ed > 0:   # bolt rows: inner (1-2*ed) of the edge length only
        a_, b_ = R.xi_lo+ed*(R.xi_hi-R.xi_lo), R.xi_hi-ed*(R.xi_hi-R.xi_lo)
        out = [n for n in out if a_-1e-9 <= R.xi(*M.xyz[n][:2]) <= b_+1e-9]
    return sorted(set(out))

# ---------------------------------------------------------------- run + post
def parse_dat(path):
    S = {}; RF = {}; cur = None; U = {}
    for line in open(path):
        m = re.match(r"\s*(forces|stresses|displacements).*for set (\w+)", line)
        if m: cur = m.group(1); continue
        if not line.strip(): continue
        t = line.split()
        try:
            if cur == "stresses" and len(t) >= 8: S.setdefault(int(t[0]), []).append([float(x) for x in t[2:8]])
            elif cur == "forces" and len(t) == 4: RF[int(t[0])] = [float(x) for x in t[1:4]]
            elif cur == "displacements" and len(t) == 4: U[int(t[0])] = [float(x) for x in t[1:4]]
        except ValueError: pass
    parse_dat.U = U
    return S, RF

def frame(p, ref):
    n = np.cross(p[1]-p[0], p[2]-p[0]); n /= np.linalg.norm(n); e1 = ref-np.dot(ref, n)*n
    if np.linalg.norm(e1) < 1e-6: e1 = np.array([1.0, 0, 0])-n[0]*n
    e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1); return np.array([e1, e2, n])

def post(M, S):
    """FI per skin element. 'fi' = membrane (mean of through-thickness points) stress recovered by area-weighted nodal averaging within the same laminate (removes quad-distortion noise);
    'fi_raw' = old max over integration points of the unaveraged element stress (includes local bending, noisy)."""
    g, R, xy = M.g, M.R, M.xy; res = []; ref = np.array([0, 1.0, 0])
    sg = {}; info = {}
    for e, rows in S.items():
        kind, k, key = M.emap[e]
        if kind not in ("U", "L"): continue
        r = np.array(rows); m = r.mean(axis=0); sg[e] = np.array([[m[0], m[3], m[4]], [m[3], m[1], m[5]], [m[4], m[5], m[2]]])
        t = M.tri[k]; info[e] = (kind, k, key, t)
    acc = {}
    for e, (kind, k, key, t) in info.items():
        a = tri_area(xy, t)
        for q in t:
            d = acc.setdefault((kind, key, int(q)), [np.zeros((3, 3)), 0.0]); d[0] += sg[e]*a; d[1] += a
    for e, (kind, k, key, t) in info.items():
        p = np.array([M.xyz[M.nodes[(kind, int(q))]] for q in t]); lam = M.lam(key); cx, cy = xy[t].mean(axis=0)
        Fr = frame(p, ref); srec = np.mean([acc[(kind, key, int(q))][0]/acc[(kind, key, int(q))][1] for q in t], axis=0)
        loc = Fr@srec@Fr.T; fi, _ = lam.ply_fi([loc[0, 0], loc[1, 1], loc[0, 1]])
        fr = 0.0
        for r_ in S[e]:
            s_ = np.array([[r_[0], r_[3], r_[4]], [r_[3], r_[1], r_[5]], [r_[4], r_[5], r_[2]]]); l2 = Fr@s_@Fr.T; fr = max(fr, lam.ply_fi([l2[0, 0], l2[1, 1], l2[0, 1]])[0])
        thk = 2*p[:, 2].mean() if kind == "U" else -2*p[:, 2].mean()
        d_edge = R.d_well(cx, cy) if CFG["WELL"] else 99.0
        res.append(dict(e=e, kind=kind, key=key, x=float(cx), y=float(cy), fi=float(fi), fi_raw=float(fr), th=float(thk), dwell=float(d_edge), area=float(tri_area(xy, t))))
    return res

def run_case(M, name, cases_loads, tag):
    d = os.path.join(FEA, tag); os.makedirs(d, exist_ok=True); p = os.path.join(d, name+".inp")
    write_deck(M, p, dict(cloads=cases_loads)); t0 = time.time()
    r = subprocess.run(["ccx", "-i", name], cwd=d, capture_output=True, text=True, timeout=7200)
    dat = os.path.join(d, name+".dat")
    if not os.path.exists(dat): raise RuntimeError(r.stdout[-1500:])
    S, RF = parse_dat(dat); res = post(M, S); sumRF = np.sum(list(RF.values()), axis=0) if RF else np.zeros(3)
    return res, sumRF, time.time()-t0

def summarize(M, res, fin_zone=0.03):
    g = M.g; ytf = g.ws["structure"]["tipfin"]["y_m"]; out = {}; yroot = CFG["Y_IN"]+0.02
    ok = [r for r in res if r["th"] > 0.0015 and abs(r["y"]-ytf) >= fin_zone and r["y"] > CFG["Y_IN"]+0.006]
    def mx(lst, tag):
        if not lst: out[tag] = 0.0; return
        r = max(lst, key=lambda r: r["fi"]); out[tag] = float(r["fi"]); out["at_"+tag] = (round(r["x"], 4), round(r["y"], 4), r["kind"], r["key"], round(r["dwell"]*1e3, 1))
    mx(ok, "FI_all_nonfin")
    if CFG["WELL"]:
        near = [r for r in ok if r["kind"] == "L" and r["dwell"] >= 0]
        mx([r for r in near if 0.002 <= r["dwell"] < 0.010], "FI_ring_2_10")
        mx([r for r in near if r["dwell"] < 0.010 and r["dwell"] >= 0.0], "FI_edge_0_10")
        mx([r for r in near if 0.010 <= r["dwell"] < 0.025], "FI_ring_10_25")
        mx([r for r in ok if r["kind"] == "U" and r["dwell"] < 0.0], "FI_upper_plug")
        mx([r for r in ok if r["kind"] == "U" and 0.0 <= r["dwell"] < 0.025], "FI_upper_ring_25")
        mx([r for r in ok if r["dwell"] > 0.025 and r["y"] > yroot], "FI_rest")
    for ya in np.arange(0.15, 0.23, 0.01):
        lst = [r for r in res if r["kind"] == "U" and ya <= r["y"] < ya+0.01 and 2.10 <= r["x"] <= 2.30 and r["th"] > 0.0015]
        out[f"prof_U_{ya:.2f}"] = float(max((r["fi"] for r in lst), default=0))
    mx([r for r in res if r["kind"] == "U" and 2.10 <= r["x"] <= 2.26 and 0.15 <= r["y"] <= 0.23 and r["th"] > 0.0015], "FI_finnear_U")
    mx([r for r in res if r["kind"] == "L" and 2.10 <= r["x"] <= 2.26 and 0.15 <= r["y"] <= 0.23 and r["th"] > 0.0015], "FI_finnear_L")
    mx([r for r in ok if r["y"] <= yroot and (not CFG["WELL"] or r["dwell"] > 0.025)], "FI_root_band")
    mx([r for r in ok if r["y"] > yroot and r["y"] < 0.2 and r["kind"] == "U"], "FI_upper_box")
    return out

CASES = [("LC1", 0, 0.0, +1.0), ("LC2", 1, 0.0, +1.0), ("LC3", 2, 0.0, -1.0), ("LC4", 3, 0.0, +1.0), ("LC5", 4, 0.0, +1.0), ("LC8", 5, 0.0, +1.0),
         ("FIN+LC2", 1, +1.0, +1.0), ("FIN+LC3", 2, -1.0, -1.0), ("FIN+LC8", 5, +1.0, +1.0)]

def main(hw, tag, which=None):
    t0 = time.time(); M = Model(hw); print(f"mesh hw={hw*1e3:.2f} mm: nodes {len(M.xy)}, tris {len(M.tri)}, webs {len(M.webs)}, {time.time()-t0:.0f}s", flush=True)
    cases, fem = build_load_cases(M); results = {}
    for nm, ci, fs, gs in CASES:
        if which and nm not in which: continue
        c = cases[ci]; F = case_loads(M, c, fs, gs, True)
        res, sumRF, dt = run_case(M, nm.replace("+", "_"), F, tag)
        sm = summarize(M, res); sm["sumRF"] = [round(float(v), 1) for v in sumRF]; sm["applied_Fz"] = round(sum(v[2] for v in F.values()), 1); sm["t_s"] = round(dt)
        results[nm] = sm; print(nm, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in sm.items()}, flush=True)
    meta = dict(hw=hw, cfg={k: v for k, v in CFG.items()}, nodes=len(M.xy), tris=len(M.tri))
    json.dump(dict(meta=meta, results=results), open(os.path.join(OUT, f"wellfe_{tag}.json"), "w"), indent=1, default=str)
    return results

if __name__ == "__main__":
    hw = float(sys.argv[1])*1e-3 if len(sys.argv) > 1 else 3e-3; tag = sys.argv[2] if len(sys.argv) > 2 else f"hw{int(hw*1e3*10)}"
    which = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    main(hw, tag, which)
