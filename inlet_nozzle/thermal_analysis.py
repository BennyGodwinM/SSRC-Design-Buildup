"""Steady radial heat balance of the hot section (engine casing zone and tailpipe) through: hot wall -> radiation + air gap -> foil shield -> insulation blanket -> skin -> external air.
All inputs ASSUMED where marked; thickness/material sweep. Not a transient (steady = conservative for a run of minutes)."""
from gd import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results"); SIG = 5.670374e-8
P = load_params(); d = Design(P)
def k_air(T): return 0.0241*(T/273.15)**0.81
def k_ins(T): return 0.020 + 3.4e-5*(T-300.0)*0.35 + 0.0 if False else 0.021 + 5.5e-5*(T-300.0)   # aerogel-class blanket, W/m/K: ~0.021 at 300 K, ~0.05 at 800 K (ASSUMED fit to published blanket data, verify datasheet)
def h_ext(M, h, x=1.5):
    T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]; Te = T0*(1+0.2*M*M*0.0)  # edge ~ freestream (slender body)
    V = M*a0; Re = rho0*V*x/mu0; Pr = 0.71; Cf = 0.0592*Re**-0.2/(1+0.144*M*M)**0.65  # flat-plate turbulent, compressible factor
    St = Cf/2/Pr**(2/3); return float(St*rho0*V*1005.0), float(T0*(1+0.85*0.2*M*M))
def solve(T_hot, r1, g1, eps_hot, eps_sh, t_ins, t_skin, M, h, k_skin=15.0, eps_in=None, extra_h_int=0.0, ground=False):
    hext, Taw = h_ext(M, h)
    if ground: hext, Taw = 15.0, 308.15       # ground run: natural convection + skin radiation to ambient (linearised) at 35 C day (ASSUMED)
    r2 = r1+g1; r3 = r2+0.0001; r4 = r3+t_ins; r5 = r4+t_skin
    eff = 1/(1/eps_hot+ (r1/r2)*(1/eps_sh-1))           # concentric-cylinder effective emissivity (hot inner surface area basis)
    def resid(Tsh):
        q_rad = eff*SIG*(T_hot**4-Tsh**4)               # W/m2 of inner surface
        q_gap = k_air(0.5*(T_hot+Tsh))*(T_hot-Tsh)/(r1*np.log(r2/r1))
        Q1 = (q_rad+q_gap)*r1                           # W per m per (2 pi)
        # insulation: Q = k(Tm) (Tsh - Ts4)/ln(r4/r3)
        def res2(Ts4):
            Tm = 0.5*(Tsh+Ts4); Q2 = k_ins(Tm)*(Tsh-Ts4)/np.log(r4/r3)
            # skin conduction (thin) and outer convection+radiation to sky ~ ignore radiation
            Q3 = hext*r5*(Ts4-Taw)
            return Q2-Q3
        Ts4 = brentq(res2, Taw-1, Tsh+1)
        Tm = 0.5*(Tsh+Ts4); Q2 = k_ins(Tm)*(Tsh-Ts4)/np.log(r4/r3)
        return Q1-Q2, Ts4, Q1
    Tsh = brentq(lambda T: resid(T)[0], Taw+1, T_hot-1)
    _, Ts4, Q1 = resid(Tsh)
    return dict(T_shield=Tsh, T_skin=Ts4, q_W_per_m2_outer=float(Q1*2*np.pi/(2*np.pi*r5)), q_loss_W_per_m=float(Q1*2*np.pi), r5=r5)
res = {}
zones = {"casing_zone": dict(T_hot=700.0, r1=0.117-0.0000, label="engine casing outer surface (ASSUMED 700 K = 427 C near combustor)"),
         "tailpipe": dict(T_hot=1050.0, r1=0.062-0.0, label="nozzle/jet-pipe wall (ASSUMED 1050 K ~ 0.95 Tt7, EGT 750-840 C)")}
for nm, z in zones.items():
    rows = []
    for t_ins in (0.0005, 0.002, 0.003, 0.004, 0.006):
        for g1 in (0.001, 0.002):
            r = solve(z["T_hot"], z["r1"], g1, 0.85, 0.15, t_ins, 0.0008, 1.1, 5000.0); r.update(t_ins_mm=t_ins*1e3, gap_mm=g1*1e3, total_radial_mm=(g1+t_ins+0.0008+0.0001)*1e3); rows.append(r)
    rowsg = []
    for t_ins in (0.002, 0.004, 0.006):
        r = solve(z["T_hot"], z["r1"], 0.002, 0.85, 0.15, t_ins, 0.0008, 0.3, 0.0, ground=True); r.update(t_ins_mm=t_ins*1e3, gap_mm=2.0); rowsg.append(r)
    res[nm] = dict(label=z["label"], rows=rows, ground=rowsg)
# external heating baseline: skin adiabatic wall
res["h_ext_taw_M1.1_5km"] = h_ext(1.1, 5000.0)
res["h_ext_taw_M1.1_3km"] = h_ext(1.1, 3000.0)
# hot-wall materials & mass of the shield per m of casing zone and tailpipe
rho_foil = 8400.0; rho_ins = 190.0
res["mass_kg"] = dict(casing_zone=0.55*2*np.pi*0.117*(0.0001*rho_foil+0.004*rho_ins), tailpipe=0.30*2*np.pi*0.075*(0.0001*rho_foil+0.004*rho_ins))
json.dump(res, open(os.path.join(OUT, "thermal.json"), "w"), indent=1, default=float)
for nm in ("casing_zone", "tailpipe"):
    print(nm, res[nm]["label"])
    for r in res[nm]['ground']: print('  GROUND ins %.1f mm: shield %.0f K, skin %.0f K (%.0f C), loss %.0f W/m' % (r['t_ins_mm'], r['T_shield'], r['T_skin'], r['T_skin']-273.15, r['q_loss_W_per_m']))
    for r in res[nm]["rows"]: print("  ins %.1f mm gap %.0f mm radial %.1f mm: shield %.0f K, skin %.0f K (%.0f C), loss %.0f W/m" % (r["t_ins_mm"], r["gap_mm"], r["total_radial_mm"], r["T_shield"], r["T_skin"], r["T_skin"]-273.15, r["q_loss_W_per_m"]))
for r in res[nm]['ground']: print('  GROUND ins %.1f mm: shield %.0f K, skin %.0f K (%.0f C), loss %.0f W/m' % (r['t_ins_mm'], r['T_shield'], r['T_skin'], r['T_skin']-273.15, r['q_loss_W_per_m']))
print(res["h_ext_taw_M1.1_5km"], res["mass_kg"])
