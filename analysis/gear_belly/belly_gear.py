"""Belly main gear (rc8 variant c) feasibility numbers. Run: python3 belly_gear.py
All inputs ASSUMED unless a source is named in the report. Units SI inside."""
import json, numpy as np
def brentq(f,a,b):
    fa=f(a)
    for _ in range(80):
        m=(a+b)/2; fm=f(m)
        if (fm>0)==(fa>0): a,fa=m,fm
        else: b=m
    return (a+b)/2
out = {}
g = 9.81
# ---------- stations (rc8 brief + gear_f JSON) ----------
xm, xn, track = 1.67, 0.45, 0.48
cg_full, cg_land = 1.400, 1.573
H = 0.35                       # body centreline height above ground, nose leg +60 mm
h_cg = H + 0.03                # CG about 30 mm above axis (matches 62.1 deg in gear_stow_cd_G2 at CG 1.507)
r_body, z_belly = 0.0986, -0.0986
r_ax = 0.025
# ---------- 1 leg geometry and invariants ----------
P = np.array([1.67, 0.030, -0.100])           # pivot on belly frame (just under skin line)
W0 = np.array([1.67, track/2, -(H - r_ax)])   # deployed axle centre
leg = W0 - P
L = np.linalg.norm(leg); d0 = leg/L
a0 = np.array([0, 1.0, 0])
psi = np.degrees(np.arccos(d0 @ a0))
out['leg'] = dict(length_m=round(L,3), splay_from_vertical_deg=round(np.degrees(np.arctan2(leg[1], -leg[2])),1),
                  angle_leg_axle_deg=round(psi,1))
# rigid leg+fork: wheel flat requires angle(d,a)=90. With a vertical, leg axis keeps elevation asin(cos psi) from horizontal
elev = np.degrees(np.arcsin(np.cos(np.radians(psi))))
for Lc in (0.12, 0.15):
    out.setdefault('rigid_single_rotation', {})[f'collapsed_{Lc}'] = dict(
        pivot_height_above_wheel_mm=round(Lc*np.sin(np.radians(elev))*1000),
        pivot_z_mm=round((-0.113 + Lc*np.sin(np.radians(elev)))*1000))
out['rigid_single_rotation']['elev_deg'] = round(elev,1)
# wheel-fold hinge (axis along x) turns axle from angle psi to 90 deg: rotation needed
out['wheel_fold_hinge_deg'] = round(90-psi,1)
# leg swing: forward-horizontal (-x) -> deployed
d1 = np.array([-1.0,0,0]); n = np.cross(d1,d0); sn = np.linalg.norm(n); n/=sn
out['swing'] = dict(angle_deg=round(np.degrees(np.arcsin(sn)),1), axis=[round(v,3) for v in n],
                    axis_tilt_from_horizontal_deg=round(np.degrees(np.arcsin(abs(n[2]))),1))
# stowed wheel centre if collapsed leg length Lc points forward
for Lc in (0.105,0.12):
    out['swing'][f'wheel_x_stowed_Lc{Lc}'] = round(P[0]-Lc-0.0,3)
# ---------- 2 fairing envelope options ----------
def half_ell(w,d): return np.pi/2*(w/2)*d*1e4  # cm2
wheel_d, wheel_w, clr = 0.050, 0.020, 0.002
opts = {}
w_side = 2*wheel_d + 3*clr + 2*0.004            # two flat wheels side by side (+4 mm skin/side)
w_tand = wheel_d + 2*clr + 2*0.004
d_std = wheel_w + 2*clr + 0.0016 + 0.0004       # pocket + door (gear_c: 26 mm incl 4.4 mm skin offset)
for name,w,d in (('side-by-side (gear_c as drawn)',0.112,0.026),
                 ('side-by-side tight',w_side,0.026),
                 ('tandem 50x20',w_tand,0.026),
                 ('tandem, wheel top 4 mm into 8.6 mm gap',w_tand,0.022),
                 ('tandem 14 mm wheel, top 4 mm into gap',w_tand,0.016)):
    opts[name] = dict(width_mm=round(w*1e3,1), depth_mm=round(d*1e3,1), frontal_cm2=round(half_ell(w,d),1),
                      drag_N_if_proportional_to_c=round(40.4*half_ell(w,d)/22.87,1))
out['envelope'] = opts
# ---------- 3 ground stability ----------
def turnover(cg, tr=track, h=h_cg, xn=xn, xm=xm):
    dx, dy = xm-xn, tr/2
    dist = (cg-xn)*dy/np.hypot(dx,dy)
    return np.degrees(np.arctan2(h, dist))
out['turnover_deg'] = {f'cg{c}': round(turnover(c),1) for c in (cg_full, cg_land)}
def track_for(limit, cg):
    return brentq(lambda t: turnover(cg, t)-limit, 0.2, 1.0)
out['track_for_63deg_m'] = {f'cg{c}': round(track_for(63,c),3) for c in (cg_full, cg_land)}
out['lateral_tip_deg'] = round(np.degrees(np.arctan2(track/2, h_cg)),1)
# crosswind (crude, as gear_stow_cd_G2): fin 0.097 m2 CLa 2.5 + body 0.5 m2 Cd 0.8, arm 0.40, wing lift unloading
def xwind_ok(V, vw, mass, tr):
    q = 0.5*1.225*(V**2+vw**2); beta = np.arctan2(vw, V)
    F = q*(0.097*2.5*beta + 0.8*0.5*np.sin(beta)**2)
    M_tip = F*0.40
    S, CL = 0.20, 0.45
    lift = 0.5*1.225*V**2*S*CL
    N = max(mass*g - lift, 0)
    M_rest = N*tr/2
    return M_tip, M_rest
res = {}
for vw in (5,10):
    lim = None
    for V in np.arange(5,100,0.5):
        mt, mr = xwind_ok(V, vw, 19.6, track)
        if mt > mr: lim = float(V); break
    res[f'{vw}ms'] = lim
out['crosswind_tip_speed_m_s'] = res
out['crosswind_note'] = 'tip begins at the speed shown for track 0.48; below that the aircraft is stable'
# ---------- 4 wheel / tyre ----------
for kt in (135,140,156):
    V = kt*0.5144
    out.setdefault('wheel_rpm',{})[kt] = round(V/(np.pi*0.050)*60)
Wland = 19.6*g
per_main_static = 0.87*Wland/2
out['tyre'] = dict(static_per_main_N=round(per_main_static), ult_per_main_N=589,
                   contact_pressure_note='589 N on 20 mm wide x ~12 mm patch assumed -> ~2.4 MPa ult')
# ---------- 5 brake energy ----------
mu_max = 0.35
out['brake'] = dict(torque_limit_per_wheel_Nm=round(mu_max*per_main_static*0.025,2),
                    energy_kJ_booked_140kt=9.6, per_wheel_kJ=4.8,
                    rotor_kg=0.044, rise_K=round(4800/(0.044*500),0), cap_K=350)
# ---------- 6 heat ----------
sig = 5.670e-8
def heat(Tc_C, ep=0.8, blanket=True, minutes=12, T_amb=250.0):
    Tc = Tc_C+273.15; m = 0.035; c = 1700.; A = np.pi*0.025**2
    eps = 0.05 if blanket else ep   # foil faced
    T = T_amb; dt = 1.0
    for t in range(int(minutes*60)):
        q = eps*sig*(Tc**4 - T**4)*A
        T += q*dt/(m*c)
    return round(T-273.15)
res={}
for lbl,Ta in (('ramp 20C',293.15),('cruise 8 km -37C',236.0)):
    res[lbl]={'no blanket 250C casing 12 min':heat(250,blanket=False,T_amb=Ta),
              'foil+felt 12 min':heat(250,blanket=True,T_amb=Ta),
              'foil+felt 300C casing':heat(300,blanket=True,T_amb=Ta)}
out['tyre_temp_C'] = res
out['radiant_flux_W_m2_250C'] = round(sig*(523.15**4-293.15**4))
# ---------- 7 retraction air torque ----------
def air_torque(kt, Cd_leg=0.5, Lleg=0.31, dleg=0.018, wheel=True, sin2=1.0):
    q = 0.5*1.225*(kt*0.5144)**2
    M = q*Cd_leg*Lleg*dleg*Lleg/2*sin2
    if wheel:
        M += q*1.0*(wheel_d*wheel_w)*0.30            # wheel edge-on in stream, arm ~0.30
    return M
out['retract_torque_Nm'] = {kt: round(air_torque(kt),2) for kt in (120,150,185,216)}
servo_Nm = 10.5*0.0981
out['servo'] = dict(X10_7p4V_stall_Nm=round(servo_Nm,2),
                    need_ratio_for_1p25_margin_at_50pct_derate={kt: round(air_torque(kt)*1.25/(0.5*servo_Nm),1) for kt in (120,150,185)})
# ---------- 8 loads at the belly attachment ----------
N_ult = 578.0                       # vertical per main, 4 g x 1.5 on 19.2 kg-class (gear_f)
Dg, Sd = 289.0, 257.0               # drag, side ultimate (gear_d3 review)
# 2-D roll plane: pivot P(y0.03,z-0.10), leg to axle, side brace from leg point Q(55 %) to frame R(y 0.085, z-0.1)
Pyz = np.array([0.030,-0.100]); Wyz = np.array([0.24,-0.325])
def reactions(Nv, Sy, br_anchor=(0.085,-0.098), frac=0.55):
    Q = Pyz + frac*(Wyz-Pyz); R = np.array(br_anchor)
    u = (R-Q)/np.linalg.norm(R-Q)      # brace axis (two-force member)
    # unknowns: brace force Fb (along u from leg to frame, tension +), pivot reaction (Px,Pz)
    # moment about P: load at W (force on leg = (Sy,-Nv)), brace at Q acts on leg: Fb*u
    r_w = Wyz-Pyz; r_q = Q-Pyz
    cross = lambda r,f: r[0]*f[1]-r[1]*f[0]
    Mw = cross(r_w, np.array([Sy,-Nv]))
    Fb = -Mw/cross(r_q,u)
    Fbv = Fb*u
    Pr = -(np.array([Sy,-Nv]) + Fbv)
    return Fb, Pr
Fb1,Pr1 = reactions(N_ult,0.0); Fb2,Pr2 = reactions(N_ult,Sd); Fb3,Pr3 = reactions(N_ult*0.5,-Sd)
out['attach_loads_ult_per_main'] = dict(
    vertical_only=dict(brace_N=round(Fb1), pivot_y_N=round(Pr1[0]), pivot_z_N=round(Pr1[1])),
    vert_plus_side_outward=dict(brace_N=round(Fb2), pivot_y_N=round(Pr2[0]), pivot_z_N=round(Pr2[1])),
    half_vert_side_inward=dict(brace_N=round(Fb3), pivot_y_N=round(Pr3[0]), pivot_z_N=round(Pr3[1])))
out['roll_moment_about_pivot_Nm'] = round(N_ult*(Wyz[0]-Pyz[0]))
out['drag_moment_Nm_at_pivot'] = round(0.5*0.6*N_ult*0.30)

# ---------- 9 shrink strut: gas-spring compress work (ASSUMED d3 oleo 15 mm bore, 127 psi preload) ----------
A_p = np.pi*0.0075**2; F0 = 127*6894.76*A_p
def gas_force(s, l0=0.268, n=1.3): return F0*(l0/(l0-s))**n
ss = np.linspace(0,0.19,200)
F = np.array([gas_force(x) for x in ss]); Wk = float(np.trapz(F,ss)) if hasattr(np,'trapz') else float(np.trapezoid(F,ss))
out['shrink'] = dict(preload_N=round(F0), force_at_0p15_N=round(gas_force(0.15)), force_at_0p19_N=round(gas_force(0.19)),
                     work_J_per_leg=round(Wk,1), servo_cable_pull_N_at_12mm_drum=round(10.5*0.0981/0.012),
                     motor_W_mech_for_3s=round(Wk/3,1), motor_W_mech_for_8s=round(Wk/8,1))
# ---------- 10 mass delta vs rc7/d3 (pair, kg) ----------
add = {'shrink drive (2 gearmotors 0.05 + lanyard/lock 0.02)':0.14,'wheel-fold hinge and link':0.03,'belly pivot hardpoint, frame ring, brace anchors':0.05,
       'swing servos 25-40 kg-cm class instead of X10 (+0.02 each)':0.04,'heat blanket and foil':0.02,'longer oleo, stroke 0.19':0.04,'door pair larger (0.020 vs 0.016)':0.005}
sub = {'d3 shells 0.076 pair replaced by belly skin 0.042':-0.034,'d3 custom skew unit (0.04 pair) replaced by belly pivot/fold':-0.04,'d3 knuckle (0.05 pair) replaced by fold link':-0.05}
credit = {'saddle/band/lugs S52 (PR 117)':-0.160,'well doubler S48':-0.049}
hw = sum(add.values())+sum(sub.values())
out['mass_pair_kg'] = dict(added=add, removed=sub, hardware_net=round(hw,3), structure_credit=credit, credit_total=round(sum(credit.values()),3),
                           net_with_credit=round(hw+sum(credit.values()),3))
print(json.dumps(out, indent=1))
json.dump(out, open('belly_gear.json','w'), indent=1)
