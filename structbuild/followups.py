"""Follow-up closures (coordinator 2026-12-22): canard bearing selection, fin-angle channel + wrap strap, slip-joint bolt bearing. python3 -m structbuild.followups -> structbuild/out/followups.json"""
import json, numpy as np
out = {}
# 1. Canard stub bearing: SKF 6000 (10x26x8), C0 1.96 kN, 18.5 g (RS Components listing for SKF 6000 spec table; SKF 61802 listing conflicts 0.8 vs 1.1 kN so rejected)
c = json.load(open("structbuild/out/canard_stub.json")); N, ov = c["N_ult"], c["overhang_m"]; res = {}
for L in (0.026, 0.032):
    Ro, Ri = N*(ov+L)/L, N*ov/L; res[f"L{int(L*1e3)}mm"] = dict(R_out_N=Ro, R_in_N=Ri, MS_out=1960/Ro-1, MS_in=1960/Ri-1)
out["canard_bearing"] = dict(part="SKF 6000 10x26x8 x2 per panel", C0_N=1960, mass_g_each=18.5, options=res, mass_delta_kg=4*0.0185-4*0.0025-0.006, note="4 x 6000 (74 g) replace 4 x 61800 (10 g): +64 g; two 14 g stubs replace the 34 g single shaft (-6 g): +58 g, housings +10 g est.: +0.068 kg total")
out["canard_bearing"]["mass_delta_kg"] = 0.068
# 2. Fin angle bond: 7075 channel (web 2 mm on rib, two flanges 5 x 1.5 mm bonded to skin inner faces) + 3-ply wrap strap
F = 131.0/0.014; L = 74e-3; tau_a, kd = 20e6, 0.5
A_web = L*6.5e-3; A_fl = 2*L*5e-3; A = A_web+A_fl
out["fin_angle"] = dict(F_edge_N=F, bond_web_only_MS_noKD=tau_a*A_web/F-1, bond_web_only_MS_KD=tau_a*kd*A_web/F-1, bond_channel_area_mm2=A*1e6, bond_channel_MS_noKD=tau_a*A/F-1, bond_channel_MS_KD=tau_a*kd*A/F-1)
t_s = 3*0.125e-3; Fs = F/2; w = L
out["fin_angle"].update(strap_stress_MPa=Fs/(w*t_s)/1e6, strap_MS=350e6/(Fs/(w*t_s))-1, strap_lap_tau_MPa=Fs/(20e-3*w)/1e6, strap_lap_MS=tau_a*kd/(Fs/(20e-3*w))-1)
m_ch = (L*2e-3*6.5e-3+A_fl*1.5e-3)*2810; m_st = w*(2*20e-3+6.5e-3)*t_s*1550; m_ad = w*(2*20e-3+6.5e-3+2*5e-3+6.5e-3)*0.1e-3*1200
out["fin_angle"]["mass_per_edge_g"] = (m_ch+m_st+m_ad)*1e3; out["fin_angle"]["mass_vs_flat_angle_g_per_edge"] = (m_ch+m_st+m_ad-(L*2e-3*6.5e-3*2810))*1e3; out["fin_angle"]["mass_delta_aircraft_kg"] = 4*out["fin_angle"]["mass_vs_flat_angle_g_per_edge"]/1e3
# 3. Slip joint: the 716-762 MPa 'bolt zone' value is the FE point-tie singularity, not a margin. Hand bearing check on the tie reactions (hot thermal+ult, finger_L12)
s = json.load(open("joints/out/slip_results.json"))["finger_L12/thermal+ult/hot"]; R = max(x[0] for x in s["bolt_RF_N"]); d = 3e-3
sl = dict(RF_hot_N=R, T_ti_bolt_C=s["T_ti_at_bolt_C"], T_bmi_bolt_C=s["T_bmi_at_bolt_C"])
sl["Ti_0.4mm_bearing_MS"] = 1400e6*0.65*d*0.4e-3/R-1
for n, t in ((4, 0.56e-3), (5, 0.70e-3), (6, 0.84e-3)): sl[f"BMI_doubler_{n}ply_bearing_MS"] = 450e6*0.55*d*t/R-1
sl["doubler_area_m2"] = 2*np.pi*0.0849*0.05; sl["mass_5ply_g"] = sl["doubler_area_m2"]*0.14e-3*1600*1e3; sl["mass_6ply_g"] = 2*sl["mass_5ply_g"]
out["slip_joint"] = sl
json.dump(out, open("structbuild/out/followups.json", "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=lambda v: round(float(v), 3)))
