"""Fin root attachment: tongue-and-bulkhead joint, 2 bolt rows x 4 x M5 (steel 8.8) through a 6 mm CFRP tongue, rows 0.09 m apart in depth.
Bolt loads at ultimate, bearing/shear margins and the joint rotational stiffness K_joint (series with the fuselage local stiffness gives the installed K).
PYTHONPATH=src python3 -m fin.attach -> fin/results/attach.json.  Bolt bearing stiffness 5e7 N/m and fuselage K are ASSUMED; measure in the root static test."""
import os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); st = json.load(open(os.path.join(HERE, "results", "structure.json")))
W = max(l["Fy_ult"] for l in st["loads"]); M = max(l["M_root_ult"] for l in st["loads"])
n_row, rows, arm, d, t = 4, 2, 0.09, 5e-3, 6e-3
F_couple = M/arm; F_bolt_ax = F_couple/n_row; F_bolt_sh = W/(n_row*rows)           # bolts see the couple as shear in y (rows stacked in depth) and the side force
# couple acts in y (bolt axes along y through the tongue), so bolts carry it in SHEAR/bearing; side force V in y adds directly
F_y = F_couple/n_row+W/(n_row*rows)/rows
bear_allow = 0.7*600e6*d*t; shear_allow = 0.7*0.6*800e6*np.pi*d*d/4*2          # CFRP bearing (ASSUMED 600 MPa ult, 0.7 knock-down); bolt double-shear 8.8 (0.6 fu, fu 800 MPa)
k_b = 5e7; K_joint = n_row*k_b*arm**2/2
out = dict(M_root_ult_Nm=M, V_ult_N=W, arm_m=arm, bolts=f"{rows} rows x {n_row} x M5", F_bolt_y_N=float(F_y), bearing_allow_N=float(bear_allow), MS_bearing=float(bear_allow/F_y-1), shear_allow_N=float(shear_allow), MS_shear=float(shear_allow/F_y-1),
           K_joint_Nm_rad=float(K_joint), K_required_Nm_rad=9.6e3, K_target_Nm_rad=1.3e4, K_fuselage_needed_Nm_rad=float(1/(1/1.3e4-1/K_joint)),
           note="Installed K = series(K_joint, K_fuselage local). K_fuselage >= 1.3e4 N m/rad needs the aft bulkhead pair 6 mm CFRP-ply/foam sandwich tied to the engine bay shell; verify by root static test.")
json.dump(out, open(os.path.join(HERE, "results", "attach.json"), "w"), indent=1); print(out)
