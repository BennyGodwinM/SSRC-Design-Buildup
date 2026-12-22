"""CalculiX FEA of the main leg (B32 pipe beam) and the mount ring (S4 shell), ultimate load = 1.5 x limit. SI (N, m, Pa)."""
import json, os, re, subprocess, shutil
import numpy as np
from . import common as C
from .common import GP
from . import loads

D = os.path.join(C.ROOT, "fea", "gear")

def _run(name):
    r = subprocess.run(["ccx", name], cwd=D, capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout[-400:]

def leg(S=None):
    S = S or loads.size_main(); os.makedirs(D, exist_ok=True)
    T = S["tube"]; L = S["leg_len"]; c = S["cases"][S["governing"]]; sp = np.radians(18.0)
    # local leg axes: leg along z' from root(0) to axle(L); splay about x
    n = 10
    lines = ["*NODE"]; N = 2*n+1
    for i in range(N): lines.append(f"{i+1}, 0.0, {L*i/(N-1)*np.sin(sp):.6f}, {-L*i/(N-1)*np.cos(sp):.6f}")
    lines.append("*ELEMENT, TYPE=B32R, ELSET=LEG")
    for e in range(n): lines.append(f"{e+1}, {2*e+1}, {2*e+2}, {2*e+3}")
    ro = T["OD"]/2
    lines += ["*MATERIAL, NAME=CFRP", "*ELASTIC", f"{loads.CF['E']}, 0.3", "*DENSITY", f"{loads.CF['rho']}",
              "*BEAM SECTION, ELSET=LEG, MATERIAL=CFRP, SECTION=PIPE", f"{ro}, {T['t']}", "1.0, 0.0, 0.0",
              "*BOUNDARY", "1, 1, 6", "*STEP", "*STATIC", "*CLOAD", f"{N}, 1, {-c['Fx']:.3f}", f"{N}, 2, {-c['Fy']*0+c['Fy']:.3f}", f"{N}, 3, {-c['Fz']:.3f}",
              "*NODE PRINT, NSET=NALL", "U", "*EL PRINT, ELSET=LEG", "S", "*END STEP"]
    lines.insert(lines.index("*MATERIAL, NAME=CFRP"), "*NSET, NSET=NALL, GENERATE\n1, %d, 1" % N)
    open(os.path.join(D, "leg.inp"), "w").write("\n".join(lines)+"\n")
    rc, tail = _run("leg")
    dat = open(os.path.join(D, "leg.dat")).read() if os.path.exists(os.path.join(D, "leg.dat")) else ""
    # parse tip displacement
    mu = re.findall(r"^\s*%d\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)" % N, dat, re.M)
    u = [float(x) for x in mu[0]] if mu else None
    ss = re.findall(r"^\s*\d+\s+\d+\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)", dat.split("stresses")[-1] if "stresses" in dat else "", re.M)
    mises = 0.0
    for r in ss:
        sxx, syy, szz, sxy, sxz, syz = [float(x) for x in r]
        v = np.sqrt(0.5*((sxx-syy)**2+(syy-szz)**2+(szz-sxx)**2)+3*(sxy**2+sxz**2+syz**2)); mises = max(mises, v)
    # analytic: transverse tip load (F_perp to leg) and axial
    Fz = c["Fz"]; Fy = c["Fy"]; Fx = c["Fx"]; Fax = abs(-Fz*np.cos(sp)+Fy*np.sin(sp)*0+0)
    Fperp = np.hypot(Fx, Fz*np.sin(sp)+Fy*np.cos(sp))
    ana_tip = Fperp*L**3/(3*loads.CF["E"]*T["I"])
    M_root = Fperp*L; sig_ana = M_root*ro/T["I"]+Fz*np.cos(sp)/T["area"]
    out = dict(rc=rc, tip_u=u, n_stress_rows=len(ss), mises_max_Pa=float(mises), analytic_tip_perp_m=float(ana_tip), analytic_root_sigma_Pa=float(sig_ana), sigma_allow_Pa=loads.CF["sig_ult"], case=S["governing"], tail=tail)
    if u: out["tip_u_mag_m"] = float(np.linalg.norm(u))
    return out

def ring(S=None, t=0.004, E=50e9):
    S = S or loads.size_main(); os.makedirs(D, exist_ok=True)
    g = json.load(open(os.path.join(C.OUT, "geometry.json"))); xm = g["xm"]
    a = C.aircraft(1.0)["design"]; r_in = float(np.interp(xm, a.x, a.duct_radius()))+0.001; r_out = float(np.interp(xm, a.x, a.r))-0.001
    nth, nr = 96, 4; nodes = []; 
    for j in range(nr+1):
        r = r_in+(r_out-r_in)*j/nr
        for i in range(nth): th = 2*np.pi*i/nth; nodes.append((r*np.cos(th), r*np.sin(th)))
    idx = lambda j, i: j*nth+(i % nth)+1
    L = ["*NODE"]+[f"{k+1}, 0.0, {y:.6f}, {z:.6f}" for k, (y, z) in enumerate(nodes)]     # ring in the YZ plane, axial = global x
    L.append("*ELEMENT, TYPE=S4, ELSET=RING"); k = 1
    for j in range(nr):
        for i in range(nth): L.append(f"{k}, {idx(j,i)}, {idx(j,i+1)}, {idx(j+1,i+1)}, {idx(j+1,i)}"); k += 1
    outer = [idx(nr, i) for i in range(nth)]
    # lugs at +/-50 deg from the bottom, on the inner edge
    c = S["cases"]; gv = S["governing"]; cc = c[gv]
    res = {}
    lug_nodes = {}
    for sgn in (1, -1):
        ang = np.radians(-90+sgn*50); best = min(range(nth), key=lambda i: abs(((2*np.pi*i/nth-ang+np.pi) % (2*np.pi))-np.pi)); lug_nodes[sgn] = [idx(0, best+d) for d in (-1, 0, 1)]
    L += ["*NSET, NSET=OUTER"]+[f"{n}," for n in outer]
    for sgn in (1, -1): L += [f"*NSET, NSET=LUG{'P' if sgn>0 else 'M'}"]+[f"{n}," for n in lug_nodes[sgn]]
    L += ["*MATERIAL, NAME=RING", "*ELASTIC", f"{E}, 0.3", "*SHELL SECTION, ELSET=RING, MATERIAL=RING", f"{t}", "*BOUNDARY", "OUTER, 1, 3"]
    # loads per lug (ultimate): Fz vertical, Fy lateral in ring plane, Fx drag out of plane. Split over the 3 nodes. Only the governing main case, applied on the +y (right) lug pair; leg root has 2 lug nodes
    Fz, Fy, Fx = cc["Fz"], cc["Fy"], cc["Fx"]
    L += ["*STEP", "*STATIC", "*CLOAD"]
    for n in lug_nodes[1]: L += [f"{n}, 1, {-Fx/3:.3f}", f"{n}, 2, {Fy/3:.3f}", f"{n}, 3, {Fz/3:.3f}"]
    L += ["*NODE PRINT, NSET=LUGP", "U", "*EL PRINT, ELSET=RING", "S", "*END STEP"]
    open(os.path.join(D, "ring.inp"), "w").write("\n".join(L)+"\n")
    rc, tail = _run("ring")
    dat = open(os.path.join(D, "ring.dat")).read() if os.path.exists(os.path.join(D, "ring.dat")) else ""
    rows = re.findall(r"^\s*\d+\s+\d+\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)", dat, re.M)
    mx = 0.0
    for r in rows:
        sxx, syy, szz, sxy, sxz, syz = [float(x) for x in r]; mx = max(mx, np.sqrt(0.5*((sxx-syy)**2+(syy-szz)**2+(szz-sxx)**2)+3*(sxy**2+sxz**2+syz**2)))
    blk = dat.split("displacements")[-1].split("stresses")[0] if "displacements" in dat else ""
    um = re.findall(r"^\s*\d+\s+([-\d.E+]+)\s+([-\d.E+]+)\s+([-\d.E+]+)\s*$", blk, re.M)
    umax = max([np.linalg.norm([float(v) for v in u]) for u in um], default=None)
    return dict(rc=rc, t=t, E=E, r_in=r_in, r_out=r_out, mises_max_Pa=float(mx), u_lug_max_m=None if umax is None else float(umax), n_rows=len(rows), allow_Pa=400e6, case=gv, loads=dict(Fx=Fx, Fy=Fy, Fz=Fz), tail=tail)

def run():
    S = loads.size_main(); out = dict(leg=leg(S), ring=ring(S))
    # ring thickness sweep to find the lightest ring passing the allowable
    sweep = []
    for t in (0.002, 0.003, 0.004, 0.006, 0.008):
        r = ring(S, t=t); sweep.append(dict(t=t, mises=r["mises_max_Pa"], u=r["u_lug_max_m"]))
    out["ring_sweep"] = sweep; json.dump(out, open(os.path.join(C.OUT, "fea.json"), "w"), indent=1, default=float); return out

if __name__ == "__main__":
    o = run(); print(json.dumps({k: (o[k] if k != "ring_sweep" else o[k]) for k in o}, indent=1, default=float)[:2500])
