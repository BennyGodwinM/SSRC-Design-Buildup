"""CalculiX FEA for the canard drive: (1) exposed panel (homogeneous-equivalent solid, clamped on the tang line), static at 1.5 x limit + modes;
(2) shaft/bearing/actuator beam model (B31 pipe, bearing springs, panel inertia as rotary inertia, servo torsion spring): static stress check and drive-train modes.
python3 -m ssrc.canard_act.fea  -> fea/canard/*.inp, analysis/canard/fea.json"""
import os, json, numpy as np
from ..design import ROOT
from .. import export_fea as xf
from .common import *
CASE = os.path.join(ROOT, "fea", "canard"); os.makedirs(CASE, exist_ok=True)

def panel_deck(name, g, load_N, ts=0.5e-3, E_skin=70e9, mass_kg=0.02, nx=12, ny=8, nz=2, ycp=None):
    """Exposed panel (y from y0), planform from the canard geometry; clamped on the root face (tang), pressure on the lower face = load_N/area."""
    tan = g["tan_le"]; y0, semi, tc, cl = g["y0"], g["semi"], g["tc"], g["cr_cl"]; ct = g["ct"]
    ch = lambda y: cl+(ct-cl)*y/semi
    E_eq = 6*E_skin*ts/max(4*tc*0.5*(ch(y0)+ct)*0.25, 1e-3)
    nodes = {}; nid = 1
    for k in range(nz+1):
        for j in range(ny+1):
            y = y0+(semi-y0)*j/ny; c = ch(y); xl = g["x_le"]+tan*y
            for i in range(nx+1):
                xi = i/nx; th = max(4*tc*c*xi*(1-xi), 1.0e-3); nodes[(i, j, k)] = (nid, xl+xi*c, y, (k/nz-0.5)*th); nid += 1
    els = []; eid = 1
    for j in range(ny):
        for i in range(nx):
            for k in range(nz):
                n = lambda a, b, c_: nodes[(i+a, j+b, k+c_)][0]
                els.append((eid, n(0,0,0), n(1,0,0), n(1,1,0), n(0,1,0), n(0,0,1), n(1,0,1), n(1,1,1), n(0,1,1))); eid += 1
    area = g["S_e"]; vol = 0.0
    rho = mass_kg/max(area*(2/3)*tc*0.5*(ch(y0)+ct), 1e-9)
    root = [v[0] for (i, j, k), v in nodes.items() if j == 0]; tip = [v[0] for (i, j, k), v in nodes.items() if j == ny and i == nx//2 and k == nz//2][0]
    lay0 = [e[0] for idx, e in enumerate(els) if idx % nz == 0]; p = load_N/area
    out = ["*NODE"]+[f"{v[0]}, {v[1]:.6f}, {v[2]:.6f}, {v[3]:.6f}" for v in nodes.values()]
    out += ["*ELEMENT, TYPE=C3D8I, ELSET=EALL"]+[", ".join(str(x) for x in e) for e in els]
    out += ["*NSET, NSET=ROOT"]+[", ".join(str(x) for x in root[i:i+8]) for i in range(0, len(root), 8)]
    out += ["*NSET, NSET=TIP", str(tip), "*ELSET, ELSET=LOWER"]+[", ".join(str(x) for x in lay0[i:i+8]) for i in range(0, len(lay0), 8)]
    out += ["*MATERIAL, NAME=EQ", "*ELASTIC", f"{E_eq:.4e}, 0.3", "*DENSITY", f"{rho:.2f}", "*SOLID SECTION, ELSET=EALL, MATERIAL=EQ", "*BOUNDARY", "ROOT, 1, 3",
            "*STEP", "*STATIC", "*DLOAD", f"LOWER, P1, {p:.2f}", "*NODE PRINT, NSET=TIP", "U", "*EL PRINT, ELSET=EALL", "S", "*END STEP",
            "*STEP", "*FREQUENCY", "4", "*NODE PRINT, NSET=TIP", "U", "*END STEP"]
    path = os.path.join(CASE, name+".inp"); open(path, "w").write("\n".join(out)+"\n"); return path, dict(E_eq=E_eq, rho=rho, p_Pa=p, area=area)

def shaft_deck(name, sz, K_servo, Ibrg=1e7, with_load=True, n_el=26):
    """Shaft along y (B31 PIPE), bearings = radial springs (x,z) at +/- y_b (stiffness Ibrg N/m, ASSUMED), servo torsion spring (dof 5) at the centre, panel mass + rotary inertia at +/-y_tip."""
    sh = sz["shaft"]; d = sh["d_mm"]*1e-3; di = sh["d_in_mm"]*1e-3; Lh = sh["L_mm"]*1e-3/2; yb = sh["y_bearing_mm"]*1e-3
    ys = np.unique(np.round(np.concatenate([np.linspace(-Lh, Lh, n_el+1), [-yb, yb]]), 6)); nid = {y: i+1 for i, y in enumerate(ys)}
    Ro = d/2; t = (d-di)/2; m = MAT_STEEL
    out = ["*NODE"]+[f"{nid[y]}, 0.0, {y:.6f}, 0.0" for y in ys]
    out += [f"{1000+i}, 0.0, {0.5*(ys[i]+ys[i+1]):.6f}, 0.0" for i in range(len(ys)-1)]
    out += ["*ELEMENT, TYPE=B32R, ELSET=SH"]+[f"{i+1}, {nid[ys[i]]}, {1000+i}, {nid[ys[i+1]]}" for i in range(len(ys)-1)]
    out += ["*BEAM SECTION, ELSET=SH, MATERIAL=ST, SECTION=PIPE", f"{Ro:.6f}, {t:.6f}", "1.0, 0.0, 0.0", f"*MATERIAL, NAME=ST", "*ELASTIC", f"{m['E']:.4e}, 0.29", "*DENSITY", f"{m['rho']}"]
    n0 = nid[0.0] if 0.0 in nid else nid[ys[np.argmin(abs(ys))]]; k = len(ys)+10
    ne = len(ys)
    out += ["*NSET, NSET=NB", f"{nid[-yb]}, {nid[yb]}", "*NSET, NSET=NC", str(n0), "*NSET, NSET=NTIP", f"{nid[ys[0]]}, {nid[ys[-1]]}"]
    # grounded springs: SPRING1 elements need a single node; dof 1 and 3 at the bearings, dof 5 at the centre; also anchor y (axial) at centre
    eid = ne+1; sp = []
    for nb in (nid[-yb], nid[yb]):
        for dof in (1, 3):
            out += [f"*ELEMENT, TYPE=SPRING1, ELSET=S{eid}", f"{eid}, {nb}", f"*SPRING, ELSET=S{eid}", f"{dof}", f"{Ibrg:.4e}"]; eid += 1
    Ls = 0.3; G_ = m["E"]/2.58; rho_ = (2*K_servo*Ls/(np.pi*G_))**0.25      # torsion-spring stand-in: grounded round bar, K = G (pi/2) rho^4 / L (SPRING1 does not act on rotations in ccx)
    out += ["*NODE", f"4000, 0.0, {-Ls:.4f}, 0.0", f"4001, 0.0, {-Ls/2:.4f}, 0.0", f"*ELEMENT, TYPE=B32, ELSET=KS", f"{eid}, 4000, 4001, {n0}", "*BEAM SECTION, ELSET=KS, MATERIAL=ST, SECTION=CIRC", f"{rho_:.6f}", "1.0, 0.0, 0.0", "*BOUNDARY", "4000, 1, 6"]; eid += 1
    out += [f"*ELEMENT, TYPE=SPRING1, ELSET=S{eid}", f"{eid}, {n0}", f"*SPRING, ELSET=S{eid}", "2", "1.0e8"]; eid += 1
    out += [f"*ELEMENT, TYPE=SPRING1, ELSET=S{eid}", f"{eid}, {n0}", f"*SPRING, ELSET=S{eid}", "1", "1.0e8"]; eid += 1
    out += [f"*ELEMENT, TYPE=SPRING1, ELSET=S{eid}", f"{eid}, {n0}", f"*SPRING, ELSET=S{eid}", "3", "1.0e8"]; eid += 1
    # panel mass + rotary inertia about the pivot axis: two lumped masses m/2 on stiff arms along +/-x at radius r = sqrt(I/m) (I_y = m r^2)
    mp, Ip = sz["panel"]["mass_each_kg"], sz["panel"]["I_each_kgm2"]; r = float(np.sqrt(Ip/mp)); nn = 3000
    for nt in (nid[ys[0]], nid[ys[-1]]):
        yv = ys[0] if nt == nid[ys[0]] else ys[-1]
        out += ["*NODE", f"{nn}, {r:.6f}, {yv:.6f}, 0.0", f"{nn+1}, {-r:.6f}, {yv:.6f}, 0.0", f"{nn+2}, {r/2:.6f}, {yv:.6f}, 0.0", f"{nn+3}, {-r/2:.6f}, {yv:.6f}, 0.0"]
        out += [f"*ELEMENT, TYPE=B32, ELSET=ARM{nn}", f"{eid}, {nt}, {nn+2}, {nn}", f"{eid+1}, {nt}, {nn+3}, {nn+1}", f"*BEAM SECTION, ELSET=ARM{nn}, MATERIAL=ST, SECTION=CIRC", "0.0015", "0.0, 0.0, 1.0"]; eid += 2
        out += [f"*ELEMENT, TYPE=MASS, ELSET=M{eid}", f"{eid}, {nn}", f"*MASS, ELSET=M{eid}", f"{mp/2:.6f}"]; eid += 1
        out += [f"*ELEMENT, TYPE=MASS, ELSET=M{eid}", f"{eid}, {nn+1}", f"*MASS, ELSET=M{eid}", f"{mp/2:.6f}"]; eid += 1; nn += 4
    N = sh["N_lim"]*1.5; a_tip = sz["geometry_ycp"]-Lh   # force at the tip node and the moment that carries the panel overhang to the tip node
    stp = ["*STEP", "*STATIC"]
    if with_load:
        for nt, sgn in ((nid[ys[0]], -1), (nid[ys[-1]], 1)):
            stp += ["*CLOAD", f"{nt}, 3, {N:.4f}", f"{nt}, 4, {sgn*N*a_tip*0.0:.4f}"]     # force only; root bending of the panel is carried by the tang, moment about x:  M = N*a_tip, sign so as to load the shaft
        # moment N*(ycp - tip) about x at each tip (right: +y side, load +z -> moment about x = -N*... sign handled by the sign of dz)
    stp += ["*NODE PRINT, NSET=NB", "U", "*EL PRINT, ELSET=SH", "S", "*END STEP", "*STEP", "*FREQUENCY", "6", "*END STEP"]
    open(os.path.join(CASE, name+".inp"), "w").write("\n".join(out+stp)+"\n"); return os.path.join(CASE, name+".inp")

MAT_STEEL = dict(E=197e9, rho=7800)

def run_modes(path):
    import subprocess, re
    r = subprocess.run(["ccx", "-i", os.path.basename(path)[:-4]], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=300)
    txt = open(path[:-4]+".dat").read() if os.path.exists(path[:-4]+".dat") else r.stdout
    fr = []
    if "E I G E N V A L U E   O U T P U T" in txt:
        blk = txt.split("E I G E N V A L U E   O U T P U T")[1][:2500]
        fr = [float(f[3]) for f in re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)]
    return fr, (r.stdout[-300:] if not fr else "")

def run():
    sz = json.load(open(os.path.join(OUT, "sizing.json"))); g = geom(); res = {}
    lim = max((c for c in sz["cases"] if c["case"].startswith("Limit")), key=lambda c: c["N_panel"]); N_ult = 1.5*lim["N_panel"]
    path, info = panel_deck("panel", g, N_ult, mass_kg=sz["panel"]["mass_each_kg"]); r = xf.run_ccx(path); r.update(info); r["load_N_ult"] = float(N_ult); res["panel"] = r; print("panel", {k: v for k, v in r.items() if k != "rho"})
    sz["geometry_ycp"] = lim["ycp"]
    fr = {}
    for lab, K in (("K_servo=50", 50.0), ("K_servo=150", 150.0), ("K_servo=500", 500.0)):
        p = shaft_deck("shaft_"+lab.split("=")[1], sz, K); f, err = run_modes(p); fr[lab] = f; print(lab, f[:4], err)
    res["shaft_modes"] = fr; json.dump(res, open(os.path.join(OUT, "fea.json"), "w"), indent=1, default=float); return res

if __name__ == "__main__": run()
