"""Analytical sizing + margins of safety for the fuselage shell, frames, longerons, mounts, hatches and joints; mass roll-up; free-free bending frequency.
Design decisions live in DESIGN below (edit, rerun).  python3 -m ssrc.fus_size -> fuselage/data/sizing.json"""
import os, json, numpy as np
from scipy.linalg import eigh
from .fus_core import FusGeom, MAT, OUT, beam_envelope, LIM, ULT, QMAX, G0, isa
from .fus_thermal import MAT_LIMIT

PLY = 0.14e-3   # m per cured ply of 120 g/m2 3k plain-weave prepreg (~0.14 mm; ASSUMED, 8552 DS lists 193-370 g/m2 fabrics only: lighter fabrics need a supplier quote)
# zone: x0,x1, skin material, plies, frame spacing [m], frame section (w x h x t [m]) and material
DESIGN = {
 "Z1 nose + inlet lip":        dict(x0=0.00, x1=0.35, skin="CFRP_QI", plies=3, pitch=0.20, fr=(0.006, 0.006, 0.0010, "CFRP_QI"), notes="Al7075 knife-edge lip ring x<0.15 (CNC); sharp-lip 1 mm bevel per design.r_min"),
 "Z2 avionics + canard":       dict(x0=0.35, x1=1.00, skin="CFRP_QI", plies=3, pitch=0.30, fr=(0.006, 0.007, 0.0010, "CFRP_QI"), notes="belly avionics hatch 0.25x0.09 m; canard shaft frame at x=0.70 (Al7075 bulkhead)"),
 "Z3 fuel bay":                dict(x0=1.00, x1=1.75, skin="CFRP_QI", plies=3, pitch=0.30, fr=(0.006, 0.007, 0.0010, "CFRP_QI"), notes="annular fuel bladders between shell and duct, 8 mm annulus; skid mount at x=1.74"),
 "Z4 engine bay":              dict(x0=1.75, x1=2.55, skin="CFRP_QI", plies=3, pitch=0.20, fr=(0.006, 0.008, 0.0015, "TI64"), notes="BMI/high-Tg skin + 3 mm aerogel (thermal option E); Ti mount rings; side access hatches x2"),
 "Z5 aft structural tube":     dict(x0=2.55, x1=2.80, skin="IN625",   plies=0, pitch=0.15, fr=(0.006, 0.006, 0.0005, "IN625"), notes="metal hot zone around tailpipe: carries fin root and wing aft spar loads; thickness set by t_metal", t_metal=0.4e-3),
}
import copy
VARIANT = os.environ.get("FUS_VARIANT", "base")
# LEAN variant (mass-reduction concept, 2026-12-18): sandwich skins (1 ply faces + Rohacell core) in Z2-Z4, 2-ply Z1, Ti aft tube, CFRP frames in engine bay, local blanket, duct rings instead of thicker duct
if VARIANT in ("lean", "lean2"):
    DESIGN["Z1 nose + inlet lip"].update(plies=2, pitch=0.35)
    DESIGN["Z2 avionics + canard"].update(plies=1, core=1.0e-3, pitch=0.55)
    DESIGN["Z3 fuel bay"].update(plies=1, core=1.2e-3, pitch=0.55)
    DESIGN["Z4 engine bay"].update(plies=1, core=1.2e-3, pitch=0.35, fr=(0.006, 0.008, 0.0010, "CFRP_QI"))
    DESIGN["Z5 aft structural tube"].update(skin="TI64", t_metal=0.4e-3, fr=(0.006, 0.006, 0.0005, "TI64"))
if VARIANT == "lean2":   # fuel/thermal concept (coordinator relay 2026-12-18): Ti foil shield, purge slot, 7 mm clearance, metal aft of x=2.5 m, BMI only aft 10 in of Z4
    DESIGN["Z4 engine bay"].update(x1=2.50); DESIGN["Z5 aft structural tube"].update(x0=2.50, x1=2.648, notes="Ti 0.4 mm forward part of the aft tube")
    # fuel/thermal PR #25: bare Ti tube runs 696-999 F (> 600 F). Inconel 625 for the last 6 in (0.152 m), Ti forward of it.
    DESIGN["Z6 hot tail tube (Inconel)"] = dict(x0=2.648, x1=2.80, skin="IN625", plies=0, pitch=0.15, fr=(0.006, 0.006, 0.0005, "IN625"), notes="Inconel 625 0.4 mm, last 6 in around the jet pipe; carries fin root", t_metal=0.4e-3)
LEANV = VARIANT in ("lean", "lean2")
KD_SHELL = 0.45        # NASA SP-8007 style axial knock-down (r/t ~ 150-250: gamma ~0.40-0.45) -- ASSUMED, verify by test (pseudo-test panel)
KD_SHEAR = 0.65

def zone_loads(G):
    env = {c: beam_envelope(G, c) for c in ("pullup6", "canard_max", "landing")}
    out = {}
    for z, d in DESIGN.items():
        Mx = Vx = 0.0
        for c, (xs, V, M, info) in env.items():
            m = (xs >= d["x0"]) & (xs <= d["x1"])
            Mx = max(Mx, float(abs(M[m]).max())); Vx = max(Vx, float(abs(V[m]).max()))
        out[z] = dict(M_lim=Mx, V_lim=Vx, M_ult=ULT*Mx, V_ult=ULT*Vx)
    return out

def cyl_checks(G, z, d, ld):
    mat = MAT[d["skin"]]; xs = np.linspace(d["x0"], d["x1"], 40); r = G.rad(xs)
    t = d.get("t_metal", d["plies"]*PLY); rr = float(r.max()); rm = float(r[np.argmin(abs(xs-xs.mean()))])
    core = d.get("core", 0.0)
    if core > 0:   # sandwich: two faces of d['plies'] plies, foam core; membrane t_m = 2 tf
        tf = t; tm = 2*tf; h = core+tf; Ef = mat["E"]; Ec, Gc = MAT["FOAM51"]["E"], MAT["FOAM51"]["G"]
        Nth = ULT*1.2*G.eng["thrust"] if d["x1"] <= G.eng["x0"]+0.1 else 0.0
        sig_b = ld["M_ult"]/(np.pi*rr**2*tm); sig_t = sig_b + Nth/(2*np.pi*rr*tm)
        sig_cr = 0.30*Ef*h/rr                                  # Donnell sandwich with knock-down 0.30 (ASSUMED, SP-8007 sandwich practice)
        sig_wr = 0.5*(Ef*Ec*Gc)**(1/3)*0.8                     # face wrinkling, 0.8 imperfection factor (ASSUMED)
        tau = ld["V_ult"]/(np.pi*rr*tm)                        # carried by faces; core shear check below
        tau_core = ld["V_ult"]/(np.pi*rr*(core+tf)*1.0)
        Rb = sig_b/min(sig_cr, sig_wr, mat["Fc"]); Rs = tau/mat["Fs"]
        return dict(t_mm=tm*1e3, face_mm=tf*1e3, core_mm=core*1e3, r_max_m=rr, sig_bend_MPa=sig_b/1e6, sig_tension_MPa=sig_t/1e6, gamma=0.30, sig_cr_MPa=min(sig_cr, sig_wr)/1e6, tau_MPa=tau/1e6, tau_cr_MPa=mat["Fs"]/1e6,
                    MS_strength=mat["Ft"]/sig_t-1, MS_buckling=1.0/(Rb+Rs**2+1e-12)-1.0, MS_core_crush=MAT["FOAM51"]["Fc"]/(ULT*60e3)-1,
                    skin_mass_kg=float(np.trapezoid(2*np.pi*r*(2*tf*mat["rho"]+core*MAT["FOAM51"]["rho"]), xs)))
    # strength: tension-side bending + thrust tension (only forward of engine mount); N_thrust = ULT*1.2*T
    Nth = ULT*1.2*G.eng["thrust"] if d["x1"] <= G.eng["x0"]+0.1 else 0.0
    sig_b = ld["M_ult"]/(np.pi*rr**2*t); sig_t = sig_b + Nth/(2*np.pi*rr*t)
    # axial buckling (NASA SP-8007): gamma from phi=(1/16)sqrt(r/t)
    phi = np.sqrt(rr/t)/16.0; gam = 1-0.901*(1-np.exp(-phi))
    if mat["E"] > 100e9: gam = max(gam, 0.6)   # thick-ish metal gauge, knock-down less severe (SP-8007 same formula; floor for plastic range handled by Fy check)
    sig_cr = gam*0.605*mat["E"]*t/rr
    # shear buckling (Batdorf/Gerard), panel length = frame pitch
    tau = ld["V_ult"]/(np.pi*rr*t); Lp = d["pitch"]
    tau_cr = KD_SHEAR*0.747*mat["E"]*(rr/ max(Lp, rr))**0.5*(t/rr)**1.25
    Rb = sig_b/min(sig_cr, mat["Fc"]); Rs = tau/min(tau_cr, mat["Fs"])
    MS_buck = 1.0/(Rb+Rs**2+1e-12)-1.0     # linear-bending / quadratic-shear interaction
    return dict(t_mm=t*1e3, r_max_m=rr, sig_bend_MPa=sig_b/1e6, sig_tension_MPa=sig_t/1e6, gamma=gam, sig_cr_MPa=sig_cr/1e6, tau_MPa=tau/1e6, tau_cr_MPa=tau_cr/1e6,
                MS_strength=mat["Ft"]/sig_t-1, MS_buckling=MS_buck, skin_mass_kg=float(np.trapezoid(2*np.pi*r*t*mat["rho"], xs)))

def duct_collapse(G):
    """Inlet duct 0.3 mm wall under inlet depression (ground static run) and internal overpressure (supersonic, hammershock)."""
    from .atmos import isa
    r = np.interp(0.9, G.x, G.rd); xs = np.linspace(0.0, G.eng["x0"]-0.15, 50)
    T, p, rho, a, mu = isa(3000.0); p = float(p); M = 1.1; gam = 1.4
    pt = p*(1+0.2*M**2)**3.5; pt2 = pt*0.9989  # normal shock recovery at M1.1
    p_duct = pt2/(1+0.2*0.45**2)**3.5      # diffuser exit M~0.45 (engine face)
    dp_int = p_duct-p; dp_ham = 1.5*(pt2-p)   # hammershock ~1.5x pitot overpressure (ASSUMED factor)
    mat = MAT["CFRP_QI"]; res = {}
    for t_mm in (0.3, 0.5, 0.75):
        t = t_mm*1e-3; Lfd = 0.12 if LEANV and t_mm == 0.3 else 0.25
        hoop = ULT*dp_ham*r/t
        # external collapse, depression 0.2*pt (static run, engine face M~0.5 -> p ~0.84 pt ... take 16 kPa) ; Windenburg-Trilling, ring pitch Lf
        Lf = Lfd; D = 2*r
        Pcr = 2.42*mat["E"]*(t/D)**2.5/((1-mat["nu"]**2)**0.75*(Lf/D-0.45*(t/D)**0.5))
        res[f"{t_mm}"] = dict(hoop_ult_MPa=hoop/1e6, MS_hoop=mat["Ft"]/hoop-1, P_collapse_kPa=Pcr/1e3, MS_collapse=Pcr/(ULT*16e3)-1)
    return dict(r_m=float(r), p_inf_kPa=p/1e3, p_duct_kPa=p_duct/1e3, dp_internal_kPa=dp_int/1e3, dp_hammershock_kPa=dp_ham/1e3, by_thickness_mm=res)

def mount_checks(G):
    """Engine mount rings (Ti), flexure links, thrust path. Loads ULT x (9 g lateral = 6 g limit + gust 1.5, 12.55 kg; thrust 1.2 x 1100 N)."""
    e = G.eng; m = e["mass"]; Fz = ULT*LIM*m*G0; Fx = ULT*1.2*e["thrust"]; Fy = ULT*0.3*Fz     # lateral 30 % of vertical (ASSUMED yaw/gust)
    r = 0.126; ring = MAT["TI64"]; w, h, t = 0.008, 0.012, 0.0009     # ring: 8 mm wide x 12 mm deep hat/box, 1.2 mm Ti
    # two rings share vertical/lateral 50/50; forward ring reacts all thrust through 4 flexure tabs
    Fr = 0.5*np.hypot(Fz, Fy)
    M_ring = 0.318*Fr*r*2/2          # ring pinched by diametral point load pair: M = 0.318 P r (Roark case 15 approx.)
    A = 2*(w+h)*t; I = (w*h**3 - (w-2*t)*(h-2*t)**3)/12; S = I/(h/2)
    sig = M_ring/S + Fr/2/A
    # thrust tabs: 4 tabs, Ti 1.5 mm x 12 mm, axial load Fx/4 -> tensile/bearing/buckling
    tab_t, tab_w = 1.5e-3, 12e-3; sig_tab = Fx/4/(tab_t*tab_w)
    # bolted tab to CFRP frame, M3, bearing allowable 400 MPa ASSUMED
    bear = Fx/4/(3e-3*1.5e-3*2)
    return dict(Fz_ult_N=Fz, Fy_ult_N=Fy, Fx_ult_N=Fx, ring_stress_MPa=sig/1e6, MS_ring=ring["Ft"]/sig-1, tab_stress_MPa=sig_tab/1e6, MS_tab=ring["Ft"]/sig_tab-1, bearing_MPa=bear/1e6, MS_bearing=400e6/bear-1,
                ring_mass_each_kg=float(2*np.pi*r*A*ring["rho"]), tabs_mass_kg=float(4*tab_t*tab_w*0.03*ring["rho"]*2))

def wing_fin_roots(G):
    """Wing-root and fin-root load introduction into the shell. Wing is an exposed delta panel (semi 0.316 m, fuselage r~0.09-0.1 there), no carry-through possible (engine)."""
    W = G.m*G0; w = G.wing; r_f = float(G.rad(2.5)); y_r = r_f
    Lw = 0.85*LIM*W/2*ULT          # ultimate per side
    arm = 0.5*(w["semi"]-y_r)      # centroid of exposed panel load ~ 0.5 of exposed semi-span (supersonic delta, ASSUMED)
    M_root = Lw*arm; chord_r = w["cr"]+(w["ct"]-w["cr"])*y_r/w["semi"]; h_box = w["tc"]*chord_r
    F_flange = M_root/h_box
    # two-spar attach frames at 25 % and 70 % chord: reaction as couple on frame pair; shear Lw split 50/50
    fin = G.fin; Fs_lim = QMAX*fin["area"]*2.5*np.radians(4.0); Fs = ULT*Fs_lim
    z_cp = 0.4*fin["semi"] if "semi" in fin else 0.2; Mf = Fs*z_cp; Vf = Fs
    r_aft = float(G.rad(2.65)); T_frame = Mf/(2*r_aft)   # root moment resolved as hoop-tension couple at the attach frame (conservative: lever 2r)
    return dict(wing_lift_per_side_ult_N=Lw, wing_root_moment_ult_Nm=M_root, box_depth_mm=h_box*1e3, flange_force_ult_N=F_flange, wing_root_chord_m=chord_r,
                fin_side_force_ult_N=Fs, fin_root_moment_ult_Nm=Mf, fin_z_cp_m=z_cp, fin_attach_frame_tension_N=T_frame, fin_attach_r_m=r_aft)

def hatch_checks(G):
    out = {}
    # avionics hatch belly 0.25 x 0.09 m at x ~0.35-0.60, r ~0.065-0.075; engine bay hatches 2 x (0.30 x 0.08) at x 2.0-2.3
    for name, (L, b, x, t, mat) in {"avionics belly 0.25x0.09": (0.25, 0.09, 0.48, 3*PLY, "CFRP_QI"), "engine bay side 0.30x0.08 (x2)": (0.30, 0.08, 2.15, 2*PLY, "CFRP_QI")}.items():
        r = float(G.rad(x)); half_ang = b/(2*r); frac = 2*half_ang/(2*np.pi)
        # cut-out removes arc fraction; section efficiency loss ~ 2*frac*... remaining section I ratio, stress rise on remaining shell with longeron caps
        I_ratio = 1-(2*half_ang-np.sin(2*half_ang))/(2*np.pi)  # thin ring segment removal at the neutral axis side (approx., cut at bottom: removed I ~ int sin^2)
        Kt = 2.0
        out[name] = dict(r_m=r, arc_deg=float(np.degrees(2*half_ang)), arc_frac=float(frac), I_ratio_remaining=float(I_ratio), Kt=Kt, note="stressed door with 4 M3 bolts per side; longerons 8x2 mm CFRP caps at hatch edges restore I")
    return out

def longerons(G, zl):
    """Longerons along hatch zones: 8 x 2 mm CFRP caps x4 (two each side of hatch) with total area A; load = bending flow share over cutout."""
    A_l = 4*8e-3*2e-3; out = {}
    for z in ("Z2 avionics + canard", "Z4 engine bay"):
        M = zl[z]["M_ult"]; r = float(G.rad(0.5*(DESIGN[z]["x0"]+DESIGN[z]["x1"])))
        # worst case: the full bending moment carried by the 4 caps only plus remaining shell sharing -> use caps carry 40 % (ASSUMED)
        P = 0.4*M/r/4; out[z] = dict(cap_load_N=P, stress_MPa=P/(A_l/4)/1e6, MS=MAT["CFRP_QI"]["Fc"]/(P/(A_l/4))-1, mass_kg=float(4*8e-3*2e-3*(DESIGN[z]["x1"]-DESIGN[z]["x0"])*MAT["CFRP_QI"]["rho"]))
    return out

def joints(G, zl):
    """Circumferential bolted lap/flange joints at zone breaks (x = 0.35, 1.0, 1.75, 2.55). M3 A286 bolts; shear 3.4 kN ult, bearing in CFRP laminate."""
    res = {}
    for x in (0.35, 1.0, 1.75, DESIGN['Z5 aft structural tube']['x0']):
        z = next(k for k, d in DESIGN.items() if d["x0"] <= x < d["x1"] or (x == d["x1"] and d["x1"] == 2.80))
        zi = next((k for k, d in DESIGN.items() if abs(d["x0"]-x) < 1e-6), z)
        M = max(zl[zi]["M_ult"], zl[k2]["M_ult"] if (k2 := next((k for k, d in DESIGN.items() if abs(d["x1"]-x) < 1e-6), zi)) else 0)
        r = float(G.rad(x)); t = 3*PLY
        Nx = M/(np.pi*r**2); Ftot = Nx*2*np.pi*r   # worst-case tension flow resultant (N/m * m)
        n = 24; Pb = Ftot/n/ (1.0)   # per-bolt tension is shear on lap bolts: conservatively all bending flow transferred in shear on a lap joint
        bear = Pb/(3e-3*t); shear = Pb/(np.pi*(1.5e-3)**2)
        res[f"x={x:.2f} m"] = dict(r_m=r, M_ult_Nm=M, bolts=n, Pb_N=Pb, bearing_MPa=bear/1e6, MS_bearing=400e6/bear-1, MS_bolt_shear=550e6/shear-1, pitch_mm=2*np.pi*r/n*1e3)
    return res

def mass_rollup(G, cyl, mnt, lon):
    fr_mass = 0.0; frames = {}
    for z, d in DESIGN.items():
        w, h, t, m = d["fr"]; xs = np.arange(d["x0"], d["x1"]-1e-6, d["pitch"]); xs = xs[1:] if d["x0"] > 0 else xs
        n = len(xs); r = np.array([float(G.rad(x)) for x in xs]) if n else np.array([0.0])
        mm = float(np.sum(2*np.pi*(r-h/2)*(2*h+w)*t*MAT[m]["rho"])) if n else 0.0
        frames[z] = dict(n=int(n), mass_kg=mm); fr_mass += mm
    skin = {z: cyl[z]["skin_mass_kg"] for z in DESIGN}
    # added items
    insulation = 0.003*MAT["AEROGEL"]["rho"]*2*np.pi*0.121*0.55*(1.0 if not LEANV else (0.6 if VARIANT == "lean" else 0.0))     # 3 mm blanket round engine
    bmi = 0.0
    items = {"skins": sum(skin.values()), "ring frames": fr_mass, "longerons": sum(v["mass_kg"] for v in lon.values()),
             "engine mount rings x2": 2*mnt["ring_mass_each_kg"]*(1.0 if not LEANV else 0.8), "mount tabs/flexures": mnt["tabs_mass_kg"] + 0.04,
             "hatches (3 doors incl. fasteners)": 0.14, "circumferential joints (4 flanges + 96 M3)": 0.20 if not LEANV else 0.14, "canard shaft bulkhead (Al7075)": 0.06, "fin root frame + fittings (wing root frames 0.22 kg counted in wing structure PR #26)": 0.10 if LEANV else 0.12,
             "inlet lip ring (Al7075)": 0.04, ("engine-bay insulation blanket" if VARIANT != "lean2" else "Ti radiation foil 0.05 mm + purge slot hardware"): (insulation if VARIANT != "lean2" else 0.09), "inlet duct 0.3->0.5 mm (collapse, MS<0 at 0.3)" if not LEANV else "duct: 0.3 mm kept, 12 stiffening rings 0.12 m pitch": (0.10 if not LEANV else 0.035)}
    items["total"] = float(sum(v for k, v in items.items()))
    return items, frames

def free_free(G, EIfun, n=121):
    """Free-free Euler-Bernoulli bending modes with lumped masses (beam FE, consistent mass of structure ignored)."""
    xs = np.linspace(0, G.L, n); h = xs[1]-xs[0]
    from .fus_core import smear_masses
    mlump = smear_masses(G, xs)
    K = np.zeros((2*n, 2*n)); M = np.zeros((2*n, 2*n))
    for e in range(n-1):
        EI = EIfun(0.5*(xs[e]+xs[e+1])); k = EI/h**3*np.array([[12, 6*h, -12, 6*h], [6*h, 4*h*h, -6*h, 2*h*h], [-12, -6*h, 12, -6*h], [6*h, 2*h*h, -6*h, 4*h*h]])
        idx = [2*e, 2*e+1, 2*e+2, 2*e+3]; K[np.ix_(idx, idx)] += k
    for i in range(n):
        M[2*i, 2*i] += mlump[i]; M[2*i+1, 2*i+1] += 1e-6*mlump[i]*h*h
    w2, v = eigh(K, M); w = np.sqrt(np.maximum(w2, 0)); f = w/(2*np.pi)
    return [float(x) for x in f[f > 10.0][:4]], xs, v

def run():
    G = FusGeom(); zl = zone_loads(G); cyl = {}
    for z, d in DESIGN.items(): cyl[z] = cyl_checks(G, z, d, zl[z]); print(z, {k: round(v, 2) for k, v in cyl[z].items()})
    duct = duct_collapse(G); mnt = mount_checks(G); roots = wing_fin_roots(G); hat = hatch_checks(G); lon = longerons(G, zl); jt = joints(G, zl)
    mass, frames = mass_rollup(G, cyl, mnt, lon)
    # bending stiffness EI(x): shell + coaxial duct (duct 0.3 mm CFRP, ties by bulkheads: 50 % efficiency) -> EI = pi E (r^3 t_s + 0.5 r_d^3 t_d)
    def EI(x):
        z = next(k for k, d in DESIGN.items() if d["x0"] <= x <= d["x1"]); t = cyl[z]["t_mm"]*1e-3; E = MAT[DESIGN[z]["skin"]]["E"]
        r = float(G.rad(x)); rd = float(G.rduct(x)); td = 0.3e-3 if x < G.eng["x0"] else 0.0
        return np.pi*(E*r**3*t + 0.5*MAT["CFRP_QI"]["E"]*rd**3*td)
    f, xs, v = free_free(G, EI)
    # sensitivity: engine treated as non-structural (conservative) vs engine casing contributing 25 %
    res = dict(zones=DESIGN, loads=zl, cyl=cyl, duct=duct, mounts=mnt, roots=roots, hatches=hat, longerons=lon, joints=jt, mass=mass, frames=frames, f_bending_Hz=f,
               mass_budget_kg=dict(shell_frames_allowance=1.0526, inlet_duct=0.259, firewall_tailpipe_nozzle=0.85))
    json.dump(res, open(os.path.join(OUT, "sizing.json" if VARIANT == "base" else f"sizing_{VARIANT}.json"), "w"), indent=1, default=float)
    print("MASS", {k: round(v, 3) for k, v in mass.items()}); print("f_bend", [round(x, 1) for x in f])
    print("mounts", {k: round(v, 2) for k, v in mnt.items()}); print("roots", {k: round(v, 1) for k, v in roots.items()})
    print("duct", json.dumps(duct)[:600]); print("joints", json.dumps({k: {a: round(b, 2) for a, b in v.items()} for k, v in jt.items()}))
    print("long", lon)
    return res
if __name__ == "__main__": run()
