"""CalculiX shell+beam FEA of the Rev E fuselage (S4 skin, B31 ring frames and Ti mount rings). Duct tube NOT modelled (conservative).
Cases: LC1 6 g pull-up (ult), LC2 fin side load + roll, LC3 engine 9 g + thrust through mount rings, LC4 thermal (flight / soak), BUCKLE on LC1.
python3 -m ssrc.fus_fea [cases...] -> fuselage/fea/*.inp, fuselage/data/fea_results.json"""
import os, re, sys, json, subprocess, numpy as np
from .fus_core import FusGeom, MAT, OUT, beam_envelope, smear_masses, LIM, ULT, QMAX, G0
from .fus_size import DESIGN, PLY, VARIANT
FEA = os.path.join(os.path.dirname(OUT), "fea" if VARIANT == "base" else "fea_"+VARIANT); os.makedirs(FEA, exist_ok=True)
NT = 24

class Mesh:
    def __init__(self, G, extra_x=()):
        self.G = G
        xs = set(np.round(np.linspace(0, G.L, 71), 4))
        for d in DESIGN.values():
            xs |= set(np.round(np.arange(d["x0"], d["x1"]+1e-9, d["pitch"]), 4)); xs.add(d["x0"]); xs.add(d["x1"])
        xs |= set(extra_x); xb = {round(v, 4) for d in DESIGN.values() for v in (d["x0"], d["x1"])} | {round(v, 4) for v in extra_x}   # zone boundaries and requested stations are kept
        xl = []
        for v in sorted(xs):    # drop stations closer than 4 mm to a kept one (sliver shells crash CalculiX gen3dnor, e.g. a zone edge 1 mm from a linspace station on the 2.5 m fuselage)
            if xl and v-xl[-1] < 0.004:
                if v in xb and xl[-1] not in xb: xl[-1] = v
                elif v in xb and xl[-1] in xb: xl.append(v)
                continue
            xl.append(v)
        self.xs = np.array(xl); self.th = np.linspace(0, 2*np.pi, NT, endpoint=False)
        self.nid = {}; self.coord = []; self.sc = {}
        for i, x in enumerate(self.xs):
            r = float(G.rad(x)) if x < G.L-1e-9 else float(G.rad(G.L-1e-6))
            for j, a in enumerate(self.th):
                self.coord.append((x, r*np.sin(a), r*np.cos(a))); self.nid[(i, j)] = len(self.coord)    # y lateral, z up (theta=0 at top)
    def ring(self, x): return int(np.argmin(abs(self.xs-x)))
    def ring_nodes(self, x): i = self.ring(x); return [self.nid[(i, j)] for j in range(NT)]
    def node_at(self, x, th_deg):
        i = self.ring(x); j = int(round(((np.radians(th_deg) % (2*np.pi))/(2*np.pi))*NT)) % NT; return self.nid[(i, j)]
    def zone(self, x):
        for k, d in DESIGN.items():
            if d["x0"] <= x <= d["x1"]+1e-9: return k
        return list(DESIGN)[-1]

def write_deck(M, name, loads, temps=None, buckle=False, bc="321", ring_T=None, rigid_rings=True, extra_frames=None, print_nodes=None):
    G = M.G; out = ["*NODE"]+[f"{i+1}, {c[0]:.5f}, {c[1]:.5f}, {c[2]:.5f}" for i, c in enumerate(M.coord)]
    el = 1; sets = {}; shell_lines = []; zone_of = {}
    for i in range(len(M.xs)-1):
        z = M.zone(0.5*(M.xs[i]+M.xs[i+1])); zone_of.setdefault(z, [])
        for j in range(NT):
            n = [M.nid[(i, j)], M.nid[(i, (j+1) % NT)], M.nid[(i+1, (j+1) % NT)], M.nid[(i+1, j)]]
            shell_lines.append(f"{el}, {n[0]}, {n[1]}, {n[2]}, {n[3]}")
            pod = getattr(M, "pod", None)    # belly pod cut-out (x0, x1, half-angle deg about the bottom, theta 180): elements get a near-zero thickness section, closed by the pod's own structure
            if pod and pod[0] <= 0.5*(M.xs[i]+M.xs[i+1]) <= pod[1] and abs(((np.degrees(M.th[j]+0.5*2*np.pi/NT)-180+180) % 360)-180) <= pod[2]: zone_of.setdefault("POD", []).append(el)
            else: zone_of[z].append(el)
            el += 1
    nshell = el-1
    out.append("*ELEMENT, TYPE=S4, ELSET=SHELL"); out += shell_lines
    for z, ids in zone_of.items():
        tag = "POD" if z == "POD" else "Z"+z[1]; out.append(f"*ELSET, ELSET={tag}")
        for k in range(0, len(ids), 12): out.append(", ".join(map(str, ids[k:k+12])))
    # frames (B31 rings) at zone pitch + mount rings
    frames = []
    for z, d in DESIGN.items():
        for x in np.arange(d["x0"], d["x1"]-1e-6, d["pitch"]):
            if x > 1e-6: frames.append((round(x, 4), z, d["fr"]))
    for xf_, fr_ in (extra_frames or []): frames.append((round(xf_, 4), M.zone(xf_), fr_))
    G_e = G.eng; mounts = [(round(G_e["x0"]+0.10, 4), "MR1"), (round(G_e["x0"]+0.40, 4), "MR2")]
    out.append("*ELEMENT, TYPE=B31, ELSET=FRAMES")
    fr_by_mat = {}
    for x, z, (w, h, t, m) in frames:
        i = M.ring(x)
        for j in range(NT):
            out.append(f"{el}, {M.nid[(i, j)]}, {M.nid[(i, (j+1) % NT)]}"); fr_by_mat.setdefault(((w, h, t), m), []).append(el); el += 1
    rim = getattr(M, "rim", None)    # belly pod cut-out rim caps (w, h): beams along both long edges (theta 135 and 225 deg, +-45 deg from the bottom), CFRP
    if rim and getattr(M, "pod", None):
        out.append("*ELEMENT, TYPE=B31, ELSET=RIM"); rim_ids = []
        for i in range(len(M.xs)-1):
            if M.pod[0]-1e-6 <= M.xs[i] and M.xs[i+1] <= M.pod[1]+1e-6:
                for j in (9, 15): out.append(f"{el}, {M.nid[(i, j)]}, {M.nid[(i+1, j)]}"); rim_ids.append(el); el += 1
        out.append("*ELSET, ELSET=RIMS"); out += [", ".join(map(str, rim_ids[q:q+12])) for q in range(0, len(rim_ids), 12)]
        out.append("*BEAM SECTION, ELSET=RIMS, MATERIAL=CFRP_QI, SECTION=RECT"); out.append(f"{rim[1]:.4f}, {rim[0]:.4f}"); out.append("1.0, 0.0, 0.0")
    mount_ids = []
    out.append("*ELEMENT, TYPE=B31, ELSET=MRINGS")
    for x, tag in mounts:
        i = M.ring(x)
        for j in range(NT): out.append(f"{el}, {M.nid[(i, j)]}, {M.nid[(i, (j+1) % NT)]}"); mount_ids.append(el); el += 1
    for k, ((w, h, t), m) in enumerate(fr_by_mat.keys()):
        out.append(f"*ELSET, ELSET=FR{k}")
        for q in range(0, len(fr_by_mat[((w, h, t), m)]), 12): out.append(", ".join(map(str, fr_by_mat[((w, h, t), m)][q:q+12])))
    out.append("*ELSET, ELSET=MR"); out += [", ".join(map(str, mount_ids[q:q+12])) for q in range(0, len(mount_ids), 12)]
    # materials
    mats = {"CFRP_QI", "SS321", "TI64", "IN625", "FOAM51", "AL7075"}
    for m in mats:
        p = MAT[m]; out += [f"*MATERIAL, NAME={m}", "*ELASTIC", f"{p['E']:.4e}, {p['nu']}", "*DENSITY", f"{p['rho']}", "*EXPANSION", f"{p['cte']:.3e}"]
    for z, d in DESIGN.items():
        t = d.get("t_metal", d["plies"]*PLY)
        if d.get("core"):   # equivalent homogeneous shell (S4 cannot be COMPOSITE): same membrane EA and bending D as the sandwich
            tf, c = t, d["core"]; h = c+tf; Ef = MAT[d["skin"]]["E"]; te = 3**0.5*h; Ee = 2*Ef*tf/te; rho_e = (2*tf*MAT[d["skin"]]["rho"]+c*MAT["FOAM51"]["rho"])/te
            out += [f"*MATERIAL, NAME=EQ{z[1]}", "*ELASTIC", f"{Ee:.4e}, 0.3", "*DENSITY", f"{rho_e:.2f}", "*EXPANSION", f"{MAT[d['skin']]['cte']:.3e}"]
            out.append(f"*SHELL SECTION, ELSET=Z{z[1]}, MATERIAL=EQ{z[1]}"); out.append(f"{te:.6f}"); M.sc["Z"+z[1]] = Ef/Ee
        else: out.append(f"*SHELL SECTION, ELSET=Z{z[1]}, MATERIAL={d['skin']}"); out.append(f"{t:.5f}")
    if "POD" in zone_of: out.append("*SHELL SECTION, ELSET=POD, MATERIAL=CFRP_QI"); out.append("0.00001")
    for k, ((w, h, t), m) in enumerate(fr_by_mat.keys()):
        out.append(f"*BEAM SECTION, ELSET=FR{k}, MATERIAL={m}, SECTION=RECT"); out.append(f"{h:.4f}, {w:.4f}"); out.append("1.0, 0.0, 0.0")   # approx. solid rect; real frames are hat sections of similar I (documented)
    out.append("*BEAM SECTION, ELSET=MR, MATERIAL=TI64, SECTION=RECT"); out.append("0.012, 0.0045"); out.append("1.0, 0.0, 0.0")
    # BC 3-2-1 on ring at x1 (A top, B bottom, C side)
    xb = bc if isinstance(bc, float) else 1.0
    iA = M.node_at(xb, 0); iB = M.node_at(xb, 180); iC = M.node_at(xb, 90)
    out += ["*BOUNDARY", f"{iA}, 1, 3", f"{iB}, 1, 2", f"{iC}, 1, 1"]
    if temps: out += ["*INITIAL CONDITIONS, TYPE=TEMPERATURE"] + [f"{i+1}, 20.0" for i in range(len(M.coord))]
    out += ["*STEP"]; out += ["*BUCKLE", "6, , 40"] if buckle else ["*STATIC"]
    if temps: out += ["*TEMPERATURE"]+[f"{n}, {T:.1f}" for n, T in temps]
    out += ["*CLOAD"]+[f"{n}, {d}, {f:.3f}" for n, d, f in loads]
    out += ["*NODE PRINT, NSET=NALL, TOTALS=NO", "U"] if False else []
    if print_nodes: out += ["*NSET, NSET=PN"] + [", ".join(map(str, print_nodes[k:k+8])) for k in range(0, len(print_nodes), 8)] + ["*NODE PRINT, NSET=PN", "U"]
    out += ["*EL PRINT, ELSET=SHELL", "S", "*EL PRINT, ELSET=MR", "S"] if not buckle else []
    out += ["*END STEP"]
    p = os.path.join(FEA, name+".inp"); open(p, "w").write("\n".join(out)+"\n"); return p, dict(n_nodes=len(M.coord), n_shell=nshell, n_beams=el-1-nshell, frames=len(frames))

def run_ccx(path, M=None):
    base = os.path.splitext(path)[0]; r = subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=590)
    dat = base+".dat"; res = {}
    if not os.path.exists(dat): return dict(error=(r.stdout[-500:]+r.stderr[-500:]))
    txt = open(dat).read(); blocks = re.split(r"stresses \(elem[^\n]*for set (\w+)[^\n]*\n", txt)
    zmax = {}
    for k in range(1, len(blocks), 2):
        setn, body = blocks[k], blocks[k+1]; best = (0.0, 0, 0.0, 0.0, 0.0)
        for ln in body.splitlines():
            t = ln.split()
            if len(t) in (8, 9):
                try:
                    e = int(t[0]); sx, sy, sz, sxy, sxz, syz = map(float, t[2:8])
                except ValueError: continue
                vm = np.sqrt(0.5*((sx-sy)**2+(sy-sz)**2+(sz-sx)**2)+3*(sxy**2+sxz**2+syz**2))
                if setn == "SHELL" and M is not None:
                    z = M.zone(0.5*(M.xs[(e-1)//NT]+M.xs[(e-1)//NT+1])); k_ = M.sc.get('Z'+z[1], 1.0); zz = zmax.setdefault(z, [0.0, 1e9, -1e9]); zz[0] = max(zz[0], vm*k_); zz[1] = min(zz[1], sx*k_, sy*k_); zz[2] = max(zz[2], sx*k_, sy*k_)
                if vm > best[0]: best = (vm, e, sx, sy, sxy)
        if best[1]:
            res[f"{setn}_vm_max_MPa"] = round(best[0]/1e6, 2); res[f"{setn}_vm_el"] = best[1]
            if setn == "SHELL" and M is not None:
                i = (best[1]-1)//NT; res["SHELL_vm_x_m"] = round(float(0.5*(M.xs[i]+M.xs[i+1])), 3)
    if zmax: res["zone_vm_MPa"] = {z: round(v[0]/1e6, 1) for z, v in zmax.items()}; res["zone_s_min_max_MPa"] = {z: [round(v[1]/1e6, 1), round(v[2]/1e6, 1)] for z, v in zmax.items()}
    if "B U C K L I N G" in txt:
        blk = txt.split("B U C K L I N G")[1][:900]; res["buckling_factors"] = [float(x[1]) for x in re.findall(r"^\s+(\d+)\s+(\S+)\s*$", blk, re.M)][:6]
    res["ccx_ok"] = "*ERROR" not in r.stdout+r.stderr
    if not res["ccx_ok"]: res["ccx_msg"] = (r.stdout+r.stderr)[-400:]
    return res

def smeared_vertical(G, M, az, alpha, sgn, xcg, exclude_engine=True):
    """Inertial vertical nodal loads (N) for non-engine masses: -m*(az+g) ... returns list of (node, dof, F) and the engine inertial force (N)."""
    w = smear_masses(G, M.xs); eng_x0, eng_x1 = G.eng["x0"], G.eng["x0"]+G.eng["length"]
    return w

def lc1_loads(M, G, ult=ULT):
    """6 g pull-up: lift at wing-root attach frames (x 2.39/2.62) and canard shaft frame (x 0.70), inertia on smeared masses, engine inertia at the two mount rings.
    Self-equilibrated: az and pitch accel recomputed on this mesh from the actual application points."""
    w = smear_masses(G, M.xs); m = w.sum(); xcg = float((w*M.xs).sum()/m); W = m*G0
    Ltot = LIM*W; Lc = 0.15*Ltot; Lw = Ltot-Lc
    pts = [(2.39, 0.5*Lw), (2.62, 0.5*Lw), (0.70, Lc)]
    Mc = sum(f*(x-xcg) for x, f in pts); Iyy = float((w*(M.xs-xcg)**2).sum()); alpha = Mc/Iyy; az = (Ltot-W)/m
    inert = -w*(az+alpha*(M.xs-xcg)) - w*G0
    sel = (M.xs >= G.eng["x0"]) & (M.xs <= G.eng["x0"]+G.eng["length"]); eng_force = float(inert[sel].sum()); inert[sel] = 0.0
    loads = []
    for i, x in enumerate(M.xs):
        f = inert[i]*ult
        if abs(f) > 1e-9:
            for n in M.ring_nodes(x): loads.append((n, 3, f/NT))
    for x_att, f0 in pts[:2]:
        for side in (90, 270):
            for dth in (-15, 0, 15): loads.append((M.node_at(x_att, side+dth), 3, ult*f0/2/3))
    for side in (90, 270):
        for dth in (-15, 0, 15): loads.append((M.node_at(0.70, side+dth), 3, ult*Lc/2/3))
    for x_mr in (G.eng["x0"]+0.10, G.eng["x0"]+0.40):
        for n in M.ring_nodes(x_mr): loads.append((n, 3, ult*eng_force/2/NT))
    sumF = sum(f for n, d, f in loads); sumM = sum(f*(M.coord[n-1][0]-xcg) for n, d, f in loads)
    return loads, dict(az_g=az/G0, Lw=Lw, Lc=Lc, eng_force_N=eng_force, residual_sum_N=float(sumF), residual_moment_Nm=float(sumM), alpha=alpha)

def balance(M, G, loads, skip_engine=True):
    """Add d'Alembert inertia on the non-engine masses so the applied set is self-equilibrated (F and pitch/yaw moments about the CG; roll must be closed by the caller)."""
    w = smear_masses(G, M.xs); eng = (M.xs >= G.eng["x0"]) & (M.xs <= G.eng["x0"]+G.eng["length"]); w = np.where(eng, 0.0, w) if skip_engine else w
    m = w.sum(); xc = float((w*M.xs).sum()/m); Iy = float((w*(M.xs-xc)**2).sum()); out = list(loads)
    F = {1: 0.0, 2: 0.0, 3: 0.0}; Mom = {2: 0.0, 3: 0.0}
    for n, d, f in loads:
        x = M.coord[n-1][0]; F[d] += f
        if d == 3: Mom[2] += f*(x-xc)
        if d == 2: Mom[3] += f*(x-xc)
    for d in (1, 2, 3):
        a = -F[d]/m; al = -Mom[{3: 2, 2: 3}[d]]/Iy if d in (2, 3) else 0.0
        for i, x in enumerate(M.xs):
            f = w[i]*(a + al*(x-xc))
            if abs(f) > 1e-12:
                for n in M.ring_nodes(x): out.append((n, d, f/NT))
    return out

def lc2_fin(M, G, ult=ULT):
    fin = G.fin; Fs = ult*QMAX*fin["area"]*2.5*np.radians(4.0); z_cp = 0.2; Mx = Fs*z_cp; loads = []
    # side force at the fin attach frames (top nodes), split 50/50 on x=2.62 and 2.72 -> y direction
    for x in (2.62, 2.72):
        for dth in (-15, 0, 15): loads.append((M.node_at(x, dth), 2, Fs/2/3))
    # roll moment: +/-z couple on side nodes of the same frames (fin root), reacted by an opposite couple at wing frame x=2.39 (aero roll relief)
    r = float(M.G.rad(2.67)); T = Mx/(2*r)
    def spread(x, th, d, f):
        for dth in (-45, -30, -15, 0, 15, 30, 45): loads.append((M.node_at(x, th+dth), d, f/7))
    for x in (2.62, 2.72): spread(x, 90, 3, -T/2); spread(x, 270, 3, T/2)
    r2 = float(M.G.rad(2.39)); T2 = Mx/(2*r2); spread(2.39, 90, 3, T2/2); spread(2.39, 270, 3, -T2/2); spread(2.62, 90, 3, T2/2); spread(2.62, 270, 3, -T2/2)
    # wing couple was applied at one frame at 2.39 -> now shared by the two wing frames 2.39/2.62 (spar frames)
    loads = balance(M, G, loads)
    return loads, dict(Fs_ult=Fs, Mx_ult=Mx)

def lc3_engine(M, G, ult=ULT):
    e = G.eng; Fz = ult*LIM*e["mass"]*G0; Fy = ult*0.3*LIM*e["mass"]*G0; Fx = ult*1.2*e["thrust"]; loads = []
    xm1, xm2 = e["x0"]+0.10, e["x0"]+0.40
    for x in (xm1, xm2):
        ns = M.ring_nodes(x)
        for n in ns: loads.append((n, 3, Fz/2/NT)); loads.append((n, 2, Fy/2/NT))
    for n in M.ring_nodes(xm1): loads.append((n, 1, Fx/NT))
    loads = balance(M, G, loads)
    return loads, dict(Fz=Fz, Fy=Fy, Fx=Fx)

def thermal_temps(M, G, case):
    """Nodal temperature (C): engine-bay zone Z4 skin at flight/soak value; elsewhere 20 C. Mount rings carried at ring temperature by sharing nodes (shell temps only)."""
    th = json.load(open(os.path.join(OUT, "thermal.json")))["options"]["E option B with BMI (high-Tg) skin in engine bay"]
    Tflight = th["flight_max_C"]; Tsoak = th["soak_peak_C"]
    if VARIANT == "lean2": Tflight, Tsoak = 93.0, 66.0   # fuel/thermal concept: <200 F flight, <150 F soak (coordinator relay, unverified)
    T = Tflight if case == "flight" else Tsoak
    out = []
    for i, x in enumerate(M.xs):
        for j in range(NT):
            Tn = 20.0
            if x >= DESIGN['Z5 aft structural tube']['x0']: Tn = 300.0   # ASSUMED shielded stainless tube temperature around the tailpipe
            if DESIGN["Z4 engine bay"]["x0"] <= x < DESIGN["Z4 engine bay"]["x1"]: Tn = T
            elif False and DESIGN["Z3 fuel bay"]["x1"]-0.1 <= x < DESIGN["Z4 engine bay"]["x0"]: Tn = 20+(T-20)*(x-(DESIGN["Z3 fuel bay"]["x1"]-0.1))/0.1
            out.append((M.nid[(i, j)], Tn))
    return out

def main(which=("lc1", "lc2", "lc3", "buckle", "thermal_flight", "thermal_soak")):
    G = FusGeom(); M = Mesh(G, extra_x=(0.70, 1.74, 2.39, 2.62, 2.72, G.eng["x0"]+0.10, G.eng["x0"]+0.40)); res = {}
    jf = os.path.join(OUT, "fea_results.json" if VARIANT == "base" else f"fea_results_{VARIANT}.json"); res = json.load(open(jf)) if os.path.exists(jf) else {}
    for name in which:
        if name == "lc1": loads, info = lc1_loads(M, G); p, mi = write_deck(M, "lc1_pullup", loads, bc=1.0)
        elif name == "lc2": loads, info = lc2_fin(M, G); p, mi = write_deck(M, "lc2_fin", loads, bc=1.0)
        elif name == "lc3": loads, info = lc3_engine(M, G); p, mi = write_deck(M, "lc3_engine", loads, bc=1.0)
        elif name == "buckle": loads, info = lc1_loads(M, G, ult=1.0); p, mi = write_deck(M, "buckle_lc1", loads, buckle=True, bc=1.0)
        elif name.startswith("thermal"): info = {}; p, mi = write_deck(M, name, [], temps=thermal_temps(M, G, name.split("_")[1]), bc=1.0)
        r = run_ccx(p, M); r.update(info); r.update(mi); res[name] = r; print(name, {k: v for k, v in r.items() if k not in ("ccx_msg",)})
        json.dump(res, open(jf, "w"), indent=1, default=float)
    return res
if __name__ == "__main__": main(tuple(sys.argv[1:]) or ("lc1", "lc2", "lc3", "buckle", "thermal_flight", "thermal_soak"))
