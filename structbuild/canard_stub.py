"""Canard stub-shaft, bearing-pair and servo-mount sizing for Rev F.2 (two HV70 servos, one per panel; shaft cannot cross the 82 mm duct).
Scales the Rev E canard thread sizing (analysis/canard/sizing.json) by S/0.035: panel limit normal force N_lim=101 N, overhang 43.6 mm, 1.5 ultimate. python3 -m structbuild.canard_stub -> structbuild/out/canard_stub.json"""
import json, os, numpy as np
S0, S = 0.035, 0.068; k = S/S0
N_lim = 101.17*k; ov = 43.62e-3*np.sqrt(k); ULT = 1.5
N_ult = N_lim*ULT; T_panel = {"mission": 2.78/2, "6deg": 5.47/2, "10deg": 7.75/2}     # N m per panel, canard_F2_scaling.json (total /2)
r_fus = 0.0749*np.sqrt(1.0); r_duct = 0.041; L_avail = r_fus-r_duct-2e-3             # annulus between duct outer wall and fuselage skin (duct dia 82 mm, ASSUMED same at x=0.70 m)
res = dict(N_lim=N_lim, N_ult=N_ult, overhang_m=ov, L_available_m=L_avail, options=[])
Ftu, Fsu = 1070e6, 640e6                                                   # 17-4PH H1025 (as canard sizing)
for L in (0.034, 0.045, 0.060):
    Rout = N_ult*(ov+L)/L; Rin = N_ult*ov/L
    for (do, di) in ((10, 8), (12, 8), (12, 6), (15, 10)):
        I = np.pi*((do*1e-3)**4-(di*1e-3)**4)/64; J = 2*I; M = N_ult*ov; c = do*1e-3/2
        sig = M*c/I; tau = T_panel["10deg"]*ULT*c/J; vm = np.sqrt(sig**2+3*tau**2)
        res["options"].append(dict(L_mm=L*1e3, shaft=f"{do}x{di}", R_out_N=Rout, R_in_N=Rin, vm_MPa=vm/1e6, MS_shaft=Ftu/vm-1, C0_req_N=max(Rout, Rin)*1.0, shaft_mass_g=(np.pi*((do*1e-3)**2-(di*1e-3)**2)/4*(L+0.03)*7800)*1e3))
# servo mount: HV70 peak torque per panel 6.35 N m (12.7 total / 2), servo output spline; mount reacts the torque as a bolt couple on arm a_m
T_servo = 6.35*ULT; res["servo_mount"] = {}
for a in (0.030, 0.040):
    Fb = T_servo/a/2; res["servo_mount"][f"arm_{int(a*1e3)}mm"] = dict(couple_N_per_bolt_pair=Fb, M3_A286_shear_MS=620e6*np.pi*(1.5e-3)**2/Fb-1, bearing_in_2mm_7075_MS=800e6*3e-3*2e-3/Fb-1, bearing_in_CFRP_1mm_MS=450e6*0.55*3e-3*1e-3/Fb-1)
os.makedirs("structbuild/out", exist_ok=True); json.dump(res, open("structbuild/out/canard_stub.json", "w"), indent=1, default=float)
print("N_ult", round(N_ult), "overhang mm", round(ov*1e3, 1), "annulus mm", round(L_avail*1e3, 1))
for o in res["options"]: print({k_: (round(v, 1) if isinstance(v, float) else v) for k_, v in o.items()})
print(json.dumps(res["servo_mount"], default=float)[:600])
