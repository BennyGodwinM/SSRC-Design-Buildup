"""Hatch cut-out shell FEA (CalculiX S4): belly avionics hatch and engine-bay side hatches in the Rev E lean2 fuselage.
Cylinder segment 0.7 m long, clamped at one end, free end loaded by end ring forces giving bending M and shear V at the hatch (ULTIMATE loads from fuselage/data/sizing_lean2.json).
Cases per hatch: uncut | open cut-out (unreinforced) | cut-out with edge caps (8x2 mm CFRP longerons) + end hoop bands.  Equivalent homogeneous shell stands in for the sandwich (S4 has no composite
sections in CalculiX): t_eq = sqrt(3) h, E_eq = 2 E_f t_f / t_eq; face stresses recovered from top/bottom surface stress.   python3 -m joints.hatch [belly|side]"""
import os, sys, json, numpy as np
from .common import *
SZ = json.load(open(os.path.join(ROOT, "fuselage", "data", "sizing_lean2.json")))
LC = 0.70
HATCHES = {
 "belly": dict(name="Avionics belly hatch 0.25 x 0.09 m (Z2)", xc=0.48, L=0.25, W=0.090, theta_c=[180.0], zone="Z2 avionics + canard", r=float(SZ["hatches"]["avionics belly 0.25x0.09"]["r_m"]), nth=120,
               tf=0.14e-3, core=1.0e-3, signs=(+1, -1), V_dir="vert"),
 "side":  dict(name="Engine-bay side hatches 0.30 x 0.08 m (Z4, x2)", xc=2.15, L=0.30, W=0.080, theta_c=[90.0, 270.0], zone="Z4 engine bay", r=float(SZ["hatches"]["engine bay side 0.30x0.08 (x2)"]["r_m"]), nth=144,
               tf=0.14e-3, core=1.2e-3, signs=(+1,), V_dir="vert"),
}
RC = 0.008   # hatch corner radius (m): stress risers need R>=~3 t_core; ASSUMED design rule, FE resolves it with 3 elements

def build(h, case, tf=None):
    r, nth = h["r"], h["nth"]; xc, L, W = h["xc"], h["L"], h["W"]
    # x grid: fine (4 mm) within +-(L/2+0.04), then graded to 12 mm
    xl = np.concatenate([np.arange(-LC/2, -(L/2+0.04), 0.012), np.arange(-(L/2+0.04), (L/2+0.04), 0.004), np.arange(L/2+0.04, LC/2+1e-6, 0.012)]); xl = np.unique(np.round(np.append(xl, [-LC/2, LC/2]), 6))
    # hatch edges and band nodes forced onto grid
    for v in (-L/2, L/2, -L/2-0.008, L/2+0.008, -L/2-0.016, L/2+0.016): xl = np.unique(np.round(np.append(xl, v), 6))
    th = np.linspace(0, 2*np.pi, nth, endpoint=False); dth = th[1]-th[0]
    nid = {}; coord = []
    for i, xv in enumerate(xl):
        for j, a in enumerate(th): coord.append((xc+xv, r*np.sin(a), r*np.cos(a))); nid[(i, j)] = len(coord)
    tfv = tf or h["tf"]; hh = h["core"]+tfv; teq = np.sqrt(3)*hh; Eeq = 2*M["CFRP_QI"]["E"]*tfv/teq
    elems = []; cuts = 0
    def in_hole(s, a, cx):
        # rounded rectangle half sizes L/2, W/2 centred (0,0) in (s,a)
        dx, dy = abs(s)-(L/2-RC), abs(a)-(W/2-RC)
        if dx <= 0 and dy <= 0: return abs(s) < L/2 and abs(a) < W/2
        if dx <= 0: return abs(a) < W/2 and abs(s) < L/2
        if dy <= 0: return abs(s) < L/2 and abs(a) < W/2
        return dx*dx+dy*dy < RC*RC
    band_edge = 0.008
    for i in range(len(xl)-1):
        sm = 0.5*(xl[i]+xl[i+1])
        for j in range(nth):
            tc = th[j]+0.5*dth; sec = "SK"
            hit = False; band = False
            for tcen in h["theta_c"]:
                a = r*((tc-np.radians(tcen)+np.pi) % (2*np.pi)-np.pi)
                if case != "uncut" and in_hole(sm, a, 0): hit = True
                if case == "capped":
                    if abs(a) < W/2+band_edge and abs(a) > W/2 and abs(sm) < L/2: band = True       # long edge caps 8 mm wide
                    if abs(sm) > L/2 and abs(sm) < L/2+band_edge and abs(a) < W/2+band_edge+0.012: band = True   # hoop band at the cut ends
            if hit: cuts += 1; continue
            elems.append((i, j, "BD" if band else "SK"))
    return dict(xl=xl, th=th, nid=nid, coord=coord, elems=elems, teq=teq, Eeq=Eeq, tf=tfv, hh=hh)

def deck(h, case, M_end, V_end, name, buckle=False, tf=None):
    B = build(h, case, tf); r = h["r"]; nth = h["nth"]; xl, th, nid = B["xl"], B["th"], B["nid"]
    used = set(); ee = []
    for k, (i, j, sec) in enumerate(B["elems"], 1):
        n = [nid[(i, j)], nid[(i, (j+1) % nth)], nid[(i+1, (j+1) % nth)], nid[(i+1, j)]]; ee.append((k, n, sec)); used |= set(n)
    used = sorted(used); L = ["*NODE"]
    for n in used: c = B["coord"][n-1]; L.append(f"{n},{c[0]:.6f},{c[1]:.6f},{c[2]:.6f}")
    L.append("*ELEMENT,TYPE=S4,ELSET=EALL")
    for k, n, sec in ee: L.append(f"{k},{n[0]},{n[1]},{n[2]},{n[3]}")
    for s in ("SK", "BD"):
        ids = [k for k, n, sc in ee if sc == s]
        if ids:
            L.append(f"*ELSET,ELSET={s}")
            for q in range(0, len(ids), 14): L.append(",".join(map(str, ids[q:q+14])))
    mc = M["CFRP_QI"]
    L += ["*MATERIAL,NAME=EQ", "*ELASTIC", f"{B['Eeq']:.6g},0.3", "*MATERIAL,NAME=CF", "*ELASTIC", f"{mc['E']*0.0025/B['teq']:.6g},0.3",
          f"*SHELL SECTION,ELSET=SK,MATERIAL=EQ", f"{B['teq']:.6g}"]
    if any(s == "BD" for _, _, s in ee): L += ["*SHELL SECTION,ELSET=BD,MATERIAL=CF", f"{B['teq']:.6g}"]   # same thickness (CalculiX fails to factor shells of unequal thickness sharing nodes): band modulus scaled to 2.5 mm CFRP membrane stiffness
    first = [nid[(0, j)] for j in range(nth)]; last = [nid[(len(xl)-1, j)] for j in range(nth)]
    L += ["*NSET,NSET=CLAMP"]+[",".join(map(str, first[q:q+14])) for q in range(0, nth, 14)]
    L += ["*NSET,NSET=ENDN"]+[",".join(map(str, last[q:q+14])) for q in range(0, nth, 14)]
    L += ["*BOUNDARY", "CLAMP,1,6"]
    # end ring loads: bending F_x = M z/sum z^2 ; shear tangential flow
    z = np.array([B["coord"][n-1][2] for n in last]); y = np.array([B["coord"][n-1][1] for n in last])
    Fx = M_end*z/np.sum(z**2); dth = th[1]-th[0]
    Fy = -V_end*dth/np.pi*np.sin(th)*np.cos(th); Fz = V_end*dth/np.pi*np.sin(th)**2
    L += ["*STEP"+(",PERTURBATION" if buckle else ""), "*BUCKLE" if buckle else "*STATIC"]
    if buckle: L.append("4")
    L.append("*CLOAD")
    for n, fx, fy, fz in zip(last, Fx, Fy, Fz): L += [f"{n},1,{fx:.6g}", f"{n},2,{fy:.6g}", f"{n},3,{fz:.6g}"]
    if buckle: L += ["*NODE FILE", "U"]
    else: L += ["*EL PRINT,ELSET=EALL", "S"]
    L.append("*END STEP"); path = os.path.join(FE, name+".inp"); open(path, "w").write("\n".join(L)+"\n")
    return B, ee

def post(h, B, ee, name):
    d = parse_dat(os.path.join(FE, name+".dat")); S = d[("stresses", "EALL")]
    tf, hh, teq = B["tf"], B["hh"], B["teq"]; r = h["r"]
    n = S.shape[0]//8; S = S[:, 2:8].reshape(n, 8, 6); top = S[:, :4].mean(1); bot = S[:, 4:].mean(1)
    m = 0.5*(top+bot); b = 0.5*(top-bot)
    sec = np.array([s for _, _, s in ee]); ids = np.arange(n)
    cx = np.array([[np.mean([B["coord"][q-1][c] for q in nn]) for c in range(3)] for _, nn, _ in ee])
    nrm = np.stack([np.zeros(n), cx[:, 1], cx[:, 2]], 1); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    f1 = np.where((sec == "SK")[:, None], m*teq/(2*tf)+b*hh/(2*tf), top*teq/0.0025); f2 = np.where((sec == "SK")[:, None], m*teq/(2*tf)-b*hh/(2*tf), bot*teq/0.0025)
    # transverse shear from traction on the shell normal (core shear estimate: the equivalent plate carries Q over t_eq; core carries it over h)
    tr = np.einsum("nij,nj->ni", np.stack([S[:, 0, [0, 3, 4]], S[:, 0, [3, 1, 5]], S[:, 0, [4, 5, 2]]], 1), nrm)
    tau = np.linalg.norm(tr-np.einsum("ni,ni->n", tr, nrm)[:, None]*nrm, axis=1)*(teq/hh)
    win = np.abs(cx[:, 0]-h["xc"]) < h["L"]/2+0.06      # evaluate near the hatch only (free-end and clamp end effects excluded)
    f1, f2, sec, tau = f1[win], f2[win], sec[win], tau[win]
    allf = np.concatenate([f1, f2]); sk = np.concatenate([sec == "SK", sec == "SK"])
    vmf = vm(allf)
    return dict(sx_max_MPa=float(allf[:, 0].max()/1e6), sx_min_MPa=float(allf[:, 0].min()/1e6), vm_max_MPa=float(vmf.max()/1e6), vm_sk_max_MPa=float(vmf[sk].max()/1e6),
                tau_core_max_MPa=float(tau[sec == "SK"].max()/1e6), tau_core_p99_MPa=float(np.percentile(tau[sec == "SK"], 99)/1e6), n_elem=int(win.sum())), dict(cx=cx[win], f1=f1, f2=f2, sec=sec, tau=tau)

def run_hatch(key, tf_override=None, cases=("uncut", "open", "capped"), do_buckle=True):
    h = HATCHES[key]; z = (json.load(open(os.environ["HATCH_LOADS"])) if os.environ.get("HATCH_LOADS") else SZ["loads"])[h["zone"]]; Mh, V = z["M_ult"], z["V_ult"]; res = {"hatch": h["name"], "M_ult_Nm": Mh, "V_ult_N": V, "r_m": h["r"], "cases": {}}
    for sg in h["signs"]:
        for case in cases:
            nm = f"hatch_{key}_{case}_{'p' if sg > 0 else 'n'}" + (f"_t{int(tf_override*1e6)}" if tf_override else "")
            M_end = sg*Mh+0.35*V   # end moment so that bending at hatch centre = sg*Mh with shear V
            B, ee = deck(h, case, M_end, V, nm, tf=tf_override); run_ccx(nm+".inp"); p, _ = post(h, B, ee, nm)
            if do_buckle:
                nb = nm+"_bk"; deck(h, case, M_end, V, nb, buckle=True, tf=tf_override)
                run_ccx(nb+".inp"); fct = buckling_factors(os.path.join(FE, nb+".dat")) or buckling_factors(os.path.join(FE, nb+".12d")); p["buckle_factors"] = fct[:3]
            res["cases"][f"{case}_{'+' if sg > 0 else '-'}M"] = p; print(key, case, sg, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in p.items()}, flush=True)
    return res
if __name__ == "__main__":
    keys = sys.argv[1:] or list(HATCHES); out = {}
    for k in keys: out[k] = run_hatch(k)
    json.dump(out, open(os.path.join(OUT, "hatch_results_%s.json" % "_".join(keys)), "w"), indent=1)
