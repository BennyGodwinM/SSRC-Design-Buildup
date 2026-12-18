"""Coupled CalculiX S8R shell model of ONE wing panel (clamped at the fuselage side, y = 0.09 m) carrying an up and a down fin at 70 % semispan, tied along the wing mid-plane.
Outputs: coupled modes (with / without fins), static fin-tip and wing deflection at ultimate side loads, effective root rotational stiffness of the fin pair on the wing.
PYTHONPATH=src python3 -m fin.tipwing_fea -> fin/fea/tipwing.inp, fin/results/tipwing_fea.json.  Wing skin 8 plies (1.0 mm eq. QI) from wingstruct/params_ws.json; fuselage side rigid (ASSUMED)."""
import os, re, json, subprocess, numpy as np
from ssrc.reve import load_E
from ssrc.flutter import E_SKIN, NU, RHO_SKIN, RHO_CORE, E_CORE
from . import tipfins as T, structure as S, tipfin_struct as TS, tipbase as B
HERE = os.path.dirname(os.path.abspath(__file__))
NX, NY1, NY2, NZ, I0 = 10, 6, 3, 6, 2          # chord elements, span elements inboard/outboard of the fin, fin height elements, fin root starts at chord index I0 (xi = 0.1)

def build(P, up, dn, ts_w=1.0e-3, fins=True, loadN=None, name="tipwing", d=None, soft=1.0):
    W = T.wing(P); y0, ys = 0.09, B.ETA*W["semi"]; semi = W["semi"]; tanL = np.tan(W["sweep"]); x_te = W["x_le"]+W["cr"]
    cw = lambda y: W["cr"]*(1-(1-W["taper"])*y/semi)
    ylines = np.concatenate([np.linspace(y0, ys, 2*NY1+1), np.linspace(ys, semi, 2*NY2+1)[1:]]); jf = 2*NY1
    nodes = {}; coords = []
    def addnode(key, xyz):
        coords.append(xyz); nodes[key] = len(coords); return nodes[key]
    for j, y in enumerate(ylines):
        for i in range(2*NX+1): addnode(("w", i, j), (x_te-cw(y)*(1-i/(2*NX)), y, 0.0))
    els = []; sect = []    # (id, n1..n8, thickness_skin, core_h, E_factor)
    def tri(h): return max(h, 1e-3)
    for j in range(len(ylines)//2):
        for i in range(NX):
            I, J = 2*i, 2*j; ids = [nodes[("w", I, J)], nodes[("w", I+2, J)], nodes[("w", I+2, J+2)], nodes[("w", I, J+2)], nodes[("w", I+1, J)], nodes[("w", I+2, J+1)], nodes[("w", I+1, J+2)], nodes[("w", I, J+1)]]
            xi = (i+0.5)/NX; ym = ylines[J+1]; h = 4*W_tc*cw(ym)*xi*(1-xi) if (W_tc := 0.04) else 0; els.append(("W", ids)); sect.append((ts_w, tri(h-2*ts_w)))
    finsets = []
    if fins:
        for tag, g, sgn in (("U", up, +1.0), ("D", dn, -1.0)):
            gg = g["g"]; h = gg["semi"]; cf = gg["cr"]; ct = gg["ct"]; ts = g["ts_mm"]*1e-3
            nxf = (2*NX-I0)//2; zl = np.linspace(0, h, 2*NZ+1)
            for jz in range(1, 2*NZ+1):
                for ii in range(2*nxf+1):
                    i = I0+ii; xip = ii/(2*nxf); c = cf*(1-(1-T.LAMBDA_F)*zl[jz]/h); addnode((tag, i, jz), (x_te-c*(1-xip), ylines[jf], sgn*zl[jz]))
            def nid(i, jz): return nodes[("w", i, jf)] if jz == 0 else nodes[(tag, i, jz)]
            ids_f = []
            for jz in range(NZ):
                for ii in range(nxf):
                    I, J = I0+2*ii, 2*jz
                    ids = [nid(I, J), nid(I+2, J), nid(I+2, J+2), nid(I, J+2), nid(I+1, J), nid(I+2, J+1), nid(I+1, J+2), nid(I, J+1)]
                    xi = (ii+0.5)/nxf; zm = zl[J+1]; c = cf*(1-(1-T.LAMBDA_F)*zm/h); hh = max(4*gg.get("tc", 0.045)*c*xi*(1-xi), 3e-3); cap = S.CAP_MIN*(1-0.7*zm/h) if S.X_F <= xi <= S.X_R else 0.0
                    els.append((tag, ids)); sect.append((ts+cap, tri(hh-2*(ts+cap)))); ids_f.append(len(els))
            finsets.append((tag, ids_f, sgn))
    o = ["*NODE"]+[f"{k+1}, {c[0]:.6f}, {c[1]:.6f}, {c[2]:.6f}" for k, c in enumerate(coords)]
    o += ["*ELEMENT, TYPE=S8R, ELSET=EALL"]+[f"{k+1}, "+", ".join(map(str, e[1])) for k, e in enumerate(els)]
    o += ["*MATERIAL, NAME=CF", "*ELASTIC", f"{E_SKIN:.4e}, {NU}", "*DENSITY", f"{RHO_SKIN}", "*MATERIAL, NAME=FM", "*ELASTIC", f"{E_CORE:.4e}, 0.35", "*DENSITY", f"{RHO_CORE}"]
    for k, (e, (t_, hc)) in enumerate(zip(els, sect)): o += [f"*ELSET, ELSET=E{k+1}", str(k+1), f"*SHELL SECTION, ELSET=E{k+1}, COMPOSITE, OFFSET=0", f"{t_:.6e}, 3, CF", f"{hc:.6e}, 3, FM", f"{t_:.6e}, 3, CF"]
    root = [nodes[("w", i, 0)] for i in range(2*NX+1)]
    o += ["*NSET, NSET=ROOT"]+[", ".join(map(str, root[i:i+8])) for i in range(0, len(root), 8)]
    o += ["*NSET, NSET=WMID", str(nodes[("w", NX, jf)]), "*NSET, NSET=WINB", str(nodes[("w", NX, jf-2)])]
    tipU = nodes.get(("U", 2*NX, 2*NZ)); tipD = nodes.get(("D", 2*NX, 2*NZ))
    if fins: o += ["*NSET, NSET=TIPU", str(tipU), "*NSET, NSET=TIPD", str(tipD)]
    o += ["*BOUNDARY", "ROOT, 1, 6"]
    o += ["*STEP", "*STATIC"]
    if fins and loadN:
        for (tag, ids_f, sgn), F in zip(finsets, loadN):
            nl = sorted({n for k in ids_f for n in els[k-1][1]} - {nodes[("w", i, jf)] for i in range(2*NX+1)}); o += ["*CLOAD"]+[f"{n}, 2, {F/len(nl):.5f}" for n in nl]
        o += ["*NODE PRINT, NSET=TIPU", "U", "*NODE PRINT, NSET=TIPD", "U"]
    o += ["*NODE PRINT, NSET=WMID", "U", "*NODE PRINT, NSET=WINB", "U", "*END STEP", "*STEP", "*FREQUENCY", "8", "*NODE PRINT, NSET=WMID", "U", "*END STEP"]
    d = d or os.path.join(HERE, "fea"); os.makedirs(d, exist_ok=True); path = os.path.join(d, name+".inp"); open(path, "w").write("\n".join(o)+"\n"); return path, dict(ys=float(ylines[jf]), y_inb=float(ylines[jf-2]))

def run(path):
    base = os.path.splitext(path)[0]; subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=550)
    txt = open(base+".dat").read(); res = {}
    blk = txt.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T I C I P A T I O N")[0]
    res["freq_Hz"] = [round(float(x[3]), 1) for x in re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)]
    pieces = re.split(r"displacements \(vx,vy,vz\) for set (\w+) and time\s+(\S+)", txt); disp = {}
    for k in range(1, len(pieces), 3):
        line = [ln for ln in pieces[k+2].splitlines() if ln.strip()][0].split(); disp.setdefault(pieces[k], []).append([float(z) for z in line[1:4]])
    res["static_U_m"] = {k: v[0] for k, v in disp.items()}; return res

if __name__ == "__main__":
    P = load_E(); st = json.load(open(os.path.join(HERE, "results", "tipbase_struct.json"))); up, dn = st["up"], st["down"]; out = {}
    p, info = build(P, up, dn, fins=False, name="wing_only"); out["wing_only"] = run(p)
    p, info = build(P, up, dn, fins=True, loadN=[up["Fy_ult"], dn["Fy_ult"]], name="tipwing"); r = run(p); out["with_fins"] = r; out["info"] = info
    u = r["static_U_m"]; dy = info["ys"]-info["y_inb"]; slope = (u["WMID"][2]-u["WINB"][2])/dy      # wing-plane z slope at the fin line, rad
    M_net = up["M_root_ult"]-dn["M_root_ult"]; out["wing_slope_rad_at_ult"] = slope; out["M_net_ult_Nm"] = M_net; out["K_wing_Nm_rad"] = abs(M_net/slope) if abs(slope) > 1e-12 else None
    out["fin_tip_y_mm"] = dict(up=1e3*u["TIPU"][1], down=1e3*u["TIPD"][1]); out["wing_z_mm_at_fin"] = 1e3*u["WMID"][2]
    json.dump(out, open(os.path.join(HERE, "results", "tipwing_fea.json"), "w"), indent=1); print(json.dumps({k: v for k, v in out.items()}, indent=0)[:1800])
