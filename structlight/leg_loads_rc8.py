"""Leg tube bending moment at the pivot for the d3 geometry (pivot P (1.740, 0.0893, -0.0390), axle (1.670, 0.235, -0.3467), tyre radius 0.025 m).
Ground load at the contact point (ultimate): Fz 578 up, drag Fx 289 aft (spin-up, mu 0.5), side Fy 257 either way; tube bending = moment about the pivot minus the torque about the leg axis.
Axes: x aft, y right (outboard for the right leg), z up. python3 structlight/leg_loads_rc8.py"""
import numpy as np, json
P = np.array([1.740, 0.0893, -0.0390]); A = np.array([1.670, 0.235, -0.3467]); C = A + np.array([0, 0, -0.025])
u = (A-P)/np.linalg.norm(A-P); L = np.linalg.norm(A-P)
cases = {"vertical": (0, 0, 578), "vertical+drag": (289, 0, 578), "vertical+side out": (0, 257, 578), "vertical+side in": (0, -257, 578), "vertical+drag+side out": (289, 257, 578), "vertical+drag+side in": (289, -257, 578),
         "half vertical+drag+side in (swerve)": (289, -257, 289), "side only": (0, 257, 0)}
out = {"L_m": L, "u": u.tolist()}
for k, F in cases.items():
    F = np.array(F, float); Mv = np.cross(C-P, F); Mt = Mv.dot(u)*u; Mb = Mv-Mt
    out[k] = dict(M_total=float(np.linalg.norm(Mv)), torque_about_axis=float(abs(Mv.dot(u))), bending_Nm=float(np.linalg.norm(Mb)), pitch_part=float(abs(Mb[1])), roll_part=float(abs(Mb[0])))
# with the down-lock strut node at 0.4 L from the axle: bending above the node falls; bending AT the node = F_perp x 0.4 L (leg beam, strut a transverse support in the roll plane)
for k, F in cases.items():
    F = np.array(F, float); Fperp = F-F.dot(u)*u; out[k]["Fperp_N"] = float(np.linalg.norm(Fperp)); out[k]["M_at_strut_node_Nm"] = float(np.linalg.norm(Fperp)*0.4*L)
json.dump(out, open("structlight/out/leg_loads_rc8.json", "w"), indent=1); 
for k, v in out.items():
    if isinstance(v, dict): print(f"{k:42s} bend {v['bending_Nm']:6.1f}  torque {v['torque_about_axis']:5.1f}  Fperp {v['Fperp_N']:6.1f}  M@node {v['M_at_strut_node_Nm']:5.1f}")
