"""Deformable gear-pivot model (Rev G.2 rc6/rc7, x 1.74 m): 0.375 mm [45,-45,0] fuselage shell + MG-114 doubler + Ti saddle plate + Ti hat pedestal (beam) + 360-deg 7075 belt band.
Replaces the rigid-saddle patch of pivotfe.py (singular at the patch edge). Pedestal = box beam to a rigid footprint on the saddle; saddle = Ti shell sharing the skin nodes (perfect bond, no parallel-axis offset: slightly soft).
Run: SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.pivotfe2 <tag>   env PV2_SX PV2_SA PV2_DBL(plies) PV2_TS(mm) PV2_H(mm) PV2_BAND(none|al7075) PV2_BW PV2_BT PV2_FY PV2_PED=a,b,t (mm)"""
import os, sys, json, re, subprocess, math
import numpy as np
from wingstruct.laminate import Laminate
from wingstruct.geometry import load_ws
from structlight.pivotfe import grade, MET
E = os.environ.get
P = dict(R=0.0966, xp=1.74, psi0=math.radians(-23.6), L=0.24, sx=float(E("PV2_SX", 0.100)), sa=float(E("PV2_SA", 0.080)), dbl=int(E("PV2_DBL", 6)), ts=float(E("PV2_TS", 1.0))*1e-3,
         h=float(E("PV2_H", 3))*1e-3, band=E("PV2_BAND", "al7075"), bw=float(E("PV2_BW", 0.020)), bt=float(E("PV2_BT", 0.0008)), stand=0.008, ped=[float(v)*1e-3 for v in E("PV2_PED", "30,24,1.0").split(",")],
         F=(289.0, float(E("PV2_FY", 258.0)), 578.0), M=(77.0, float(E("PV2_MY", 127.0)), 0.0), tsk=0.375e-3)
FEA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fea", "pivot2"); os.makedirs(FEA, exist_ok=True)

def build(tag):
    R, xp, psi0, h = P["R"], P["xp"], P["psi0"], P["h"]
    xs = grade(xp, 0.050, h, 0.012, xp-P["L"], xp+P["L"]); nb = int(round(P["bw"]/h)); bx = np.linspace(xp-P["bw"]/2, xp+P["bw"]/2, nb+1)
    xs = np.array(sorted(set(np.round(list(xs)+list(bx)+[xp-P["sx"]/2, xp+P["sx"]/2], 7)))); xs = np.array([x for x in xs if all(abs(x-b) > 0.35*h or abs(x-b) < 1e-9 for b in bx) and all(abs(x-c) > 0.35*h or abs(x-c) < 1e-9 for c in (xp-P["sx"]/2, xp+P["sx"]/2))])
    arc = grade(0.0, 0.050, h, 0.012, -math.pi*R, math.pi*R); arc = np.array(sorted(set(np.round(list(arc)+[-P["sa"]/2, P["sa"]/2], 7)))); arc = np.array([a for a in arc if all(abs(a-c) > 0.35*h or abs(a-c) < 1e-9 for c in (-P["sa"]/2, P["sa"]/2))])
    closed = abs(arc[-1]-arc[0]-2*math.pi*R) < 1e-6; psis = psi0+arc/R
    if closed: psis = psis[:-1]; arc = arc[:-1]
    nodes = {}; xyz = {}; n = 0
    for i, x in enumerate(xs):
        for j, ps in enumerate(psis): n += 1; nodes[(i, j)] = n; xyz[n] = (x, R*math.cos(ps), R*math.sin(ps))
    nj = len(psis); sets = {"SKIN": [], "DBL": [], "DB3": [], "SAD": [], "BAND": []}; wt = float(E("PV2_TAPER", 0))*1e-3; eid = 0; el = {}
    for i in range(len(xs)-1):
        xm = 0.5*(xs[i]+xs[i+1])
        for j in range(nj):
            j2 = (j+1) % nj; am = 0.5*(arc[j]+(arc[j+1] if j+1 < nj else arc[0]+2*math.pi*R))
            c = (nodes[(i, j)], nodes[(i+1, j)], nodes[(i+1, j2)], nodes[(i, j2)]); eid += 1; el[eid] = c
            ind = abs(xm-xp) <= P["sx"]/2 and abs(am) <= P["sa"]/2
            core = abs(xm-xp) <= P["sx"]/2-wt and abs(am) <= P["sa"]/2-wt
            sets[("DBL" if core else "DB3") if ind else "SKIN"].append(eid)
            if ind: sets["SAD"].append((eid, core))
    # band on columns bx (elements between them): separate elements sharing nodes
    ibx = [i for i, x in enumerate(xs) if any(abs(x-b) < 1e-9 for b in bx)]
    if P["band"] != "none":
        for a, b in zip(ibx[:-1], ibx[1:]):
            for j in range(nj): eid += 1; el[eid] = (nodes[(a, j)], nodes[(b, j)], nodes[(b, (j+1) % nj)], nodes[(a, (j+1) % nj)]); sets["BAND"].append(eid)
    # pedestal footprint: nodes within ped a/2 (x) and b/2 (arc)
    pa, pb, pt = P["ped"]; foot = [nodes[(i, j)] for i in range(len(xs)) for j in range(nj) if abs(xs[i]-xp) <= pa/2+1e-9 and abs(arc[j]) <= pb/2+1e-9]
    n += 1; base = n; xyz[base] = (xp, R*math.cos(psi0), R*math.sin(psi0)); n += 1; rot = n; xyz[rot] = xyz[base]
    Rr = R+P["stand"]; n += 1; top = n; xyz[top] = (xp, Rr*math.cos(psi0), Rr*math.sin(psi0))
    n += 1; mid = n; xyz[mid] = (xp, (R+P["stand"]/2)*math.cos(psi0), (R+P["stand"]/2)*math.sin(psi0))
    ws = load_ws(); m = ws["materials"]["cfrp_ud"]; l0 = Laminate(m, [45, -45, 0], "sk"); ld = Laminate(m, [45, -45, 0]+[45, -45, 0, 0, -45, 45][:P["dbl"]], "dbl"); l3 = Laminate(m, [45, -45, 0]+[45, -45, 0, 0, -45, 45][:max(P["dbl"]//2, 1)], "d3")
    out = ["*NODE"]+[f"{k},{v[0]:.7f},{v[1]:.7f},{v[2]:.7f}" for k, v in sorted(xyz.items())]
    for s, ids in sets.items():
        if ids and s != "SAD": out += [f"*ELEMENT, TYPE=S4, ELSET={s}"]+[f"{e},"+",".join(map(str, el[e])) for e in ids]
    out += ["*ORIENTATION, NAME=OX, SYSTEM=RECTANGULAR", "1,0,0, 0,1,0"]
    for nm, l in (("MSK", l0), ("MDB", ld), ("MD3", l3)): out += [f"*MATERIAL, NAME={nm}", "*ELASTIC, TYPE=ENGINEERING CONSTANTS", f"{l.E1:.4e},{l.E2:.4e},{l.E2:.4e},{l.nu12:.4f},{l.nu12:.4f},{l.nu12:.4f},{l.G12:.4e},{l.G12:.4e},", f"{l.G12:.4e}"]
    out += ["*SHELL SECTION, ELSET=SKIN, MATERIAL=MSK, ORIENTATION=OX", f"{l0.t:.6e}", "*SHELL SECTION, ELSET=DBL, MATERIAL=MDB, ORIENTATION=OX", f"{ld.t:.6e}"]+(["*SHELL SECTION, ELSET=DB3, MATERIAL=MD3, ORIENTATION=OX", f"{l3.t:.6e}"] if sets["DB3"] else [])
    ti = MET["ti"]; out += ["*MATERIAL, NAME=MTI", "*ELASTIC", f"{ti['E']:.4e},{ti['nu']}", "*SHELL SECTION, ELSET=SAD, MATERIAL=MTI", f"{P['ts']:.6e}"] if False else []
    # saddle plate as an extra overlapping element set sharing nodes (separate element ids)
    sad_ids = []
    flg_ids = []
    for e, cr in sets["SAD"]:
        eid += 1; el[eid] = el[e]
        (sad_ids if (cr or not E("PV2_FLG")) else flg_ids).append(eid)
    out += ["*ELEMENT, TYPE=S4, ELSET=SADT"]+[f"{e},"+",".join(map(str, el[e])) for e in sad_ids]
    out += ["*MATERIAL, NAME=MTI", "*ELASTIC", f"{ti['E']:.4e},{ti['nu']}", "*SHELL SECTION, ELSET=SADT, MATERIAL=MTI", f"{P['ts']:.6e}"]
    if flg_ids: out += ["*ELEMENT, TYPE=S4, ELSET=SADF"]+[f"{e},"+",".join(map(str, el[e])) for e in flg_ids]+["*SHELL SECTION, ELSET=SADF, MATERIAL=MTI", f"{0.3*P['ts']:.6e}"]
    if sets["BAND"]:
        bm = MET[P["band"]]; out += ["*MATERIAL, NAME=MBD", "*ELASTIC", f"{bm['E']:.4e},{bm['nu']}", "*SHELL SECTION, ELSET=BAND, MATERIAL=MBD", f"{P['bt']:.6e}"]
    # pedestal beam top -> base ; base rigidly tied to footprint
    out += ["*NSET, NSET=FOOT"]+[", ".join(map(str, foot[i:i+10])) for i in range(0, len(foot), 10)]
    out += ["*NSET, NSET=BASEN", str(base), "*NSET, NSET=ROTN", str(rot), f"*RIGID BODY, NSET=FOOT, REF NODE={base}, ROT NODE={rot}"]
    ai, bi = pa-2*pt, pb-2*pt; Ab = pa*pb-ai*bi; I11 = (pa*pb**3-ai*bi**3)/12; I22 = (pb*pa**3-bi*ai**3)/12; Jt = 4*(pa-pt)**2*(pb-pt)**2*pt/(2*((pa-pt)+(pb-pt)))
    out += ["*ELEMENT, TYPE=B32R, ELSET=PED", f"{eid+1},{base},{mid},{top}", "*MATERIAL, NAME=MPED", "*ELASTIC", f"{ti['E']:.4e},{ti['nu']}",
            "*BEAM SECTION, ELSET=PED, MATERIAL=MPED, SECTION=BOX", f"{pa:.5f},{pb:.5f},{pt:.5f},{pt:.5f},{pt:.5f},{pt:.5f}", "0,0,1"]
    for d in (1, 2, 3): out += ["*EQUATION", "2", f"{base},{d+3},1.0,{rot},{d},-1.0"]
    end = [nodes[(0, j)] for j in range(nj)]+[nodes[(len(xs)-1, j)] for j in range(nj)]
    out += ["*NSET, NSET=ENDS"]+[", ".join(map(str, end[i:i+10])) for i in range(0, len(end), 10)]+["*BOUNDARY", "ENDS, 1, 6"]
    Fx, Fy, Fz = P["F"]; Mx, My, Mz = P["M"]
    out += ["*STEP", "*STATIC", "*CLOAD", f"{top},1,{Fx}", f"{top},2,{Fy}", f"{top},3,{Fz}", f"{top},4,{Mx}", f"{top},5,{My}", f"{top},6,{Mz}"]
    # beam end rotation dofs need the node attached to the beam only: ok (B31 has 6 dof)
    for s in ("SKIN", "DBL", "DB3", "SADT", "SADF", "BAND"):
        if s == "SADF" and not flg_ids: continue
        if s not in ("SADT", "SADF") and not sets.get(s, True): continue
        out += [f"*EL PRINT, ELSET={s}", "S"]
    out += ["*EL PRINT, ELSET=PED", "S", "*NODE PRINT, NSET=BASEN", "U", "*END STEP"]
    d = os.path.join(FEA, tag); os.makedirs(d, exist_ok=True); open(os.path.join(d, "p.inp"), "w").write("\n".join(out)+"\n")
    return d, dict(el=el, sets=dict(sets, SADT=sad_ids+flg_ids), xyz=xyz, l0=l0, ld=ld, l3=l3, xs=xs, arc=arc, nj=nj, nodes=nodes, foot=foot, ped_id=eid+1)

def run(tag):
    d, I = build(tag)
    for f in ("p.dat", "p.frd"):
        if os.path.exists(os.path.join(d, f)): os.remove(os.path.join(d, f))
    r = subprocess.run(["ccx", "-i", "p"], cwd=d, capture_output=True, text=True, timeout=3600)
    if not os.path.exists(os.path.join(d, "p.dat")): raise RuntimeError(r.stdout[-1500:])
    S = {}; cur = None
    for line in open(os.path.join(d, "p.dat")):
        mm = re.match(r"\s*(displacements|stresses).*for set (\w+)", line)
        if mm: cur = (mm.group(1), mm.group(2)); continue
        t = line.split()
        try:
            if cur and cur[0] == "stresses" and len(t) >= 8: S.setdefault(int(t[0]), []).append([float(x) for x in t[2:8]])
        except ValueError: pass
    xyz = I["xyz"]; xp, R = P["xp"], P["R"]; res = {}; footset = set(I["foot"])
    def frame(p):
        nrm = np.cross(p[1]-p[0], p[3]-p[0]); nrm /= np.linalg.norm(nrm); e1 = np.array([1.0, 0, 0]); e1 -= np.dot(e1, nrm)*nrm; e1 /= np.linalg.norm(e1); return np.array([e1, np.cross(nrm, e1), nrm])
    def fi_set(name, lam):
        out = []
        for e in I["sets"][name]:
            rows = S.get(e)
            if not rows: continue
            c = I["el"][e]; p = np.array([xyz[q] for q in c]); Fr = frame(p); f_ = 0.0
            for r_ in rows:
                s = np.array([[r_[0], r_[3], r_[4]], [r_[3], r_[1], r_[5]], [r_[4], r_[5], r_[2]]]); l = Fr@s@Fr.T; f_ = max(f_, lam.ply_fi([l[0, 0], l[1, 1], l[0, 1]])[0])
            adj = any(q in footset for q in c); out.append((f_, p.mean(axis=0), adj))
        return out
    for name, lam in (("SKIN", I["l0"]), ("DBL", I["ld"]), ("DB3", I["l3"])):
        if not I["sets"][name]: continue
        L = fi_set(name, lam)
        if L:
            allm = max(L, key=lambda t: t[0]); far = max((t for t in L if not t[2]), key=lambda t: t[0]); res[name] = dict(FI_max=allm[0], at=[round(float(v), 4) for v in allm[1]], FI_excl_footprint_ring=far[0])
    ti = MET["ti"]
    def vm(r_): s = np.array(r_); return math.sqrt(0.5*((s[0]-s[1])**2+(s[1]-s[2])**2+(s[2]-s[0])**2)+3*(s[3]**2+s[4]**2+s[5]**2))
    sv = [(max(vm(r_) for r_ in S[e]), e) for e in I["sets"]["SADT"] if e in S and not any(q in footset for q in I["el"][e])]; mx = max(sv)
    svall = max((max(vm(r_) for r_ in S[e]) for e in I["sets"]["SADT"] if e in S))
    res["saddle_Ti"] = dict(vm_MPa_all=svall/1e6, vm_MPa=mx[0]/1e6, MS_ult=ti["Ftu"]/mx[0]-1, MS_yield_on_ult=ti["Fty"]/mx[0]-1, at=[round(float(v), 4) for v in np.mean([xyz[q] for q in I["el"][mx[1]]], axis=0)])
    if I["sets"]["BAND"]:
        bm = MET[P["band"]]; b = max(max(vm(r_) for r_ in S[e]) for e in I["sets"]["BAND"] if e in S); res["band"] = dict(vm_MPa=b/1e6, MS_ult=bm["Ftu"]/b-1, MS_yield_on_ult=bm["Fty"]/b-1)
    pr = S.get(I["ped_id"]); 
    if pr: 
        p_ = max(vm(r_) for r_ in pr); res["pedestal_hat"] = dict(vm_MPa=p_/1e6, MS_ult=ti["Ftu"]/p_-1)
    res["P"] = {k: (v if not isinstance(v, (list, tuple)) else list(v)) for k, v in P.items() if k in ("sx", "sa", "dbl", "ts", "h", "band", "bt", "ped")}; res["nj"] = I["nj"]; res["nx"] = len(I["xs"]); return res

if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "t"; r = run(tag); print(json.dumps(r, indent=1, default=float))
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"pivotfe2_{tag}.json"), "w"), indent=1, default=float)
