"""Option B: rigid arm + trailing rocker + in-line shock (no shrink stage). Screening, ASSUMED inputs."""
import json, numpy as np
g=9.81
out={}
# geometry (side plane x-z for the rocker; leg plane y-z for the arm)
Pyz=np.array([0.030,-0.100]); Ax_z=-0.325; y_ax=0.24
Rk=0.195; gam=np.radians(50); dlt=np.radians(30)        # rocker length, mean angle below horizontal-aft, +-swing
vtrav=2*Rk*np.sin(gam)*np.sin(dlt)                       # vertical wheel travel
trail=Rk*np.cos(gam)*1.0; drop=Rk*np.sin(gam)            # (cos/sin swap: gam measured from vertical below)
# gam is angle from vertical: horizontal trail = Rk sin(gam), vertical drop = Rk cos(gam)
trail=Rk*np.sin(gam); drop=Rk*np.cos(gam)
Rz=Ax_z+drop
arm=np.hypot(y_ax-Pyz[0], Rz-Pyz[1])
Px=1.67-trail
out['rocker']=dict(Rk_m=Rk,mean_angle_from_vertical_deg=50,swing_deg=30,vertical_travel_m=round(vtrav,3),trail_aft_of_hinge_m=round(trail,3),
    hinge_z_m=round(Rz,3),rigid_arm_m=round(arm,3),arm_splay_from_vertical_deg=round(np.degrees(np.arctan2(y_ax-Pyz[0],-(Rz-Pyz[1]))),1),pivot_x_m=round(Px,3))
# stowed: arm forward along -x, rocker folded along the arm: wheel centre ~arm from pivot
wheel_x=Px-arm+0.02
out['stow']=dict(wheel_centre_x_m=round(wheel_x,3),plateau_start_x_m=round(wheel_x-0.05,3),vs_A_plateau_start=1.50,
    extension_forward_m=round(1.50-(wheel_x-0.05),3),
    stagger_by_rocker_fold_mm='56 mm possible: left rocker folds forward over the arm, right folds aft (rocker hinge exists)')
# energy at 2.7 m/s, mass per main
m_main=0.87*19.6/2
E=0.5*m_main*2.7**2
out['energy']=dict(sink_m_s=2.7,kinetic_J_per_main=round(E,1),limit_load_N_per_main=385,wheel_travel_m=round(vtrav,3),
    work_available_J_at_385N_eff0p8=round(385*vtrav*0.8,1),margin=round(385*vtrav*0.8/E,2))
# shock force: lever ratio = wheel horizontal arm about hinge / shock arm
for sarm in (0.06,0.09):
    arm_w=trail
    Fs=385*arm_w/sarm; stroke=vtrav*sarm/arm_w
    out.setdefault('shock',{})[f'shock_arm_{sarm}']=dict(force_at_limit_N=round(Fs),stroke_m=round(stroke,3),
        bore_mm_at_1MPa=round(2*np.sqrt(Fs/1e6/np.pi)*1e3,1),bore_mm_at_2MPa=round(2*np.sqrt(Fs/2e6/np.pi)*1e3,1),
        coil_rate_kN_m=round(Fs/stroke/1e3,1))
# retract air torque (forward fold, faired arm + rocker + wheel)
def Tq(kt):
    q=0.5*1.225*(kt*0.5144)**2
    arm_t=q*0.5*arm*0.018*arm/2
    rock=q*0.5*Rk*0.020*(arm+Rk/2)
    wheel=q*1.0*(0.05*0.02)*(arm+0.02)
    return arm_t+rock+wheel
servo=10.5*0.0981
out['retract_Nm']={kt:round(Tq(kt),2) for kt in (120,150,185)}
out['ratio_needed']={kt:round(Tq(kt)*1.25/(0.5*servo),1) for kt in (120,150,185)}
# mass (pair, kg) vs d3 booking
base_d3=0.178+0.11
B=dict(arm_tube=0.12,rocker_plates=0.06,coilover_or_airoil_shock=0.08,hinge_bearings=0.02)
B_leg=sum(B.values())
rest=dict(fold_hinge=0.03,hardpoint=0.05,swing_servos=0.04,blanket=0.02,doors=0.005,skin_delta_d3=-0.034,skew_unit=-0.04,knuckle=-0.05,longer_fairing_skin_doors=0.036)
net=B_leg-base_d3+sum(rest.values())
out['mass_pair_kg']=dict(B_leg=B,B_leg_total=round(B_leg,3),d3_leg_total=round(base_d3,3),other=rest,hardware_net_vs_d3=round(net,3),
    with_S52_S48_credit=round(net-0.209,3),A_for_comparison=dict(hardware=0.201,with_credit=-0.008))
# drag: longer fairing wetted
out['drag']=dict(extra_wetted_m2=round(0.2*0.2,3),friction_N=round(0.0025*27500*0.04,1),note='frontal area unchanged; +3 N ASSUMED on top of belly c')
print(json.dumps(out,indent=1)); json.dump(out,open('option_b.json','w'),indent=1)
