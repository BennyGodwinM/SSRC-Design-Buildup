"""Belly gear hardpoint (rc8): hand checks, masses and net credit. python3 structlight/belly_hardpoint.py -> structlight/out/belly_hardpoint.json
Everything ASSUMED is labelled. Loads per leg, ultimate (gear_d3_review_G2.json): Fz 578, Fx 289, Fy 257; belly check PR #123: roll couple 121 N.m (B) / 139 N.m about the centreline (A), drag couple 94 N.m (B, 0.325 m below pivot) / 90 (A)."""
import json, math
TI, AL, CF = 4.43e3, 2.81e3, 0.194   # kg/m3 Ti-6Al-4V, 7075; kg/m2 per CFRP ply (wing-root FE basis)
out = {}
# --- masses (kg), saddle 120 x 140 mm Ti 1.5 mm feathered (x0.85 of plate), same scaling that reproduces 0.045 kg for the 100 x 80 saddle of PR #117
def saddle(sx, sa, t=1.5e-3, f=0.85): return sx*sa*t*TI*f
m = dict(saddle_120x140=saddle(.12, .14), saddle_100x80_check=saddle(.10, .08))
m["hat_box_60x90x1_h8_plus_2_pivot_2_brace_lugs"] = 0.040      # ASSUMED: box 0.011 + four machined lugs/anchors 0.029
m["doubler_6ply_taper_plus_3ply_ring"] = (0.12*0.14*6 + (0.144*0.164-0.12*0.14)*3)*CF
m["band_1p2x25_360deg"] = 0.084*0.0978/0.0966                  # PR #117 booked 0.084 for R 96.6 mm (includes adhesive/bump)
m["adhesive_fasteners"] = 0.010
m["total"] = sum(v for k, v in m.items() if k != "saddle_100x80_check")
out["mass_kg"] = {k: round(v, 3) for k, v in m.items()}
# --- hand checks (ultimate)
t = 1.0e-3; a, b = 0.060, 0.090
Ab = a*b-(a-2*t)*(b-2*t)
Iy = (a*b**3-(a-2*t)*(b-2*t)**3)/12; Ix = (b*a**3-(b-2*t)*(a-2*t)**3)/12
Mx, My, Fz, Fx, Fy = 121.4, 94.0, 578.0, 289.0, 257.0
out["hat_hand_MPa"] = dict(axial=Fz/Ab/1e6, bend_roll=Mx*(b/2)/Iy/1e6, bend_pitch=My*(a/2)/Ix/1e6, shear=math.hypot(Fx, Fy)/(2*a*t)/1e6)
out["hat_hand_MPa"]["sum"] = sum(out["hat_hand_MPa"].values())
out["hat_MS_Ti_Ftu950"] = 950/out["hat_hand_MPa"]["sum"]-1
out["lug_bearing_MPa"] = dict(load_N=2400, pin_mm=6, t_mm=3, double_shear=2400/(6e-3*2*3e-3)/1e6, MS_Ti=950*1.5/(2400/(6e-3*2*3e-3)/1e6)-1)
Rs, tsk = 0.0978, 0.4e-3
V = 2*Fz; Lx = 0.35; M = V*Lx                                    # both legs one-wheel-each worst symmetric, 0.35 m to wing-root frame x 1.87
out["shell"] = dict(bending_Nm=M, sigma_MPa=M/(math.pi*Rs**2*tsk)/1e6, shear_MPa=V/(math.pi*Rs*tsk)/1e6, wrinkling_allow_MPa=0.45*0.5*(50e3*70*30)**(1/3), note="E_f 50 GPa, Rohacell 71 E_c 70 MPa G_c 30 MPa ASSUMED, 0.45 knock-down")
# --- mass accounting
cred = dict(S52=0.160, S48=0.049); inh = 0.063                  # inherited wing-root pivot items in the gear d3 mass: MG-110 0.008, MG-114 0.010, MG-115 0.045
gear_thread_hardpoint = 0.050
out["net"] = dict(credit_S52_S48=-(cred["S52"]+cred["S48"]), hardpoint_FE=m["total"], inherited_MG110_114_115_if_not_yet_removed=-inh,
    structure_only_net=m["total"]-(cred["S52"]+cred["S48"])-inh, gear_thread_assumption=gear_thread_hardpoint-(cred["S52"]+cred["S48"]),
    overstatement_of_credit=m["total"]-inh-gear_thread_hardpoint)
json.dump(out, open("structlight/out/belly_hardpoint.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
