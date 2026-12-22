"""Rev G.0 copy of fus_f1.py (zones from fusG.py). Fuselage FE on Rev F.1 (2.5 m) with the new load cases: belly pod cut-out (x 0.40-0.92 m, half-angle 40 deg ASSUMED, PR #78), main-gear one-wheel landing into the wing-root frames (x 1.72 m, PR #81),
wing-root shear and flange couple at the spar frames, engine, pull-up, buckling and thermal (aft tube 0.3 mm Ti / 0.25 mm Inconel). Results -> structlight/out/fus_f1.json.
SSRC_REV=F FUS_VARIANT=lean2 PYTHONPATH=src:. python3 -m structlight.fus_f1 [pod=0|1]   (afterwards: git checkout fuselage)"""
import os, sys, json
os.environ["SSRC_REV"] = "G"; os.environ["FUS_VARIANT"] = "lean2"
import numpy as np
from ssrc import fus_size as fs, fus_fea as ff
from ssrc.fus_core import FusGeom, MAT, OUT, ULT, LIM, G0
from structlight import fusG
fusG.apply(fs.DESIGN)
fs.DESIGN["Z5 aft structural tube"].update(skin="TI64", t_metal=float(os.environ.get("Z5_T", 0.3))*1e-3, fr=(0.006, 0.006, 0.0005, "TI64"))   # Rev G: 0.65 m Ti aft tube around the reheat module (shell thickness mm in Z5_T)
POD = (0.40, 0.92, 40.0)
GEAR = json.load(open("analysis/gear/loads.json"))["cases"]["one_wheel"]      # one-wheel landing: Fz 1099 N, Fx 275 N per main leg (gear thread, ultimate basis as published)
XW = 1.6745; CR = 0.6428; XM = 1.72

def lc_wing(M, G):
    r = float(G.rad(XW+0.46*CR)); Lw = 0.85*LIM*G.m*G0/2*ULT; Mroot = Lw*0.5*(0.316-r); Ff = Mroot/0.022
    loads = []; xs = (XW+0.30*CR, XW+0.62*CR)       # spar frames; flange couple spread over 2 frames and 2 nodes per flange
    for x in xs:
        for th in (90, 270): loads.append((M.node_at(x, th), 3, Lw/len(xs)))               # shear up, both sides
        for th, d, sg in ((65, 2, 1), (80, 2, 1), (115, 2, -1), (100, 2, -1), (295, 2, -1), (280, 2, -1), (245, 2, 1), (260, 2, 1)): loads.append((M.node_at(x, th), d, sg*Ff/len(xs)/2))
    return ff.balance(M, G, loads), dict(Lw=Lw, Mroot=Mroot, Fflange=Ff)

def lc_gear(M, G):
    loads = [(M.node_at(XM, 90), 3, GEAR["Fz"]), (M.node_at(XM, 90), 1, -GEAR["Fx"])]
    return ff.balance(M, G, loads), dict(Fz=GEAR["Fz"], Fx=GEAR["Fx"])

WF = tuple(float(v)*1e-3 for v in os.environ.get("WING_FRAME", "3x14").split("x"))   # wing-root spar frames: 7075 ring, axial x radial depth [mm]
EFW = [(XW+0.30*CR, (WF[0], WF[1], 0.001, "AL7075")), (XW+0.62*CR, (WF[0], WF[1], 0.001, "AL7075"))]
EF = [(0.40, (0.010, 0.012, 0.002, "CFRP_QI")), (0.92, (0.010, 0.012, 0.002, "CFRP_QI"))]   # end frames of the pod cut-out
if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "pod=1"; pod = arg != "pod=0"; rim = None if arg in ("pod=0", "pod=1") else tuple(float(v)*1e-3 for v in arg.split("=")[1].split("x"))   # e.g. rim=12x3 (mm)
    G = FusGeom(); e = G.eng; M = ff.Mesh(G, extra_x=(0.70, XM, XW+0.30*CR, XW+0.62*CR, 0.40, 0.92, e["x0"]+0.10, e["x0"]+0.40)); M.pod = POD if pod else None; M.rim = rim
    res = {}
    for name, fn in (("lc1_pullup", lambda: ff.lc1_loads(M, G)), ("lc3_engine", lambda: ff.lc3_engine(M, G)), ("lc_wing", lambda: lc_wing(M, G)), ("lc_gear", lambda: lc_gear(M, G))):
        loads, info = fn(); p, mi = ff.write_deck(M, name, loads, bc=1.0, extra_frames=(EF if pod else [])+EFW); r = ff.run_ccx(p, M); r.update(info); r.update(mi); res[name] = r; print(name, {k: v for k, v in r.items() if k in ("SHELL_vm_max_MPa", "SHELL_vm_x_m", "zone_vm_MPa", "ccx_ok")}, flush=True)
    loads, info = ff.lc1_loads(M, G, ult=1.0); p, mi = ff.write_deck(M, "buckle_lc1", loads, buckle=True, bc=1.0); r = ff.run_ccx(p, M); res["buckle"] = r; print("buckle", r.get("buckling_factors"), r.get("ccx_ok"))
    p, mi = ff.write_deck(M, "thermal_flight", [], temps=ff.thermal_temps(M, G, "flight"), bc=1.0); r = ff.run_ccx(p, M); res["thermal_flight"] = r; print("thermal", {k: v for k, v in r.items() if k in ("zone_vm_MPa", "ccx_ok")})
    os.makedirs("structlight/out", exist_ok=True); json.dump(res, open(f"structlight/out/fus_g_{arg.replace('=', '_')}.json", "w"), indent=1, default=float)
