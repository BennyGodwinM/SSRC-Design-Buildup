"""Solid-element sub-model of the tip-fin root fitting (Rev F.1) with displacement-transfer boundaries from the global shell FE.

Replaces the min-norm nodal load introduction of wingstruct/fem.py fin_loads as the SOURCE OF THE LOCAL MARGIN: the window y = 0.14-0.30 m, xi = 0.20-0.62 is rebuilt with C3D8I solids
(skins as orthotropic laminate-equivalent layers, Rohacell core, 8-ply double ribs at the slot edges, 7075 angles, 7075 fin root block), the fin loads are applied to the root block and the
window boundary is driven by the global shell displacements of the same load case (cut-boundary submodelling). Failure indices inside the window come from the solid; the global shell indices
inside the window are discarded.
Run: SSRC_REV=F PYTHONPATH=src:. python3 -m structlight.finfit_g [bond|bolts] [h_mm]  -> structlight/out/finfit_*.json
"""
import os, sys, json, subprocess, re, numpy as np
from scipy.interpolate import LinearNDInterpolator
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct.laminate import Laminate
from wingstruct import run_static

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
Y0, Y1 = 0.14, float(os.environ.get("FF_Y1", 0.30)); XI0, XI1 = 0.20, 0.62
CORE = (0.16, 0.27, 0.22, 0.60)   # y0, y1, xi0, xi1 of the region where the solid index replaces the global one
NB = 3                       # boundary rows excluded from FI
PLUG = os.environ.get("FF_PLUG"); PY0 = float(os.environ.get("FF_PY0", 0.14)); PY1 = float(os.environ.get("FF_PY1P", 0.265)); PX0 = float(os.environ.get("FF_PXI0", 0.34)); TAU_ALLOW = 40e6
T_OUT = 0.375e-3            # outer surface sits this far outside the global shell plane

def grid_1d(breaks, h):
    pts = [breaks[0]]
    for a, b in zip(breaks[:-1], breaks[1:]):
        n = max(1, int(round((b-a)/h))); pts += list(np.linspace(a, b, n+1)[1:])
    return np.array(pts)

class Sub:
    def __init__(self, g, ws, mode="bond", h=3e-3, rib_t=1.0e-3, ang_t=2.0e-3, nbolt=4, bolt_d=3e-3):
        self.g, self.ws, self.mode, self.h = g, ws, mode, h
        tf = ws["structure"]["tipfin"]; self.tf = tf; sl = g.slot; self.sl = sl
        m = ws["materials"]["cfrp_ud"]; lay = ws["layup"]
        self.lam = dict(skin=Laminate(m, lay["skin"], "s"), patch=Laminate(m, lay["skin"]+lay.get("patch_extra", []), "p"), rib=Laminate(m, lay["rib"], "r"), web=Laminate(m, lay["web_rear"], "w"))
        self.lam["plug"] = Laminate(m, [45,-45]+[0]*20+[-45,45], "pl"); self.t_sk = self.lam["skin"].t; self.t_pa = self.lam["patch"].t; self.rib_t, self.ang_t = rib_t, ang_t
        ys = [Y0, sl[0]-rib_t-0.0, sl[0]]; self.yb = dict(rib1=(sl[0]-rib_t, sl[0]), ang1=(sl[0], sl[0]+ang_t), blk=(sl[0]+ang_t, sl[1]-ang_t), ang2=(sl[1]-ang_t, sl[1]), rib2=(sl[1], sl[1]+rib_t))
        brk = [Y0]
        yl = grid_1d([Y0, sl[0]-rib_t], h); yr = grid_1d([sl[1]+rib_t, Y1], h)
        yin = [sl[0]-rib_t, sl[0], sl[0]+ang_t]+list(np.linspace(sl[0]+ang_t, sl[1]-ang_t, 4)[1:-1])+[sl[1]-ang_t, sl[1], sl[1]+rib_t]
        self.Y = np.array(list(yl[:-1])+yin+list(yr[1:]))
        xis = [XI0, 0.30, tf["xi_lo"], tf["xi_hi"], XI1]; xis += [x for x in (tf["patch"]["xi0"],) if x not in xis]; xis = sorted(set(round(x, 6) for x in xis))
        c = g.chord(0.22); xi_w = XI1-1.25e-3/c; xis = sorted(set(xis+[xi_w])); xis = [x for x in xis if x <= XI1]+([] if XI1 in xis else [XI1])
        self.XI = grid_1d(xis, h/c); self.XI = np.concatenate([[v for v in self.XI if v < xi_w-1e-9], [xi_w, XI1]]) if False else self.XI
        self.xi_w = xi_w
        self.nx, self.ny = len(self.XI), len(self.Y)
        self.build()
    def patch_node(self, xi, y):
        p = self.tf["patch"]; return xi >= p["xi0"]-1e-9 and p["y0"]-1e-9 <= y <= p["y1"]+1e-9
    def in_open(self, xi, y):       # skin opening for the fin (xi_lo..xi_hi, between slot edges)
        return self.tf["xi_lo"]-1e-9 <= xi <= self.tf["xi_hi"]+1e-9 and self.sl[0]-1e-9 <= y <= self.sl[1]+1e-9
    def build(self):
        g = self.g; nx, ny = self.nx, self.ny; self.nid = {}; self.xyz = {}; k = 0
        self.zl = {}
        for j, y in enumerate(self.Y):
            for i, xi in enumerate(self.XI):
                x = g.xle(y)+xi*g.chord(y); th = g.th(y, xi); o = th/2+T_OUT; t = self.t_pa if self.patch_node(xi, y) else self.t_sk
                zs = [-o, -(o-t), 0.0, o-t, o]
                for l, z in enumerate(zs):
                    k += 1; self.nid[(i, j, l)] = k; self.xyz[k] = (x, y, z)
        self.nmain = k
        # elements: (i,j,l) cell -> 8 nodes
        self.el = []   # (eid, nodes, kind, laminate/material key, centre)
        names = {"rib1": 0, "ang1": 1, "blk": 2, "ang2": 3, "rib2": 4}
        eid = 0; self.cell_kind = {}
        for j in range(ny-1):
            ym = 0.5*(self.Y[j]+self.Y[j+1]); band = None
            for nm, (a, b) in self.yb.items():
                if a-1e-9 <= ym <= b+1e-9: band = nm
            for i in range(nx-1):
                xim = 0.5*(self.XI[i]+self.XI[i+1]); inx = self.tf["xi_lo"] <= xim <= self.tf["xi_hi"]
                for l in range(4):
                    kind = None
                    if band is not None and inx:
                        kind = {"rib1": "rib", "rib2": "rib", "ang1": "angle", "ang2": "angle", "blk": "block"}[band]
                        if kind == "rib" and l in (0, 3): kind = "skin"          # skin layers continue to the slot edge
                    elif band in ("rib1", "rib2", "ang1", "ang2", "blk") and not inx:
                        kind = "skin" if l in (0, 3) else "foam"
                    else:
                        kind = "skin" if l in (0, 3) else "foam"
                    if PLUG and kind == "foam" and PY0 <= ym <= PY1 and PX0 <= xim <= self.xi_w: kind = "plug"
                    if xim > self.xi_w and l in (1, 2) and kind in ("foam",): kind = "web"       # rear spar web (10-ply, 1.25 mm) as a solid column
                    # skin layer in cells of the thickened patch
                    key = None
                    if kind == "skin":
                        key = "patch" if (self.patch_node(xim, ym)) else "skin"
                    eid += 1
                    n = [self.nid[(i, j, l)], self.nid[(i+1, j, l)], self.nid[(i+1, j+1, l)], self.nid[(i, j+1, l)], self.nid[(i, j, l+1)], self.nid[(i+1, j, l+1)], self.nid[(i+1, j+1, l+1)], self.nid[(i, j+1, l+1)]]
                    self.el.append(dict(id=eid, n=n, kind=kind, key=key, band=band, ij=(i, j, l)))
        # bolts-only mode: angle interface nodes duplicated (rib side keeps the original ids)
        self.springs = []; self.bolt_nodes = []
        if self.mode == "bolts":
            self.dup = {}; ixl = int(np.argmin(np.abs(self.XI-self.tf["xi_lo"])))
            jf = {"ang1": self.jidx(self.yb["ang1"][0]), "ang2": self.jidx(self.yb["ang2"][1])}
            def newid(key, p):
                if key not in self.dup: self.nmain += 1; self.dup[key] = self.nmain; self.xyz[self.nmain] = p
                return self.dup[key]
            for e in self.el:
                if e["kind"] not in ("angle", "block"): continue
                new = []
                for nn in e["n"]:
                    p = self.xyz[nn]; fF = abs(p[0]-self.xyz[self.nid[(ixl, 0, 0)]][0]) < 0 or False
                    onF = nn in self.frontnodes(ixl); onI = e["kind"] == "angle" and abs(p[1]-self.Y[jf[e["band"]]]) < 1e-9
                    new.append(newid((nn, onF, onI if e["kind"] == "angle" else False), p) if (onF or onI) else nn)
                e["n"] = new
            # bolt positions: nbolt per edge evenly over xi_lo..xi_hi (inner 90 %), at z = 0 plane
            tf = self.tf; nb = tf["fitting"]["n_bolts_per_edge"]; xb = np.linspace(tf["xi_lo"], tf["xi_hi"], nb+2)[1:-1]
            for edge in ("ang1", "ang2"):
                jj = self.jidx(self.yb[edge][0] if edge == "ang1" else self.yb[edge][1])
                for xbv in xb:
                    i = int(np.argmin(np.abs(self.XI-xbv))); nn = self.nid[(i, jj, 2)]
                    k1 = (nn, False, True)
                    if k1 in self.dup: self.bolt_nodes.append((edge, nn, self.dup[k1]))
    def frontnodes(self, ixl):
        return {self.nid[(ixl, j, l)] for j in range(self.ny) for l in range(5)}
    def jidx(self, y): return int(np.argmin(np.abs(self.Y-y)))
    # ---- materials
    def mats(self):
        L = self.lam; out = []; m = self.ws["materials"]; fo = m["foam"]; al = m["al7075"]
        for key in ("skin", "patch", "plug"):
            l = L[key]; nu_xy = l.nu12*l.E2/l.E1
            out += [f"*MATERIAL, NAME=M_{key.upper()}", "*ELASTIC, TYPE=ENGINEERING CONSTANTS", f"{l.E2:.5e},{l.E1:.5e},8.5e9,{nu_xy:.4f},0.3,0.3,{l.G12:.5e},4.5e9,", "4.5e9"]
        l = L["rib"]; Eq = 0.5*(l.E1+l.E2); out += ["*MATERIAL, NAME=M_RIB", "*ELASTIC", f"{Eq:.5e},0.3"]
        lw = L["web"]; out += ["*MATERIAL, NAME=M_WEB", "*ELASTIC", f"{0.5*(lw.E1+lw.E2):.5e},0.3"]
        out += ["*MATERIAL, NAME=M_FOAM", "*ELASTIC", f"{fo['E']:.4e},0.3", "*MATERIAL, NAME=M_AL", "*ELASTIC", f"{al['E']:.5e},{al['nu']}"]
        return out
    def write(self, path, ubnd, loads, kb=(1.0e8, 3.5e8)):
        out = ["*NODE"]+[f"{n},{p[0]:.7f},{p[1]:.7f},{p[2]:.7f}" for n, p in sorted(self.xyz.items())]
        groups = {}
        for e in self.el:
            if e["kind"] is None: continue
            gk = {"skin": f"SKIN_{e['key']}", "foam": "FOAM", "rib": "RIB", "angle": "ANGLE", "block": "BLOCK", "web": "WEB", "plug": "PLUG"}[e["kind"]]; groups.setdefault(gk, []).append(e)
        for gk, es in groups.items():
            out += [f"*ELEMENT, TYPE=C3D8I, ELSET={gk}"]+[f"{e['id']},"+",".join(map(str, e["n"])) for e in es]
        self.groups = {k: [e["id"] for e in v] for k, v in groups.items()}
        mm = {"SKIN_skin": "M_SKIN", "SKIN_patch": "M_PATCH", "FOAM": "M_FOAM", "RIB": "M_RIB", "ANGLE": "M_AL", "BLOCK": "M_AL", "WEB": "M_WEB", "PLUG": "M_PLUG"}
        for gk in groups: out += [f"*SOLID SECTION, ELSET={gk}, MATERIAL={mm[gk]}"]
        out += self.mats()
        if self.mode == "bolts":
            k_s, k_t = kb; eid = 900000
            for n, (edge, a, b) in enumerate(self.bolt_nodes):
                for d, k in ((1, k_s), (2, k_t), (3, k_s)):
                    eid += 1; out += [f"*ELEMENT, TYPE=SPRING2, ELSET=BS{eid}", f"{eid},{a},{b}", f"*SPRING, ELSET=BS{eid}", f"{d},{d}", f"{k:.4e}"]
        # unused nodes (void cells) must not exist: keep only referenced nodes by fixing orphan nodes
        used = set(n for e in self.el if e["kind"] for n in e["n"]) | set(n for (_, a, b) in self.bolt_nodes for n in (a, b))
        self.used = used
        out += ["*NSET, NSET=ALLN"]+[",".join(map(str, sorted(used)[i:i+10])) for i in range(0, len(used), 10)]
        out += ["*STEP", "*STATIC", "*BOUNDARY"]
        for n, u in ubnd.items():
            for d in (1, 2, 3): out.append(f"{n},{d},{d},{u[d-1]:.7e}")
        out += ["*CLOAD"]+[f"{n},{d},{f[d-1]:.6e}" for n, f in loads.items() for d in (1, 2, 3) if abs(f[d-1]) > 1e-12]
        out += ["*NODE PRINT, NSET=ALLN", "U"]
        for gk in groups: out += [f"*EL PRINT, ELSET={gk}", "S"]
        out += ["*END STEP"]
        open(path, "w").write("\n".join(out)+"\n"); return path

def parse(datpath, groups):
    U = {}; S = {}; cur = None
    for line in open(datpath):
        m = re.match(r"\s*(displacements|stresses).*for set (\w+)", line)
        if m: cur = m.group(1); continue
        if not line.strip(): continue
        t = line.split()
        try:
            if cur == "displacements" and len(t) == 4: U[int(t[0])] = [float(x) for x in t[1:4]]
            elif cur == "stresses" and len(t) == 8: S.setdefault(int(t[0]), []).append([float(x) for x in t[2:8]])
        except ValueError: pass
    return U, S

def boundary_u(sub, fem, Uglob):
    """Interpolate global shell displacements (upper/lower planes) to the window boundary nodes (linear through thickness)."""
    up, lo = [], []
    for k, n in fem.nodes.items():
        if k[0] == "U" and k[3] == 0: up.append((fem.xyz[n][0], fem.xyz[n][1], Uglob[n]))
        elif k[0] == "L" and k[3] == 0: lo.append((fem.xyz[n][0], fem.xyz[n][1], Uglob[n]))
    def mk(a): P = np.array([[p[0], p[1]] for p in a]); V = np.array([p[2] for p in a]); return LinearNDInterpolator(P, V)
    fu, fl = mk(up), mk(lo); out = {}; g = sub.g
    free = set(n for e in sub.el if e["kind"] in ("block", "angle") or (e["kind"] == "rib") for n in e["n"])
    for (i, j, l), n in sub.nid.items():
        if n not in sub.used or n in free: continue
        if i in (0, sub.nx-1) or j == 0 or (j == sub.ny-1 and Y1 < sub.g.semi-1e-6):
            x, y, z = sub.xyz[n]; th2 = g.th(y, sub.XI[i])/2
            a = fu(x, y); b = fl(x, y)
            if a is None or np.any(np.isnan(a)) or np.any(np.isnan(b)): continue
            w = (z+th2)/(2*th2) if th2 > 0 else 0.5; out[n] = list((1-w)*b+w*a)
    return out

def block_loads(sub, sign, fem):
    tf = sub.tf; g = sub.g
    F = sign*(np.array(tf["up"]["F"])+np.array(tf["down"]["F"])); M = sign*(np.array(tf["up"]["M"])+np.array(tf["down"]["M"]))
    ref = np.array([tf["x_ref_m"]+(g.x0-tf.get("x_wing_ref_m", g.x0)), tf["y_m"], 0.0])
    ns = sorted({n for e in sub.el if e["kind"] == "block" for n in e["n"]}); A = np.zeros((6, 3*len(ns)))
    for k, nn in enumerate(ns):
        r = np.array(sub.xyz[nn])-ref
        for d in range(3): A[d, 3*k+d] = 1.0
        A[3, 3*k+1] = -r[2]; A[3, 3*k+2] = r[1]; A[4, 3*k+0] = r[2]; A[4, 3*k+2] = -r[0]; A[5, 3*k+0] = -r[1]; A[5, 3*k+1] = r[0]
    f = np.linalg.lstsq(A, np.r_[F, M], rcond=None)[0]
    return {nn: [float(f[3*k]), float(f[3*k+1]), float(f[3*k+2])] for k, nn in enumerate(ns)}

def fi_elements(sub, S):
    """Failure index per solid element from the element-average stress."""
    ws = sub.ws; m = ws["materials"]; al = m["al7075"]; res = {}
    for e in sub.el:
        if e["id"] not in S or e["kind"] in (None, "foam"): continue
        i, j, l = e["ij"]
        if i < NB or i > sub.nx-2-1 or j < NB or j > sub.ny-2-(NB if Y1 < sub.g.semi-1e-6 else 0): continue      # boundary rows (prescribed-displacement artefacts) are not evaluated
        xic = 0.5*(sub.XI[i]+sub.XI[i+1]); yc = 0.5*(sub.Y[j]+sub.Y[j+1])
        if not (CORE[0] <= yc <= CORE[1] and CORE[2] <= xic <= CORE[3]): continue   # outside the core the global shell indices are used
        s = np.mean(np.array(S[e["id"]]), axis=0); sxx, syy, szz, sxy, sxz, syz = s
        if e["kind"] == "skin": fi, _ = sub.lam[e["key"]].ply_fi([syy, sxx, sxy])
        elif e["kind"] == "rib": fi, _ = sub.lam["rib"].ply_fi([sxx, szz, sxz])
        elif e["kind"] == "web": fi, _ = sub.lam["web"].ply_fi([syy, szz, syz])
        elif e["kind"] == "plug": fi = max(sub.lam["plug"].ply_fi([syy, sxx, sxy])[0], float(np.hypot(sxz, syz))/TAU_ALLOW)
        else:
            vm = np.sqrt(0.5*((sxx-syy)**2+(syy-szz)**2+(szz-sxx)**2)+3*(sxy**2+sxz**2+syz**2)); fi = vm/al["Ftu"]
        res[e["id"]] = (float(fi), e["kind"], e["key"], e["band"])
    return res

def run_case(sub, fem_global_U, sign, tag, d):
    from_dir = d; os.makedirs(d, exist_ok=True)
    ub = boundary_u(sub, sub.fem, fem_global_U); ld = block_loads(sub, sign, sub.fem)
    if os.environ.get("FF_NOLOAD"): ld = {}
    p = os.path.join(d, tag+".inp"); sub.write(p, ub, ld)
    r = subprocess.run(["ccx", "-i", tag], cwd=d, capture_output=True, text=True, timeout=1800)
    dat = os.path.join(d, tag+".dat")
    if not os.path.exists(dat): raise RuntimeError(r.stdout[-800:])
    U, S = parse(dat, sub.groups); fi = fi_elements(sub, S)
    # bolt forces
    bolts = []
    if sub.mode == "bolts":
        for edge, a, b in sub.bolt_nodes:
            du = np.array(U[a])-np.array(U[b]); bolts.append(dict(edge=edge, Fx=1.0e8*du[0], Fy=3.5e8*du[1], Fz=1.0e8*du[2]))
    return fi, bolts, U

def main(mode="bond", h=3e-3, rib_t=1.0e-3, tag=""):
    g = WingGeom(); ws = g.ws; cap = {}
    if os.environ.get("FF_Q28"):      # G.0 28 kPa envelope: up fin only, loads x28/59, optional swept-fin yaw moment (FF_SWEEP x Fy)
        tf0 = ws["structure"]["tipfin"]; k0 = 28/59
        tf0["up"]["F"] = [x*k0 for x in tf0["up"]["F"]]; tf0["up"]["M"] = [x*k0 for x in tf0["up"]["M"]]; tf0["up"]["M"][2] += float(os.environ.get("FF_SWEEP", 0))*tf0["up"]["F"][1]
        tf0["down"].update(F=[0, 0, 0], M=[0, 0, 0], mass_kg=0.0)
    if os.environ.get("FF_ARM"): tf0 = ws["structure"]["tipfin"]; tf0["up"]["M"] = [x*float(os.environ["FF_ARM"]) for x in tf0["up"]["M"]]
    if os.environ.get("FF_PYA0"): ws["structure"]["tipfin"]["patch"]["y0"] = float(os.environ["FF_PYA0"])
    if os.environ.get("FF_CAPN"): ws["layup"]["skin_cap_extra"] = [0]*int(os.environ["FF_CAPN"])
    if os.environ.get("FF_PLIES"): ws["layup"]["patch_extra"] = [0]*int(os.environ["FF_PLIES"])
    g = WingGeom(ws=ws); fem = WingFEM(g)
    orig = run_static.summarize
    def summ(fem_, r, c, g_, ult):
        o = orig(fem_, r, c, g_, ult)
        if getattr(fem_, "fin_excl", False): cap[c["name"]] = dict(U={int(n): v for n, v in fem_.U_cache.items()}, fi=dict(fem_.last_fi), kinds={e: fem_.eid_info[e]["kind"] for e in fem_.last_fi}, cen={e: np.mean([fem_.xyz[n] for n in dict(fem_.el_nodes)[e]], axis=0) for e in fem_.last_fi})
        return o
    run_static.summarize = summ; run_static.WingGeom = lambda: g
    run_static.run(fem=fem, tag="finfit_glob", verbose=False)
    if os.environ.get("FF_PY1"): ws["structure"]["tipfin"]["patch"]["y1"] = float(os.environ["FF_PY1"])
    sub = Sub(g, ws, mode=mode, h=h, rib_t=rib_t); sub.fem = fem
    # trial mesh to obtain used nodes
    out = {}
    for name, c in cap.items():
        sign = {"LC2": 1.0, "LC3": -1.0, "LC8": 1.0}[name[:3]]
        sub.write(os.path.join(OUT, "tmp.inp"), {}, {})
        fi, bolts, U = run_case(sub, c["U"], sign, f"ff_{mode}{tag}_{name[:3]}", os.path.join(HERE, "fea", f"ff_{mode}{tag}"))
        # global FI outside the window (window x/y test on element centre)
        outside = {}
        for e, v in c["fi"].items():
            x, y, z = c["cen"][e]; xi = (x-g.xle(y))/g.chord(y)
            if c["kinds"][e].startswith("elev"): continue
            if CORE[0] <= y <= CORE[1] and CORE[2] <= xi <= CORE[3]: continue
            outside[e] = v
        gl_out = max(outside.values()); gl_in = max((v for e, v in c["fi"].items() if (CORE[0] <= c["cen"][e][1] <= CORE[1] and CORE[2] <= (c["cen"][e][0]-g.xle(c["cen"][e][1]))/g.chord(c["cen"][e][1]) <= CORE[3] and not c["kinds"][e].startswith("elev"))), default=0)
        by = {}
        for e, (v, kind, key, band) in fi.items():
            kk = kind+("_"+key if key else ""); by[kk] = max(by.get(kk, 0), v)
        cen = {x["id"]: np.mean([sub.xyz[n] for n in x["n"]], axis=0) for x in sub.el}
        near = {}
        for lo_, hi_, nm_ in ((0.17, 0.19, "y.17-.19"), (0.19, 0.21, "y.19-.21")):
            v_ = [(v[0], cen[e]) for e, v in fi.items() if v[1] == "skin" and 2.13 <= cen[e][0] <= 2.23 and lo_ <= cen[e][1] < hi_]
            near[nm_] = max((q[0] for q in v_), default=None)
        print("   near x2.13-2.23 skin FI:", near, flush=True)
        top = sorted(fi.items(), key=lambda kv: -kv[1][0])[:6]
        locs = [(e, round(v[0], 3), v[1], v[3], [round(float(q), 4) for q in np.mean([sub.xyz[n] for n in next(x["n"] for x in sub.el if x["id"] == e)], axis=0)]) for e, v in top]
        out[name] = dict(FI_solid_max=max(v[0] for v in fi.values()), FI_by_kind=by, FI_near=near, FI_global_outside=gl_out, FI_global_inside=gl_in, top=locs, bolts=bolts)
        print(name, {k: out[name][k] for k in ("FI_solid_max", "FI_global_outside", "FI_global_inside")}, by, flush=True)
    json.dump(out, open(os.path.join(OUT, f"finfit_{mode}{tag}_{int(h*1e3)}mm.json"), "w"), indent=1, default=float)
    return out

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "bond"; h = float(sys.argv[2])*1e-3 if len(sys.argv) > 2 else 3e-3
    rt = float(sys.argv[3])*1e-3 if len(sys.argv) > 3 else 1.0e-3
    main(mode, h, rt, os.environ.get("FF_TAG", "")+os.environ.get("SSRC_REV", ""))
