"""SSRC-1 Rev E full-mission model: start/taxi, takeoff roll, climb, transonic acceleration, M1.1 dash, deceleration, idle descent/return, landing, reserves.
Point-mass 2-D flight (x,h) integrated in time. Inputs (all existing project sources, nothing re-derived):
  thrust/fuel flow : propulsion/p1000_deck.py (P1000, duct_revE: 4.6-5.2 % duct loss), installed x params.engine.install_loss (0.935)
  drag             : src/ssrc/aero.py Aero of the Rev E design (params/ssrc1_revE.json) + CFD correction of analysis/revE_perf.json (dN*q/q0)
  mass             : bottom-up massprops through reve.RevE.ms (dry = mass(full fuel) - fuel)
  stability        : reve.RevE.pitch(M,h)['SM'] with fuel burn moving the CG aft (forward-only tank at 36 % L)
Part-throttle: datasheet power laws (thrust ~ n^bF, fuel ~ n^bM, anchored at idle 45 N / 550 ml/min and 1100 N / 3200 ml/min); the cycle deck cannot solve below 80 % rpm.
Idle in flight (ASSUMED): gross thrust and fuel flow scale with idle airflow, net thrust = gross - airflow x V.
Run from repo root:  python3 mission/mission_model.py   (needs numpy scipy)"""
import os, sys, json, copy
import numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "propulsion")]
from ssrc.atmos import isa, G0
from p1000_deck import P1000, duct_revE, DS

N_IDLE = 19000/61500; BF = np.log(45/1100)/np.log(N_IDLE); BM = np.log(550/3200)/np.log(N_IDLE)
IDLE_MF_SL = 550*0.8/60000   # kg/s (550 ml/min kerosene at 0.8 kg/L)
IDLE_F_SL = 45.0
CACHE = os.path.join(HERE, "out", "tables_hi.npz")

def build_tables(force=False):
    if os.path.exists(CACHE) and not force:
        return dict(np.load(CACHE))
    from ssrc.reve import load_E, RevE
    from ssrc.aero import Aero
    P = load_E(); inst = P["engine"]["install_loss"]
    eng = P1000(duct=duct_revE)
    Ms = np.round(np.concatenate([np.arange(0.0, 0.9, 0.1), np.arange(0.9, 1.31, 0.05)]), 3); Hs = np.arange(0.0, 10001.0, 500.0)
    F = np.zeros((len(Ms), len(Hs))); MF = np.zeros_like(F); MD = np.zeros_like(F); EGT = np.zeros_like(F)
    for i, M in enumerate(Ms):
        for j, h in enumerate(Hs):
            p = eng.point(M, h)
            F[i, j] = p["F"]*inst; MF[i, j] = p["mf"]; MD[i, j] = p["md"]; EGT[i, j] = p["egt_C"]
    R = RevE(P, 0.0); R.set_fuel(0.0, 0.6); A = Aero(R.d)
    m_mid = R.ms["mass"]; Sref = R.d.Sref
    Mg = np.round(np.concatenate([np.arange(0.05, 0.9, 0.05), np.arange(0.9, 1.31, 0.025)]), 3); Lg = np.array([40.0, 100.0, 170.0, 250.0, 350.0, 500.0, 700.0, 1000.0])
    D = np.zeros((len(Mg), len(Hs), len(Lg)))
    for i, M in enumerate(Mg):
        for j, h in enumerate(Hs):
            for k, L in enumerate(Lg):
                D[i, j, k] = A.drag(M, L, h)[0]
    # empty mass and fuel at full tank
    fuel_full = P["mass_kg"]["fuel"]; R.set_fuel(0.0, 1.0); m_full = R.ms["mass"]
    # CFD correction (analysis/revE_perf.json): dN at M1.1, 3 km, scaled by q
    perf = json.load(open(os.path.join(ROOT, "analysis", "revE_perf.json")))
    dN = perf["cfd"]["dN"] or 0.0
    # Rev E drag in revE_perf (D_cfd - D_model) at each grid point, average ratio for info
    out = dict(Ms=Ms, Hs=Hs, F=F, MF=MF, MD=MD, EGT=EGT, Mg=Mg, Lg=Lg, D=D, Sref=np.array(Sref), m_dry=np.array(m_full-fuel_full),
               fuel_full=np.array(fuel_full), dN=np.array(dN), inst=np.array(inst))
    np.savez(CACHE, **out); return out

class Tables:
    def __init__(s, T=None, kt=1.0, kd=1.0):
        T = T or build_tables(); s.T = T; s.kt = kt; s.kd = kd
        s.Ff = RGI((T["Ms"], T["Hs"]), T["F"], bounds_error=False, fill_value=None)
        s.Mf = RGI((T["Ms"], T["Hs"]), T["MF"], bounds_error=False, fill_value=None)
        s.Md = RGI((T["Ms"], T["Hs"]), T["MD"], bounds_error=False, fill_value=None)
        s.Dd = RGI((T["Mg"], T["Hs"], T["Lg"]), T["D"], bounds_error=False, fill_value=None)
        s.Sref = float(T["Sref"]); s.dN = float(T["dN"])
        q0 = 0.5*float(isa(3000.0)[2])*(1.1*float(isa(3000.0)[3]))**2; s.q0 = q0
    def full(s, M, h):
        M = min(max(M, 0.0), 1.3); h = min(max(h, 0.0), 10000.0); pt = (M, h)
        return float(s.Ff([pt])[0])*s.kt, float(s.Mf([pt])[0]), float(s.Md([pt])[0])
    def drag(s, M, h, L):
        M = min(max(M, 0.05), 1.3); h = min(max(h, 0.0), 10000.0); L = min(max(L, 40.0), 1000.0)
        T, p, rho, a, mu = isa(h); q = 0.5*float(rho)*(M*float(a))**2
        return (float(s.Dd([(M, h, L)])[0]) + s.dN*q/s.q0)*s.kd

def prop(tb, M, h, f, V, idle_scale=1.0):
    """Net thrust and fuel flow for thrust fraction f in [0,1] of full, or f<0 -> idle. Returns (F, mf)."""
    Ff, mf, md = tb.full(M, h)
    if f >= 0:
        f = min(f, 1.0); n = f**(1.0/BF) if f > 0 else N_IDLE
        return Ff*f, mf*max(n, N_IDLE)**BM
    md_i = md*N_IDLE**1.2; k = md_i/(1.8*N_IDLE**1.2)
    return IDLE_F_SL*k*tb.kt - md_i*V, IDLE_MF_SL*max(k, 0.6)*idle_scale

class Mission:
    def __init__(s, tb, m_dry, fuel_load, h_dash=4000.0, M_dash=1.1, t_dash=10.0, t_ground=90.0, gamma_max=45.0, M_climb=0.80, q_max=60e3,
                 M_desc=0.60, h_pat=100.0, dt=0.1, start_kg=0.04, mu=0.03, CL_lo=0.483, idle_scale=1.0, M_cr_ret=0.55, return_margin=1.1,
                 wave_off=False, mass_scale=1.0, n_climb=1.0, orbit=True, M_desc_auto=True, t_pat=30.0, desc_idle_scale=None):
        s.tb = tb; s.m_dry = m_dry*mass_scale; s.fuel = fuel_load; s.h_dash = h_dash; s.M_dash = M_dash; s.t_dash = t_dash; s.t_ground = t_ground
        s.gmax = np.radians(gamma_max); s.M_climb = M_climb; s.q_max = q_max; s.M_desc = M_desc; s.h_pat = h_pat; s.dt = dt; s.start_kg = start_kg
        s.mu = mu; s.CL_lo = CL_lo; s.idle_scale = idle_scale; s.M_cr = M_cr_ret; s.ret_margin = return_margin; s.mass_scale = mass_scale; s.t_pat = t_pat; s.desc_idle = idle_scale if desc_idle_scale is None else desc_idle_scale; s.M_desc_auto = M_desc_auto
        s.log = []; s.TD_dash = None; s.ok = True; s.why = ""; s.n_load = 1.0; s.n_climb = n_climb; s.orbit = orbit; s.R_req_extra = 1500.0
    # ---- state: t,x,h,V,burn
    def m(s, burn): return s.m_dry + s.fuel - burn
    def rec(s, ph, t, x, h, V, burn, F=0.0, D=0.0, mf=0.0, gam=0.0):
        a = float(isa(h)[3]); s.log.append((ph, t, x, h, V, V/a, burn, F, D, mf, gam))
    def integrate(s, ph, st, ctrl, stop, tmax=600.0):
        t, x, h, V, burn = st; dt = s.dt; n = 0
        while True:
            a = float(isa(h)[3]); M = V/a; m = s.m(burn); W = m*G0
            f, gam, ground = ctrl(t, x, h, V, M, m)
            gam = float(gam)
            F, mf = prop(s.tb, M, h, f, V, s.desc_idle if ph == "descent" else s.idle_scale)
            D = s.tb.drag(max(M, 0.05), h, (s.n_load*W*np.cos(gam)) if not ground else W)
            if ground: V_dot = (F - D - s.mu*(W - 0.0))/m; hd = 0.0
            else: V_dot = (F*np.cos(0.0) - D)/m - G0*np.sin(gam); hd = V*np.sin(gam)
            if ph in ("climb",):
                V_dot = (F - D)/m - G0*np.sin(gam)
            if n % 5 == 0: s.rec(ph, t, x, h, V, burn, F, D, mf, gam)
            if stop(t, x, h, V, M, m, F, D) or t > tmax or burn > s.fuel + 1e-6:
                if burn > s.fuel + 1e-6: s.ok = False; s.why = "fuel exhausted in " + ph
                if t > tmax: s.ok = False; s.why = "timeout in " + ph
                s.rec(ph, t, x, h, V, burn, F, D, mf, gam); return (t, x, h, V, burn)
            t += dt; x += V*np.cos(gam)*dt; h = max(h + hd*dt, 0.0); V = max(V + V_dot*dt, 1.0); burn += mf*dt; n += 1
    def run(s):
        tb = s.tb; st = (0.0, 0.0, 0.0, 0.1, 0.0)
        # ground idle + start
        burn0 = s.start_kg + s.t_ground*IDLE_MF_SL*s.idle_scale; s.rec("ground", 0.0, 0.0, 0.0, 0.0, 0.0)
        st = (s.t_ground, 0.0, 0.0, 0.1, burn0); s.rec("ground", s.t_ground, 0, 0, 0.0, burn0)
        T0 = st[0]
        # takeoff roll
        def V_lo(m): return np.sqrt(2*m*G0/(1.225*s.tb.Sref*s.CL_lo))
        st = s.integrate("roll", st, lambda t, x, h, V, M, m: (1.0, 0.0, True), lambda t, x, h, V, M, m, F, D: V >= V_lo(m))
        s.x_roll = st[1]; s.V_lo = st[3]; s.t_to = st[0]
        # climb: speed controller + gamma cap
        def Vtgt(h):
            T, p, rho, a, mu = isa(h); return min(s.M_climb*float(a), np.sqrt(2*s.q_max/float(rho)))
        def climb(t, x, h, V, M, m):
            F, mf = prop(s.tb, M, h, 1.0, V); W = m*G0
            D = s.tb.drag(max(M, 0.05), h, s.n_load*W*np.cos(0.5))
            Vd = np.clip(0.6*(Vtgt(h) - V), -5.0, 8.0)
            sg = np.clip((F - D)/W - Vd/G0, -1, 1); gam = min(np.arcsin(sg), s.gmax)
            return 1.0, gam, False
        s.n_load = s.n_climb
        st = s.integrate("climb", st, climb, lambda t, x, h, V, M, m, F, D: h >= s.h_dash)
        s.t_climb_end = st[0]; s.x_climb_end = st[1]; s.M_climb_end = st[3]/float(isa(st[2])[3])
        # level acceleration
        s.n_load = 1.0; s.x_track0 = st[1] if s.orbit else 0.0; a = float(isa(s.h_dash)[3]); 
        def accel_stop(t, x, h, V, M, m, F, D):
            if M >= s.M_dash: return True
            if (F - D)/m < 0.02 and M > 0.5 and t - s.t_climb_end > 3.0: s.ok = False; s.why = "thrust-drag pinch at M%.2f" % M; return True
            return False
        st = s.integrate("accel", st, lambda t, x, h, V, M, m: (1.0, 0.0, False), accel_stop)
        s.t_accel_end = st[0]; s.x_accel_end = st[1]; s.burn_at_dash = st[4]
        if not s.ok: return s.summary(st)
        # dash: hold M_dash at T=D
        tD = st[0] + s.t_dash; Vd = s.M_dash*a; s.TD_dash = None
        def dash(t, x, h, V, M, m):
            F1, _ = prop(s.tb, M, h, 1.0, V); D = s.tb.drag(M, h, m*G0)
            s.TD_dash = F1/D
            if D > F1: s.ok = False; s.why = "T<D in dash"
            return min(1.0, D/F1), 0.0, False
        def dash_ctrl(t, x, h, V, M, m):
            f, g, gr = dash(t, x, h, V, M, m); return f, g, gr
        # constant speed: override V update by holding V (thrust = drag by construction)
        st = s.hold_speed("dash", st, Vd, tD)
        s.t_dash_end = st[0]; s.x_dash_end = st[1]; s.burn_dash_end = st[4]
        # decel at idle, level, to M_desc
        st = s.integrate("decel", st, lambda t, x, h, V, M, m: (-1.0, 0.0, False), lambda t, x, h, V, M, m, F, D: M <= s.M_desc)
        s.x_decel_end = st[1]; s.t_decel_end = st[0]; s.burn_decel_end = st[4]
        # idle descent to pattern altitude; speed chosen as the fastest that still reaches the field (R_req), else powered return
        s.R_req = (s.x_decel_end - s.x_track0)*s.ret_margin + s.R_req_extra
        s.n_load = 1.0
        def desc_run(Md, st0, log):
            def desc(t, x, h, V, M, m):
                F, mf = prop(s.tb, M, h, -1.0, V, s.desc_idle); W = m*G0; D = s.tb.drag(max(M, 0.05), h, W*0.95)
                Vtg = Md*float(isa(h)[3]); Vd = np.clip(0.6*(Vtg - V), -5, 5)
                gam = np.arcsin(np.clip((F - D)/W - Vd/G0, -1, 1)); return -1.0, gam, False
            keep = len(s.log)
            r = s.integrate("descent", st0, desc, lambda t, x, h, V, M, m, F, D: h <= s.h_pat, tmax=2000.0)
            if not log: del s.log[keep:]
            return r
        best = None
        cands = [s.M_desc] if not s.M_desc_auto else [0.7, 0.6, 0.55, 0.5, 0.45, 0.4, 0.35, 0.3, 0.27, 0.24]
        ok_save = s.ok
        for Md in cands:
            r = desc_run(Md, st, False); s.ok = ok_save
            rng = r[1] - st[1]; best = (Md, r, rng)
            if rng >= s.R_req: break
        Md, r, rng = best; s.M_desc_used = Md; s.glide_range_km = rng/1e3
        s.desc_ok = rng >= s.R_req
        st = desc_run(Md, st, True)
        s.x_desc_end = st[1]; s.burn_desc_end = st[4]; s.burn_power_return = 0.0
        if not s.desc_ok:
            # powered level return of the missing distance at M_cr and T = D at 2,000 m (ASSUMED), fuel added
            miss = s.R_req - rng; hh = 2000.0; a2 = float(isa(hh)[3]); V2 = s.M_cr*a2; m = s.m(st[4]); D = s.tb.drag(s.M_cr, hh, m*G0)
            F1, mf1 = prop(s.tb, s.M_cr, hh, 1.0, V2); f = min(1.0, D/F1); F, mf = prop(s.tb, s.M_cr, hh, f, V2)
            tt = miss/V2; s.burn_power_return = mf*tt; s.t_power_return = tt; st = (st[0] + tt, st[1], st[2], st[3], st[4] + mf*tt)
        # landing: pattern + flare at idle from h_pat: ~60 s (ASSUMED)
        s.t_pattern = s.t_pat; st = (st[0] + s.t_pattern, st[1], 0.0, 0.0, st[4] + s.t_pattern*IDLE_MF_SL*s.idle_scale); s.rec("landing", st[0], st[1], 0, 0, st[4])
        if st[4] > s.fuel: s.ok = False; s.why = s.why or "fuel exhausted before landing"
        s.total_burn = st[4]; return s.summary(st)
    def hold_speed(s, ph, st, Vd, t_end):
        t, x, h, V, burn = st; dt = s.dt; a = float(isa(h)[3]); n = 0
        while t < t_end:
            m = s.m(burn); M = Vd/a; F1, mf1 = prop(s.tb, M, h, 1.0, Vd); D = s.tb.drag(M, h, m*G0); f = min(1.0, D/F1)
            if D > F1: s.ok = False; s.why = "T<D in dash"
            F, mf = prop(s.tb, M, h, f, Vd)
            if n % 5 == 0: s.rec(ph, t, x, h, Vd, burn, F, D, mf, 0.0)
            t += dt; x += Vd*dt; burn += mf*dt; n += 1
            if burn > s.fuel: s.ok = False; s.why = "fuel exhausted in dash"; break
        s.TD_dash = F1/D; s.rec(ph, t, x, h, Vd, burn, F, D, mf, 0.0); return (t, x, h, Vd, burn)
    def summary(s, st):
        L = s.log; burn = st[4]
        out = dict(ok=s.ok, why=s.why, burn_kg=float(burn), fuel_load=s.fuel, m_to=float(s.m_dry + s.fuel), m_dry=float(s.m_dry))
        if hasattr(s, "t_to"): out.update(roll_m=float(s.x_roll), V_lo=float(s.V_lo), t_climb_s=float(s.t_climb_end - s.t_to), x_climb_km=float(s.x_climb_end/1e3), M_climb_end=float(s.M_climb_end))
        if hasattr(s, "burn_at_dash"):
            out.update(t_accel_s=float(s.t_accel_end - s.t_climb_end), x_accel_km=float((s.x_accel_end - s.x_climb_end)/1e3), burn_at_dash=float(s.burn_at_dash),
                       fuel_at_dash_kg=float(s.fuel - s.burn_at_dash), fuel_at_dash_frac=float((s.fuel - s.burn_at_dash)/s.tb.T["fuel_full"]), TD_dash=float(s.TD_dash or 0))
        if hasattr(s, "burn_dash_end"):
            out.update(dash_burn=float(s.burn_dash_end - s.burn_at_dash), x_dash_km=float((s.x_dash_end - s.x_accel_end)/1e3), x_decel_km=float((s.x_decel_end - s.x_dash_end)/1e3),
                       x_out_km=float(s.x_decel_end/1e3), x_desc_km=float((s.x_desc_end - s.x_decel_end)/1e3), t_decel_s=float(s.t_decel_end - s.t_dash_end),
                       t_desc_s=float(s.log[-2][1] - s.t_decel_end), M_desc=float(s.M_desc_used), glide_range_km=float(s.glide_range_km), R_req_km=float(s.R_req/1e3), desc_ok=bool(s.desc_ok), burn_power_return=float(s.burn_power_return), x_track_km=float((s.x_decel_end - s.x_track0)/1e3), burn_decel=float(s.burn_decel_end - s.burn_dash_end), burn_descent=float(s.burn_desc_end - s.burn_decel_end),
                       M_max=float(max(r[5] for r in s.log)), t_total_s=float(s.log[-1][1]))
        return out

def fly(fuel, tb=None, m_dry=None, ret=True, **kw):
    tb = tb or Tables(); m_dry = m_dry if m_dry is not None else float(tb.T["m_dry"])
    M = Mission(tb, m_dry, fuel, **kw); r = M.run(); r["log"] = M.log; r["mission"] = M; return r

if __name__ == "__main__":
    tb = Tables(build_tables(force="--rebuild" in sys.argv)); r = fly(3.7, tb)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k not in ("log", "mission")})
