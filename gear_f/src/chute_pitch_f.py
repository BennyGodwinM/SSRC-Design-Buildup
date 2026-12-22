"""Nose-wheel load during chute roll-out (moment balance about the main contact) for G.2. python3 chute_pitch_f.py (no repo deps)"""
import json, os, numpy as np
KT = 0.514444; G0 = 9.80665; RHO = 1.225
M = 20.0; W = M*G0; XM, XN = 1.67, 0.45; WB = XM-XN; H = 0.33; ZCG = 0.006; HCG = H+ZCG
S = 0.20; CDA = 0.31; SC = 0.068; XC = 0.554+0.05    # canard centre x (ASSUMED)
def run(xcg, z_hp, t_ch=1.0, V0=117.0, mu=0.35, canard_cl=0.0, ch_ramp=1.0, dt=0.01):
    V = V0*KT; t = 0.0; Nmin = 1e9; rows = []; hch = H+z_hp
    while V > 3.0:
        q = 0.5*RHO*V*V; dch = q*CDA*min(1.0, max(0.0, (t-t_ch)/ch_ramp)); da = q*S*0.026+30.0
        a = XM-xcg; Fc = q*SC*canard_cl                      # canard_cl negative = nose-down force (down)
        # moment balance (nose-up positive) about main contact; canard force F_c (up positive) at lever (XM - XC) forward
        Nn = (W*a + mu*W*HCG + (dch+da)*HCG - dch*hch - Fc*(XM-XC))/(WB+mu*HCG)
        Nmin = min(Nmin, Nn); rows.append((t, V/KT, Nn))
        Fb = mu*max(W-Nn, 0) if t > 0.5 else 0.015*W
        V -= (da+dch+Fb)/M*dt; t += dt
    return Nmin, rows
out = {}
for name, kw in {"dorsal hardpoint z +0.075, deploy t=1 s, no canard": dict(z_hp=0.075),
                 "dorsal, deploy at 90 kt (delay to V<=90), no canard": dict(z_hp=0.075, t_ch=4.0),
                 "dorsal, canard nose-down CL -0.8": dict(z_hp=0.075, canard_cl=-0.8),
                 "dorsal, deploy 90 kt + canard -0.8": dict(z_hp=0.075, t_ch=4.0, canard_cl=-0.8),
                 "hardpoint at centerline z 0": dict(z_hp=0.0),
                 "hardpoint low z -0.05": dict(z_hp=-0.05)}.items():
    res = {}
    for lab, xcg in (("light fuel CG 1.574", 1.574), ("mid CG 1.492", 1.492)):
        Nmin, rows = run(xcg, **kw); res[lab] = dict(Nn_min_N=float(Nmin), Nn_min_fraction=float(Nmin/W))
    out[name] = res
    print(name, {k: (round(v["Nn_min_N"], 1), round(v["Nn_min_fraction"], 3)) for k, v in res.items()})
# no-chute reference
Nmin, _ = run(1.574, 0.075, canard_cl=0.0, t_ch=1e9); out["no chute"] = dict(Nn_min_N=float(Nmin))
print("no chute", Nmin)
# pitch-up moment about main contact from the chute alone at deployment (V 117 kt): D*(h_ch - h_cg)
q = 0.5*RHO*(117*KT)**2; out["chute_force_N_117kt"] = q*CDA; out["nose_up_moment_Nm"] = q*CDA*(H+0.075-HCG); out["weight_restoring_light_Nm"] = W*(XM-1.574)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "out", "chute_pitch_f.json"), "w"), indent=1)
print(out["chute_force_N_117kt"], out["nose_up_moment_Nm"], out["weight_restoring_light_Nm"])
