"""Fuel system analyses: volume, packaging, CG travel, feed, slosh, vent, mass. Run: python3 ft_fuel.py -> analysis/fuel.json"""
import copy, json
from ftcommon import *
from scipy.optimize import brentq
from ssrc.performance import Perf
from ssrc.reve import RevE
from ssrc.engine import ENGINES

X_FACE = D.x_eng_face            # engine face station (m)
X_TANK0, X_TANK1 = 0.30, X_FACE-0.15   # tank allowed from after the pitot lip region to 0.15 m ahead of engine face (firewall + accessory zone)
def duct_profile(x, theta_deg=None):
    """Inlet duct radius. theta_deg=None: Rev E baseline (throat radius to x=0.2 m, linear diffuser to casing at X_FACE-0.15).
    Otherwise a shorter diffuser of that half-angle ending at the same station (OML unchanged)."""
    rc = float(np.sqrt(D.inlet_capture_area(P["mission"]["altitude_test_m"])/np.pi)); rE = D.r_eng_casing; xe = X_FACE-0.15
    if theta_deg is None: x0 = 0.20 if CFG == "e2" else 0.05
    else: x0 = max(xe-(rE-rc)/np.tan(np.radians(theta_deg)), 0.20)
    return np.where(x < x0, rc, np.where(x < xe, rc+(rE-rc)*(x-x0)/(xe-x0), rE)), x0, xe, rc, rE

def net_gap(r, rd):
    return np.maximum(r-rd-a("t_skin")-a("t_duct")-2*a("clear"), 0.0)
def annulus_volume(x, r, rd, x0=X_TANK0, x1=X_TANK1, dr_oml=0.0):
    """Net fuel volume (m3) of the conformal annular bag between duct wall and skin over x0..x1."""
    m = (x >= x0) & (x <= x1); g = net_gap(r+dr_oml*m, rd); rm = rd+a("t_duct")+a("clear")+g/2
    dv = 2*np.pi*rm*g*a("pack")
    return float(np.trapezoid(dv[m], x[m])), float(np.trapezoid(dv[m]*x[m], x[m])/max(np.trapezoid(dv[m], x[m]), 1e-12))

def duct_loss(theta_deg=None, M=1.1, h=3000.0, Cf=0.0035):
    """1-D total-pressure recovery of the subsonic duct from throat to engine face (friction + diffuser loss). ASSUMED correlations."""
    x = np.linspace(0.0, X_FACE-0.15, 800); rd = duct_profile(x, theta_deg)[0]; Ar = np.pi*rd**2
    eng = ENGINES[P["engine"]["model"]]; md = eng.perf(M, h)[2]
    T, p, rho, aa, mu = [float(v) for v in isa(h)]; Tt = T*(1+0.2*M*M); pt = p*(1+0.2*M*M)**3.5
    pt *= ((1.2*M*M)/(1+0.2*M*M))**3.5*(6/(7*M*M-1))**2.5 if M > 1 else 1.0
    def mach(pt_, A):
        F = md*np.sqrt(Tt)/(A*pt_)/np.sqrt(1.4/287.05)
        return brentq(lambda m: m*(1+0.2*m*m)**-3-F, 1e-4, 1.0) if F < 0.5787 else 1.0
    K = lambda two_th: np.interp(two_th, [0, 2, 4, 6, 8, 10, 14, 20], [0.0, 0.02, 0.04, 0.07, 0.11, 0.16, 0.30, 0.5])
    pt0 = pt; Mprev = mach(pt, Ar[0]); mmax = Mprev
    for i in range(1, len(x)):
        dx = x[i]-x[i-1]; Mi = mach(pt, Ar[i]); mmax = max(mmax, Mi); Dh = 2*rd[i]
        pt -= pt*(0.7*Mi*Mi)*(4*Cf/Dh)*dx                          # friction
        q1 = 0.7*Mprev**2*p*1.0; q2 = 0.7*Mi**2*p*1.0               # (approx) dynamic pressure with p~const scale
        slope = (rd[i]-rd[i-1])/dx
        if slope > 0:   # diffuser loss: K(2 theta) x drop in dynamic head (q ~ 0.7 M^2 p, p ~ pt/(1+0.2M^2)^3.5)
            pt -= K(2*np.degrees(np.arctan(slope)))*0.7*max(Mprev**2-Mi**2, 0)*pt/(1+0.2*Mi**2)**3.5
        Mprev = Mi
    return dict(pt_ratio=pt/pt0, M_throat=float(mach(pt0, Ar[0])), M_max=float(mmax), M_exit=float(Mprev), md=float(md))

def wave_delta(dr_m, x0=X_TANK0, x1=X_TANK1, M=1.1, h=3000.0):
    """Change in fuselage+wing/tail area-rule wave drag (N) and friction drag (N) for a radial OML bump dr over the tank zone (cosine-blended ends).
    Truncated-series area rule: use only as a delta (see HANDOFF Rev B finding on absolute accuracy)."""
    from ssrc.aero import Aero
    from ssrc.areaRule import wave_drag_DoQ
    ae = Aero(D); S0 = ae.S_net_closed.copy(); xx = D.x
    ramp = np.clip((xx-x0)/0.2, 0, 1)*np.clip((x1-xx)/0.2, 0, 1); ramp = 0.5-0.5*np.cos(np.pi*ramp)
    S1 = S0+2*np.pi*D.r*dr_m*ramp
    d0 = wave_drag_DoQ(M, L, xx, S0, D.planforms(), nphi=7); d1 = wave_drag_DoQ(M, L, xx, S1, D.planforms(), nphi=7)
    d0 = float(np.mean(d0)) if not np.isscalar(d0) else d0; d1 = float(np.mean(d1)) if not np.isscalar(d1) else d1
    T, p, rho, aa, mu = [float(v) for v in isa(h)]; q = 0.7*p*M*M
    dS = float(np.trapezoid(2*np.pi*dr_m*ramp, xx))
    return dict(dD_wave_N=(d1-d0)*q, dD_fric_N=0.0026*q*dS, dSwet_m2=dS)

def cg_study():
    """CG and static-margin travel vs fuel centroid (single forward tank, no transfer). RevE pitch model with CFD calibration, wing position held at the Rev E value."""
    out = []; Lm = L
    for xf in (1.0, 1.2, 1.4, 1.6, 1.8, 2.0):
        Q = copy.deepcopy(P); Q["layout"]["fuel_x_fwd_frac"] = xf/Lm; Q["layout"]["fuel_x_aft_frac"] = xf/Lm
        R = RevE(Q, 0.0); rows = []
        for fr in (1.0, 0.6, 0.15, 0.0):
            R.set_fuel(0.0, fr); rows.append(dict(frac=fr, x_cg=float(R.ms["x_cg"]), SM_M03=float(R.pitch(0.3, 0.0)["SM"]), SM_M11=float(R.pitch(1.1, 3000.0)["SM"])))
        out.append(dict(x_fuel=xf, rows=rows, travel_cg_m=rows[-1]["x_cg"]-rows[0]["x_cg"], dSM_M11_full_to_15=rows[0]["SM_M11"]-rows[2]["SM_M11"], dSM_M03_full_to_15=rows[0]["SM_M03"]-rows[2]["SM_M03"]))
    return out

def flows():
    d = Design(P); pf = Perf(d); fl, tot, req = pf.mission()
    Tn, ff_dash = pf.thrust(1.1, P["mission"]["altitude_test_m"]); Tn0, ff0 = pf.thrust(0.2, 0.0)
    return dict(mission=[(n, float(t), float(f)) for n, t, _, f in fl], burn_kg=float(tot), req_kg=float(req), carried_kg=P["mass_kg"]["fuel"], mdot_dash=float(ff_dash), mdot_max_sl=float(ff0), mdot_datasheet=a("engine_max_flow"))

def feed(fl, dp_launch_g=2.7):
    """Pickup, NPSH, line loss, bubble release, vent, launch/landing pressure."""
    rho = a("rho_fuel"); Q = fl["mdot_max_sl"]/rho; r = {}
    Dl = 6.0e-3; Aln = np.pi*Dl**2/4; v = Q/Aln; Re = v*Dl/a("nu_fuel_cold"); f = 64/Re if Re < 2300 else 0.316*Re**-0.25
    Ll = 1.2; K = 6.0   # 1.2 m line, 6 velocity heads for filter, valve, fittings (ASSUMED)
    dp_line = (f*Ll/Dl+K)*0.5*rho*v*v
    r["line"] = dict(D_mm=Dl*1e3, v_ms=v, Re_cold=Re, dp_kPa=dp_line/1e3, Q_L_min=Q*6e4)
    pv = {25: 0.4e3, 60: 3.5e3}   # Jet A-1 vapour pressure Pa (order of magnitude, ASSUMED from TVP ~0.5 kPa at 38 C)
    npsh = []
    for hkm in (0, 3, 5):
        p = float(isa(hkm*1e3)[1]); head = rho*G0*0.0   # bladder is expelled: no gravity head counted
        for pbag_g in (0.0, 5e3):
            for Tc, pvap in pv.items():
                margin = p+pbag_g-dp_line-pvap-3.0e3          # 3 kPa pump NPSH-required allowance (ASSUMED, gear pump)
                npsh.append(dict(h_km=hkm, bag_gauge_kPa=pbag_g/1e3, T_C=Tc, margin_kPa=margin/1e3))
    r["npsh"] = npsh
    # dissolved air release on climb from sea level to 3 km and 5 km, per litre fuel, then void fraction in feed line if released over t_rel
    V = P["mass_kg"]["fuel"]/rho*1e3
    r["bubbles"] = []
    for hkm in (3, 5):
        frac = a("ostwald")*(1-float(isa(hkm*1e3)[1])/101325.0)      # L air at ambient p per L fuel (approx., isothermal)
        v_air = frac*V; 
        for t_rel in (12.0, 60.0):
            r["bubbles"].append(dict(h_km=hkm, air_L=v_air, release_s=t_rel, void_fraction_if_all_in_feed=float((v_air/t_rel)/((v_air/t_rel)+Q*1e3))))
    # vent: shell-side void around bag, V_air (L) between bag and rigid shell during climb
    dpdt = (101325-float(isa(3000.0)[1]))/12.2     # Pa/s during energy climb (12 s)
    Vair = 0.6e-3; Qv = Vair*dpdt/float(isa(1500.0)[1]); dp_allow = 1.5e3
    Av = Qv/(0.62*np.sqrt(2*dp_allow/1.0)); r["vent"] = dict(dpdt_Pa_s=float(dpdt), V_air_L=Vair*1e3, vent_dia_mm=float(2*np.sqrt(Av/np.pi)*1e3), note="size to 3 mm minimum for icing/debris")
    # launch/landing loads on a 4-compartment bag
    Lc = (X_TANK1-X_TANK0)/4
    r["accel"] = dict(rail_launch_g=2.7, dp_per_compartment_kPa=rho*dp_launch_g*G0*Lc/1e3, dp_whole_tank_kPa=rho*dp_launch_g*G0*(X_TANK1-X_TANK0)/1e3, chute_decel_g_assumed=5.0, compartment_len_m=Lc)
    # collector (hopper): ride-through of neg-g or ullage events
    neg_t = 3.0; Vh = Q*neg_t*1e3*1.5
    r["hopper"] = dict(ride_through_s=neg_t, volume_L=max(Vh, 0.25), flow_L_s=Q*1e3, note="0.25 L minimum: pump line fill + de-aeration vane; sits at aft end of aftmost compartment")
    # slosh in one compartment with free surface (bag half full), thin gap: Abramson parallel-plate deep-tank estimate along axis
    g_eff = 1.0*G0; hdep = 0.05; w1 = np.sqrt(g_eff*np.pi/Lc*np.tanh(np.pi*hdep/Lc)); gap = float(np.mean(net_gap(np.interp([0.6, 1.0, 1.4], D.x, D.r), np.interp([0.6, 1.0, 1.4], D.x, D.duct_radius()))))
    nu = a("nu_fuel"); decay = nu*(np.pi/gap)**2/2.0
    Bo = rho*G0*gap**2/a("sigma_fuel"); hcap = 2*a("sigma_fuel")/(rho*G0*gap)
    r["slosh"] = dict(compartment_len_m=Lc, f1_Hz=w1/2/np.pi, w1=w1, gap_mm=gap*1e3, decay_rate_1_s=decay, zeta=decay/w1, Bond_1g=Bo, Bond_0p1g=Bo*0.1, capillary_rise_mm=hcap*1e3, note="screening: Abramson deep-tank formula; bag compartments and thin gap damp it")
    return r

def run():
    x, r, rd0 = grid(); res = {}
    fl = flows(); res["flows"] = fl
    rho = a("rho_fuel"); V_fuel = P["mass_kg"]["fuel"]/rho*1e3
    V_req = V_fuel*(1+a("unusable_frac")+a("ullage_frac")+a("beta_fuel")*40)       # unusable, ullage, +40 K thermal expansion
    res["volume"] = dict(fuel_kg=P["mass_kg"]["fuel"], fuel_L=V_fuel, required_bag_L=V_req, dT_expansion_K=40)
    opts = {}
    V1, xc1 = annulus_volume(x, r, rd0); opts["O1 baseline (OML and duct unchanged)"] = dict(V_L=V1*1e3, x_centroid=xc1, dr_mm=0, theta=None)
    for th in (3.0, 4.0, 5.0):
        rdn = duct_profile(x, th)[0]; V, xc = annulus_volume(x, r, rdn); lo = duct_loss(th)
        opts["O2 duct diffuser %.0f deg half-angle (OML unchanged)" % th] = dict(V_L=V*1e3, x_centroid=xc, dr_mm=0, theta=th, **lo)
    for dr in (0.002, 0.004, 0.006):
        V, xc = annulus_volume(x, r, rd0, dr_oml=dr); dS = 2*np.pi*float(np.mean(r[(x > X_TANK0) & (x < X_TANK1)]))*dr*(X_TANK1-X_TANK0)
        opts["O3 OML +%.0f mm radius over tank" % (dr*1e3)] = dict(V_L=V*1e3, x_centroid=xc, dr_mm=dr*1e3, theta=None, **wave_delta(dr))
    res["options"] = opts; res["duct_baseline"] = duct_loss(None)
    # best-fit: smallest OML growth with baseline duct for V_req
    f = lambda dr: annulus_volume(x, r, rd0, dr_oml=dr)[0]*1e3-V_req
    res["dr_needed_mm"] = float(brentq(f, 0, 0.03)*1e3) if f(0) < 0 else 0.0
    g = lambda th: annulus_volume(x, r, duct_profile(x, th)[0])[0]*1e3-V_req
    try: res["theta_needed_deg"] = float(brentq(g, 2.45, 6.0)); res["theta_needed_loss"] = duct_loss(res["theta_needed_deg"])
    except ValueError: res["theta_needed_deg"] = None; res["theta_needed_loss"] = None
    res["dr_needed_loss"] = wave_delta(res["dr_needed_mm"]*1e-3)
    scan = []
    for th in (None, 2.6, 2.8, 3.0, 3.5, 4.0):
        rdn = duct_profile(x, th)[0]; lo = duct_loss(th)
        for xs in (0.30, 0.6, 0.9, 1.1):
            V, xc = annulus_volume(x, r, rdn, x0=xs); scan.append(dict(theta=th, x_start=xs, V_L=V*1e3, x_centroid=xc, pt_ratio=lo["pt_ratio"]))
    res["scan"] = scan
    sens = []
    for allow_mm in (2.6, 3.5, 4.5, 5.5):
        sv = {}
        for th in (None, 2.8, 3.0):
            rdn = duct_profile(x, th)[0]; g = np.maximum(r-rdn-allow_mm*1e-3, 0); m = (x >= X_TANK0) & (x <= X_TANK1)
            rm = rdn+a("t_duct")+g/2; sv[str(th)] = float(np.trapezoid((2*np.pi*rm*g*a("pack"))[m], x[m])*1e3)
        sens.append(dict(structure_allowance_mm=allow_mm, V_L=sv))
    res["sensitivity"] = sens
    res["wing_tank"] = wing_tank()
    res["cg"] = cg_study(); res["feed"] = feed(fl)
    res["mass"] = mass_budget(x, r, rd0)
    json.dump(res, open("analysis/fuel%s.json" % TAG, "w"), indent=1, default=float)
    return res

def wing_tank():
    w = D.wing; cr = w["cr"]; lam = w["taper"]; semi = w["span"]/2 if "span" in w else np.sqrt(w["ar"]*w["area"])/2; tc = w["tc"]
    # volume of airfoil-section planform between 15 % and 60 % chord: section area ~ 0.6*c*t*(fraction) 
    Vg = 2*0.6*tc*cr**2*(1+lam+lam**2)/3*semi
    return dict(gross_L=float(Vg*1e3), usable_L=float(Vg*1e3*0.45), x_centroid_m=float(w["x_le"]+0.45*cr), semi_m=float(semi), note="root over engine bay (0.1 m from casing): fire and heat; CG far aft: not recommended for primary fuel")

def mass_budget(x, r, rd0):
    m = (x >= X_TANK0) & (x <= X_TANK1); rm = rd0[m]+a("t_duct")+a("clear")+net_gap(r[m], rd0[m])/2
    Abag = 2*np.trapezoid(2*np.pi*rm, x[m])*1.0           # inner+outer faces
    items = [("Bladder bags, 4 compartments (0.20 mm TPU film, %.2f m2)" % Abag, Abag*0.20e-3*1150*1.15),
             ("Collector/hopper 0.25 L (printed PA12, vane, 2 level pins)", 0.06), ("Feed line, filter, shutoff, fittings", 0.10),
             ("Vent, relief, ground fill and drain fittings", 0.04), ("Fuel-level sensor (pressure transducer) + wiring", 0.03), ("Compartment bulkheads/lids (CFRP 0.4 mm)", 0.08)]
    tot = sum(v for _, v in items)
    return dict(items=[(n, round(v, 3)) for n, v in items], total_kg=tot, budget_kg=P["mass_model"]["fuel_system_kg"], over_kg=tot-P["mass_model"]["fuel_system_kg"], bag_area_m2=float(Abag))

if __name__ == "__main__":
    R = run()
    print(json.dumps({k: R[k] for k in ("volume", "dr_needed_mm", "duct_baseline", "wing_tank", "mass")}, indent=1, default=float))
    for k, v in R["options"].items(): print(k, {a_: round(b, 3) for a_, b in v.items() if isinstance(b, (int, float))})
    for c in R["cg"]: print(c["x_fuel"], round(c["travel_cg_m"], 3), round(c["dSM_M11_full_to_15"], 3), round(c["dSM_M03_full_to_15"], 3))
    print(json.dumps(R["feed"], indent=1, default=float)[:2500])
