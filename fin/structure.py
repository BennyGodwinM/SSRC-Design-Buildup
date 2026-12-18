"""Rev E fin + rudder structure sizing (closed-form box-beam design; the CalculiX shell model in fea.py checks stiffness and modes).
Layup: QI CFRP skins (thickness fixed by flutter), UD CFRP caps between a front web (22 % c) and the hinge/rear web (68 % c), tapered along span;
+-45 CFRP webs sized from the shear V(y)/hw(y); rudder = 32 % c trailing flap on 3 hinges, horn-balanced, driven by one servo.
PYTHONPATH=src python3 fin/structure.py -> fin/results/structure.json.  Allowables ASSUMED (0.7 knock-down on typical prepreg): coupon tests required."""
import os, json, numpy as np
from ssrc.reve import load_E
from ssrc.design import Design
from ssrc.stability import _cla_surface
from ssrc.atmos import isa
from ssrc.flutter import E_SKIN, RHO_SKIN, screen, fin_mass
HERE = os.path.dirname(os.path.abspath(__file__)); G0 = 9.80665
KD = 0.7
MAT = dict(qi_comp=KD*450e6, ud_comp=KD*850e6, ud_tens=KD*1500e6, web_shear=KD*90e6, E_ud=130e9, E_qi=E_SKIN, G_qi=E_SKIN/2.6, E_core=92e6, G_core=29e6,
           core_shear=KD*1.3e6, rho_ud=1550.0, rho_core=75.0)
X_F, X_R, CF = 0.22, 0.68, 0.32          # front web, rear (hinge) web, rudder chord fraction
BAL = 0.25                                # horn/overhang balance: fraction of rudder chord ahead of hinge (ASSUMED; to be tuned in wind tunnel/ground test)
CAP_MIN = 0.6e-3                          # UD cap floor at the root, tapering as (1-0.7 eta): buys installed first-mode margin (fin/fea.py cap trade)
QD = 1.02e5                               # dive dynamic pressure = M1.2 at sea level (same dive case as the flutter screen)
CASES = [("A dive gust: q_D 102 kPa, beta 3 deg", 1.2, 0.0, QD, 3.0, 0.0),
         ("B rudder at SAS limit: 0.7 q_D, beta 2 deg + rudder 3 deg", 1.2, 0.0, 0.7*QD, 2.0, 3.0),
         ("C dash M1.1 3 km: beta 3 deg + rudder 3 deg", 1.1, 3000.0, None, 3.0, 3.0),
         ("D transonic M0.95 3 km: beta 3 deg + rudder 5 deg (SAS limit 5 deg below 35 kPa)", 0.95, 3000.0, None, 3.0, 5.0),
         ("E landing crosswind 25 kt: beta 14 deg, rudder 15 deg", 0.15, 0.0, None, 14.0, 15.0)]
ULT = 1.5
def tauf(cf): th = np.arccos(2*cf-1); return float(1-(th-np.sin(th))/np.pi)

def geometry(P):
    v = Design(P).vtail
    return dict(cr=float(v["cr"]), ct=float(v["ct"]), semi=float(v["semi"]), tc=float(v["tc"]), area=float(v["area"]), ar=float(v["ar"]), taper=float(v["taper"]), sweep_le=float(v["sweep_le"]), x_le=float(v["x_le"]), mac=float(v["mac"]))

def chord(g, eta): return g["cr"]+(g["ct"]-g["cr"])*eta

def loads(g):
    out = []; ys = np.linspace(0.08, 0.94, 80)*g["semi"]; c = chord(g, ys/g["semi"]); cfc = CF*c
    for tag, M, h, q, beta, dr in CASES:
        T, p, rho, a, mu = isa(h); q = q if q else 0.5*float(rho)*(M*float(a))**2
        cla = _cla_surface(max(M, 0.2), g["ar"], g["sweep_le"], g["taper"]); tau = tauf(CF)*0.9*(0.8 if M > 1.1 else 1.0)
        Fy = q*g["area"]*cla*(np.radians(beta)+tau*np.radians(dr)); eta_cp = 0.42 if M < 0.85 else 0.45
        # hinge moment: supersonic flat-plate flap (Ackeret) dp = 4 q alpha/beta_M, CP at mid-flap, 0.6 relief for 3-D/thickness; transonic x1.3; subsonic Ch_delta ~ -0.8, Ch_alpha ~ -0.3 (ASSUMED, DATCOM-class)
        bM = max(np.sqrt(max(M*M-1, 0.0)), 0.66)          # 4/beta_M capped at its M1.2 value (linear theory is singular at M1; transonic data are bounded)
        if M > 1.15: kk = 0.6*(4/bM)*(0.5-BAL); ang = np.radians(abs(dr)+beta)
        elif M >= 0.85: kk = 0.6*(4/bM)*(0.5-BAL)*1.3; ang = np.radians(abs(dr)+beta)
        else: kk = (0.35-BAL)*2*0.8; ang = np.radians(abs(dr)+0.4*beta)
        H = float(np.trapezoid(q*kk*ang*cfc**2, ys))
        out.append(dict(case=tag, M=M, h=h, q=float(q), cla=float(cla), tau=float(tau), Fy_limit=float(Fy), Fy_ult=float(ULT*Fy), arm_m=float(eta_cp*g["semi"]), M_root_ult=float(ULT*Fy*eta_cp*g["semi"]), hinge_Nm_limit=H))
    return out

def section(g, eta, ts, cap, web):
    """Box properties at span station eta: EI, section modulus data, shear area."""
    c = chord(g, eta); xi = np.linspace(X_F, X_R, 80); t = 4*g["tc"]*c*xi*(1-xi); wx = (X_R-X_F)*c/79
    tskin = ts+cap; EA = (MAT["E_qi"]*ts+MAT["E_ud"]*cap)*2*wx           # both skins; QI skin continues under the caps
    z = t/2; EI = float((EA*z**2).sum()); hw = 0.5*(t[0]+t[-1])
    # skin outside box carries bending too (LE and TE panels): neglected (conservative)
    return dict(c=float(c), EI=EI, z=float(z.max()), t_box=float(t.mean()), hw=float(hw), cbox=float((X_R-X_F)*c), EA_ud_frac=float(MAT["E_ud"]*cap/(MAT["E_qi"]*ts+MAT["E_ud"]*cap)))

def design(g, ts, Fy_ult, M_root, cap_root_mm=None, web_root_mm=None, MS_target=0.20):
    """Solve cap and web thickness along 8 span stations so MS >= MS_target; M(y) and V(y) from a triangular-ish load distribution (CP at 0.45 semi: uniform-in-y load => CP 0.5; use trapezoid ~ q(y) ~ c(y))."""
    eta = np.linspace(0, 1, 9); cc = chord(g, eta); w = cc/np.trapezoid(cc, eta*g["semi"])    # load per unit span ~ chord
    y = eta*g["semi"]; Vy = np.array([Fy_ult*np.trapezoid(w[i:]*1.0, y[i:]) if i < 8 else 0.0 for i in range(9)])
    My = np.array([Fy_ult*np.trapezoid(w[i:]*(y[i:]-y[i]), y[i:]) if i < 8 else 0.0 for i in range(9)])
    wr = 0.5*(MAT["E_qi"]*MAT["E_core"]*MAT["G_core"])**(1/3)
    caps = []; webs = []; rows = []
    for i in range(9):
        lo, hi = 0.0, 8e-3
        for _ in range(40):
            cp = 0.5*(lo+hi); s = section(g, eta[i], ts, cp, 0)
            sig_cap = My[i]*MAT["E_ud"]*s["z"]/s["EI"]; ok = MAT["ud_comp"]/max(sig_cap, 1) - 1 >= MS_target
            if ok: hi = cp
            else: lo = cp
        cp = max(hi, CAP_MIN*(1-0.7*eta[i])); s = section(g, eta[i], ts, cp, 0)
        sig_cap = My[i]*MAT["E_ud"]*s["z"]/s["EI"]; sig_skin = My[i]*MAT["E_qi"]*s["z"]/s["EI"]
        tw = Vy[i]/(MAT["web_shear"]/(1+MS_target)*2*s["hw"])           # two webs share the shear equally
        sk_ok = min(MAT["qi_comp"], wr)/max(sig_skin, 1)-1
        rows.append(dict(eta=float(eta[i]), y_m=float(y[i]), chord_m=s["c"], V_ult_N=float(Vy[i]), M_ult_Nm=float(My[i]), cap_mm=float(cp*1e3), web_mm_each=float(tw*1e3), sigma_cap_MPa=float(sig_cap/1e6), MS_cap=float(MAT["ud_comp"]/max(sig_cap, 1)-1),
                         sigma_skin_MPa=float(sig_skin/1e6), MS_skin=float(sk_ok), tau_web_MPa=float(Vy[i]/(2*s["hw"]*max(tw, 1e-6))/1e6), hw_mm=s["hw"]*1e3, box_t_mm=s["t_box"]*1e3))
    return rows, wr

def mass_breakdown(g, ts, rows):
    S = g["area"]; semi = g["semi"]; eta = np.array([r["eta"] for r in rows]); cap = np.array([r["cap_mm"] for r in rows])*1e-3; web = np.array([r["web_mm_each"] for r in rows])*1e-3; hw = np.array([r["hw_mm"] for r in rows])*1e-3
    cc = chord(g, eta); y = eta*semi
    skin = 2*S*ts*RHO_SKIN
    cap_m = 2*np.trapezoid(cap*(X_R-X_F)*cc, y)*MAT["rho_ud"]
    web_m = 2*np.trapezoid(web*hw, y)*MAT["rho_ud"]
    tbar = (2/3)*g["tc"]*0.5*(g["cr"]+g["ct"]); core = S*max(tbar-2*ts, 1e-3)*MAT["rho_core"]
    hardware = 0.050+0.045+0.025          # root fitting + 4 bolts 0.050, 3 hinges + pins 0.045, tip cap/ antenna/ paint 0.025 (ASSUMED)
    rud_extra = 0.020                     # horn balance + push horn
    tot = skin+cap_m+web_m+core+hardware+rud_extra
    return dict(skin=float(skin), caps=float(cap_m), webs=float(web_m), core=float(core), hardware=hardware, rudder_horn=rud_extra, total=float(tot))

SERVO_T = 6.9      # N m: 70 kgf.cm class brushless HV servo (9imod BLS-HV70KG, KST SV6010-12 are listed at 70 kgf.cm, 0.09 s/60 deg, ~83 g); two servos push-pull
N_SERVO, HORN_RATIO = 2, 3.0     # horn radius / servo-arm radius (torque x2, rudder travel / 2)
def servo(g, L, FS=2.0):
    H = max(l["hinge_Nm_limit"] for l in L); T = FS*H
    cmean = CF*chord(g, 0.5); S_r = CF*g["area"]*0.86; m_r = 0.9*S_r+0.02; I_r = m_r*(0.45*cmean)**2
    out = dict(H_limit_max_Nm=float(H), T_required_Nm=float(T), T_required_kgfcm=float(T/0.0980665), FS=FS, S_rudder_m2=float(S_r), rudder_mass_kg=float(m_r), I_hinge_kgm2=float(I_r), c_rudder_mean_m=float(cmean))
    out["T_available_Nm"] = float(N_SERVO*SERVO_T*HORN_RATIO); out["MS_servo_at_FS"] = float(N_SERVO*SERVO_T*HORN_RATIO/T-1); out["servo_mass_kg"] = 0.083*N_SERVO
    out["rudder_travel_deg"] = float(45.0/HORN_RATIO)
    for k in (20e3, 40e3, 80e3):
        K = k*0.018**2; out[f"f_rot_Hz_k{int(k/1e3)}"] = float(np.sqrt(K/I_r)/(2*np.pi))
    return out

if __name__ == "__main__":
    P = load_E(); g = geometry(P); ts = P["fin_structure"]["ts_mm"]*1e-3; L = loads(g); worst = max(L, key=lambda l: l["Fy_ult"])
    rows, wr = design(g, ts, worst["Fy_ult"], worst["M_root_ult"]); mb = mass_breakdown(g, ts, rows); sv = servo(g, L); sc = screen(P)
    res = dict(geometry=g, ts_mm=ts*1e3, X_F=X_F, X_R=X_R, CF=CF, BAL=BAL, QD=QD, material=MAT, loads=L, worst_case=worst["case"], stations=rows, wrinkle_MPa=wr/1e6, mass=mb, servo=sv, flutter_screen={k: dict(ratio=v["ratio"], Mf=v["Mf"]) for k, v in sc["cases"].items()}, baseline_fin_mass_model=fin_mass(P)["total"])
    json.dump(res, open(os.path.join(HERE, "results", "structure.json"), "w"), indent=1, default=float)
    for l in L: print("%-56s Fy_ult %5.0f N  Mroot %4.0f Nm  H_hinge %5.2f Nm" % (l["case"], l["Fy_ult"], l["M_root_ult"], l["hinge_Nm_limit"]))
    for r in rows[::2]: print("eta %.2f chord %.3f V %5.0f M %5.0f cap %.2f mm web %.2f mm  MS_skin %.2f" % (r["eta"], r["chord_m"], r["V_ult_N"], r["M_ult_Nm"], r["cap_mm"], r["web_mm_each"], r["MS_skin"]))
    print("mass", {k: round(v, 3) for k, v in mb.items()}, "| model fin mass", round(res["baseline_fin_mass_model"], 3)); print(sv)
