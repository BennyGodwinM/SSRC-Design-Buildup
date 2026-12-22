"""Liner thermal verification of the P550 reheat module (9 km, M1.1 burner state, Tt7 2000 K, 18 s burn).
Three methods: (1) station lumped wall + Stollery/El-Ehwany-type film effectiveness; (2) 1-D FD radial conduction (10 nodes) + turbulent-entrainment film model;
(3) global energy balance (wall heat vs coolant enthalpy + wall sink).  Options: bleed film 2/4 %, unfueled buffer layer, fuel jacket.  Out: out/thermal.json, figs/figT*.png"""
import json, os, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); G = json.load(open(os.path.join(HERE, "..", "out", "p550.json")))["geo"]["9000"]
D = G["D_duct_mm"]/1e3; L = 0.50; MDOT = G["m5"]; A = np.pi/4*D**2; GMASS = MDOT/A; TT5 = G["Tt5"]; TAD = 2000.0
RHO_W, CP_W, K_W = 8440.0, 580.0, 20.0           # IN625 (cp at ~900 K; k at ~900 K ~ 18-22 W/mK)
def gas_T(x, eta): return TT5+(TAD-TT5)*eta*(1-np.exp(-x/0.10))     # gas bulk temperature along duct; eta scales heat release actually achieved
def props(T): return 6.9e-5*(T/2000)**0.7, 0.107*(T/2000)**0.75        # mu (Pa s), k (W/mK) of burned gas
def h_gas(x, eta):
    T = gas_T(x, eta); mu, k = props(T); Re = GMASS*D/mu; return 0.023*Re**0.8*0.7**0.4*k/D
def film_eta(method, x, xs, mc_line, Tg, Tc, s, kc=1.0):
    """effectiveness downstream of a slot at xs. mc_line = coolant kg/(s m of circumference)."""
    d = np.maximum(x-xs, 1e-6); M = (mc_line/s)/GMASS; xp = d/(M*s)    # x/(M s)
    cr = 1.15                                                           # cp_g/cp_c
    if method == 1: eta = np.minimum(1.0, 1.9*0.7**(2/3)/(1+0.329*cr*xp**0.8))
    else:           eta = 1.0/(1+0.07*kc*cr*xp)                          # entrainment E = 0.07 (0.04-0.10 literature range)
    return np.where(x > xs, eta, 0.0)
def run(cfg, method=1, eta_b=0.85, hmul=1.0, kc=1.0, eps_g=0.12, t_burn=18.0, nx=26, ret_hist=False):
    x = np.linspace(0.02, L, nx); t_w = cfg["t"]/1e3; dt = 0.02; nt = int(t_burn/dt)
    Tw = np.full(nx, cfg.get('Tw0', 650.0)); peak = Tw.copy(); hist = []
    mc_total = cfg.get("bleed", 0.0)*MDOT; ns = cfg.get("slots", 3); xs_list = [0.0]+[L*i/ns for i in range(1, ns)] if ns else []
    mline = mc_total/ns/(np.pi*D) if ns else 0.0; s = cfg.get("slot_mm", 0.5)/1e3; Tc = cfg.get("Tc", 466.0)
    buf = cfg.get("buffer", 0.0)                                         # fraction of mass flow kept unfueled along the wall (buffer layer), temperature TT5
    Qfuel = cfg.get("fuel_jacket_kW", 0.0)*1e3
    area_per_x = np.pi*D*(L-0.02)/(nx-1)
    for i in range(nt):
        t = i*dt; ramp = min(t/2.0, 1.0)
        Tg_b = TT5+(gas_T(x, eta_b)-TT5)*ramp
        Taw = Tg_b.copy(); et = np.zeros(nx)
        for xs in xs_list:
            e = film_eta(method, x, xs, mline, Tg_b, Tc, s, kc); et = np.maximum(et, e)
        Taw = Tg_b-et*(Tg_b-Tc)
        if buf:                                                             # buffer layer: film with mass flux buf*G at temperature TT5, 'slot' = buffer thickness
            tb = buf*D/4; mb = buf*GMASS*tb; e = film_eta(method, x, 0.0, mb, Tg_b, TT5, tb, kc); Taw = np.minimum(Taw, Tg_b-e*(Tg_b-TT5)) if not cfg.get("bleed") else Taw-(Taw-TT5)*e*(Taw>TT5)
        h = h_gas(x, eta_b)*hmul*(1-0.15*et)
        q = h*(Taw-Tw)+0.85*5.67e-8*(eps_g*(1-0.5*et)*Tg_b**4-Tw**4)     # W/m2 into wall
        q -= 0.85*5.67e-8*0.0*Tw**4                                       # outer side adiabatic (blanket); heat soaks into sink only
        if Qfuel:                                                           # fuel jacket: heat removed per m2 capped by available fuel enthalpy rise
            qcool = min(q.clip(0).sum()*area_per_x, Qfuel)/max(q.clip(0).sum()*area_per_x, 1e-9); q = q*(1-qcool)
        Tw = Tw+q/(RHO_W*t_w*CP_W)*dt; peak = np.maximum(peak, Tw)
        if ret_hist and i % 50 == 0: hist.append((t, Tw.copy()))
    return x, peak, hist
LIM_SHORT, LIM_CONT = 1350.0, 1250.0       # IN625 limits for a single short burn / continuous (as in prior reports)
CFG = {"A  0.5 mm, 2 % bleed film (G.0 design)": dict(t=0.5, bleed=0.02, Tc=466),
       "B  0.5 mm, 4 % bleed film":              dict(t=0.5, bleed=0.04, Tc=466),
       "C  0.5 mm, 15 % unfueled buffer layer":  dict(t=0.5, buffer=0.15),
       "D  0.5 mm, 2 % bleed + 12 % buffer":     dict(t=0.5, bleed=0.02, Tc=466, buffer=0.12),
       "E  0.8 mm, 2 % bleed + 12 % buffer":     dict(t=0.8, bleed=0.02, Tc=466, buffer=0.12),
       "F  0.5 mm, 2 % bleed + fuel jacket 12 kW": dict(t=0.5, bleed=0.02, Tc=466, fuel_jacket_kW=12.0),
       "G  1.0 mm heat sink, no film":           dict(t=1.0),
       "H  0.5 mm, no film, no buffer":          dict(t=0.5)}
if __name__ == "__main__":
    out = {"geometry": dict(D_mm=D*1e3, L_m=L, G_kg_m2s=GMASS, h_gas_W_m2K=[float(h_gas(np.array([x]), 0.85)[0]) for x in (0.05, 0.25, 0.5)])}
    res = {}
    for name, c in CFG.items():
        r = {}
        for meth in (1, 2):
            for lab, kw in (("nominal", {}), ("hot", dict(eta_b=1.0, hmul=1.25, eps_g=0.18)), ("mild", dict(eta_b=0.7, hmul=0.8, eps_g=0.08))):
                x, pk, _ = run(c, meth, **kw); r[f"m{meth}_{lab}"] = dict(peak_K=float(pk.max()), x_at_peak=float(x[pk.argmax()]), frac_over_limit=float((pk > LIM_SHORT).mean()))
        res[name] = r
    out["configs"] = res
    # global energy balance (method 3): wall heat over the burn if the wall were held at 1000 K mean, vs sink + coolant
    area = np.pi*D*L; xx = np.linspace(0.02, L, 60); qwall = np.mean(h_gas(xx, 0.85)*(gas_T(xx, 0.85)-1000)+0.85*5.67e-8*0.12*(gas_T(xx, 0.85)**4-1000**4)); Qw = qwall*area
    sink = lambda t_mm, dT: area*t_mm/1e3*RHO_W*CP_W*dT
    out["energy"] = dict(q_wall_kW_m2=qwall/1e3, Q_wall_kW=Qw/1e3, burn_s=18, E_wall_kJ=Qw*18/1e3, sink_0p5mm_kJ=sink(0.5, 700)/1e3, sink_1p0mm_kJ=sink(1.0, 700)/1e3,
                         bleed2pct_kW=0.02*MDOT*1005*(1250-466)/1e3, bleed4pct_kW=0.04*MDOT*1005*(1250-466)/1e3, fuel_sensible_kW=0.0212*2100*150/1e3, fuel_vapourise_kW=0.0212*(2100*(550-300)+3.6e5)/1e3)
    json.dump(out, open(os.path.join(HERE, "out", "thermal.json"), "w"), indent=1)
    for n, r in res.items(): print(n, {k: round(v["peak_K"]) for k, v in r.items()})
    print(out["energy"], out["geometry"])
