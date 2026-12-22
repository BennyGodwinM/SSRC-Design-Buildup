"""CalculiX shell model of the exposed Rev E delta-wing panel: upper/lower CFRP skins (membrane-equivalent orthotropic S4), spar-cap bands,
front/rear spar webs, ribs, separate elevon with 3 hinge ties + servo spring, lumped foam/hardware masses. Static (ultimate), modal.
python3 -m wingstruct.fem"""
import os, re, json, subprocess, numpy as np
from .geometry import WingGeom, HERE
from .laminate import Laminate
G0 = 9.80665

class WingFEM:
    def __init__(self, g=None, sk_angles=None, scale_skin=1.0, nx_refine=1):
        self.g = g or WingGeom(); self.ws = self.g.ws; ws = self.ws; m = ws["materials"]["cfrp_ud"]; lay = ws["layup"]
        self.lam = dict(skin=Laminate(m, lay["skin"], "skin"), cap=Laminate(m, lay["skin"]+lay["skin_cap_extra"], "cap"), patch=Laminate(m, lay["skin"]+lay.get("patch_extra", lay["skin_cap_extra"]), "patch"), web_r=Laminate(m, lay["web_rear"], "web_r"), web_p=Laminate(m, lay["web_pivot"], "web_p"),
                        web=Laminate(m, lay["web"], "web"), rib=Laminate(m, lay["rib"], "rib"), elev=Laminate(m, lay["elevon_skin"], "elev"), elev_rib=Laminate(m, lay["elev_rib"], "elev_rib"))
        self.build()
    # ---------------------------------------------------------------- mesh
    def pv(self, j):
        g = self.g; ys = self.ys
        return self.in_ev[j] and self.in_ev[j+1] and not (g.slot and abs(ys[j]-g.slot[0]) < 1e-6 and abs(ys[j+1]-g.slot[1]) < 1e-6)
    def build(self):
        g = self.g; ys = g.span_stations(); xis = g.xi_stations(); self.ys, self.xis = ys, xis; nx, ny = len(xis), len(ys)
        self.i_f = xis.index(g.xi_f) if g.xi_f in xis else int(np.argmin(np.abs(np.array(xis)-g.xi_f))); self.i_h = int(np.argmin(np.abs(np.array(xis)-g.xi_h))); self.i_s = int(np.argmin(np.abs(np.array(xis)-g.xi_s)))
        self.in_ev = [(g.y_e1-1e-9 <= y <= g.y_e2+1e-9) and not (g.slot and g.slot[0]+1e-6 < y < g.slot[1]-1e-6) for y in ys]
        self.nodes = {}; self.nid = 0; self.xyz = {}
        def mk(key, p):
            self.nid += 1; self.nodes[key] = self.nid; self.xyz[self.nid] = p; return self.nid
        for j, y in enumerate(ys):
            for i, xi in enumerate(xis):
                x, yy = g.pt(y, xi); th = g.th(y, xi); zo = g.zoff(y, xi) if hasattr(g, 'zoff') else 0.0
                if i in (0, nx-1):
                    n = mk(("U", i, j, 0), (x, yy, 0.0)); self.nodes[("L", i, j, 0)] = n
                else:
                    mk(("U", i, j, 0), (x, yy, th/2+zo)); mk(("L", i, j, 0), (x, yy, -th/2+zo))
                if self.in_ev[j] and i >= self.i_s:
                    if i == nx-1:
                        n = mk(("U", i, j, 1), (x, yy, 0.0)); self.nodes[("L", i, j, 1)] = n
                    else:
                        mk(("U", i, j, 1), (x, yy, th/2)); mk(("L", i, j, 1), (x, yy, -th/2))
        N = lambda s, i, j, e: self.nodes[(s, i, j, e)]
        self.N = N; self.el = {k: [] for k in ("skin_u", "skin_l", "cap_u", "cap_l", "patch_u", "patch_l", "spar_f", "spar_r", "spar_p", "rib", "elev_u", "elev_l", "elev_rib")}
        self.cells = []   # (nodesU, nodesL, plan area, elevon flag, xi_c, y_c)
        eid = 0; self.eid_info = {}
        def add(kind, nodes, **kw):
            nonlocal eid; eid += 1; self.el[kind].append((eid, nodes)); self.eid_info[eid] = dict(kind=kind, **kw); return eid
        for j in range(ny-1):
            ev = self.in_ev[j] and self.in_ev[j+1] and not (g.slot and abs(ys[j]-g.slot[0]) < 1e-6 and abs(ys[j+1]-g.slot[1]) < 1e-6)
            for i in range(nx-1):
                e = 1 if (ev and i >= self.i_s) else 0
                cap = i in (self.i_f-1, self.i_f, self.i_h-1) and e == 0 and False
                pp_ = self.ws["structure"]["tipfin"].get("patch", dict(y0=0.19, y1=0.25)); fp = g.slot and pp_["y0"] <= 0.5*(ys[j]+ys[j+1]) <= pp_["y1"] and pp_.get("xi0", 0.10) <= xis[i] and xis[i+1] <= pp_.get("xi1", 0.62)+1e-9 and e == 0      # tip-fin root patch: skin + 4 extra 0-deg plies
                capc = ((i in (self.i_f-1, self.i_f) or i in (self.i_s-1, self.i_s)) and e == 0)
                cu = [N("U", i, j, e), N("U", i+1, j, e), N("U", i+1, j+1, e), N("U", i, j+1, e)]; cl = [N("L", i, j, e), N("L", i, j+1, e), N("L", i+1, j+1, e), N("L", i+1, j, e)]
                kk = ("elev" if e else ("patch" if fp else ("cap" if capc else "skin")))
                add(f"{kk}_u" if kk != "elev" else "elev_u", cu, region=kk); add(f"{kk}_l" if kk != "elev" else "elev_l", cl, region=kk)
                P = np.array([g.pt(ys[j], xis[i]), g.pt(ys[j], xis[i+1]), g.pt(ys[j+1], xis[i+1]), g.pt(ys[j+1], xis[i])])
                A = 0.5*abs(np.dot(P[:, 0], np.roll(P[:, 1], -1))-np.dot(P[:, 1], np.roll(P[:, 0], -1)))
                self.cells.append((cu, cl, A, e, 0.5*(xis[i]+xis[i+1]), 0.5*(ys[j]+ys[j+1]), i, j))
        for j in range(ny-1):
            for ii, kind in ((self.i_f, "spar_f"), (self.i_s, "spar_r")):
                add(kind, [N("L", ii, j, 0), N("L", ii, j+1, 0), N("U", ii, j+1, 0), N("U", ii, j, 0)])
            if self.pv(j):   # pivot beam (bearing support web) at 75 % chord, inside the slot
                add("spar_p", [N("L", self.i_h, j, 0), N("L", self.i_h, j+1, 0), N("U", self.i_h, j+1, 0), N("U", self.i_h, j, 0)])
        self.rib_j = [int(np.argmin(np.abs(np.array(ys)-y))) for y in g.rib_stations()]
        for j in self.rib_j:
            full = j in (0, ny-1)
            i0, i1 = (0, nx-1) if full else (self.i_f, self.i_s)
            for i in range(i0, i1):
                if full and self.in_ev[j] and i >= self.i_h: ee = 1 if False else 0
                add("rib", [N("L", i, j, 0), N("L", i+1, j, 0), N("U", i+1, j, 0), N("U", i, j, 0)], j=j)
            if (not full) and j in [int(np.argmin(np.abs(np.array(ys)-yy))) for yy in g.y_hinge]:      # bearing-support rib across the slot (62-75 % c)
                for i in range(self.i_s, self.i_h): add("rib", [N("L", i, j, 0), N("L", i+1, j, 0), N("U", i+1, j, 0), N("U", i, j, 0)], j=j)
        # elevon: nose rib (closes elevon at hinge line) + elevon ribs at hinge stations and ends
        je = [j for j in range(ny) if self.in_ev[j]]
        for j in range(ny-1):
            if self.pv(j):
                add("elev_rib", [N("L", self.i_s, j, 1), N("L", self.i_s, j+1, 1), N("U", self.i_s, j+1, 1), N("U", self.i_s, j, 1)])
        yh = self.g.y_hinge; self.hinge_j = [int(np.argmin(np.abs(np.array(ys)-y))) for y in yh]
        ends = [j for j in je if not (j > 0 and self.pv(j-1)) or not (j < ny-1 and self.pv(j))]
        for j in sorted(set(ends+self.hinge_j)):
            for i in range(self.i_s, nx-1):
                add("elev_rib", [N("L", i, j, 1), N("L", i+1, j, 1), N("U", i+1, j, 1), N("U", i, j, 1)])
    # ---------------------------------------------------------------- loads
    def pressure_forces(self, cp):
        """Nodal z-forces [N] for chordwise shape (cp) and per-unit-area scale; returns dict node->fz (limit, normalised to F_target by caller)."""
        from .loads import shape_mix, spanwise_loading
        F = {}; g = self.g
        for cu, cl, A, e, xic, yc, i, j in self.cells:
            lam = float(spanwise_loading(g, np.array([yc]))[0]); p = lam*float(shape_mix(np.array([xic]), cp)[0])/g.chord(yc)
            f = p*A
            for n in cu+cl: F[n] = F.get(n, 0.0)+f/8.0
        return F
    def elevon_forces(self, p_el):
        F = {}
        for cu, cl, A, e, xic, yc, i, j in self.cells:
            if e:
                for n in cu+cl: F[n] = F.get(n, 0.0)+p_el*A/8.0
        return F
    # ---------------------------------------------------------------- masses
    def masses(self):
        g = self.g; ws = self.ws; ro_f = ws["materials"]["foam"]["rho"]; anc = 0.10   # kg/m2 adhesive+paint+surface (ASSUMED)
        mn = {}; tot = dict(skin=0.0, cap=0.0, patch=0.0, web=0.0, web_r=0.0, web_p=0.0, rib=0.0, elev=0.0, elev_rib=0.0, foam=0.0, anc=0.0)
        L = self.lam
        for cu, cl, A, e, xic, yc, i, j in self.cells:
            th = np.mean([self.xyz[n][2] for n in cu])*2; th = max(th, 0.0)
            # true surface area ~ plan area; skin pair areal mass
            kind = self.eid_info  # unused
        for kind, key in (("skin_u", "skin"), ("skin_l", "skin"), ("cap_u", "cap"), ("cap_l", "cap"), ("patch_u", "patch"), ("patch_l", "patch"), ("elev_u", "elev"), ("elev_l", "elev")):
            for eid, nn in self.el[kind]:
                A = self.quad_area(nn); m = A*L[key].rho_area; tot[key] += m
                for n in nn: mn[n] = mn.get(n, 0)+m/4
        for kind, key in (("spar_f", "web"), ("spar_r", "web_r"), ("spar_p", "web_p"), ("rib", "rib"), ("elev_rib", "elev_rib")):
            for eid, nn in self.el[kind]:
                A = self.quad_area(nn); m = A*L[key].rho_area; tot[key] += m
                for n in nn: mn[n] = mn.get(n, 0)+m/4
        for cu, cl, A, e, xic, yc, i, j in self.cells:    # foam core + ancillary, split to U/L nodes
            h = np.mean([self.xyz[n][2]-self.xyz[cl[k]][2] for k, n in enumerate(cu)])
            mf = A*h*0.55*ro_f   # 0.55: foam fills ~55 % of the box volume after spar/rib cut-outs, bonding gaps and engine/servo pockets (ASSUMED)
            ma = A*2*anc*0.5; tot["foam"] += mf; tot["anc"] += ma
            for n in cu+cl: mn[n] = mn.get(n, 0)+(mf+ma)/8
        self.mass_breakdown = {k: float(v) for k, v in tot.items()}; self.node_mass = mn
        return self.mass_breakdown
    def quad_area(self, nn):
        p = np.array([self.xyz[n] for n in nn]); return 0.5*(np.linalg.norm(np.cross(p[2]-p[0], p[3]-p[1])))
    # ---------------------------------------------------------------- deck
    def write(self, path, cloads=None, mode="static", extra_mass=None, fix_root=True, nfreq=10, buckle=False, wing_rigid=False):
        g = self.g; ws = self.ws; L = self.lam; out = ["*NODE"]
        out += [f"{n}, {p[0]:.6f}, {p[1]:.6f}, {p[2]:.6f}" for n, p in sorted(self.xyz.items())]
        for kind, nodes in self.el.items():
            if not nodes: continue
            q = [(e, nn) for e, nn in nodes if len(set(nn)) == 4]; t3 = [(e, list(dict.fromkeys(nn))) for e, nn in nodes if len(set(nn)) == 3]
            if q: out += [f"*ELEMENT, TYPE=S4, ELSET={kind.upper()}"]+[f"{eid}, "+", ".join(str(n) for n in nn) for eid, nn in q]
            if t3: out += [f"*ELEMENT, TYPE=S3, ELSET={kind.upper()}"]+[f"{eid}, "+", ".join(str(n) for n in nn) for eid, nn in t3]
        sec = dict(SKIN_U="skin", SKIN_L="skin", CAP_U="cap", CAP_L="cap", PATCH_U="patch", PATCH_L="patch", SPAR_F="web", SPAR_R="web_r", SPAR_P="web_p", RIB="rib", ELEV_U="elev", ELEV_L="elev", ELEV_RIB="elev_rib")
        ori = dict(SKIN_U="OSK", SKIN_L="OSK", CAP_U="OSK", CAP_L="OSK", PATCH_U="OSK", PATCH_L="OSK", ELEV_U="OSK", ELEV_L="OSK", SPAR_F="OWB", SPAR_R="OWB", SPAR_P="OWB", RIB="ORB", ELEV_RIB="ORB")
        out += ["*ORIENTATION, NAME=OSK, SYSTEM=RECTANGULAR", "0,1,0, 1,0,0", "*ORIENTATION, NAME=OWB, SYSTEM=RECTANGULAR", "0,1,0, 0,0,1", "*ORIENTATION, NAME=ORB, SYSTEM=RECTANGULAR", "1,0,0, 0,0,1"]
        for key, lam in L.items():
            out += [f"*MATERIAL, NAME=M_{key.upper()}", "*ELASTIC, TYPE=ENGINEERING CONSTANTS", f"{lam.E1:.5e},{lam.E2:.5e},{lam.E2:.5e},{lam.nu12:.4f},{lam.nu12:.4f},{lam.nu12:.4f},{lam.G12:.5e},{lam.G12:.5e},", f"{lam.G12:.5e}", "*DENSITY", f"{lam.m['rho']:.1f}"]
        for k, mkey in sec.items():
            if self.el[k.lower()]: out += [f"*SHELL SECTION, ELSET={k}, MATERIAL=M_{mkey.upper()}, ORIENTATION={ori[k]}", f"{L[mkey].t:.6e}"]
        # lumped masses (foam + ancillary + hardware)
        mm = dict(self.node_mass)
        for n, m in (extra_mass or {}).items(): mm[n] = mm.get(n, 0)+m
        out += ["*ELEMENT, TYPE=MASS, ELSET=LUMPS"]; eid0 = 100000
        for k, (n, m) in enumerate(sorted(mm.items())): out.append(f"{eid0+k}, {n}")
        # one mass element per node needs its own value: group by writing individual elsets
        out = [l for l in out if l not in ("*ELEMENT, TYPE=MASS, ELSET=LUMPS",)]
        out = [l for l in out if not re.match(r"^\d+, \d+$", l) or int(l.split(",")[0]) < eid0]
        for k, (n, m) in enumerate(sorted(mm.items())):
            out += [f"*ELEMENT, TYPE=MASS, ELSET=MS{k}", f"{eid0+k}, {n}", f"*MASS, ELSET=MS{k}", f"{m:.6e}"]
        # root clamp
        root = sorted({self.N(s, i, 0, 0) for i in range(len(self.xis)) for s in ("U", "L")}); self.root_nodes = root
        out += ["*NSET, NSET=ROOT"]+[", ".join(map(str, root[i:i+10])) for i in range(0, len(root), 10)]
        if fix_root: out += ["*BOUNDARY", "ROOT, 1, 6"]
        if wing_rigid:        # elevon-only analysis: wing frozen (hinge line + servo reaction rigid), elevon loaded alone
            wn = sorted({v for k, v in self.nodes.items() if k[3] == 0}); out += ["*NSET, NSET=WINGALL"]+[", ".join(map(str, wn[i:i+10])) for i in range(0, len(wn), 10)]+["*BOUNDARY", "WINGALL, 1, 6"]
            wn_h = {self.N("L", self.i_h, j, 0) for j in range(len(self.ys)) if self.in_ev[j]}
            out = [l for l in out]                                  # (wing nodes fixed, hinge ties replaced by direct supports on the elevon nose line)
            hw = sorted(self.N("L", self.i_h, j, 1) for j in range(len(self.ys)) if self.in_ev[j]); out += ["*NSET, NSET=HLINE"]+[", ".join(map(str, hw[i:i+10])) for i in range(0, len(hw), 10)]
            jmid = self.hinge_j[len(self.hinge_j)//2]; out += ["*BOUNDARY", "HLINE, 1, 1", "HLINE, 3, 3", f"{self.N('L', self.i_h, jmid, 1)}, 2, 2"]
        # hinge ties and servo
        ev0 = None; eq = []; self.hinge_pairs = []
        self.hinge_ties = []; ih = self.i_h; spr = []; self.servo_list = []
        ysa = np.array(self.ys)
        for (pa, pb) in g.panels:
            js = [j for j in range(len(self.ys)) if self.in_ev[j] and pa-1e-9 <= self.ys[j] <= pb+1e-9 and j > 0]
            hj_p = [self.hinge_j[k] for k in range(len(self.hinge_j)) if pa-1e-9 <= self.ys[self.hinge_j[k]] <= pb+1e-9]
            jmid = hj_p[int(np.argmin([abs(self.ys[h]-0.5*(pa+pb)) for h in hj_p]))]      # y-tie and servo at the bearing nearest the panel centre
            for j in js:       # continuous pivot line along each panel: avoids point-tie singularities
                wn = self.N("L", ih, j, 0); en = self.N("L", ih, j, 1)
                if j in self.hinge_j: self.hinge_pairs.append((wn, en))
                self.hinge_ties.append((wn, en))
                for d in ((1, 2, 3) if j == jmid else (1, 3)): eq += ["2", f"{wn},{d},1.0,{en},{d},-1.0"]
            jlo = max(j for j in js if j <= jmid-1) if any(j <= jmid-1 for j in js) else jmid
            pw = [self.N("L", ih, j, 0) for j in (jmid-1, jmid, jmid+1) if j in js]
            pe = [self.N("L", ih+2, j, 1) for j in (jmid-1, jmid, jmid+1) if j in js]
            xh = np.mean([self.xyz[n][0] for n in pe]); xs = self.xyz[self.N("L", ih, jmid, 0)][0]; arm = abs(xh-xs)
            k = getattr(self, 'servo_scale', 1.0)*ws["structure"]["elevon"]["servo_k_rot_Nm_per_rad"]/max(arm, 1e-3)**2
            self.servo_list.append(dict(n_w=pw[0], n_e=pe[0], arm=arm, k=k, pad_nodes=len(pe)))
            n0 = len(spr); spr += [(str(900000+n0+q), a_, b_, k/len(pe)) for q, (a_, b_) in enumerate(zip(pw, pe))]
        if not wing_rigid: out += ["*EQUATION"]+eq
        self.servo = self.servo_list[0]
        out += ["*ELEMENT, TYPE=SPRING2, ELSET=SERVO"]+[f"{i}, {a_}, {b_}" for i, a_, b_, kk in spr]+["*SPRING, ELSET=SERVO", "3,3", f"{spr[0][3]:.4e}"]
        tipn = self.N("U", self.xis.index(0.6) if 0.6 in self.xis else len(self.xis)//2, len(self.ys)-1, 0)
        evn = self.N("U", len(self.xis)-2, self.hinge_j[1], 1)
        out += [f"*NSET, NSET=TIPN", str(tipn), "*NSET, NSET=EVN", str(evn), "*NSET, NSET=ALLN, GENERATE", f"1,{self.nid}"]
        if mode == "static":
            out += ["*STEP", "*STATIC", "*CLOAD"]
            for n, f in (cloads or {}).items():
                for d in (1, 2, 3):
                    if abs(f[d-1]) > 1e-12: out.append(f"{n}, {d}, {f[d-1]:.6e}")
            out += (["*NODE PRINT, NSET=HLINE", "RF"] if wing_rigid else []) + ["*NODE PRINT, NSET=ROOT", "RF", "*NODE PRINT, NSET=TIPN", "U", "*NODE PRINT, NSET=EVN", "U", "*NODE PRINT, NSET=ALLN", "U",
                    "*EL PRINT, ELSET=SKIN_U", "S", "*EL PRINT, ELSET=SKIN_L", "S", "*EL PRINT, ELSET=CAP_U", "S", "*EL PRINT, ELSET=CAP_L", "S", "*EL PRINT, ELSET=PATCH_U", "S", "*EL PRINT, ELSET=PATCH_L", "S", "*EL PRINT, ELSET=SPAR_F", "S", "*EL PRINT, ELSET=SPAR_R", "S", "*EL PRINT, ELSET=SPAR_P", "S", "*EL PRINT, ELSET=RIB", "S",
                    "*EL PRINT, ELSET=ELEV_U", "S", "*EL PRINT, ELSET=ELEV_L", "S", "*EL PRINT, ELSET=ELEV_RIB", "S", "*NODE FILE", "U", "*END STEP"]
        else:
            out += ["*NSET, NSET=ALLN, GENERATE", f"1,{self.nid}", "*STEP", "*FREQUENCY, STORAGE=YES", f"{nfreq}", "*NODE PRINT, NSET=ALLN", "U", "*END STEP"]
        open(path, "w").write("\n".join(out)+"\n"); return path
    def fin_nodes(self):
        g = self.g; ys = self.ys; tf = self.ws["structure"]["tipfin"]; out = {}
        for yy in g.slot:
            j = int(np.argmin(np.abs(np.array(ys)-yy)))
            out[yy] = [self.N(sd, i, j, 0) for i in range(len(self.xis)) if tf["xi_lo"]-1e-9 <= self.xis[i] <= tf["xi_hi"]+1e-9 and 0 < i for sd in ("U", "L")]
        return out
    def fin_masses(self):
        tf = self.ws["structure"]["tipfin"]; fn = self.fin_nodes(); ns = [n for v in fn.values() for n in v]; m = tf["up"]["mass_kg"]+tf["down"]["mass_kg"]+tf["wing_doubler_kg"]
        return {n: m/len(ns) for n in ns}
    def fin_loads(self, sign=1.0):
        """Statically equivalent nodal forces of the up+down tip-fin ultimate loads (one wing), distributed on the slot-edge nodes (double rib).
        Mx is carried as a +-z couple between the two slot edges (arm = slot width); Fy,Fx,Fz uniform; My as +-z couple over x; Mz as +-y couple over x."""
        tf = self.ws["structure"]["tipfin"]; g = self.g
        F = np.array(tf["up"]["F"])+np.array(tf["down"]["F"]); M = np.array(tf["up"]["M"])+np.array(tf["down"]["M"]); F, M = sign*F, sign*M
        fn = self.fin_nodes(); allnodes = [nn for ns in fn.values() for nn in ns]; n = len(allnodes)
        ref = np.array([tf["x_ref_m"]+(g.x0-tf.get("x_wing_ref_m", g.x0)), tf["y_m"], 0.0]); A = np.zeros((6, 3*n))   # fin load reference moves with the wing LE (tip fins move with the wing, Rev E.6/F)
        for k, nn in enumerate(allnodes):
            r = np.array(self.xyz[nn])-ref
            for d in range(3): A[d, 3*k+d] = 1.0
            # moment = r x f
            A[3, 3*k+1] = -r[2]; A[3, 3*k+2] = r[1]; A[4, 3*k+0] = r[2]; A[4, 3*k+2] = -r[0]; A[5, 3*k+0] = -r[1]; A[5, 3*k+1] = r[0]
        f = np.linalg.lstsq(A, np.r_[F, M], rcond=None)[0]       # minimum-norm statically equivalent set
        return {nn: [float(f[3*k]), float(f[3*k+1]), float(f[3*k+2])] for k, nn in enumerate(allnodes)}
    # ---------------------------------------------------------------- run / parse
    def run(self, path):
        base = os.path.splitext(path)[0]; r = subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=1200)
        return r.stdout[-500:] if not os.path.exists(base+".dat") else ""
    def parse_static(self, datpath):
        txt = open(datpath).read(); res = dict(RF={}, U={}, S={})
        for blk in re.split(r"\n\s*\n\s*(?=\w)", txt):
            pass
        cur = None
        for line in txt.splitlines():
            m = re.match(r"\s*(forces|displacements|stresses).*for set (\w+)", line)
            if m: cur = (m.group(1), m.group(2)); continue
            if not line.strip(): continue
            if cur is None: continue
            t = line.split()
            try:
                if cur[0] == "forces": res["RF"][int(t[0])] = [float(x) for x in t[1:4]]
                elif cur[0] == "displacements": res["U"].setdefault(cur[1], {})[int(t[0])] = [float(x) for x in t[1:4]]
                elif cur[0] == "stresses": res["S"].setdefault(int(t[0]), []).append([float(x) for x in t[2:8]])
            except ValueError: pass
        return res
    def elem_frame(self, eid, kind):
        nn = dict(self.el_nodes)[eid]; p = np.array([self.xyz[n] for n in nn]); n = np.cross(p[2]-p[0], p[3]-p[1]); n /= np.linalg.norm(n)
        ref = np.array([1.0, 0, 0]) if kind in ("rib", "elev_rib") else np.array([0, 1.0, 0])
        e1 = ref-np.dot(ref, n)*n; e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1); return np.array([e1, e2, n])
    def post_fi(self, S):
        self.el_nodes = [(eid, nn) for k in self.el for eid, nn in self.el[k]]
        key = dict(skin_u="skin", skin_l="skin", cap_u="cap", cap_l="cap", patch_u="patch", patch_l="patch", spar_f="web", spar_r="web_r", spar_p="web_p", rib="rib", elev_u="elev", elev_l="elev", elev_rib="elev_rib")
        out = {}; worst = {}; sing = set()
        for a, b in self.hinge_ties: sing.update((a, b))
        sing.update([self.servo["n_w"], self.servo["n_e"]]); self.n_excl = 0
        for eid, rows in S.items():
            kind = self.eid_info[eid]["kind"]; nn = dict(self.el_nodes)[eid]
            if kind.endswith("rib") or kind.startswith("spar"):
                zs = [self.xyz[n][2] for n in nn]; hgt = max(zs)-min(zs)
                if hgt < 0.003: self.n_excl += 1; continue              # sliver web (foam-filled / bond-line governed): excluded, see report
            if any(n in sing for n in nn) and False: self.n_excl += 1; continue   # hinge/horn tie singularity: covered by hinge/horn hand checks
            yc = np.mean([self.xyz[n][1] for n in nn]); xc = np.mean([self.xyz[n][0] for n in nn])
            if kind.startswith(("skin", "cap", "patch")) and self.g.th(yc, min(max((xc-self.g.xle(yc))/self.g.chord(yc), 0.0), 1.0)) < 0.0015: self.n_excl += 1; continue   # LE/TE sliver skin elements thinner than the 1.5 mm skin itself (sub-mm local depth, unphysical)
            if getattr(self, "fin_excl", False) and abs(yc-self.ws["structure"]["tipfin"]["y_m"]) < 0.03: self.n_excl += 1; continue   # fin load-introduction zone: needs a local fitting (see report)
            lam = self.lam[key[kind]]; Fr = self.elem_frame(eid, kind); fi_max = 0.0; sx = []
            for r in rows:
                sxx, syy, szz, sxy, sxz, syz = r; sig = np.array([[sxx, sxy, sxz], [sxy, syy, syz], [sxz, syz, szz]]); loc = Fr@sig@Fr.T
                s1, s2, t12 = loc[0, 0], loc[1, 1], loc[0, 1]; fi, _ = lam.ply_fi([s1, s2, t12]); fi_max = max(fi_max, fi); sx.append((s1, s2, t12))
            out[eid] = fi_max; self.last_fi = out; w = worst.setdefault(kind, [0, None, [0, 0, 0]]); a = np.abs(np.array(sx)).max(axis=0); w[2] = np.maximum(w[2], a).tolist()
            if fi_max > w[0]: w[0] = fi_max; w[1] = eid
        return worst
