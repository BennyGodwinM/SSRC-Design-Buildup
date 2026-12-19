"""Write the final tip-fin overlay (variant b, 3.0 % t/c, up skin 1.5 mm) to params/tipfins.json; save the E.4 overlay as params/tipfins_e4.json."""
import json, os, shutil, numpy as np
from ssrc.reve import load_E
from . import tipfins as T, tipfin_struct as TS
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SKIN_UP = 1.5e-3
P = load_E(); R = json.load(open(os.path.join(HERE, "results", "final_b.json"))); T.TC_F = 0.03
if not os.path.exists(os.path.join(ROOT, "params", "tipfins_e4.json")): shutil.copy(os.path.join(ROOT, "params", "tipfins.json"), os.path.join(ROOT, "params", "tipfins_e4.json"))
old = json.load(open(os.path.join(ROOT, "params", "tipfins_e4.json")))
def gof(f): return dict(cr=f["root_chord_m"], ct=f["tip_chord_m"], semi=f["height_m"], tc=0.03, area=f["area_m2"], ar=f["height_m"]**2/f["area_m2"], taper=0.4, sweep_le=float(np.radians(f["sweep_le_deg"])), x_le=f["x_le_root_m"], mac=(2/3)*f["root_chord_m"]*(1+0.4+0.16)/1.4)
fu = next(f for f in R["fins"] if f["role"] == "up"); fd = next(f for f in R["fins"] if f["role"] == "down")
up = TS.analyse_fin(P, gof(fu), True, ts_override=SKIN_UP); dn = TS.analyse_fin(P, gof(fd), False); up["g"]["tc"] = dn["g"]["tc"] = 0.03
json.dump(dict(up=up, down=dn), open(os.path.join(HERE, "results", "final_b_chosen.json"), "w"), indent=1, default=float)
fins = []
for f in R["fins"]:
    a = up if f["role"] == "up" else dn
    fins.append(dict(role=f["role"], side=f["side"], y_station_m=f["y_station_m"], height_m=f["height_m"], root_chord_m=f["root_chord_m"], tip_chord_m=f["tip_chord_m"], area_m2=f["area_m2"], taper=0.4, tc=0.03, sweep_le_deg=f["sweep_le_deg"],
                    x_le_root_m=f["x_le_root_m"], vertical_sign=f["vertical_sign"], rudder_cf=0.32 if f["role"] == "up" else 0.0, skin_mm=a["ts_mm"], mass_kg=a["mass"]["total"], flutter_screen_ratio=a["flutter_ratio"]))
new = dict(old); new["_doc"] = "Rev E.5 tip-fin pairs: variant b (root on the aft 60 % of local wing chord), t/c 3.0 %, equal E.4 Cn_b; CFD winner (534 N total at M1.1 3 km). Source fin/final_b.py, fin/write_final.py. E.4 overlay kept in params/tipfins_e4.json."
new["fins"] = fins; new["total_fin_area_m2"] = sum(f["area_m2"] for f in fins); new["eta"] = 0.7
fm = 2*(up["mass"]["total"]+dn["mass"]["total"]); servos = old["mass"]["servos_kg"]
new["mass"] = dict(fin_structure_kg=fm, servos_kg=servos, net_vs_centre_tricycle_kg=old["mass"]["net_vs_centre_tricycle_kg"]+(fm-old["mass"]["fin_structure_kg"]), net_vs_centre_belly_kg=old["mass"]["net_vs_centre_belly_kg"]+(fm-old["mass"]["fin_structure_kg"]))
new["drag"] = dict(extra_N_M1p1_3km=-30.0, src="CFD thread: 534 N total (variant b 3.0 %) vs 564 N centre fin, M1.1 3 km a0")
new["rudders"] = dict(on="up fins", cf=0.32, balance=0.25, servo="1 x 70 kgf-cm class per rudder, 3:1 horn (ACTUATION MUST MOVE OUT OF THE FIN: up-fin root is only 4.8 mm thick, chord 0.16 m)", hinge_moment_limit_Nm=up["H_hinge_max"])
new["flutter"] = R["flutter"]; new["structure"] = dict(skin_up_mm=SKIN_UP*1e3, skin_dn_mm=dn["ts_mm"], f1_soft_up_Hz=up["f1_soft02"], screen_ratio_up=up["flutter_ratio"], min_MS_up=up["min_MS"], note="skin 1.94 mm would meet the TN4197 screen 1.30 (+0.045 kg per up fin)")
new.pop("wing_interface", None); json.dump(new, open(os.path.join(ROOT, "params", "tipfins.json"), "w"), indent=1, default=float)
print("fin mass kg", fm, "vs E.4", old["mass"]["fin_structure_kg"], "up", up["mass"]["total"], "dn", dn["mass"]["total"], "H", up["H_hinge_max"])
