"""CalculiX S8R composite-shell model of the Rev E fin (QI skins + tapered UD caps between 22-68 % chord + foam core), rudder locked.
Outputs: first 6 natural frequencies + mode type, static tip deflection and root-element shell stresses at the worst ultimate load.
Run from repo root: PYTHONPATH=src python3 -m fin.fea  -> fin/fea/fin.inp, fin/results/fea.json"""
import os, re, json, subprocess, numpy as np
from ssrc.reve import load_E
from ssrc.flutter import E_SKIN, NU, RHO_SKIN, RHO_CORE, E_CORE
from . import structure as S
HERE = os.path.dirname(os.path.abspath(__file__)); E_UD = S.MAT["E_ud"]

def deck(g, rows, ts, load_N, nx=12, ny=14, name="fin", d=None, f_root=1.0, cap_min_mm=0.0):
    """f_root < 1 softens the first element row (all of E, G of its skins and core) to represent an installed (compliant) root: K_theta = f_root EI_root / h_row, same factor for twist."""
    cr, ct, semi, tc, x0 = g["cr"], g["ct"], g["semi"], g["tc"], g["x_le"]; tan = np.tan(g["sweep_le"])
    capf = lambda eta: float(np.interp(eta, [r["eta"] for r in rows], [max(r["cap_mm"], cap_min_mm*(1-0.7*r["eta"])) for r in rows]))*1e-3     # 0.3 mm minimum cap
    nid = {}; nodes = []
    for j in range(2*ny+1):
        eta = j/(2*ny); ch = cr+(ct-cr)*eta; xl = x0+tan*semi*eta
        for i in range(2*nx+1):
            n = len(nodes)+1; nid[(i, j)] = n; nodes.append((n, xl+ch*i/(2*nx), 0.0, eta*semi))
    els = []; secs = []; root_el = []
    for j in range(ny):
        for i in range(nx):
            I, J = 2*i, 2*j; e = len(els)+1
            els.append((e, nid[(I, J)], nid[(I+2, J)], nid[(I+2, J+2)], nid[(I, J+2)], nid[(I+1, J)], nid[(I+2, J+1)], nid[(I+1, J+2)], nid[(I, J+1)]))
            eta = (j+0.5)/ny; xi = (i+0.5)/nx; ch = cr+(ct-cr)*eta; h = max(4*tc*ch*xi*(1-xi), 3e-3)
            cap = capf(eta) if S.X_F <= xi <= S.X_R else 0.0; hc = max(h-2*(ts+cap), 1e-3)
            secs.append((e, ts, cap, hc))
            if j == 0: root_el.append(e)
    o = ["*NODE"]+[f"{n[0]}, {n[1]:.6f}, {n[2]:.6f}, {n[3]:.6f}" for n in nodes]
    o += ["*ELEMENT, TYPE=S8R, ELSET=EALL"]+[", ".join(map(str, e)) for e in els]
    o += ["*MATERIAL, NAME=QI", "*ELASTIC", f"{E_SKIN:.4e}, {NU}", "*DENSITY", f"{RHO_SKIN}",
          "*MATERIAL, NAME=UD", "*ELASTIC, TYPE=ISO", f"{E_UD:.4e}, {NU}", "*DENSITY", f"{RHO_SKIN}",      # UD cap as isotropic at E_UD (spanwise stiffness is what matters; chordwise stiffness over-estimated, conservative for modes? no: slightly high)
          "*MATERIAL, NAME=FOAM", "*ELASTIC", f"{E_CORE:.4e}, 0.35", "*DENSITY", f"{RHO_CORE}"]
    for e, t_s, cap, hc in secs:                 # one homogenised skin material per element (QI + UD cap merged by rule of mixtures) keeps 3 layers (CalculiX nk_ limit)
        tt = t_s+cap; Ee = (E_SKIN*t_s+E_UD*cap)/tt*(f_root if (e-1)//nx == 0 else 1.0); re_ = RHO_SKIN
        o += [f"*MATERIAL, NAME=SK{e}", "*ELASTIC", f"{Ee:.4e}, {NU}", "*DENSITY", f"{re_}",
              f"*ELSET, ELSET=E{e}", str(e), f"*SHELL SECTION, ELSET=E{e}, COMPOSITE, OFFSET=0", f"{tt:.6e}, 3, SK{e}", f"{hc:.6e}, 3, FOAM", f"{tt:.6e}, 3, SK{e}"]
    root = [nid[(i, 0)] for i in range(2*nx+1)]; tip_le, tip_te = nid[(0, 2*ny)], nid[(2*nx, 2*ny)]
    o += ["*NSET, NSET=ROOT"]+[", ".join(map(str, root[i:i+8])) for i in range(0, len(root), 8)]
    o += ["*NSET, NSET=TIPLE", str(tip_le), "*NSET, NSET=TIPTE", str(tip_te), "*NSET, NSET=MIDTE", str(nid[(2*nx, ny)]),
          "*ELSET, ELSET=ROOTEL"]+[", ".join(map(str, root_el[i:i+8])) for i in range(0, len(root_el), 8)]
    o += ["*BOUNDARY", "ROOT, 1, 6"]
    p = load_N/g["area"]
    o += ["*STEP", "*STATIC", "*DLOAD", f"EALL, P, {p:.2f}", "*NODE PRINT, NSET=TIPLE", "U", "*NODE PRINT, NSET=TIPTE", "U", "*END STEP",
          "*STEP", "*FREQUENCY", "6", "*NODE PRINT, NSET=TIPLE", "U", "*NODE PRINT, NSET=TIPTE", "U", "*END STEP"]
    d = d or os.path.join(HERE, "fea"); os.makedirs(d, exist_ok=True); path = os.path.join(d, name+".inp"); open(path, "w").write("\n".join(o)+"\n"); return path

def run(path):
    base = os.path.splitext(path)[0]; r = subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=500)
    dat = base+".dat"
    if not os.path.exists(dat): return dict(error=(r.stdout+r.stderr)[-500:])
    txt = open(dat).read(); res = {}
    blk = txt.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T I C I P A T I O N")[0]
    res["freq_Hz"] = [round(float(x[3]), 1) for x in re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)]
    pieces = re.split(r"displacements \(vx,vy,vz\) for set (\w+) and time\s+(\S+)", txt); disp = []
    for k in range(1, len(pieces), 3):
        line = [ln for ln in pieces[k+2].splitlines() if ln.strip()][0].split(); disp.append((pieces[k], float(pieces[k+1]), [float(z) for z in line[1:4]]))
    res["tip_static_mm"] = [round(1e3*c, 2) for c in disp[0][2]]
    seq = disp[2:]; kinds = []
    for k in range(0, len(seq)-1, 2):
        le, te = seq[k][2], seq[k+1][2]; yl, yt = le[1], te[1]
        kinds.append("chordwise" if max(abs(yl), abs(yt)) < 0.3*max(abs(le[0]), abs(te[0]), 1e-12) else ("bending" if yl*yt > 0 else "torsion"))
    res["mode_kind"] = kinds
    m = re.search(r"stresses \(elem, integ.pt.,sxx,syy,szz,sxy,sxz,syz\) for set ROOTEL.*?\n\n(.*?)(?=\n\s*\n|\Z)", txt, re.S)
    if m:
        vals = [[float(z) for z in ln.split()] for ln in m.group(1).splitlines() if ln.strip() and ln.split()[0].isdigit()]
        if vals:
            a = np.array(vals); res["root_sxx_max_MPa"] = round(float(np.abs(a[:, 2]).max())/1e6, 1); res["root_szz_max_MPa"] = round(float(np.abs(a[:, 4]).max())/1e6, 1); res["root_stress_n_points"] = len(a)
    return res

def installed_sweep(P=None):
    """First-mode frequency vs root softness f (K_theta = f EI_root/h_row; EI_root from structure.section at the root, h_row = semi/14), clamped = 1."""
    P = P or load_E(); g = S.geometry(P); ts = P["fin_structure"]["ts_mm"]*1e-3; L = S.loads(g); w = max(L, key=lambda l: l["Fy_ult"]); rows, _ = S.design(g, ts, w["Fy_ult"], w["M_root_ult"]); out = []
    cap0 = rows[0]["cap_mm"]*1e-3; EI = S.section(g, 0.0, ts, cap0, 0)["EI"]; h_row = g["semi"]/14
    for f in (1.0, 0.3, 0.2, 0.15, 0.1, 0.05, 0.02):
        path = deck(g, rows, ts, w["Fy_ult"], name="fin_inst", f_root=f); r = run(path)
        out.append(dict(f_root=f, K_theta_Nm_rad=f*EI/h_row, f1=r["freq_Hz"][0], freq=r["freq_Hz"][:4], kinds=r["mode_kind"][:4], tip_mm=r["tip_static_mm"][1]))
    capt = []
    for cm in (0.3, 0.6, 1.0, 1.5):          # cap trade: stiffer fin box buys installed margin at root softness f = 0.2 (K ~ 1e4 N m/rad)
        mass_caps = S.mass_breakdown(g, ts, [dict(r, cap_mm=max(r["cap_mm"], cm*(1-0.7*r["eta"]))) for r in rows])["caps"]
        r1 = run(deck(g, rows, ts, w["Fy_ult"], name="fin_cap", f_root=1.0, cap_min_mm=cm)); r2 = run(deck(g, rows, ts, w["Fy_ult"], name="fin_cap", f_root=0.2, cap_min_mm=cm))
        capt.append(dict(cap_root_mm=cm, caps_mass_kg=mass_caps, f1_clamped=r1["freq_Hz"][0], f1_installed_f02=r2["freq_Hz"][0], tip_mm_installed=r2["tip_static_mm"][1]))
    json.dump(dict(root_sweep=out, cap_trade=capt), open(os.path.join(HERE, "results", "fea_installed.json"), "w"), indent=1); return out, capt

if __name__ == "__main__":
    import sys
    P = load_E(); g = S.geometry(P); ts = P["fin_structure"]["ts_mm"]*1e-3; L = S.loads(g); w = max(L, key=lambda l: l["Fy_ult"])
    rows, _ = S.design(g, ts, w["Fy_ult"], w["M_root_ult"]); path = deck(g, rows, ts, w["Fy_ult"]); r = run(path)
    r["load_N_ult"] = w["Fy_ult"]; r["case"] = w["case"]; json.dump(r, open(os.path.join(HERE, "results", "fea.json"), "w"), indent=1); print(r)
    o_, c_ = installed_sweep(P)
    for x in c_: print(x)
