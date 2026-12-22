"""Hot/cold joint at x = 2.5 m: Ti-6Al-4V aft tube (0.4 mm, hot) to BMI engine-bay shell (cold).  15-degree sector (24 fingers) of the castellated slip flange vs a continuous rigid flange.
Uncoupled thermal-structural CalculiX S4 shell model: steady heat conduction + film, then thermal stress + ultimate joint loads (bending + fin torque flux) in the same step.
Assumed temperatures from fuel_thermal PR #25 (bare Ti tube 696 F at x=2.5 m rising to 999 F at the tail, 369-537 C).   python3 -m joints.slip"""
import os, json, numpy as np
from .common import *
R = 0.0849; X0, X1 = 2.30, 2.648; XJ = 2.50; X_LAP = 2.48; X_SLOT = 2.50; NPH = 22; PHM = np.radians(7.5)
T_TUBE0, T_TUBE1 = 369.0, 537.0      # C, Ti tube wall at x=2.5 and 2.648 (fuel_thermal PR #25: 696-999 F)
T_AMB = 20.0; H_EFF, T_EFF = 70.0, 91.0   # film: outer 60 W/m2K to 81 C + inner 10 W/m2K to 150 C (ASSUMED), lumped
T_BMI_FWD = 120.0                      # C, BMI shell at x = 2.30 (ASSUMED, below BMI service 232 C and CFRP 126 C)
N_FLUX = float(os.environ.get("SLIP_N_FLUX", 23.4e3))                        # N/m: bending flux (329 N m pitch + 415 N m fin-yaw resultant 530 N m) / (pi r^2)
Q_FLUX = 15.7e3                        # N/m: fin roll torque 710 N m / (2 pi r^2)   -> ULTIMATE (project 1.5 factor already in loads)
TREF = 0.4e-3

def make(variant, name, mech=True, thermal=True, finger_hw_steps=19, x_lap=None, film=True):
    global X_LAP
    X_LAP = x_lap or 2.48
    xs = np.unique(np.round(np.concatenate([np.arange(X0, 2.43, 0.005), np.arange(2.43, 2.55, 0.001), np.arange(2.55, X1+1e-9, 0.004), [X_LAP, XJ, X_SLOT, X1]]), 6))
    ph = np.linspace(-PHM, PHM, 2*NPH+1)
    def P(x, p): return (x, R*np.sin(p), R*np.cos(p))
    nodes = {}; coords = []
    def nd(layer, i, j):
        k = (layer, i, j)
        if k not in nodes: coords.append(P(xs[i], ph[j])); nodes[k] = len(coords)
        return nodes[k]
    els = {"TI": [], "BM": [], "BD": []}
    fh = finger_hw_steps
    for i in range(len(xs)-1):
        xm = 0.5*(xs[i]+xs[i+1])
        for j in range(len(ph)-1):
            pm = 0.5*(ph[j]+ph[j+1]); jc = abs(j+0.5-NPH)   # distance from centre in steps
            if xm < XJ:   # BMI shell (x<2.5): sandwich eq forward, 4-ply solid doubler in the lap zone
                lay = "B"; sec = "BD" if xm > 2.45 else "BM"
                els[sec].append([nd("B", i, j), nd("B", i, j+1), nd("B", i+1, j+1), nd("B", i+1, j)])
            if xm > X_LAP:   # Ti tube + fingers
                if variant == "finger" and xm < X_SLOT and jc > fh: continue
                els["TI"].append([nd("T", i, j), nd("T", i, j+1), nd("T", i+1, j+1), nd("T", i+1, j)])
    # material membrane scaling to constant section thickness TREF
    mti, mbm = M["TI64"], M["BMI_QI"]; tbm = 0.28e-3; tbd = 0.56e-3
    L = ["*NODE"]+[f"{k+1},{c[0]:.6f},{c[1]:.6f},{c[2]:.6f}" for k, c in enumerate(coords)]
    eid = 0; sets = {}
    for tag, lst in els.items():
        if not lst: continue
        L.append(f"*ELEMENT,TYPE=S4,ELSET={tag}")
        for n in lst: eid += 1; L.append(f"{eid},{n[0]},{n[1]},{n[2]},{n[3]}")
    # the heat/film sets span all elements
    L += ["*ELSET,ELSET=EALL", "TI,BM,BD"] if els["BM"] else []
    def mat(nm, E, nu, a, k, cp, rho, scale):
        return [f"*MATERIAL,NAME={nm}", "*ELASTIC", f"{E*scale:.6g},{nu}", "*EXPANSION", f"{a}", "*CONDUCTIVITY", f"{k*scale:.6g}", "*SPECIFIC HEAT", f"{cp}", "*DENSITY", f"{rho}"]
    L += mat("MTI", mti["E"], mti["nu"], mti["cte"], mti["k"], mti["cp"], mti["rho"], 1.0)+mat("MBM", mbm["E"], mbm["nu"], mbm["cte"], mbm["k"], mbm["cp"], mbm["rho"], tbm/TREF)+mat("MBD", mbm["E"], mbm["nu"], mbm["cte"], mbm["k"], mbm["cp"], mbm["rho"], tbd/TREF)
    L += [f"*SHELL SECTION,ELSET=TI,MATERIAL=MTI", f"{TREF}", f"*SHELL SECTION,ELSET=BM,MATERIAL=MBM", f"{TREF}", f"*SHELL SECTION,ELSET=BD,MATERIAL=MBD", f"{TREF}"]
    # node sets
    def nset(name, ids):
        ids = sorted(ids); out = [f"*NSET,NSET={name}"]+[",".join(map(str, ids[q:q+12])) for q in range(0, len(ids), 12)]; return out if ids else []
    byx = lambda layer, cond: [n for (ly, i, j), n in nodes.items() if ly == layer and cond(xs[i], j)]
    L += nset("CLAMP", byx("B", lambda x, j: abs(x-X0) < 1e-6)); L += nset("TUBE", byx("T", lambda x, j: x > X_SLOT+1e-6))
    L += nset("AFT", byx("T", lambda x, j: abs(x-X1) < 1e-6)); allid = list(range(1, len(coords)+1)); L += nset("ALLN", allid)
    # bolt pairs at phi=0: two per finger
    pairs = []; ib = int(np.argmin(abs(xs-(X_LAP+0.008))))
    for dj in (-11, 11): pairs.append((nodes[("T", ib, NPH+dj)], nodes[("B", ib, NPH+dj)]))   # 2 x M3 side by side, +-5.6 mm, 8 mm from the finger tip, 12 mm from the BMI edge
    L += ["*TRANSFORM,NSET=ALLN,TYPE=C", "0.,0.,0.,1.,0.,0."]
    if thermal: L += ["*INITIAL CONDITIONS,TYPE=TEMPERATURE", "ALLN,%g" % T_AMB]
    L += ["*BOUNDARY", "CLAMP,1,3"]
    # periodic (cyclic) ties: nodes at +phi_m and -phi_m, all 3 local components
    for lay in ("B", "T"):
        for i in range(len(xs)):
            if lay == "B" and i == 0: continue
            a, b = nodes.get((lay, i, 0)), nodes.get((lay, i, 2*NPH))
            if a and b and any(((lay, i, 0) in nodes) for _ in [0]):
                for d in (1, 2, 3): L += ["*EQUATION", "2", f"{b},{d},1.0,{a},{d},-1.0"]
    for k, (t, b) in enumerate(pairs):
        for d in (1, 2, 3): L += ["*EQUATION", "2", f"{t},{d},1.0,{b},{d},-1.0"]
    L += [f"*STEP", "*UNCOUPLED TEMPERATURE-DISPLACEMENT,STEADY STATE" if thermal else "*STATIC"]
    if thermal:
        L.append("*BOUNDARY")
        for (ly, i, j), n in nodes.items():
            if ly == "T" and xs[i] > X_SLOT+1e-6:
                Tt = T_TUBE0+(T_TUBE1-T_TUBE0)*(xs[i]-XJ)/(X1-XJ); L.append(f"{n},11,11,{max(Tt, T_TUBE0 - 0.0):.2f}")
        L += [f"{n},11,11,{T_BMI_FWD}" for n in byx("B", lambda x, j: abs(x-X0) < 1e-6)]
        if film: L += ["*FILM", f"EALL,F1,{T_EFF},{2*H_EFF}"]   # both faces lumped on face 1 (CalculiX rejects F1+F2 together)
    if mech:
        aft = sorted(byx("T", lambda x, j: abs(x-X1) < 1e-6)); dxy = 2*PHM*R/(2*NPH)
        L.append("*CLOAD")
        for n in aft:
            wgt = 0.5 if (n == nodes[("T", len(xs)-1, 0)] or n == nodes[("T", len(xs)-1, 2*NPH)]) else 1.0
            L += [f"{n},3,{N_FLUX*dxy*wgt:.6g}", f"{n},2,{Q_FLUX*dxy*wgt:.6g}"]
    L += ["*NODE PRINT,NSET=ALLN", "NT,U" if thermal else "U", "*EL PRINT,ELSET=EALL", "S"]
    for k, (t, b) in enumerate(pairs): L += [f"*NSET,NSET=BT{k}", str(t), f"*NSET,NSET=BB{k}", str(b)]
    L += ["*NODE PRINT,NSET=BT0", "RF", "*NODE PRINT,NSET=BT1", "RF"]
    L.append("*END STEP"); open(os.path.join(FE, name+".inp"), "w").write("\n".join(L)+"\n")
    return dict(xs=xs, nodes=nodes, coords=coords, els=els, pairs=pairs)

def post(name, G):
    d = parse_dat(os.path.join(FE, name+".dat")); S = d[("stresses", "EALL")]
    out = {}; eid = 0; tags = {}
    for tag in ("TI", "BM", "BD"):
        for _ in G["els"][tag]: eid += 1; tags[eid] = tag
    n = S.shape[0]//8; Sv = S[:, 2:8].reshape(n, 8, 6); eids = S[::8, 0].astype(int)
    tg = np.array([tags[e] for e in eids]); vmx = vm(Sv).max(1)
    bn = set(n for p in G["pairs"] for n in p); allel = [(tag, nn) for tag in ("TI", "BM", "BD") for nn in G["els"][tag]]
    nearb = np.array([any(q in bn for q in allel[e-1][1]) for e in eids]); vmx_all = vmx.copy(); vmx = np.where(nearb, 0.0, vmx)   # bolt-adjacent elements hold point-tie singularities: excluded here, hand-checked in the report
    scale = {"TI": 1.0, "BM": TREF/0.28e-3, "BD": TREF/0.56e-3}
    for tag in ("TI", "BM", "BD"):
        m = tg == tag
        if m.any(): out[f"vm_max_{tag}_MPa"] = float(vmx[m].max()*scale[tag]/1e6); out[f"vm_boltzone_{tag}_MPa"] = float(vmx_all[m&nearb].max()*scale[tag]/1e6) if (m&nearb).any() else None
    # peak axial/hoop tension in Ti away from bolts: use 99th percentile of element-max VM
    out["vm_p95_TI_MPa"] = float(np.percentile(vmx[(tg == "TI") & ~nearb], 95)/1e6)
    T = d.get(("temperatures", "ALLN"))
    if T is None: T = np.array([[nid, 20.0] for nid in G["nodes"].values()])
    out["T_max_C"] = float(T[:, 1].max())
    U = d[("displacements", "ALLN")]; out["u_max_mm"] = float(np.abs(U[:, 1:]).max()*1e3)
    ti_ids = {v: k for k, v in G["nodes"].items()}
    # temperatures at BMI lap region and at the bolt line
    nb = {k: n for k, n in G["nodes"].items()}
    def Tat(layer): 
        n = G["pairs"][0][0 if layer == "T" else 1]; return float(T[T[:, 0] == n, 1][0])
    out["T_ti_at_bolt_C"] = Tat("T"); out["T_bmi_at_bolt_C"] = Tat("B")
    rf = [d.get(("forces", f"BT{k}")) for k in (0, 1)]; out["bolt_RF_N"] = [None if r is None else [float(np.linalg.norm(r[0, 1:4]))] for r in rf]
    return out

def run(hot_only=False):
    res = json.load(open(os.path.join(OUT, "slip_results.json"))) if hot_only and os.path.exists(os.path.join(OUT, "slip_results.json")) else {}
    for var, xl, tag0 in (("rigid", 2.48, "rigid_L20"), ("finger", 2.488, "finger_L12"), ("finger", 2.48, "finger_L20"), ("finger", 2.47, "finger_L30")):
        for film in ((False,) if hot_only else (True, False)):
            for tag, mech, thermal in (("thermal", False, True), ("thermal+ult", True, True)) + ((("mech", True, False),) if film else ()):
                nm = f"slip_{tag0}_{tag.replace('+', '_')}"+("" if film else "_hot"); G = make(var, nm, mech, thermal, x_lap=xl, film=film); run_ccx(nm+".inp"); r = post(nm, G); res[f"{tag0}/{tag}"+("" if film else "/hot")] = r
                print(tag0, tag, film, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items() if "RF" not in k}, flush=True)
    json.dump(res, open(os.path.join(OUT, "slip_results.json"), "w"), indent=1); return res
if __name__ == "__main__": run(hot_only=("hot" in __import__("sys").argv))
