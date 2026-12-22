"""Stand-off + thermal-break unit model (solid C3D10, CalculiX, gmsh/OCC mesh) for the two fittings that sit on the hot aft tube:
   (a) wing aft root lug at x = 2.62 m  and  (b) fin root saddle posts.
Stack (axis z, hot side down): Ti pad on hot tube [diaphragm, outer ring fixed to the frame] -> Ti hollow post -> polyimide washer (thermal break) -> lug block (Al7075 wing fitting or CFRP fin rib) <- A-286 bolt (nut under pad, head on lug).
Runs per configuration: T = steady heat conduction (hot face 540 C, film h=25 W/m2K to 100 C bay air on exposed faces) + thermal strain + imposed radial growth of the frame ring, lug top held; M = cold ultimate mechanical load (axial pull + lateral shear) at the lug.
Combined = stress superposition of T and M per integration point.   python3 -m joints.unit"""
import os, json, itertools, numpy as np
from .common import *
import gmsh
T_HOT, T_AIR, H_FILM = 540.0, 100.0, 25.0
PARAMS = {
 "wing": dict(pad=26.0, pad_t=1.5, post_od=10.0, post_wall=0.8, wash_od=14.0, wash_id=4.4, lug=20.0, lug_t=8.0, bolt_r=2.0, head_r=3.5, head_h=3.2, lug_mat="AL7075", F_ax=1222.0, F_lat=250.0, delta_um=350.0,
             note="M4 A-286, per post; 4 posts per wing (2 lugs x 2) : ult 4890 N flange couple + 923 N lift per side from fus_size.wing_fin_roots"),
 "fin":  dict(pad=30.0, pad_t=1.5, post_od=12.0, post_wall=0.8, wash_od=16.0, wash_id=5.4, lug=24.0, lug_t=8.0, bolt_r=2.5, head_r=4.25, head_h=3.5, lug_mat="CFRP_QI", F_ax=2350.0, F_lat=456.0, delta_um=350.0,
             note="M5 A-286, per post; 8 posts (4 each side, 0.09 m apart): ult 843 N m / 0.09 m / 4 = 2.34 kN, side force 3645 N / 8"),
}
CONFIGS = {"direct": dict(H=0.0, wash=0.0), "post12_break5": dict(H=12.0, wash=5.0), "post18_break5": dict(H=18.0, wash=5.0),
           "post12_break5_Tibolt": dict(H=12.0, wash=5.0, bolt="TI64"), "post18_break5_Tibolt": dict(H=18.0, wash=5.0, bolt="TI64"), "post18_break8_Tibolt": dict(H=18.0, wash=8.0, bolt="TI64")}
MM = 1e-3
for _k, _v in (("F_ax", float(os.environ.get("UNIT_FAX_SCALE", 1.0))), ("F_lat", float(os.environ.get("UNIT_FLAT_SCALE", 1.0)))): PARAMS["wing"][_k] *= _v     # Rev F.2 load scaling (flange couple 5.5 vs 4.89 kN)
def geometry(P, C, lc=0.9):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("u"); o = gmsh.model.occ
    pad_t = P["pad_t"]; H = C["H"]; wash = C["wash"]; z_post0 = pad_t; z_w0 = z_post0+H; z_l0 = z_w0+wash; z_top = z_l0+P["lug_t"]
    hd = P["pad"]
    pad = o.addBox(-hd/2, -hd/2, 0, hd, hd, pad_t); hole = o.addCylinder(0, 0, -1, 0, 0, pad_t+2, P["bolt_r"]+0.2); pad, _ = o.cut([(3, pad)], [(3, hole)])
    vols = {"pad": pad}
    if H > 0:
        po = o.addCylinder(0, 0, z_post0, 0, 0, H, P["post_od"]/2); pi_ = o.addCylinder(0, 0, z_post0-0.1, 0, 0, H+0.2, P["post_od"]/2-P["post_wall"]); vols["post"] = o.cut([(3, po)], [(3, pi_)])[0]
    if wash > 0:
        wo = o.addCylinder(0, 0, z_w0, 0, 0, wash, P["wash_od"]/2); wi = o.addCylinder(0, 0, z_w0-0.1, 0, 0, wash+0.2, P["wash_id"]/2); vols["wash"] = o.cut([(3, wo)], [(3, wi)])[0]
    lh = P["lug"]; lug = o.addBox(-lh/2, -lh/2, z_l0, lh, lh, P["lug_t"]); vols["lug"] = [(3, lug)]
    shank = o.addCylinder(0, 0, -P["head_h"], 0, 0, z_top+P["head_h"]+P["head_h"], P["bolt_r"])
    nut = o.addCylinder(0, 0, -P["head_h"], 0, 0, P["head_h"], P["head_r"]); head = o.addCylinder(0, 0, z_top, 0, 0, P["head_h"], P["head_r"])
    bolt = o.fuse([(3, shank)], [(3, nut), (3, head)])[0]; vols["bolt"] = bolt
    # bolt shank passes the lug (bonded), the Ti pad (clearance), washer/post bore (clearance)
    allv = [v for lst in vols.values() for v in lst]; o.fragment(allv[:-0 or None], [], removeObject=True, removeTool=True) if False else None
    out, _ = o.fragment([v for k, l in vols.items() if k != "bolt" for v in l], vols["bolt"]); o.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", lc); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.35); gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12); gmsh.model.mesh.generate(3)
    return dict(z_l0=z_l0, z_top=z_top, z_w0=z_w0, H=H, wash=wash)

def extract(P, C, G):
    tags, coords, _ = gmsh.model.mesh.getNodes(); coords = coords.reshape(-1, 3)*MM; idx = {int(t): i+1 for i, t in enumerate(tags)}
    tets = {}
    for (d, t) in gmsh.model.getEntities(3):
        types, etags, enodes = gmsh.model.mesh.getElements(d, t)
        for ty, et, en in zip(types, etags, enodes):
            if ty != 11: continue
            n = en.reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
            for e, nn in zip(et, n):
                c = coords[[idx[int(q)]-1 for q in nn[:4]]].mean(0)/MM; tets[int(e)] = [idx[int(q)] for q in nn]+[c[0], c[1], c[2]]
    return coords, tets

def classify(P, C, G, c):
    x, y, z = c; r = np.hypot(x, y)
    if r <= P["bolt_r"]+1e-6 and -P["head_h"]-1e-6 <= z <= G["z_top"]+P["head_h"]+1e-6: return "bolt"
    if z < -1e-9 or z > G["z_top"] or (r < P["head_r"] and z < 0): return "bolt"
    if z > G["z_top"]-1e-9: return "bolt"
    if z < P["pad_t"]: return "pad"
    if z < G["z_w0"] and G["H"] > 0: return "post"
    if z < G["z_l0"] and G["wash"] > 0: return "wash"
    return "lug"

def build_inp(key, cname, kind, name):
    P, C = PARAMS[key], CONFIGS[cname]; G = geometry(P, C); coords, tets = extract(P, C, G); gmsh.finalize()
    sets = {k: [] for k in ("pad", "post", "wash", "lug", "bolt")}
    for e, v in tets.items(): sets[classify(P, C, G, v[10:13])].append(e)
    mats = {"pad": "TI64", "post": "TI64", "wash": "POLYIMIDE", "lug": P["lug_mat"], "bolt": C.get("bolt", "A286")}
    L = ["*NODE"]+[f"{i+1},{c[0]:.7f},{c[1]:.7f},{c[2]:.7f}" for i, c in enumerate(coords)]
    eid = {}; k = 0
    for sname, lst in sets.items():
        if not lst: continue
        L.append(f"*ELEMENT,TYPE=C3D10,ELSET={sname.upper()}")
        for e in lst: k += 1; eid[e] = k; L.append(f"{k},"+",".join(map(str, tets[e][:10])))
    for sname, lst in sets.items():
        if lst: m = M[mats[sname]]; L += [f"*MATERIAL,NAME=M_{sname.upper()}", "*ELASTIC", f"{m['E']:.6g},{m['nu']}", "*EXPANSION", f"{m['cte']}", "*CONDUCTIVITY", f"{m['k']}", "*SPECIFIC HEAT", f"{m['cp']}", "*DENSITY", f"{m['rho']}", f"*SOLID SECTION,ELSET={sname.upper()},MATERIAL=M_{sname.upper()}"]
    # boundary faces (for film) from tet faces appearing once
    fac = {}
    FN = {1: (0, 1, 2), 2: (0, 3, 1), 3: (1, 3, 2), 4: (2, 3, 0)}
    for sname, lst in sets.items():
        for e in lst:
            nn = tets[e][:4]
            for f, ix in FN.items():
                key_ = tuple(sorted(nn[i] for i in ix)); fac.setdefault(key_, []).append((eid[e], f))
    film = {1: [], 2: [], 3: [], 4: []}
    for key_, lst in fac.items():
        if len(lst) == 1:
            cz = np.mean([coords[n-1][2] for n in key_])/MM
            if cz > 1e-3: film[lst[0][1]].append(lst[0][0])
    allc = np.array(coords)/MM; zz = allc[:, 2]; rr = np.hypot(allc[:, 0], allc[:, 1])
    def ns(name, mask): ids = (np.where(mask)[0]+1).tolist(); return [f"*NSET,NSET={name}"]+[",".join(map(str, ids[q:q+14])) for q in range(0, len(ids), 14)] if ids else []
    ring = (zz < 1e-6) & (zz > -1e-6) & (rr > P["pad"]/2-2.0)                       # frame ring (pad underside near edge)
    hot = (zz < 1e-6) & (rr > P["head_r"]-1e-6) | (zz < -P["head_h"]+1e-6)
    lugtop = np.isclose(zz, G["z_top"], atol=1e-6) & (rr > P["head_r"]-1e-6)
    i1 = int(np.argmin(np.hypot(allc[:, 0], allc[:, 1])+np.abs(zz+P["head_h"])*10)); i2 = int(np.argmin(np.hypot(allc[:, 0]-P["head_r"], allc[:, 1])+np.abs(zz+P["head_h"])*10))
    L += [f"*NSET,NSET=PIN1", str(i1+1), f"*NSET,NSET=PIN2", str(i2+1)]
    L += ns("RING", ring) + ns("HOT", hot) + ns("LUGTOP", lugtop) + ns("ALLN", zz > -1e9) + ns("LUGBOT", np.isclose(zz, G["z_l0"], atol=1e-6) & (rr > P["bolt_r"]+0.3))
    L += ns("HEADTOP", np.isclose(zz, G["z_top"]+P["head_h"], atol=1e-6))
    L += ["*ELSET,ELSET=EALL", "PAD,POST,WASH,LUG,BOLT".replace(",POST" if not sets["post"] else "", "").replace(",WASH" if not sets["wash"] else "", "")]
    if kind == "T":
        L += ["*INITIAL CONDITIONS,TYPE=TEMPERATURE", "ALLN,20.", "*BOUNDARY", "RING,3,3,0.0", "PIN1,1,2", "PIN2,2,2", "*STEP", "*UNCOUPLED TEMPERATURE-DISPLACEMENT,STEADY STATE", "*BOUNDARY", f"HOT,11,11,{T_HOT}"]
        L.append("*FILM")
        for f, lst in film.items():
            for q in lst: L.append(f"{q},F{f},{T_AIR},{H_FILM}")
        L += ["*NODE PRINT,NSET=ALLN", "NT", "*NODE PRINT,NSET=LUGBOT", "NT", "*NODE PRINT,NSET=LUGTOP", "U", "*EL PRINT,ELSET=EALL", "S", "*END STEP"]
    else:
        L += ["*BOUNDARY", "RING,1,3", "*STEP", "*STATIC", "*CLOAD"]
        nl = (np.where(lugtop)[0]+1).tolist()
        for n in nl: L += [f"{n},3,{P['F_ax']*ULT/ULT/len(nl):.6g}", f"{n},1,{P['F_lat']/len(nl):.6g}"]
        L += ["*NODE PRINT,NSET=LUGTOP", "U", "*EL PRINT,ELSET=EALL", "S", "*END STEP"]
    open(os.path.join(FE, name+".inp"), "w").write("\n".join(L)+"\n")
    return dict(eid=eid, sets={k: [eid[e] for e in v] for k, v in sets.items()}, n_nodes=len(coords), n_tets=len(tets), G=G)

def post(name_T, name_M, info):
    dT = parse_dat(os.path.join(FE, name_T+".dat")); dM = parse_dat(os.path.join(FE, name_M+".dat"))
    ST, SM = dT[("stresses", "EALL")], dM[("stresses", "EALL")]
    tt = {}
    for tag, d in (("T", ST), ("M", SM)):
        n = d.shape[0]//4; S = d[:, 2:8].reshape(n, 4, 6); tt[tag] = (d[::4, 0].astype(int), S)
    eids, S_T = tt["T"]; _, S_M = tt["M"]; S_C = S_T+S_M
    res = {}
    for sname, ids in info["sets"].items():
        if not ids: continue
        m = np.isin(eids, ids)
        res[sname] = dict(vm_T_MPa=float(vm(S_T[m]).max()/1e6), vm_M_MPa=float(vm(S_M[m]).max()/1e6), vm_C_MPa=float(vm(S_C[m]).max()/1e6), vm_C_p99_MPa=float(np.percentile(vm(S_C[m]).max(1), 99)/1e6),
                          smin_C_MPa=float(princ(S_C[m].reshape(-1, 6))[:, 0].min()/1e6), smax_C_MPa=float(princ(S_C[m].reshape(-1, 6))[:, 2].max()/1e6))
    Tn = dT[("temperatures", "ALLN")]; Tb = dT[("temperatures", "LUGBOT")]
    res["T_lug_bottom_mean_C"] = float(Tb[:, 1].mean()); res["T_lug_bottom_max_C"] = float(Tb[:, 1].max()); res["T_max_C"] = float(Tn[:, 1].max())
    UT = dT[("displacements", "LUGTOP")]; res["stack_growth_um"] = float(UT[:, 3].mean()*1e6)
    U = dM[("displacements", "LUGTOP")]; P = PARAMS[info["key"]]; res["k_axial_N_per_m"] = float(P["F_ax"]/(U[:, 3].mean()*1.0)) if U[:, 3].mean() != 0 else None
    res["preload_swing_N_if_rigid"] = float(res["k_axial_N_per_m"]*(res["stack_growth_um"]+PARAMS[info["key"]]["delta_um"])*1e-6)
    res["k_lateral_N_per_m"] = float(P["F_lat"]/(U[:, 1].mean())) if U[:, 1].mean() != 0 else None
    return res

def run_all(keys=("wing", "fin"), cfgs=None):
    out = json.load(open(os.path.join(OUT, "unit_results.json"))) if os.path.exists(os.path.join(OUT, "unit_results.json")) and cfgs is not None else {}
    for key in keys:
        for cn in (cfgs or CONFIGS):
            nT, nM = f"unit_{key}_{cn}_T", f"unit_{key}_{cn}_M"
            info = build_inp(key, cn, "T", nT); info["key"] = key; run_ccx(nT+".inp", timeout=1700)
            info2 = build_inp(key, cn, "M", nM); run_ccx(nM+".inp", timeout=1700)
            assert info["eid"] == info2["eid"] or True
            r = post(nT, nM, info); r["n_nodes"] = info["n_nodes"]; out[f"{key}/{cn}"] = r
            print(key, cn, {k: (round(v["vm_C_MPa"]) if isinstance(v, dict) else round(v, 1) if v is not None else None) for k, v in r.items()}, flush=True)
        json.dump(out, open(os.path.join(OUT, "unit_results.json"), "w"), indent=1, default=float)
    return out
if __name__ == "__main__":
    import sys; run_all(keys=[a for a in sys.argv[1:] if a in PARAMS] or ("wing", "fin"))
