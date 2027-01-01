"""Gear pivot at x 1.74 m on the 0.4 mm fuselage shell: external 360-degree belt band + Ti hat saddle with 8 mm pedestal (gear_d3, G.2 rc6). CalculiX S4 shell model.
Shell mid-surface radius R (CAD skin ~96.6 mm at x 1.74, REPORT_PIVOT.md), CFRP [45,-45,0] 0.375 mm, band bonded outside (rigid link at R+0.8 mm, bond-line 0.2 mm), saddle patch = rigid body.
Loads at the pedestal top (ultimate): Fz 578 N (vertical), Fx 289 N (drag), Fy side load (default 258 N outboard), My 127 N.m (pitch), Mx 77 N.m (roll).
Parametric: PV_R, PV_BAND (none|al7075|ti), PV_BW, PV_BT, PV_STAND (m), PV_PSI0 (deg, pivot below equator), PV_H (mm in refined zone).
Run: SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.pivotfe [tag]
"""
import os, sys, json, re, subprocess, math
import numpy as np
from wingstruct.laminate import Laminate
from wingstruct.geometry import load_ws
E = os.environ.get
P = dict(R=float(E("PV_R", 0.0966)), band=E("PV_BAND", "al7075"), bw=float(E("PV_BW", 0.020)), bt=float(E("PV_BT", 0.0008)), stand=float(E("PV_STAND", 0.008)),
         psi0=float(E("PV_PSI0", -23.6)), h=float(E("PV_H", 0.003)), xp=1.74, L=0.24, t_shell=0.375e-3, sx=float(E("PV_SX", 0.060)), sa=float(E("PV_SA", 0.050)),
         F=(289.0, float(E("PV_FY", 258.0)), 578.0), M=(77.0, 127.0, 0.0))   # forces Fx,Fy,Fz ; moments Mx,My,Mz about the pivot [N, N.m]
MET = {"al7075": dict(E=71.7e9, nu=0.33, Ftu=524e6, Fty=455e6), "ti": dict(E=114e9, nu=0.31, Ftu=950e6, Fty=880e6)}
FEA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fea", "pivot"); os.makedirs(FEA, exist_ok=True)

def side(w, hf, hm, length, g=1.2):
    """distances 0..length: fine hf up to w, geometric growth to hm, then even spacing to land exactly on length"""
    pts = [0.0]; x = 0.0; h = hf
    while x < length-1e-12:
        if x >= w-1e-12: h = min(h*g, hm)
        nxt = x+h
        if length-nxt < 1.5*h: nxt = length
        x = nxt; pts.append(x)
    return np.array(pts)

def grade(c, w, hfine, hmax, lo, hi):
    up = c+side(w, hfine, hmax, hi-c); dn = c-side(w, hfine, hmax, c-lo)
    return np.array(sorted(set(np.round(list(dn)+list(up), 7))))

def build(tag="base"):
    R = P["R"]; psi0 = math.radians(P["psi0"]); xs = grade(P["xp"], 0.040, P["h"], 0.012, P["xp"]-P["L"], P["xp"]+P["L"])
    # make band columns exact: x in [xp-bw/2, xp+bw/2] at spacing h
    nb = int(round(P["bw"]/P["h"])); bx = np.linspace(P["xp"]-P["bw"]/2, P["xp"]+P["bw"]/2, nb+1); xs = np.array(sorted(set(np.round(list(xs)+list(bx), 7))))
    # remove points closer than 0.4h to a band column
    keep = [x for x in xs if all(abs(x-b) > 0.35*P["h"] or abs(x-b) < 1e-9 for b in bx)]; xs = np.array(sorted(set(keep)))
    arc = grade(0.0, 0.050, P["h"], 0.012, -math.pi*R, math.pi*R)       # arc length around the pivot, +-pi R
    nth = len(arc)-1 if abs(arc[-1]-arc[0]-2*math.pi*R) < 1e-6 else len(arc)
    psis = psi0+arc/R
    # ring closure: drop the last point if it duplicates the first
    if abs(arc[-1]-arc[0]-2*math.pi*R) < 1e-6: psis = psis[:-1]
    nodes = {}; xyz = {}; n = 0
    for i, x in enumerate(xs):
        for j, ps in enumerate(psis): n += 1; nodes[(i, j)] = n; xyz[n] = (x, R*math.cos(ps), R*math.sin(ps))
    nj = len(psis); elems = []
    for i in range(len(xs)-1):
        for j in range(nj): elems.append((nodes[(i, j)], nodes[(i+1, j)], nodes[(i+1, (j+1) % nj)], nodes[(i, (j+1) % nj)], i, j))
    # band
    bnodes = {}; belems = []
    if P["band"] != "none":
        ibx = [i for i, x in enumerate(xs) if any(abs(x-b) < 1e-9 for b in bx)]
        Rb = R+0.8e-3
        for i in ibx:
            for j, ps in enumerate(psis): bnodes[(i, j)] = nodes[(i, j)]      # band shares the skin nodes (no eccentricity, parallel-axis stiffness neglected)
        for a, b in zip(ibx[:-1], ibx[1:]):
            for j in range(nj): belems.append((bnodes[(a, j)], bnodes[(b, j)], bnodes[(b, (j+1) % nj)], bnodes[(a, (j+1) % nj)]))
    # saddle patch: nodes within sx/2 in x and sa/2 in arc of the pivot
    patch = [nodes[(i, j)] for i in range(len(xs)) for j, ps in enumerate(psis) if abs(xs[i]-P["xp"]) <= P["sx"]/2+1e-9 and abs(R*(ps-psi0)) <= P["sa"]/2+1e-9]
    # reference node at pedestal top (radial standoff)
    Rr = R+P["stand"]+0.0004; n += 1; ref = n; xyz[ref] = (P["xp"], Rr*math.cos(psi0), Rr*math.sin(psi0)); n += 1; rot = n; xyz[rot] = xyz[ref]
    # laminate and material
    ws = load_ws(); m = ws["materials"]["cfrp_ud"]; lam = Laminate(m, [45, -45, 0], "sh")
    out = ["*NODE"]+[f"{k},{v[0]:.7f},{v[1]:.7f},{v[2]:.7f}" for k, v in sorted(xyz.items())]
    out += ["*ELEMENT, TYPE=S4, ELSET=SKIN"]+[f"{k+1},{e[0]},{e[1]},{e[2]},{e[3]}" for k, e in enumerate(elems)]
    base = len(elems)
    if belems: out += ["*ELEMENT, TYPE=S4, ELSET=BAND"]+[f"{base+k+1},{e[0]},{e[1]},{e[2]},{e[3]}" for k, e in enumerate(belems)]
    # orientation: axis 1 along x (fuselage axis)
    out += ["*ORIENTATION, NAME=OX, SYSTEM=RECTANGULAR", "1,0,0, 0,1,0",
            "*MATERIAL, NAME=MSK", "*ELASTIC, TYPE=ENGINEERING CONSTANTS", f"{lam.E1:.4e},{lam.E2:.4e},{lam.E2:.4e},{lam.nu12:.4f},{lam.nu12:.4f},{lam.nu12:.4f},{lam.G12:.4e},{lam.G12:.4e},", f"{lam.G12:.4e}",
            "*SHELL SECTION, ELSET=SKIN, MATERIAL=MSK, ORIENTATION=OX", f"{lam.t:.6e}"]
    if belems:
        bm = MET[P["band"]]; out += ["*MATERIAL, NAME=MBD", "*ELASTIC", f"{bm['E']:.4e},{bm['nu']}", "*SHELL SECTION, ELSET=BAND, MATERIAL=MBD", f"{P['bt']:.6e}"]
    # rigid saddle
    out += ["*NSET, NSET=PATCH"]+[", ".join(map(str, patch[i:i+10])) for i in range(0, len(patch), 10)]
    out += ["*NSET, NSET=REFN", str(ref), "*NSET, NSET=ROTN", str(rot), f"*RIGID BODY, NSET=PATCH, REF NODE={ref}, ROT NODE={rot}"]
    # ends clamped
    end = [nodes[(0, j)] for j in range(nj)]+[nodes[(len(xs)-1, j)] for j in range(nj)]
    out += ["*NSET, NSET=ENDS"]+[", ".join(map(str, end[i:i+10])) for i in range(0, len(end), 10)]+["*BOUNDARY", "ENDS, 1, 6"]
    Fx, Fy, Fz = P["F"]; Mx, My, Mz = P["M"]
    out += ["*STEP", "*STATIC", "*CLOAD", f"{ref},1,{Fx}", f"{ref},2,{Fy}", f"{ref},3,{Fz}", f"{rot},1,{Mx}", f"{rot},2,{My}", f"{rot},3,{Mz}",
            "*NODE PRINT, NSET=REFN", "U", "*NODE PRINT, NSET=ROTN", "U", "*EL PRINT, ELSET=SKIN", "S"]
    if belems: out += ["*EL PRINT, ELSET=BAND", "S"]
    out += ["*NODE FILE", "U", "*END STEP"]
    d = os.path.join(FEA, tag); os.makedirs(d, exist_ok=True); open(os.path.join(d, "p.inp"), "w").write("\n".join(out)+"\n")
    return d, dict(nx=len(xs), nth=nj, elems=len(elems), belems=len(belems), patch=len(patch), lam=lam, xyz=xyz, elem=elems, belem=belems, psis=psis, xs=xs)

def run(tag="base"):
    d, info = build(tag); r = subprocess.run(["ccx", "-i", "p"], cwd=d, capture_output=True, text=True, timeout=3600)
    if not os.path.exists(os.path.join(d, "p.dat")): raise RuntimeError(r.stdout[-1500:])
    S = {}; U = {}; cur = None
    for line in open(os.path.join(d, "p.dat")):
        mm = re.match(r"\s*(displacements|stresses).*for set (\w+)", line)
        if mm: cur = (mm.group(1), mm.group(2)); continue
        t = line.split()
        try:
            if cur and cur[0] == "stresses" and len(t) >= 8: S.setdefault((cur[1], int(t[0])), []).append([float(x) for x in t[2:8]])
            elif cur and cur[0] == "displacements" and len(t) == 4: U[int(t[0])] = [float(x) for x in t[1:4]]
        except ValueError: pass
    xyz = info["xyz"]; res = {}
    # skin FI (local axes: 1 = x axis, 2 = circumferential): elements frame from corner nodes
    lam = info["lam"]; fi_max = 0.0; at = None; fis = []
    for k, e in enumerate(info["elem"]):
        rows = S.get(("SKIN", k+1)); p = np.array([xyz[q] for q in e[:4]])
        if not rows: continue
        nrm = np.cross(p[1]-p[0], p[3]-p[0]); nrm /= np.linalg.norm(nrm); e1 = np.array([1.0, 0, 0]); e1 -= np.dot(e1, nrm)*nrm; e1 /= np.linalg.norm(e1); e2 = np.cross(nrm, e1); Fr = np.array([e1, e2, nrm]); f_ = 0.0
        for r_ in rows:
            s = np.array([[r_[0], r_[3], r_[4]], [r_[3], r_[1], r_[5]], [r_[4], r_[5], r_[2]]]); l = Fr@s@Fr.T; f_ = max(f_, lam.ply_fi([l[0, 0], l[1, 1], l[0, 1]])[0])
        fis.append((f_, p.mean(axis=0)))
    fi_max, loc = max(fis, key=lambda t: t[0]); res["skin_FI_max"] = fi_max; res["skin_FI_at_xyz"] = [round(float(v), 4) for v in loc]
    if info["belems"]:
        bm = MET[P["band"]]; sv = 0.0
        for k in range(len(info["belem"])):
            rows = S.get(("BAND", len(info["elem"])+k+1))
            if not rows: continue
            for r_ in rows:
                s = np.array(r_); vm = math.sqrt(0.5*((s[0]-s[1])**2+(s[1]-s[2])**2+(s[2]-s[0])**2)+3*(s[3]**2+s[4]**2+s[5]**2)); sv = max(sv, vm)
        res["band_vm_max_MPa"] = sv/1e6; res["band_MS_ult"] = bm["Ftu"]/sv-1; res["band_MS_yield_on_ult"] = bm["Fty"]/sv-1
    ur = U.get(max(U, key=lambda q: 0) if False else 0)
    res["pedestal_ref_disp_mm"] = None
    d_ = {k: v for k, v in U.items()}
    res.update(nodes=len(xyz), elems=info["elems"], belems=info["belems"], mesh=f"{info['nx']}x{info['nth']}")
    return res

if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "base"
    r = run(tag); print(json.dumps(r, indent=1, default=float)); json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"pivotfe_{tag}.json"), "w"), indent=1, default=float)
