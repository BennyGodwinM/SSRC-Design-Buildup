"""Elevon hinge ear and control horn: solid C3D10 CalculiX models.
 (1) Hinge clevis ear (wing side): ear plate with the 2 mm hinge pin hole, cosine bearing pressure from the pin (R/2 per ear, ULT), root clamped.
 (2) Control horn: L-bracket, 38 mm arm to the pushrod hole (3 mm), 240 N ULT pushrod load, base bonded to the elevon spar (base fixed).
Loads from wingstruct hand checks (hinge reaction 151 N middle hinge ULT; pushrod 239.6 N; hinge-moment cap 4.5 N m x 1.5, servo stall 6 N m).   python3 -m joints.hinge"""
import os, json, numpy as np
from .common import *
import gmsh
MM = 1e-3
R_HINGE, F_PUSH, ARM = 151.0, 240.0, 38.0
def mesh_to_inp(name, mat, load_nodes_fn, fix_fn, lc, extra=None):
    tags, coords, _ = gmsh.model.mesh.getNodes(); coords = coords.reshape(-1, 3)*MM; idx = {int(t): i+1 for i, t in enumerate(tags)}
    els = []
    for (d, t) in gmsh.model.getEntities(3):
        ty, et, en = gmsh.model.mesh.getElements(d, t)
        for a, b, c in zip(ty, et, en):
            if a == 11: els += [[idx[int(q)] for q in row] for row in c.reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]]
    m = M[mat]; L = ["*NODE"]+[f"{i+1},{c[0]:.7f},{c[1]:.7f},{c[2]:.7f}" for i, c in enumerate(coords)]+["*ELEMENT,TYPE=C3D10,ELSET=EALL"]+[f"{k+1},"+",".join(map(str, e)) for k, e in enumerate(els)]
    L += ["*MATERIAL,NAME=MM", "*ELASTIC", f"{m['E']:.6g},{m['nu']}", "*SOLID SECTION,ELSET=EALL,MATERIAL=MM"]
    c = coords/MM; fix = fix_fn(c); L += ["*NSET,NSET=FIX"]+[",".join(map(str, (np.where(fix)[0]+1)[q:q+14])) for q in range(0, int(fix.sum()), 14)]
    ln, w = load_nodes_fn(c); L += ["*NSET,NSET=LOADN"]+[",".join(map(str, ln[q:q+14])) for q in range(0, len(ln), 14)]
    L += ["*BOUNDARY", "FIX,1,3", "*STEP", "*STATIC", "*CLOAD"] + [f"{n},{d},{f:.6g}" for n, vec in zip(ln, w) for d, f in zip((1, 2, 3), vec) if abs(f) > 0]
    L += ["*NODE PRINT,NSET=LOADN", "U", "*EL PRINT,ELSET=EALL", "S", "*END STEP"]; open(os.path.join(FE, name+".inp"), "w").write("\n".join(L)+"\n")
    return len(coords), len(els), coords, els

def ear(mat, t=1.0, name=None, e_over_d=2.0):
    d = 2.0; w = 2*e_over_d*d/2*2/2*1.0   # ear width = 2 e = 2*(e/D)*D/... e/D=2 -> edge distance 4 mm -> width 8 mm
    wid = 2*e_over_d*d; hc = 6.0   # hole centre 6 mm above the root
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("e"); o = gmsh.model.occ
    box = o.addBox(-wid/2, 0, 0, wid, hc, t); top = o.addCylinder(0, hc, 0, 0, 0, t, wid/2); body = o.fuse([(3, box)], [(3, top)])[0]
    hole = o.addCylinder(0, hc, -1, 0, 0, t+2, d/2); res = o.cut(body, [(3, hole)])[0]; o.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.35); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.12); gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24); gmsh.model.mesh.generate(3)
    name = name or f"hinge_ear_{mat}"
    def fix(c): return c[:, 1] < 1e-6
    def load(c):
        rr = np.hypot(c[:, 0], c[:, 1]-hc); on = np.where(np.abs(rr-d/2) < 1e-3)[0]
        # pin bearing: p = p0 cos(phi) on the half of the hole facing +y (load pulls the ear along +y, away from the root: pin pushes toward +y)
        phi = np.arctan2(c[on, 0], c[on, 1]-hc); sel = np.abs(phi) < np.pi/2; on, phi = on[sel], phi[sel]
        wts = np.cos(phi); wts = wts/wts.sum()    # nodal share of the cosine pressure (uniform in angle ~ nodes); resultant along y
        Fy = R_HINGE/2*ULT/ULT; return [int(n+1) for n in on], [(f*Fy*np.sin(p)*0.0+0.0, f*Fy*np.cos(p)*0+f*Fy, 0.0) for f, p in zip(wts, phi)]
    n, ne, coords, els = mesh_to_inp(name, mat, load, fix, 0.35); gmsh.finalize(); run_ccx(name+".inp")
    d_ = parse_dat(os.path.join(FE, name+".dat")); S = d_[("stresses", "EALL")]; ne_ = S.shape[0]//4; S6 = S[:, 2:8].reshape(ne_, 4, 6); v = vm(S6).max(1); U = d_[("displacements", "LOADN")]
    ctr = np.array([[coords[q-1] for q in els[int(e)-1][:4]] for e in S[::4, 0]]).mean(1)/MM
    near = np.hypot(ctr[:, 0], ctr[:, 1]-6.0) < 2.4        # hole edge region
    s1 = princ(S6.reshape(-1, 6))[:, 2].reshape(ne_, 4).max(1)
    nominal_net = (R_HINGE/2)/((wid-d)*MM*t*MM); mm = M[mat]
    return dict(mat=mat, t_mm=t, width_mm=wid, n_nodes=n, vm_max_MPa=float(v.max()/1e6), s1_max_MPa=float(s1.max()/1e6), s1_hole_MPa=float(s1[near].max()/1e6), Kt_net=float(s1[near].max()/nominal_net),
                nominal_net_MPa=float(nominal_net/1e6), bearing_nominal_MPa=float(R_HINGE/2/(d*MM*t*MM*1.0)/1e6*1e-6*1e6/1e6) if False else float((R_HINGE/2)/(d*MM*t*MM)/1e6), Fbr_MPa=float(mm["Fbr"]/1e6), Ft_MPa=float(mm["Ft"]/1e6), u_pin_um=float(np.abs(U[:, 1:]).max()*1e6))

def horn(mat, t=1.5, name=None, fillet=3.0):
    """Blade horn: 24 x 20 x 2 mm base plate bonded to the elevon spar (face z=0 fixed), blade 10 mm wide x t thick up to z = ARM+4 mm, 3 mm pushrod hole at z = ARM (arm 38 mm from the bond line).
    No fillet in the solid (sharp inside corner is singular): root stress is sampled 2-5 mm above the plate and compared with the nominal M/S x Kt(fillet r=3 mm)=1.5 (Peterson, ASSUMED)."""
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("h"); o = gmsh.model.occ
    zb = 2.0; plate = o.addBox(-12, -10, 0, 24, 20, zb); blade = o.addBox(-5, -t/2, zb, 10, t, ARM+4-zb); body = o.fuse([(3, plate)], [(3, blade)])[0]
    hole = o.addCylinder(0, -t/2-1, ARM, 0, t+2, 0, 1.5); res = o.cut(body, [(3, hole)])[0]; o.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 0.9); gmsh.option.setNumber("Mesh.MeshSizeMin", 0.2); gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 20); gmsh.model.mesh.generate(3)
    name = name or f"horn_{mat}"
    def fix(c): return c[:, 2] < 1e-6
    def load(c):
        rr = np.hypot(c[:, 0], c[:, 2]-ARM); on = np.where(np.abs(rr-1.5) < 1e-3)[0]; phi = np.arctan2(c[on, 2]-ARM, c[on, 0]); sel = np.cos(phi) > 0; on, phi = on[sel], phi[sel]
        wts = np.cos(phi); wts = wts/wts.sum(); return [int(n+1) for n in on], [(f*F_PUSH, 0.0, 0.0) for f in wts]
    n, ne, coords, els = mesh_to_inp(name, mat, load, fix, 0.9); gmsh.finalize(); run_ccx(name+".inp")
    d_ = parse_dat(os.path.join(FE, name+".dat")); S = d_[("stresses", "EALL")]; ne_ = S.shape[0]//4; S6 = S[:, 2:8].reshape(ne_, 4, 6); v = vm(S6).max(1); U = d_[("displacements", "LOADN")]
    ctr = np.array([[coords[q-1] for q in els[int(e)-1][:4]] for e in S[::4, 0]]).mean(1)/MM
    root = (ctr[:, 2] > zb+2.0) & (ctr[:, 2] < zb+5.0); hole = np.hypot(ctr[:, 0], ctr[:, 2]-ARM) < 3.2
    mm = M[mat]; defl = float(U[:, 1].mean()); k_tip = F_PUSH/abs(defl)
    nominal_root = F_PUSH*(ARM-zb-3.5)*MM/(t*MM*(10*MM)**2/6)
    return dict(mat=mat, t_mm=t, n_nodes=n, vm_max_MPa=float(v.max()/1e6), vm_root_MPa=float(v[root].max()/1e6), vm_hole_MPa=float(v[hole].max()/1e6), tip_defl_um=abs(defl)*1e6, k_tip_N_per_m=float(k_tip), k_rot_Nm_per_rad=float(k_tip*(ARM*MM)**2),
                bearing_MPa=float(F_PUSH/(3e-3*t*MM)/1e6), Fbr_MPa=float(mm["Fbr"]/1e6), Ft_MPa=float(mm["Ft"]/1e6), nominal_root_MPa=float(nominal_root/1e6),
                bond_peel_MPa=float(F_PUSH*ARM*MM/(24e-3)/(12e-3*20e-3)/1e6))
def run():
    out = {"ear": {}, "horn": {}}
    for mat in ("CFRP_QI", "AL7075", "TI64"):
        for t in (1.0, 1.5):
            out["ear"][f"{mat}_t{t}"] = ear(mat, t, f"hinge_ear_{mat}_{int(t*10)}"); print("ear", mat, t, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in out["ear"][f"{mat}_t{t}"].items()}, flush=True)
    for mat in ("AL7075", "TI64", "CFRP_QI"):
        for t in (1.5, 2.0):
            out["horn"][f"{mat}_t{t}"] = horn(mat, t, f"horn_{mat}_{int(t*10)}"); print("horn", mat, t, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in out["horn"][f"{mat}_t{t}"].items()}, flush=True)
    json.dump(out, open(os.path.join(OUT, "hinge_results.json"), "w"), indent=1); return out
if __name__ == "__main__": run()
