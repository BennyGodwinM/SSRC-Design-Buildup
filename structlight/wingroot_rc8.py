"""Wing-root gear rc8 (d3h4 teardrop): oval leg tube, fairing shell and flutter hand checks. python3 structlight/wingroot_rc8.py -> structlight/out/wingroot_rc8.json
ASSUMED items labelled. Loads: gear_d3_review_G2.json (578 N vertical, 289 N drag, 257 N side ultimate; oleo tube bending 58 pitch / 82 roll N.m, SRSS 100 N.m)."""
import numpy as np, json, math
out = {}
def ring(a, b, t=None, bore=None, n=20000):
    """second moments (mm^4) of an elliptical thin ring (wall t, mid-line a x b semi-axes) or solid ellipse with round bore dia 'bore'"""
    th = np.linspace(0, 2*math.pi, n, endpoint=False)
    if bore is None:
        x, y = a*np.cos(th), b*np.sin(th); ds = np.hypot(a*np.sin(th), b*np.cos(th))*(2*math.pi/n)
        return (t*ds*y**2).sum(), (t*ds*x**2).sum(), (t*ds).sum()          # I about horizontal axis (bend in z), about vertical axis, area
    Ae = math.pi*a*b; Ab = math.pi*bore**2/4
    return math.pi*a*b**3/4 - math.pi*bore**4/64, math.pi*a**3*b/4 - math.pi*bore**4/64, Ae-Ab
# round oleo tube 18 x 1.5 (booked, gear review) and its bore
I_round = math.pi/64*(18**4-15**4); A_round = math.pi/4*(18**2-15**2)
out["round_18x1.5"] = dict(I=I_round, A=A_round, bore_mm=15)
# gear thread oval: 22 x 14 mm outside, 1.5 mm wall: bore cannot hold the 12 mm rod + gland
out["oval_22x14x1.5_thin_ring"] = dict(zip(("I_bend_in_depth_14", "I_bend_in_width_22", "A"), ring(11-0.75, 7-0.75, 1.5)))
out["oval_22x14_bore_check"] = dict(inside_minor_mm=14-2*1.5, rod_mm=12, bore_needed_mm=13.0, verdict="minor inside 11 mm < 12 mm rod: the oleo cannot be built in this oval")
# machined solid-bar oval with round bore 13 mm (rod 12 mm + 0.5 mm bush clearance), minor 15 mm so wall 1.0 mm min
for name, a2, b2, bore in (("oval_22x15_bore13_machined", 22, 15, 13.0), ("oval_24x15_bore13_machined", 24, 15, 13.0)):
    Id, Iw, A = ring(a2/2, b2/2, bore=bore)
    out[name] = dict(I_bend_in_depth=Id, I_bend_in_width=Iw, A=A, wall_min_mm=(b2-bore)/2, mass_g_per_m=A*2.81, round_g_per_m=A_round*2.81)
# bending stress ratio vs round for the gear-thread load set: both principal axes, my 58 pitch, mx 82 roll (SRSS 100), c = half depth/width
def sig(I_d, I_w, cd, cw, Mz, My):   # Mz bends in depth direction (c = cd), My in width direction
    return Mz*cd/I_d*1e3 + 0*My, My*cw/I_w*1e3
M = (58.0, 82.0)
rr = max(math.hypot(m1*9/I_round*1e3, m2*9/I_round*1e3) for m1, m2 in [M, M[::-1]])
for name in ("oval_22x15_bore13_machined", "oval_24x15_bore13_machined"):
    d = out[name]; a2 = 22 if "22x" in name else 24
    cases = []
    for phi in range(0, 180, 15):   # orientation of the long axis vs the load plane
        c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        # tube axes: depth(15) bending I_d about long axis, width(a2) I_w
        for Mp, Mr in ((58, 82), (82, 58), (58, 0), (0, 82), (58, 257*0.1*0+82)):
            Mv = Mp*c + Mr*s; Mh = -Mp*s + Mr*c      # moments resolved on the tube principal axes
            sg = math.hypot(Mv*7.5/d["I_bend_in_depth"]*1e3, Mh*(a2/2)/d["I_bend_in_width"]*1e3)
            sgsum = abs(Mv)*7.5/d["I_bend_in_depth"]*1e3 + abs(Mh)*(a2/2)/d["I_bend_in_width"]*1e3
            cases.append(sgsum)
    rsum = 100*9/I_round*1e3   # SRSS 100 N.m on the round tube = 337 MPa
    d["max_sigma_MPa_conservative_sum_of_axes"] = max(cases); d["round_sigma_MPa_SRSS100"] = rsum; d["ratio_vs_round"] = max(cases)/rsum
    d["MS_7075T6_Ftu540_x1.0"] = 540/max(cases)-1; d["MS_round_same_basis"] = 540/rsum-1
# local buckling (thin-ring formula, flat end radius a^2/b at the minor-axis ends), 7075-T6 E 71 GPa
for t in (1.5, 1.0, 0.7):
    R = (11-t/2)**2/(7-t/2); sc = 0.6*71e3*t/R*0.5   # knock-down 0.5
    out.setdefault("local_buckling_thin_oval", {})[f"t{t}"] = dict(R_mm=R, sigma_cr_MPa=sc, ratio_to_500yield=sc/500)
# --- fairing shell
Aexp = 880e-4   # m2 exposed per side from STL ray test (+-20 %), analysis in docs
q = 28e3; p_ult = 1.5*15e3   # local ultimate pressure ASSUMED +-15 kPa limit (Cp ~ +-0.55 of q); stagnation patches 1.3 q
Ef, nu = 50e9, 0.3
def D_solid(t): return Ef*t**3/(12*(1-nu**2))
def D_sand(tf, hc): h = hc+tf; return Ef*tf*h**2/2
beta = math.sqrt(1.05**2-1); lam_cr = 500.0
def a_cr(D): return (lam_cr*beta*D/(2*q))**(1/3)
fair = {}
for nm, D, rho in (("solid_0.7mm_CFRP", D_solid(0.7e-3), 0.7e-3*1550), ("solid_0.35mm_CFRP", D_solid(0.35e-3), 0.35e-3*1550), ("sandwich_1ply+1mm_Rohacell71+1ply", D_sand(0.125e-3, 1.0e-3), 2*0.194+0.075*1.0+0.05)):
    fair[nm] = dict(D_Nm=D, flutter_panel_length_limit_m=a_cr(D), mass_kg_per_m2=rho, mass_pair_kg=2*Aexp*rho)
# panel strength: strip b = 45 mm clamped, p_ult
b = 0.045; M = p_ult*b**2/12; h = 1.0e-3+0.125e-3
fair["sandwich_strength"] = dict(face_MPa=M/h/0.125e-3/1e6, core_shear_MPa=p_ult*b/2/h/1e6, wrinkling_allow_MPa=0.45*0.5*(Ef*0.092e9*0.042e9)**(1/3)/1e6, deflection_mm=p_ult/1.5*b**4/(384*D_sand(0.125e-3, 1.0e-3))*1e3)
fair["pressure_ult_kPa"] = p_ult/1e3
out["fairing"] = fair
json.dump(out, open("structlight/out/wingroot_rc8.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
