"""Wing load cases: V-n envelope, supersonic Ackeret / thin-airfoil pressure, elevon hinge loads, landing/ground.
All limit loads; FEA runs ultimate = ult x limit. Sources: FAR 23.333/23.341 (Pratt gust formula), Ackeret linear theory (NACA TN 1954 / Liepmann-Roshko), Schrenk (NACA TM 948)."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ssrc.atmos import isa
G0 = 9.80665

def vn_diagram(W, S, CLa, ws, h=0.0, n=60):
    """Returns dict with EAS(m/s) arrays for maneuver and gust envelopes at altitude h (TAS->EAS)."""
    L = ws["loads"]; T, p, rho, a, _ = isa(h); rho0 = 1.225
    mu = 2*W/G0/(rho*S*CLa*0.5*(0.719+0.072)) if False else 2*(W/S)/(rho*G0*0.48*CLa)   # Pratt mass ratio, mac ~0.48 m
    Kg = 0.88*mu/(5.3+mu)
    V = np.linspace(5, 1.3*a*1.3, n)                      # up to M1.69 TAS
    q = 0.5*rho*V**2
    n_stall = np.minimum(q*S*L["CL_max_wing_body"]/W, L["n_pos"]); n_stall_neg = -np.minimum(q*S*0.8*L["CL_max_wing_body"]/W, -L["n_neg"])
    Ude = np.where(V/a < 1.0, L["Ude_cruise_mps"], L["Ude_dive_mps"]+(L["Ude_cruise_mps"]-L["Ude_dive_mps"])*0)  # constant 25 fps up to dive, ASSUMED
    # supersonic: CLa(M)= 4/beta * Eff, Pratt formula valid subsonic; use general d n = q S CLa(M) dalpha / W with dalpha = Ude/V
    M = V/a; beta = np.sqrt(np.abs(M**2-1)+0.04); CLa_M = np.where(M < 0.8, CLa, np.minimum(CLa, 3.0*(1.0)*0+CLa*np.minimum(1.0, 0.9/np.maximum(beta, 0.45)*0.9)))
    dn = Kg*q*S*CLa_M*(Ude/V)/W*(V/V)
    return dict(V=V, M=M, q=q, n_man_pos=n_stall, n_man_neg=n_stall_neg, n_gust_pos=1+dn, n_gust_neg=1-dn, Kg=Kg, mu=mu, a=a, rho=rho)

def design_load_factors(vn, ws):
    L = ws["loads"]; n_pos = max(L["n_pos"], float(vn["n_gust_pos"].max())) if False else L["n_pos"]
    return dict(n_pos=n_pos, n_neg=L["n_neg"], n_gust_max=float(vn["n_gust_pos"].max()), n_gust_min=float(vn["n_gust_neg"].min()))

# ---- chordwise pressure shapes, integral normalised to 1 over xi in [0,1]
def shape_thin(xi):      # thin-airfoil, centre of pressure 0.25 c, normalised
    x = np.clip(xi, 1e-4, 1-1e-4); f = np.sqrt((1-x)/x); return f/np.trapezoid(f, np.linspace(1e-4, 1-1e-4, 4000)*0+np.sqrt(((1-np.linspace(1e-4, 1-1e-4, 4000))/np.linspace(1e-4, 1-1e-4, 4000)))*0+1) if False else f/(np.pi/2)
def shape_flat(xi): return np.ones_like(xi)
def shape_mix(xi, cp):   # linear blend of the two giving CP location cp in [0.25,0.5]
    w = (cp-0.25)/0.25; return (1-w)*shape_thin(xi)+w*shape_flat(xi)

ELL_WEIGHT = 0.25   # weight of the elliptic part in the spanwise load; 0.5 = Schrenk. A low-AR delta loads close to chord-proportional (uniform pressure) outboard.
def spanwise_loading(g, y, kind="schrenk"):
    """normalised running load l(y) ~ average of chord and elliptic (Schrenk), integrated over the exposed panel gives fraction of the half-wing load."""
    c = g.chord(y); ell = (4/np.pi)*c.mean()*0+np.sqrt(np.clip(1-(y/g.semi)**2, 0, None))
    c_n = c/ (0.5*(g.cr+g.ct)); e_n = ell/ (np.pi/4)
    return (1-ELL_WEIGHT)*c_n+ELL_WEIGHT*e_n

def half_wing_load(g, n, share, W):
    """Half-wing total normal force (N, limit) incl. buried part; and fraction beyond body side."""
    y = np.linspace(0, g.semi, 400); l = spanwise_loading(g, y); frac_total = np.trapezoid(l, y); m = y >= g.y_b
    frac_exposed = np.trapezoid(l[m], y[m])/frac_total
    return n*share*W/2.0, float(frac_exposed)

def elevon_loads(g, q, M, defl_deg, ws, cap=True):
    """Balanced pivoting elevon panel: normal force from Ackeret 4*delta/beta x 0.5 effectiveness (supersonic), thin-airfoil subsonic; all of N goes through the
    pivot bearings. Hinge moment about the pivot = N x arm x mean panel chord, arm 0.10 c nominal and +0.07 c CP uncertainty (avionics PR #39 convention).
    cap=True schedules the deflection down so the worst-case moment x SF stays inside the servo peak torque."""
    ev = ws["structure"]["elevon"]; d = np.radians(defl_deg)
    if M > 1.05: cn = 0.5*4*d/np.sqrt(M**2-1)
    elif M < 0.9: cn = 0.5*2*np.pi*0.8*d/np.sqrt(1-M**2)
    else: cn = 0.5*4*d/np.sqrt(0.21)
    area = g.elevon_area(); cm = area/(g.y_e2-g.y_e1); N = q*cn*area; Hn = N*ev["arm_nom"]*cm; Hw = N*(ev["arm_nom"]+ev["arm_unc"])*cm; lim = ev["servo_peak_Nm"]/ev["servo_SF"]
    if cap and abs(Hw) > lim: k = lim/abs(Hw); cn *= k; N *= k; Hn *= k; Hw *= k; defl_deg = defl_deg*k
    return dict(cn=float(cn), area=area, N=float(N), mean_chord=cm, hinge_moment_Nm=float(Hn), hinge_moment_worst_Nm=float(Hw), p_Pa=float(q*cn), defl_eff_deg=float(defl_deg))
def elevon_stall(g, ws):
    ev = ws["structure"]["elevon"]; s = ev["servo_peak_Nm"]; area = g.elevon_area(); cm = area/(g.y_e2-g.y_e1); N = s/(ev["arm_nom"]*cm)
    return dict(cn=0.0, area=area, N=float(N), mean_chord=cm, hinge_moment_Nm=float(s), hinge_moment_worst_Nm=float(s), p_Pa=float(N/area), defl_eff_deg=0.0)

def build_cases(g, W, ws, vn_sl):
    L = ws["loads"]; S = g.w["area"]; share = L["wing_lift_share"]; cases = []
    a_sl = vn_sl["a"]
    def case(name, n, M, q, cp, defl, desc):
        F_half, fr = half_wing_load(g, n, share, W)
        el = elevon_loads(g, q, M, defl, ws) if defl else None
        cases.append(dict(name=name, n=n, M=M, q=float(q), cp=cp, defl=defl, F_half_limit=F_half, frac_exposed=fr, F_exposed_limit=F_half*fr, elevon=el, desc=desc))
    qc = lambda M, h=0.0: 0.5*1.4*float(isa(h)[1])*M**2
    case("LC1 +6g M0.29 SL (corner)", L["n_pos"], 0.29, 0.5*1.225*(0.29*a_sl)**2, 0.30, 0.0, "Subsonic maneuver corner; CP at 30 % local chord")
    case("LC2 +6g M1.1 SL, panel at servo-limited deflection", L["n_pos"], 1.1, qc(1.1), 0.48, L["elevon_defl_deg_max"], "Supersonic pull-up, panel deflection scheduled to the DA 26 peak torque; Ackeret CP 48 % chord")
    case("LC3 -3g M0.50 SL", L["n_neg"], 0.50, qc(0.5), 0.30, -L["elevon_defl_deg_max"], "Negative maneuver; reversed pressure, panel -5 deg")
    case("LC4 dive M1.3 SL gust, panel servo-limited", 1+ L["Ude_dive_mps"]*0+float(vn_sl["n_gust_pos"].max())-1, 1.3, L["q_dive_Pa"], 0.50, 4.0, "Dive-speed gust: delta-n from Pratt/Ackeret, q = qmax (SL M1.3)")
    case("LC5 servo stall hinge moment, 1g", 1.0, 1.1, qc(1.1), 0.50, 0.0, "Hinge/servo sizing: servo stalls against the surface (DA 26 peak 5 N.m), 1 g wing load")
    cases[-1]["elevon"] = elevon_stall(g, ws)
    case("LC8 roll: panel +5 deg, n=3, M1.1 4 km (52 kPa)", 3.0, 1.1, qc(1.1, 4000.0), 0.48, L["elevon_defl_deg_max"], "Full +-5 deg roll command at the test condition (needs a servo bigger than DA 26, see report)")
    cases[-1]["elevon"] = elevon_loads(g, qc(1.1, 4000.0), 1.1, L["elevon_defl_deg_max"], ws, cap=False)
    return cases

def landing_loads(g, W, m_wing, ws):
    L = ws["loads"]
    return dict(inertia_N=L["landing_n"]*m_wing*G0, tip_strike_N=L["tip_strike_frac_W"]*W, tip_strike_drag_N=0.25*W*0.5)
