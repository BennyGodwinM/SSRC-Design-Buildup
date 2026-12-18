"""Structure, mass and rudder/servo roll-up of the baseline up/down fin pairs.  PYTHONPATH=src python3 -m fin.tipbase_struct -> fin/results/tipbase_struct.json"""
import os, json
from ssrc.reve import load_E
from . import tipbase as B, tipfin_struct as TS, tipfins as T, structure as S
HERE = os.path.dirname(os.path.abspath(__file__))
P = load_E(); W = T.wing(P); tb = json.load(open(os.path.join(HERE, "results", "tipbase.json"))); hu, hd = tb["h_up"], tb["h_dn"]
up = TS.analyse_fin(P, TS.per_fin_g(W, B.ETA, hu), True); dn = TS.analyse_fin(P, TS.per_fin_g(W, B.ETA, hd), False)
base = TS.analyse_fin(P, S.geometry(P), True, baseline=True)
FOLD_KG = 0.06; SERVO_KG = 0.083       # fold hinge + latch + micro-servo per down fin (ASSUMED, belly-skid concept only); 70 kgf-cm servo mass from the avionics BOM listing
fin_struct = 2*up["mass"]["total"]+2*dn["mass"]["total"]
res = dict(up=up, down=dn, baseline_centre=base, fin_struct_kg=fin_struct, fold_kg_belly=2*FOLD_KG, servos_kg=2*SERVO_KG, centre_fin_removed_kg=base["mass"]["total"], centre_servos_removed_kg=0.166, fuselage_fin_frame_removed_kg=0.10)
res["net_vs_centre_tricycle_kg"] = fin_struct+2*SERVO_KG-(base["mass"]["total"]+0.166+0.10)
res["net_vs_centre_belly_kg"] = res["net_vs_centre_tricycle_kg"]+2*FOLD_KG
tot_area = tb["total_area"]; res["drag_extra_N"] = T.D_N if False else 110.0*(tot_area/0.11-1)
res["TD"] = 954.9/(903.3+res["drag_extra_N"]); json.dump(res, open(os.path.join(HERE, "results", "tipbase_struct.json"), "w"), indent=1, default=float)
for n, f in (("up", up), ("down", dn), ("centre", base)):
    print("%-6s h %.3f c %.3f A %.4f | ts %.2f mm flut %.2f f1 %.0f/%.0f MS %.2f Fy_ult %.0f N Mroot %.0f Nm H %.2f Nm | mass %.3f" % (n, f["g"]["semi"], f["g"]["cr"], f["g"]["area"], f["ts_mm"], f["flutter_ratio"], f["f1_clamped"], f["f1_soft02"], f["min_MS"], f["Fy_ult"], f["M_root_ult"], f["H_hinge_max"], f["mass"]["total"]))
print({k: round(v, 3) for k, v in res.items() if isinstance(v, float)})
