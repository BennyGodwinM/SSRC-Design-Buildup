"""Hand checks backing structlight/LEVERS.md levers 5 (aft tube gauge), 6 (mount ring wall, longeron caps) and 8 (fin skin).
Run from repo root: FUS_VARIANT=lean2 PYTHONPATH=src python3 -m structlight.handchecks  -> structlight/out/handchecks.json
Reuses the fuselage thread's functions (src/ssrc/fus_size.py) so margins are on the same basis as sizing_lean2.json."""
import os, json, copy
os.environ.setdefault("FUS_VARIANT", "lean2")
import numpy as np
from ssrc import fus_size as fs
from ssrc.fus_core import FusGeom, MAT

if os.environ.get("SSRC_REV") == "F":
    from structlight import fusF; fusF.apply(fs.DESIGN)
G = FusGeom(); zl = fs.zone_loads(G); out = {}
# Lever 5: aft tube gauge
res = {}
for z in ("Z5 aft structural tube", "Z6 hot tail tube (Inconel)"):
    for t in (0.4, 0.3, 0.25, 0.2):
        d = copy.deepcopy(fs.DESIGN[z]); d["t_metal"] = t*1e-3
        c = fs.cyl_checks(G, z, d, zl[z])
        res[f"{z}|{t}"] = dict(t_mm=t, MS_strength=c["MS_strength"], MS_buckling=c["MS_buckling"], mass_kg=c["skin_mass_kg"])
out["aft_tube"] = res
# classical thermal-buckling screen of the free hot tube: sigma_cr = 0.605 E(T) t/r * knockdown 0.3; applied thermal membrane stress is the radial-gradient value (ASSUMED 120 MPa from fus_fea thermal step, check fuselage/data/fea_results_lean2.json)
r = float(G.rad(2.4 if os.environ.get("SSRC_REV") == "F" else 2.7)); sc = {}
for mat, E_hot in (("TI64", 90e9), ("IN625", 170e9)):
    for t in (0.4e-3, 0.3e-3, 0.2e-3):
        sc[f"{mat}|{t*1e3:.1f}"] = dict(sigma_cr_MPa=0.3*0.605*E_hot*t/r/1e6, r_m=r)
out["thermal_buckling_screen"] = sc
# Lever 6: engine mount ring wall 0.9 -> 0.6 mm
ring = {}
e = G.eng; m = e["mass"]
for t in (0.9e-3, 0.7e-3, 0.6e-3, 0.5e-3):
    Fz = fs.ULT*fs.LIM*m*fs.G0; Fy = fs.ULT*0.3*Fz; Fr = 0.5*np.hypot(Fz, Fy); rr = 0.126; w, h = 0.008, 0.012
    M = 0.318*Fr*rr; A = 2*(w+h)*t; I = (w*h**3-(w-2*t)*(h-2*t)**3)/12; S = I/(h/2); sig = M/S+Fr/2/A
    Ft_hot = 0.85*MAT["TI64"]["Ft"]     # 15 % hot knock-down at ~315 C (ASSUMED)
    ring[f"{t*1e3:.1f}"] = dict(sigma_MPa=sig/1e6, MS_cold=MAT["TI64"]["Ft"]/sig-1, MS_hot=Ft_hot/sig-1, mass_each_kg=2*np.pi*rr*A*MAT["TI64"]["rho"], b_over_t=h/t)
out["mount_ring"] = ring
# Lever 6b: longerons 8x2 mm -> 6x1.5 mm caps (cap load from fus_size.longerons: MS 22 / 16)
lg = fs.longerons(G, zl); out["longerons_now"] = lg
ratio = (6*1.5)/(8*2)
out["longerons_trim"] = {z: dict(MS_now=v["MS"], MS_trim=(1+v["MS"])/ratio-1, mass_now=v["mass_kg"], mass_trim=v["mass_kg"]*ratio) for z, v in lg.items()}
os.makedirs("structlight/out", exist_ok=True)
json.dump(out, open("structlight/out/handchecks.json", "w"), indent=1, default=float)
for k, v in out.items(): print(k, json.dumps(v, default=float)[:900])
