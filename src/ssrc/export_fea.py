"""CalculiX (ccx) FEA decks generated from params/ssrc1.json, run, and post-processed.
Models (criticality): wing panel [CRITICAL], all-moving tail panel [CRITICAL], vertical fin [CRITICAL], engine-mount frame [CRITICAL],
avionics tray [SECONDARY], inlet-duct ring stiffener [NON-CRITICAL].  Lifting surfaces are homogeneous-solid equivalents of CFRP sandwich:
E_eq = 6 E_skin t_skin / h_local at 50 % semi-span (bending-equivalent), rho_eq from mass model.  Loads at limit factor with 1.5 ultimate."""
import os, subprocess, re, json, numpy as np
from .design import Design, ROOT
from .mass import summary
from .atmos import G0

E_SKIN = 70e9; T_SKIN = 0.9e-3      # CFRP quasi-iso skin pair (ASSUMED T700-class, per research notes: normalized properties, not allowables)

def solid_surface_deck(name, s, mass_kg, load_N, vertical=False, nx=10, ny=8, nz=2, case_dir=None, ts=None):
    ts = T_SKIN if ts is None else ts
    cr, ct, semi, tc, x0 = s["cr"], s["ct"], s["semi"], s["tc"], s["x_le"]
    tan = np.tan(s["sweep_le"])
    h_mid = 4*tc*0.5*(cr+ct)/2*0.25      # local thickness at mid-semispan, mid-chord (xi(1-xi)=0.25)
    E_eq = 6*E_SKIN*ts/max(4*tc*(cr+ct)/2*0.25, 1e-3)
    nodes = {}; nid = 1
    for k in range(nz+1):
        for j in range(ny+1):
            eta = j/ny; ch = cr+(ct-cr)*eta; xl = x0 + tan*semi*eta
            for i in range(nx+1):
                xi = i/nx; th = max(4*tc*ch*xi*(1-xi), 1.5e-3)
                z = (k/nz-0.5)*th
                nodes[(i, j, k)] = (nid, xl+xi*ch, (eta*semi if not vertical else z), (z if not vertical else eta*semi)); nid += 1
    els = []; eid = 1
    for j in range(ny):
        for i in range(nx):
            for k in range(nz):
                n = lambda a, b, c: nodes[(i+a, j+b, k+c)][0]
                els.append((eid, n(0,0,0), n(1,0,0), n(1,1,0), n(0,1,0), n(0,0,1), n(1,0,1), n(1,1,1), n(0,1,1)) if not vertical else (eid, n(0,0,0), n(0,1,0), n(1,1,0), n(1,0,0), n(0,0,1), n(0,1,1), n(1,1,1), n(1,0,1))); eid += 1
    area = 0.5*(cr+ct)*semi   # planform area of one panel
    rho = (mass_kg/2.0 if not vertical else mass_kg)/max(area*(2/3)*tc*(cr+ct)/2*1.0, 1e-6)
    root = [v[0] for (i, j, k), v in nodes.items() if j == 0]
    tip = [v[0] for (i, j, k), v in nodes.items() if j == ny and i == nx//2 and k == nz//2][0]
    lower = [(eid_, 1) for eid_ in [e[0] for e in els]]
    # pressure on lower face of every element at k==0 layer; for vertical fin lateral load uses face on -y side
    lay0 = [e[0] for idx, e in enumerate(els) if idx % nz == 0]
    area_proj = area
    p = load_N/area_proj
    out = [f"*NODE"] + [f"{v[0]}, {v[1]:.6f}, {v[2]:.6f}, {v[3]:.6f}" for v in nodes.values()]
    out += ["*ELEMENT, TYPE=C3D8I, ELSET=EALL"] + [", ".join(str(x) for x in e) for e in els]
    out += ["*NSET, NSET=ROOT"] + [", ".join(str(x) for x in root[i:i+8]) for i in range(0, len(root), 8)]
    out += ["*NSET, NSET=TIP", str(tip), "*ELSET, ELSET=LOWER"] + [", ".join(str(x) for x in lay0[i:i+8]) for i in range(0, len(lay0), 8)]
    out += ["*MATERIAL, NAME=EQ", "*ELASTIC", f"{E_eq:.4e}, 0.3", "*DENSITY", f"{rho:.2f}", "*SOLID SECTION, ELSET=EALL, MATERIAL=EQ",
            "*BOUNDARY", "ROOT, 1, 3",
            "*STEP", "*STATIC", f"*DLOAD", f"LOWER, P1, {p:.2f}" if not vertical else f"LOWER, P1, {p:.2f}",
            "*NODE PRINT, NSET=TIP", "U", "*EL PRINT, ELSET=EALL", "S", "*END STEP",
            "*STEP", "*FREQUENCY", "6", "*NODE PRINT, NSET=TIP", "U", "*END STEP"]
    path = os.path.join(case_dir, name+".inp"); open(path, "w").write("\n".join(out)+"\n")
    return path, dict(E_eq=E_eq, rho=rho, p_Pa=p, area=area)

def run_ccx(path):
    base = os.path.splitext(path)[0]
    r = subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=600)
    dat = base+".dat"; res = {}
    if not os.path.exists(dat): return dict(error=r.stdout[-400:]+r.stderr[-400:])
    txt = open(dat).read()
    m = re.search(r"displacements.*?\n\s*\n(.*?)\n\s*\n", txt, re.S)
    if m:
        rows = [list(map(float, ln.split()[1:])) for ln in m.group(1).strip().splitlines() if ln.strip()]
        if rows: res["tip_U_mm"] = [round(1e3*v, 3) for v in rows[0]]
    sec = txt.split("stresses")[1].split("frequenc")[0] if "stresses" in txt else ""
    vms = []
    for ln in sec.splitlines():
        t = ln.split()
        if len(t) == 8:
            try:
                s = list(map(float, t[2:])); sx, sy, sz, sxy, sxz, syz = s
                vms.append(np.sqrt(0.5*((sx-sy)**2+(sy-sz)**2+(sz-sx)**2)+3*(sxy**2+sxz**2+syz**2)))
            except ValueError: pass
    if vms: res["vm_max_MPa"] = round(max(vms)/1e6, 2)
    if "E I G E N V A L U E   O U T P U T" in txt:
        blk = txt.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T")[0][:1500]
        fr = re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)
        if fr: res["freq_Hz"] = [round(float(f[3]), 1) for f in fr]
    return res

def frame_deck(name, d, case_dir):
    """Engine-mount ring frame (non-linear-free): square tube frame of 2 rings + 4 longerons (B31), thrust + 4 g engine inertia, 1.5 ult."""
    e = d.engine; r = d.r_eng_casing+0.012; xs = [0.0, 0.25*e.length, 0.8*e.length]
    nodes = []; els = []; nid = 1; ring_ids = []
    for x in xs:
        ids = []
        for a in np.linspace(0, 2*np.pi, 13)[:-1]:
            nodes.append((nid, x, r*np.cos(a), r*np.sin(a))); ids.append(nid); nid += 1
        ring_ids.append(ids)
    eid = 1; el = []
    for ids in ring_ids:
        for i in range(12): el.append((eid, ids[i], ids[(i+1) % 12])); eid += 1
    for k in range(len(ring_ids)-1):
        for i in range(12): el.append((eid, ring_ids[k][i], ring_ids[k+1][i])); eid += 1
    F_th = 1.5*e.thrust_sl*1.2; W = 1.5*e.mass*G0*6.0
    out = ["*NODE"]+[f"{n[0]}, {n[1]:.5f}, {n[2]:.5f}, {n[3]:.5f}" for n in nodes]
    nring = 12*len(ring_ids)
    out += ["*ELEMENT, TYPE=B31, ELSET=RING"]+[f"{x[0]}, {x[1]}, {x[2]}" for x in el[:nring]]
    out += ["*ELEMENT, TYPE=B31, ELSET=LONG"]+[f"{x[0]}, {x[1]}, {x[2]}" for x in el[nring:]]
    out += ["*ELSET, ELSET=EALL", "RING", "LONG"]
    out += ["*NSET, NSET=FIX"]+[", ".join(map(str, ring_ids[-1]))]
    out += ["*NSET, NSET=LOADN"]+[", ".join(map(str, ring_ids[0]))]
    out += ["*MATERIAL, NAME=CF", "*ELASTIC", "60.0e9, 0.3", "*DENSITY", "1600.0", "*BEAM SECTION, ELSET=RING, MATERIAL=CF, SECTION=RECT", "0.010, 0.0035", "1.0, 0.0, 0.0", "*BEAM SECTION, ELSET=LONG, MATERIAL=CF, SECTION=RECT", "0.010, 0.0035", "0.0, 0.0, 1.0",
            "*BOUNDARY", "FIX, 1, 6", "*STEP", "*STATIC", "*CLOAD"]
    for n in ring_ids[0]: out.append(f"{n}, 1, {F_th/12:.2f}"); out.append(f"{n}, 3, {-W/12:.2f}")
    out += ["*NODE PRINT, NSET=LOADN", "U", "*EL PRINT, ELSET=EALL", "S", "*END STEP"]
    path = os.path.join(case_dir, name+".inp"); open(path, "w").write("\n".join(out)+"\n"); return path, dict(F_th=F_th, W=W)

def run_all():
    d = Design(); ms = summary(d); case = os.path.join(ROOT, "fea"); os.makedirs(case, exist_ok=True)
    mm = d.p["mass_model"]; res = {}
    n_lim = 6.0; ult = 1.5
    W = ms["mass"]*G0
    qmax = 1.2e5; cla = 2.5
    jobs = [
      ("wing_panel", d.wing, mm["wing_kg_m2_planform"]*d.wing["area"]-sum(r["kg"] for r in d.p.get("mass_reductions", []) if r["row"] == "Wing"), 0.5*0.7*n_lim*ult*W, False, "CRITICAL"),
      ("htail_panel", d.htail, mm["htail_kg_m2_planform"]*d.htail["area"], ult*qmax*(d.htail["area"]/2)*cla*np.radians(5.0), False, "CRITICAL"),
      ("vtail_fin", d.vtail, mm["vtail_kg_m2_planform"]*d.vtail["area"], ult*qmax*d.vtail["area"]*cla*np.radians(4.0), True, "CRITICAL"),
    ]
    for name, s, m, load, vert, crit in jobs:
        ts_ = d.p.get("wing_structure", {}).get("ts_mm", 0.9)*1e-3 if name == "wing_panel" else None
        path, info = solid_surface_deck(name, s, m, load, vertical=vert, case_dir=case, ts=ts_)
        r = run_ccx(path); r.update(info); r["criticality"] = crit; r["load_N"] = round(load, 1); res[name] = r
        print(name, {k: v for k, v in r.items() if k not in ("rho",)})
    p, info = frame_deck("engine_mount_frame", d, case); r = run_ccx(p); r.update(info); r["criticality"] = "CRITICAL"; res["engine_mount_frame"] = r; print("engine_mount_frame", r)
    json.dump(res, open(os.path.join(ROOT, "analysis", "fea_results.json"), "w"), indent=1, default=float)

if __name__ == "__main__":
    run_all()
