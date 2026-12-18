"""Thermal analyses: aero heating of skin and fuel (hot day), engine-bay shield/purge, post-shutdown soak, avionics, aft shell. -> analysis/thermal.json"""
import json
from ftcommon import *
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve
from ssrc.performance import Perf
SIG = 5.670e-8; CP_AIR = 1005.0; R_ = 287.05
def air(T):   # Sutherland mu, k, Pr
    mu = 1.716e-5*(T/273.15)**1.5*(273.15+110.4)/(T+110.4); k = 0.0241*(T/273.15)**0.85; return mu, k, 0.71

# ---------------- trajectory (from the repo's mission model, Rev E params)
def trajectory():
    pf = Perf(Design(P)); h = P["mission"]["altitude_test_m"]; sol = pf.accel_run(h, 0.8, 1.1, m0=pf.m0-0.35*pf.fuel0)
    t_acc = sol.t-sol.t[0]; Ma = sol.y[0]/float(isa(h)[3])
    seg = []                          # (t_end, M0, M1, h0, h1)
    seg += [(30, 0, 0, 0, 0), (36, 0, 0.2, 0, 0), (48, 0.2, 0.8, 0, h)]
    t0 = 48.0
    ts = np.linspace(0, t_acc[-1], 12)
    for i in range(1, 12): seg.append((t0+ts[i], float(np.interp(ts[i-1], t_acc, Ma)), float(np.interp(ts[i], t_acc, Ma)), h, h))
    t1 = t0+t_acc[-1]; seg += [(t1+10, 1.1, 1.1, h, h), (t1+35, 1.1, 0.8, h, h), (t1+85, 0.6, 0.6, h, h), (t1+175, 0.5, 0.2, h, 0)]
    return seg, t1
def state(seg, t):
    tp = 0.0
    for (te, m0, m1, h0, h1) in seg:
        if t <= te:
            f = (t-tp)/max(te-tp, 1e-9); return m0+(m1-m0)*f, h0+(h1-h0)*f
        tp = te
    return seg[-1][2], seg[-1][4]

def h_ext(M, h, Tw, x, dT=25.0, turb=True):
    """External film coefficient and adiabatic wall temperature, Eckert reference-temperature method (flat plate, turbulent after a trip)."""
    Te = float(isa(h)[0])+dT; pe = float(isa(h)[1])
    if M < 0.05: return 12.0, Te      # still air: natural convection + wind (ASSUMED) W/m2K
    r = 0.89 if turb else 0.85; Taw = Te*(1+r*0.2*M*M); Ts = Te*(1+0.5*(Tw/Te-1)+0.22*(Taw/Te-1)); Ts = max(Ts, 200)
    rho = pe/(R_*Ts); V = M*np.sqrt(1.4*R_*Te); mu, k, Pr = air(Ts); Re = rho*V*x/mu
    Cf = 0.0592*Re**-0.2 if turb else 0.664*Re**-0.5; St = 0.5*Cf*1.0/Pr**(2/3)
    return float(St*rho*V*CP_AIR), float(Taw)

# ---------------- T1: skin + fuel transient (hot day ISA+25 K)
def skin_fuel(T0_skin=323.0, x_st=1.2, dT=25.0, t_skin=1.0e-3, rho_c=1550.0, c_c=900.0, h_in=22.0, Afuel=0.84, mfuel=3.7, Tf0=313.0, shade=False):
    seg, t1 = trajectory(); C = rho_c*c_c*t_skin; mc = mfuel*2000.0
    def f(t, y):
        Tw, Tf = y; M, h = state(seg, t); he, Taw = h_ext(M, h, Tw, x_st, dT)
        qrad = 0.9*SIG*(Tw**4-(Te_amb(h, dT)-10)**4) if M < 0.05 else 0.0
        qsun = 0.0 if (M >= 0.05 or shade) else 0.25*900.0
        return [(he*(Taw-Tw)+qsun-qrad-h_in*(Tw-Tf))/C, h_in*Afuel*(Tw-Tf)/mc]
    sol = solve_ivp(f, [0, seg[-1][0]], [T0_skin, Tf0], max_step=1.0, rtol=1e-4)
    M = np.array([state(seg, t)[0] for t in sol.t]); hh = np.array([state(seg, t)[1] for t in sol.t]); Taw = np.array([h_ext(m, hx, w, x_st, dT)[1] for m, hx, w in zip(M, hh, sol.y[0])])
    return dict(t=sol.t.tolist(), Tw=sol.y[0].tolist(), Tf=sol.y[1].tolist(), M=M.tolist(), Taw=Taw.tolist(), t_dash_start=t1, peak_skin_C=float(sol.y[0].max()-273.15), peak_Taw_C=float(Taw.max()-273.15), peak_fuel_C=float(sol.y[1].max()-273.15))
def Te_amb(h, dT): return float(isa(h)[0])+dT

# ---------------- T2: engine bay concentric-cylinder model (all fluxes per metre of engine length, W/m)
from scipy.optimize import brentq
EB = dict(eps_c=0.8, eps_s_in=0.10, eps_s_out=0.10, eps_k=0.9, gap1=3.5e-3, t_k=1.0e-3)
def _geom(xs=None):
    """Casing radius (envelope-limited where the engine tapers), shield radius (mid-gap, at most 3.5 mm off the casing), skin inner radius at station xs."""
    xs = D.x_eng_face+0.08 if xs is None else xs
    rc = min(D.r_eng_casing, float(np.interp(xs, D.x, D.duct_radius()))); r_oml = float(np.interp(xs, D.x, D.r)); rk = r_oml-EB["t_k"]
    return rc, rc+min(EB["gap1"], 0.5*(rk-rc)), rk
def _rad(T1, T2, e1, e2, r1, r2): return 2*np.pi*r1*SIG*(T1**4-T2**4)/(1/e1+(r1/r2)*(1/e2-1))
def _cond(T1, T2, r1, r2): return 2*np.pi*air(0.5*(T1+T2))[1]*(T1-T2)/np.log(r2/r1)
def bay_station(Tc, shield, m_purge, Tair, M, h, dT=25.0, xs=None):
    """Solve shield and skin temperatures at one station. Returns Ts, Tk, Q_air_pickup (W/m)."""
    rc, rs, rk = _geom(xs); Te = Te_amb(h, dT); he, Taw = h_ext(M, h, Te+40, (D.x_eng_face+0.3) if xs is None else xs, dT)
    sky = 0.9*SIG*2*np.pi*rk if M < 0.05 else 0.0
    hg = hgap_val(m_purge, Tair, rk, rs) if m_purge > 0 else 0.0
    if not shield:
        f = lambda Tk: _rad(Tc, Tk, EB["eps_c"], EB["eps_k"], rc, rk)+_cond(Tc, Tk, rc, rk)-he*2*np.pi*rk*(Tk-Taw)-sky*(Tk**4-(Te-10)**4)
        Tk = brentq(f, Te, Tc); return Tc, Tk, 0.0
    def Tk_of(Ts):   # skin balance given shield temperature
        def f(Tk):
            q_in = _rad(Ts, Tk, EB["eps_s_out"], EB["eps_k"], rs, rk)+(hg*2*np.pi*rk*(Tair-Tk) if m_purge > 0 else _cond(Ts, Tk, rs, rk))
            return q_in-he*2*np.pi*rk*(Tk-Taw)-sky*(Tk**4-(Te-10)**4)
        return brentq(f, 200.0, Tc+100)
    def g(Ts):
        Tk = Tk_of(Ts); q_cs = _rad(Tc, Ts, EB["eps_c"], EB["eps_s_in"], rc, rs)+_cond(Tc, Ts, rc, rs)
        q_out = _rad(Ts, Tk, EB["eps_s_out"], EB["eps_k"], rs, rk)+(hg*2*np.pi*rs*(Ts-Tair) if m_purge > 0 else _cond(Ts, Tk, rs, rk))
        return q_cs-q_out
    Ts = brentq(g, 200.0, Tc+5); Tk = Tk_of(Ts); return Ts, Tk, (hg*(2*np.pi*rs*(Ts-Tair)+2*np.pi*rk*(Tk-Tair)) if m_purge > 0 else 0.0)
def bay_state(Tc, shield, m_purge, M, h, x_len=0.55, nseg=11, dT=25.0):
    Te = Te_amb(h, dT); Tair = Te+10.0 if M < 0.05 else Te*(1+0.2*M*M); out = []; dx = x_len/nseg
    for i in range(nseg):
        Ts, Tk, qa = bay_station(Tc, shield, m_purge, Tair, M, h, dT)
        if m_purge > 0:   # exact exponential relaxation of the gas toward the (area-weighted) wall temperature over the segment
            rc_, rs_, rk_ = _geom(); hg = hgap_val(m_purge, Tair, rk_, rs_); G = hg*(2*np.pi*rs_+2*np.pi*rk_); Tw = (hg*2*np.pi*rs_*Ts+hg*2*np.pi*rk_*Tk)/G
            Tair = Tw+(Tair-Tw)*np.exp(-G*dx/(m_purge*CP_AIR))
        out.append((Ts, Tk, Tair))
    a = np.array(out); return dict(Tshield_C=float(a[:, 0].max()-273.15), Tskin_C=float(a[:, 1].max()-273.15), Tair_out_C=float(a[-1, 2]-273.15))
def hgap_val(m_purge, Tair, rk, rs):
    gap2 = rk-rs; Dh = 2*gap2; rho = 101325.0/(R_*Tair); Vg = m_purge/(rho*np.pi*(rk**2-rs**2)); mu, kk, Pr = air(Tair); Re = rho*Vg*Dh/mu
    Nu = max(0.023*Re**0.8*Pr**0.4, 5.0) if Re > 2300 else 5.0; return Nu*kk/Dh
def purge_flow(M, h, A_slot, Cd=0.62, dp_override=None):
    """Purge mass flow through a slot from the duct at the engine face to the base annulus (ASSUMED pressures)."""
    p = float(isa(h)[1]); T = float(isa(h)[0])
    if M < 0.05: dp = 600.0 if dp_override is None else dp_override           # jet-entrainment suction at nozzle exit ASSUMED 0.6 kPa on the ground
    else:
        ptot = p*(1+0.2*M*M)**3.5*(0.99 if M < 1 else 0.97*0.99); dp = 0.9*ptot*0.9-0.8*p
    rho = 1.1*(p/101325.0) if M < 0.05 else 1.4
    return Cd*A_slot*np.sqrt(2*rho*max(dp, 0)), dp

# Casing temperature profile along the 21.7 in engine (compressor -> combustor -> turbine/nozzle), ASSUMED from the cycle model + small-turbojet practice.
# Tt3 (compressor exit) is computed; combustor casing is air-cooled by compressor discharge flow so it runs near Tt3 plus liner radiation; the turbine casing runs near EGT minus a gradient.
CAS_X = [0.0, 0.2, 0.4, 0.7, 1.0]          # fraction of engine length from the face
def Tt3_static():
    e = D.engine; Tt2 = 288.15; x0 = e.pr0**0.2857-1; PRc = (1+x0)**(1/0.2857); return Tt2*(1+(PRc**0.2857-1)/e.eta_c)
CAS = {"low": [100, 180, 280, 380, 400], "nominal": [130, 230, 330, 450, 480], "high (fuselage thread, 870 K peak)": [147, 177, 427, 547, 597]}   # C
def casing_T(name, f): return float(np.interp(f, CAS_X, CAS[name]))+273.15
def bay_profile(name, shield, m_purge, M, h, nseg=11, dT=25.0):
    Te = Te_amb(h, dT); Tair = Te+10.0 if M < 0.05 else Te*(1+0.2*M*M); out = []; dx = 0.55/nseg
    for i in range(nseg):
        f = (i+0.5)/nseg; xs = D.x_eng_face+f*0.55; Ts, Tk, qa = bay_station(casing_T(name, f), shield, m_purge, Tair, M, h, dT, xs)
        if m_purge > 0:
            rc_, rs_, rk_ = _geom(); hg = hgap_val(m_purge, Tair, rk_, rs_); G = hg*(2*np.pi*rs_+2*np.pi*rk_); Tw = (hg*2*np.pi*rs_*Ts+hg*2*np.pi*rk_*Tk)/G; Tair = Tw+(Tair-Tw)*np.exp(-G*dx/(m_purge*CP_AIR))
        out.append((f, Ts-273.15, Tk-273.15, Tair-273.15))
    return out
def profile_table():
    res = {}
    for name in CAS:
        for cond, M, h in (("ground", 0.0, 0.0), ("dash", 1.1, 3000.0)):
            for lab, sh, mp in (("no shield", False, 0.0), ("foil shield", True, 0.0), ("foil + purge 10 g/s", True, 0.010), ("foil + purge 20 g/s", True, 0.020)):
                res["%s|%s|%s" % (name, cond, lab)] = bay_profile(name, sh, mp, M, h)
    return res
def bay_table():
    out = []
    for name, M, h in (("Rail, full power, still air, hot day", 0.0, 0.0), ("Dash M1.1, 3 km, hot day", 1.1, 3000.0)):
        for Tc_C in (200, 300, 400):
            for lab, sh, mp in (("no shield", False, 0.0), ("foil shield", True, 0.0), ("shield + purge 5 g/s", True, 0.005), ("shield + purge 15 g/s", True, 0.015)):
                try: r = bay_state(Tc_C+273.15, sh, mp, M, h)
                except Exception as e: r = dict(Tshield_C=float("nan"), Tskin_C=float("nan"), Tair_out_C=float("nan"))
                out.append(dict(case=name, Tcasing_C=Tc_C, config=lab, **r))
    return out

def soak(shield, Tc0=573.15, dT=25.0, t_end=1200.0, sun=True):
    """After shutdown: casing (3 kg lumped, ASSUMED) cools into the skin (1 mm CFRP) in still hot air with sun."""
    mcas = 3.0*500.0; rc, rs, rk = _geom(); Lb = 0.55; Te = Te_amb(0, dT); Ck = 1550*900*1.0e-3*2*np.pi*rk*Lb
    def f(t, y):
        Tc, Tk = y
        if shield:
            def g(Ts): return (_rad(Tc, Ts, EB["eps_c"], EB["eps_s_in"], rc, rs)+_cond(Tc, Ts, rc, rs))-(_rad(Ts, Tk, EB["eps_s_out"], EB["eps_k"], rs, rk)+_cond(Ts, Tk, rs, rk))
            Ts = brentq(g, min(Tc, Tk)-1.0, max(Tc, Tk)+1.0) if Tc > Tk+0.5 else Tk; q = _rad(Tc, Ts, EB["eps_c"], EB["eps_s_in"], rc, rs)+_cond(Tc, Ts, rc, rs)
        else: q = _rad(Tc, Tk, EB["eps_c"], EB["eps_k"], rc, rk)+_cond(Tc, Tk, rc, rk)
        qs = 0.25*900*2*rk*Lb*0.5 if sun else 0.0; Ak = 2*np.pi*rk*Lb
        return [-q*Lb/mcas, (q*Lb+qs-8.0*Ak*(Tk-Te)-0.9*SIG*Ak*(Tk**4-(Te-10)**4))/Ck]
    s = solve_ivp(f, [0, t_end], [Tc0, Te+25], max_step=2.0)
    return dict(t=s.t.tolist(), Tk=(s.y[1]-273.15).tolist(), Tc=(s.y[0]-273.15).tolist(), peak_skin_C=float((s.y[1]-273.15).max()))

def soak_profile():
    """Hot-zone (rear 40 % of the engine, 1.5 kg lumped) soak after shutdown; with and without a starter cool-down run and foil shield."""
    out = {}
    for name in ("nominal", "high (fuselage thread, 870 K peak)"):
        for sh in (False, True):
            for cd in (0.0, 60.0, 120.0):
                T0 = CAS["nominal"][-2]+273.15 if name == "nominal" else CAS[name][-2]+273.15
                # cool-down: casing relaxes toward 120 C with tau 25 s while the starter turns the rotor
                Tc0 = 393.15+(T0-393.15)*np.exp(-cd/25.0) if cd > 0 else T0
                r = soak(sh, Tc0=Tc0, t_end=900.0); out["%s|%s|%d" % (name, "foil" if sh else "bare", cd)] = dict(Tc0_C=Tc0-273.15, peak_skin_C=r["peak_skin_C"])
    return out
# ---------------- T3: avionics ring (15 W) pre-flight sit on hot sunny day
def avionics(strap_WK=0.0, alpha=0.25, P_W=15.0, t_end=3600.0, dT=25.0, mav=1.1, Tamb_C=40.0):
    Tamb = Tamb_C+273.15; Cav = mav*900.0; Cs = 1550*900*1e-3*0.25; Cf = 3.7*2000.0
    Gas = 4.0   # W/K avionics to skin, board-to-skin conduction through foam/air (ASSUMED)
    Ask = 0.2; he = 18.0; Af = 0.84
    def f(t, y):
        Ta, Ts, Tf = y; qsun = alpha*900.0*Ask*0.5
        dTa = (P_W-Gas*(Ta-Ts)-strap_WK*(Ta-Tf))/Cav
        dTs = (qsun+Gas*(Ta-Ts)-he*Ask*(Ts-Tamb)-0.9*SIG*Ask*(Ts**4-(Tamb-8)**4)-22.0*Ask*(Ts-Tf))/Cs
        dTf = (strap_WK*(Ta-Tf)+22.0*Ask*(Ts-Tf))/Cf
        return [dTa, dTs, dTf]
    s = solve_ivp(f, [0, t_end], [Tamb, Tamb+5, Tamb], max_step=10.0)
    return dict(t=s.t.tolist(), Tav=(s.y[0]-273.15).tolist(), peak_C=float((s.y[0]-273.15).max()), end_C=float(s.y[0][-1]-273.15))

def avionics_flight(strap_WK=0.0, alpha=0.25, P_W=15.0, t_pre=1800.0, dT=25.0):
    """30 min on the rail (hot, sunny), then the flight. Skin and fuel temperatures from skin_fuel(); duct wall at the stagnation temperature - 8 K (ASSUMED)."""
    pre = avionics(strap_WK, alpha, P_W, t_pre, dT); sf = skin_fuel(x_st=0.4, T0_skin=323.0); seg, t1 = trajectory()
    tt = np.array(sf["t"]); Tw = np.array(sf["Tw"]); Tf = np.array(sf["Tf"])
    Tduct = np.array([(Te_amb(state(seg, t)[1], dT))*(1+0.2*state(seg, t)[0]**2)-8.0 if state(seg, t)[0] > 0.3 else Te_amb(0, dT)+15 for t in tt])
    Cav = 1.1*900.0; Gas = 4.0; Gad = 2.5; T0 = pre["Tav"][-1]+273.15
    def f(t, y):
        Ta = y[0]; Ts = np.interp(t, tt, Tw); Td = np.interp(t, tt, Tduct); Tfl = np.interp(t, tt, Tf)
        return [(P_W-Gas*(Ta-Ts)-Gad*(Ta-Td)-strap_WK*(Ta-Tfl))/Cav]
    s = solve_ivp(f, [0, tt[-1]], [T0], max_step=2.0)
    return dict(t_pre=pre["t"], T_pre=pre["Tav"], t=s.t.tolist(), T=(s.y[0]-273.15).tolist(), peak_flight_C=float((s.y[0]-273.15).max()), start_flight_C=float(T0-273.15))

# ---------------- T4: aft shell (tailpipe fairing) options and mass
def aft_shell():
    x = np.linspace(D.x_eng_face, L, 200); r = np.interp(x, D.x, D.r); area = float(np.trapezoid(2*np.pi*r, x))
    rho_ti = 4430.0; opts = []; a_bay = float(2*np.pi*D.r_eng_casing*1.05*D.engine.length)   # casing-section wetted shell, m2
    base = 0.65*area
    opts.append(dict(name="A: CFRP (BMI/cyanate-ester resin) shell at baseline 0.65 kg/m2 + 0.05 mm Ti foil shield + purge slots", mass_kg=float(base+0.05e-3*rho_ti*a_bay+0.03)))
    opts.append(dict(name="B: Ti-6Al-4V 0.4 mm shell aft of engine face", mass_kg=float(area*0.4e-3*rho_ti)))
    opts.append(dict(name="C: Inconel 625 0.3 mm shell aft of engine face", mass_kg=float(area*0.3e-3*8440.0)))
    base = 0.65*area
    # tailpipe wall temp: gas 900 K inside (EGT ~ 630 C), outside flow h_e at M1.1
    he, Taw = h_ext(1.1, 3000.0, 600.0, 2.5, 25.0); tw = {}
    for hi in (80.0, 150.0, 250.0): tw[str(int(hi))] = float((hi*900.0+he*Taw)/(hi+he)-273.15)
    return dict(area_m2=area, baseline_cfrp_kg=float(base), options=opts, tailpipe_wall_C=tw, h_ext=he, Taw_C=float(Taw-273.15))

def aft_tube():
    """Thin Ti tailpipe wall temperature in flight: Dittus-Boelter gas side (ASSUMED 1.3 bar static, mdot 2.2 kg/s) against the M1.1 external film; wall thin (no conduction resistance). Soak is bounded by the flight value (gas stops, wall cools in about 25 s)."""
    md = 2.2; out = []
    for EGT in (630.0, 750.0):
        Tg = EGT+273.15
        for x in np.linspace(D.x_eng_face+0.55, L-0.02, 4):
            rd = float(np.interp(x, D.x, D.duct_radius())); A = np.pi*rd**2; rho = 1.3e5/(R_*Tg); V = md/(rho*A); mu, k, Pr = air(Tg); Re = rho*V*2*rd/mu
            hi = 0.023*Re**0.8*Pr**0.3*k/(2*rd); he, Taw = h_ext(1.1, 3000.0, 600.0, x, 25.0)
            row = dict(EGT_C=EGT, x_m=x, V_ms=V, h_in=hi, h_ext=he)
            for lab, f in (("bare", 1.0), ("sleeve", 0.5)):
                Tw = (hi*f*Tg+he*Taw)/(hi*f+he); row["Tw_%s_C" % lab] = Tw-273.15
            out.append(row)
    return out

def run():
    res = {}
    res["skin_fuel"] = {}
    for lab, kw in (("hot day, white, x=1.2 m (tank)", dict()), ("hot day, white, x=0.4 m (nose)", dict(x_st=0.4)), ("hot day, dark (T0 75 C)", dict(T0_skin=348.0)), ("standard day (ISA)", dict(dT=0.0, T0_skin=303.0, Tf0=293.0))):
        r = skin_fuel(**kw); res["skin_fuel"][lab] = r
    res["bay"] = bay_table(); res["profile"] = profile_table(); res["Tt3_static_C"] = Tt3_static()-273.15; res["casing_profiles_C"] = CAS; res["soak_prof"] = soak_profile()
    res["soak"] = {"no shield": soak(False), "foil shield": soak(True)}
    res["purge"] = {lab: dict(zip(("mdot_kg_s", "dp_Pa"), purge_flow(M, h, 0.5e-4))) for lab, M, h in (("ground", 0.0, 0.0), ("M1.1 3 km", 1.1, 3000.0), ("M0.6 3 km", 0.6, 3000.0))}
    res["avionics"] = {lab: avionics(**kw) for lab, kw in (("baseline (white nose, no strap)", dict()), ("dark nose (alpha 0.9)", dict(alpha=0.9)), ("white + 2 W/K graphite strap to fuel bag", dict(strap_WK=2.0)), ("white + strap + 0.6 W (fuel-cooled) idle", dict(strap_WK=2.0, P_W=15.0, t_end=1800.0)))}
    res["avionics_flight"] = {"no strap": avionics_flight(0.0), "strap 2 W/K": avionics_flight(2.0), "dark nose, no strap": avionics_flight(0.0, alpha=0.9)}
    res["aft_shell"] = aft_shell(); res["aft_tube"] = aft_tube()
    # aero heating adiabatic-wall table
    tab = []
    for dT in (0.0, 25.0):
        for h in (0.0, 3000.0, 5000.0):
            row = dict(dT=dT, h_m=h)
            for M in (0.8, 1.02, 1.1, 1.2):
                Te = float(isa(h)[0])+dT; row["Taw_C@M%.2f" % M] = float(Te*(1+0.89*0.2*M*M)-273.15)
            row["Tt_C@M1.1"] = float((float(isa(h)[0])+dT)*(1+0.2*1.21)-273.15); tab.append(row)
    res["taw"] = tab
    json.dump(res, open("analysis/thermal%s.json" % TAG, "w"), default=float)
    return res

if __name__ == "__main__":
    r = run()
    for k, v in r["skin_fuel"].items(): print(k, round(v["peak_skin_C"], 1), round(v["peak_Taw_C"], 1), round(v["peak_fuel_C"], 1))
    for b in r["bay"]:
        if b["Tcasing_C"] == 300: print(b["case"][:12], b["config"], round(b["Tshield_C"]), round(b["Tskin_C"]), round(b["Tair_out_C"]))
    print({k: (round(v['start_flight_C']),round(v['peak_flight_C'])) for k,v in r['avionics_flight'].items()})
    print({k: round(v["peak_skin_C"]) for k, v in r["soak"].items()})
    for k, v in r["avionics"].items(): print(k, round(v["peak_C"], 1), round(v["end_C"], 1))
    print(r["aft_shell"]); print(r["taw"][:3])
