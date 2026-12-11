"""Fin (vertical tail) structural dynamics and flutter screening, driven by params/ssrc1.json -> vtail + fin_structure.

Two independent pieces:
 1. A CalculiX S8R *composite shell* model of the fin (CFRP skins / foam core, optional spar-cap strip), clamped at the root, giving
    bending and torsion natural frequencies, a static tip deflection under the ultimate side load, and its own mass.
 2. The NACA TN 4197 (Martin 1958) flutter-speed criterion, the standard preliminary-design screen for missile and rocket fins:
        V_f = a * sqrt( G_E / ( 1.337 AR^3 P (lam+1) / ( 2 (AR+2) (t/c)^3 ) ) )
    with P the ambient static pressure, AR the exposed aspect ratio of the fin, lam its taper, G_E the effective shear modulus.
    For a sandwich we take G_E from the torsion constant of the closed thin-walled section relative to a solid plate of the same
    thickness ratio: G_E = (8/3) G_skin t_s / h  (h = max thickness at the mean chord, t_s = single-skin thickness).
    It is a *screen* calibrated on experience, not a flutter analysis: it ignores root compliance (we apply a knock-down) and the
    transonic dip detail.  A proper unsteady (doublet-lattice / CFD-coupled) analysis and a ground vibration test are still required.
Acceptance used here: flutter Mach >= 1.15 x design Mach at both the 3 km test altitude (M 1.3 dive) and sea level (M 1.2 dive)
(MIL-A-8870C style 15 % speed margin), after a 0.8 knock-down on G_E for root and joint compliance.
"""
import os, re, json, subprocess, numpy as np
from .design import Design, load, ROOT, PARAMS
from .atmos import G0

E_SKIN, NU = 70e9, 0.30          # quasi-isotropic CFRP, normalised (not an allowable); G = E/(2(1+nu)) = 26.9 GPa
RHO_SKIN, RHO_CORE, E_CORE = 1550.0, 75.0, 92e6   # CFRP laminate, Rohacell 71 class foam (datasheet nominal)
KNOCK = 0.8
MARGIN = 1.15

def fin_params(P):
    f = dict(P.get("fin_structure", {}))
    f.setdefault("ts_mm", 0.9); f.setdefault("spar_cap_mm", 0.0); f.setdefault("spar_x0", 0.25); f.setdefault("spar_x1", 0.45)
    return f

def sandwich_GE(ts, h):
    G = E_SKIN/(2*(1+NU)); return (8.0/3.0)*G*ts/h

def martin_Mf(AR, lam, tc, G_E, p):
    """Flutter Mach number (V_f / a) from NACA TN 4197 at static pressure p [Pa]."""
    den = 1.337*AR**3*(lam+1)/(2*(AR+2)*tc**3)*p
    return float(np.sqrt(G_E/den))

def screen(P, ts_mm=None, spar_mm=None):
    d = Design(P); v = d.vtail; f = fin_params(P)
    ts = (ts_mm if ts_mm is not None else f["ts_mm"])*1e-3
    cmean = 0.5*(v["cr"]+v["ct"]); h = 4*v["tc"]*cmean*0.25*2     # max thickness at mean chord (lenticular, xi=0.5: 4*tc*c*0.25 = tc*c)
    h = v["tc"]*cmean
    GE = KNOCK*sandwich_GE(ts, h)
    out = {}
    for tag, hh, MD in (("3 km", 3000.0, 1.3), ("sea level", 0.0, 1.2)):
        from .atmos import isa
        T, pp, rho, a, _mu = isa(hh); pp = float(pp); a = float(a)
        Mf = martin_Mf(v["ar"], v["taper"], v["tc"], GE, pp)
        out[tag] = dict(Mf=Mf, M_design=MD, ratio=Mf/MD, p=pp, a=a, pass_=Mf >= MARGIN*MD)
    return dict(G_E=GE, h_mean=h, cmean=cmean, ts=ts, cases=out)

def fin_mass(P, ts_mm=None, spar_mm=None):
    """Fin mass [kg] from the layup: skins + foam + spar strip + fixed allowance (ribs/root fitting/hinge) calibrated so the
    frozen baseline (0.90 mm skins, no spar cap) reproduces mass_model.vtail_kg_m2_planform."""
    d = Design(P); v = d.vtail; f = fin_params(P)
    ts = (ts_mm if ts_mm is not None else f["ts_mm"])*1e-3; sp = (spar_mm if spar_mm is not None else f["spar_cap_mm"])*1e-3
    S2 = 2*v["area"]
    skin = S2*ts*RHO_SKIN                                          # both faces
    hbar = (2/3)*v["tc"]*0.5*(v["cr"]+v["ct"])                     # mean thickness over chord (lenticular)
    core = v["area"]*max(hbar-2*ts, 0.001)*RHO_CORE
    cbar = 0.5*(v["cr"]+v["ct"]); spar = 2*sp*(f["spar_x1"]-f["spar_x0"])*cbar*v["semi"]*RHO_SKIN
    base = P["mass_model"]["vtail_kg_m2_planform"]*v["area"]
    ts0 = 0.9e-3; skin0 = S2*ts0*RHO_SKIN; core0 = v["area"]*max(hbar-2*ts0, 0.001)*RHO_CORE   # same geometry at the baseline layup
    allow = base-skin0-core0
    return dict(total=skin+core+spar+allow, skin=skin, core=core, spar=spar, allowance=allow)

# ------------------------------------------------------------------ CalculiX shell model
def shell_deck(P, case_dir, name="fin_shell", nx=12, ny=14, load_N=None):
    d = Design(P); v = d.vtail; f = fin_params(P)
    ts = f["ts_mm"]*1e-3; sp = f["spar_cap_mm"]*1e-3
    cr, ct, semi, tc, x0 = v["cr"], v["ct"], v["semi"], v["tc"], v["x_le"]; tan = np.tan(v["sweep_le"])
    nid = {}; nodes = []
    for j in range(2*ny+1):
        eta = j/(2*ny); ch = cr+(ct-cr)*eta; xl = x0+tan*semi*eta
        for i in range(2*nx+1):
            n = len(nodes)+1; nid[(i, j)] = n; nodes.append((n, xl+ch*i/(2*nx), 0.0, eta*semi))
    els = []; secs = []
    for j in range(ny):
        for i in range(nx):
            I, J = 2*i, 2*j
            e = len(els)+1; els.append((e, nid[(I, J)], nid[(I+2, J)], nid[(I+2, J+2)], nid[(I, J+2)], nid[(I+1, J)], nid[(I+2, J+1)], nid[(I+1, J+2)], nid[(I, J+1)]))
            eta = (j+0.5)/ny; xi = (i+0.5)/nx; ch = cr+(ct-cr)*eta
            h = max(4*tc*ch*xi*(1-xi), 3e-3); hc = max(h-2*ts, 1.0e-3)
            t_out = ts+(sp if f["spar_x0"] <= xi <= f["spar_x1"] else 0.0)
            secs.append((e, t_out, hc))
    out = ["*NODE"]+[f"{n[0]}, {n[1]:.6f}, {n[2]:.6f}, {n[3]:.6f}" for n in nodes]
    out += ["*ELEMENT, TYPE=S8R, ELSET=EALL"]+[", ".join(map(str, e)) for e in els]
    out += ["*MATERIAL, NAME=CFRP", "*ELASTIC", f"{E_SKIN:.4e}, {NU}", "*DENSITY", f"{RHO_SKIN}",
            "*MATERIAL, NAME=FOAM", "*ELASTIC", f"{E_CORE:.4e}, 0.35", "*DENSITY", f"{RHO_CORE}"]
    for e, to, hc in secs:
        out += [f"*ELSET, ELSET=E{e}", str(e), f"*SHELL SECTION, ELSET=E{e}, COMPOSITE, OFFSET=0",
                f"{to:.6e}, 3, CFRP", f"{hc:.6e}, 3, FOAM", f"{to:.6e}, 3, CFRP"]
    root = [nid[(i, 0)] for i in range(2*nx+1)]
    tip_le, tip_te = nid[(0, 2*ny)], nid[(2*nx, 2*ny)]
    out += ["*NSET, NSET=ROOT"]+[", ".join(map(str, root[i:i+8])) for i in range(0, len(root), 8)]
    out += [f"*NSET, NSET=TIPLE", str(tip_le), "*NSET, NSET=TIPTE", str(tip_te), "*BOUNDARY", "ROOT, 1, 6"]
    area = v["area"]
    if load_N is None: load_N = 1.5*1.2e5*area*2.5*np.radians(4.0)
    p = load_N/area
    out += ["*STEP", "*STATIC", "*DLOAD", f"EALL, P, {p:.2f}", "*NODE PRINT, NSET=TIPLE", "U", "*NODE PRINT, NSET=TIPTE", "U", "*END STEP",
            "*STEP", "*FREQUENCY", "6", "*NODE PRINT, NSET=TIPLE", "U", "*NODE PRINT, NSET=TIPTE", "U", "*END STEP"]
    path = os.path.join(case_dir, name+".inp"); open(path, "w").write("\n".join(out)+"\n")
    return path, dict(load_N=load_N, p_Pa=p)

def run_shell(path):
    base = os.path.splitext(path)[0]
    r = subprocess.run(["ccx", "-i", os.path.basename(base)], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=500)
    dat = base+".dat"
    if not os.path.exists(dat): return dict(error=(r.stdout+r.stderr)[-600:])
    txt = open(dat).read(); res = {}
    # eigenvalues
    blk = txt.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T I C I P A T I O N")[0] if "E I G E N V A L U E" in txt else ""
    fr = re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", blk, re.M)
    res["freq_Hz"] = [round(float(x[3]), 1) for x in fr]
    # static tip displacement (first 'displacements' block belongs to the static step)
    pieces = re.split(r"displacements \(vx,vy,vz\) for set (\w+) and time\s+(\S+)", txt)
    # pieces: [pre, set, time, body, set, time, body, ...]
    disp = []
    for k in range(1, len(pieces), 3):
        s, tm, body = pieces[k], pieces[k+1], pieces[k+2]
        line = [ln for ln in body.splitlines() if ln.strip()][0].split()
        disp.append((s, float(tm), [float(z) for z in line[1:4]]))
    res["_disp"] = disp
    static = [x for x in disp if abs(x[1]-1.0) < 1e-6][:2]
    if static: res["tip_static_mm"] = [round(1e3*c, 2) for c in static[0][2]]
    # classify modes: eigenvector at TIPLE vs TIPTE (displacements normal to the plate = y). In-phase => bending, opposite => torsion
    modes = []
    freq_sets = [x for x in disp if x[1] > 1.0 or True]
    return res

def modal_classification(res):
    d = res.get("_disp", []); modes = []
    # after the static step, entries come in LE/TE pairs per mode
    seq = d[2:] if len(d) > 2 else []
    for k in range(0, len(seq)-1, 2):
        le, te = seq[k][2], seq[k+1][2]
        yl, yt = le[1], te[1]
        kind = "chordwise/in-plane" if max(abs(yl), abs(yt)) < 0.3*max(abs(le[0]), abs(te[0]), 1e-12) else ("bending" if yl*yt > 0 and abs(abs(yl)-abs(yt)) < 0.6*max(abs(yl), abs(yt)) else "torsion")
        modes.append(kind)
    return modes

def analyse(P=None, write=True):
    P = P or load(); case = os.path.join(ROOT, "fea"); os.makedirs(case, exist_ok=True)
    path, info = shell_deck(P, case); r = run_shell(path)
    modes = modal_classification(r); r.pop("_disp", None)
    r["mode_kind"] = modes
    sc = screen(P); m = fin_mass(P)
    d = Design(P); v = d.vtail; f = fin_params(P)
    # beam estimate of root skin stress at the ultimate side load (load acts ~40 % span above root); skin carries the bending on the box (0.5 cr wide)
    M = info["load_N"]*0.40*v["semi"]; hr = v["tc"]*v["cr"]; I = 2*(f["ts_mm"]*1e-3+f["spar_cap_mm"]*1e-3)*0.5*v["cr"]*(hr/2)**2
    sigma = M*(hr/2)/I
    out = dict(vtail=dict(area=v["area"], ar=v["ar"], tc=v["tc"], taper=v["taper"], semi=v["semi"], cr=v["cr"], ct=v["ct"]), layup=f, shell=r, screen=sc, mass=m, load_N=info["load_N"], root_skin_stress_MPa=sigma/1e6)
    if write: json.dump(out, open(os.path.join(ROOT, "analysis", "fin_flutter.json"), "w"), indent=1, default=float)
    return out

if __name__ == "__main__":
    o = analyse()
    print(json.dumps({k: o[k] for k in ("layup", "shell", "mass", "root_skin_stress_MPa")}, indent=1, default=float))
    for t, c in o["screen"]["cases"].items(): print(t, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in c.items()})
    print("G_E %.2f GPa" % (o["screen"]["G_E"]/1e9))
