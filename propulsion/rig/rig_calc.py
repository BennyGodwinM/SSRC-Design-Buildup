"""SSRC-1 thrust rig + engine installation sizing calculations. Run from repo root: python3 propulsion/rig/rig_calc.py -> propulsion/rig/out/rig.json
All inputs sourced from propulsion/SOURCES.md [S1..S9], params/ssrc1_revE.json, inlet_nozzle/results/*.json, analysis/revE_perf.json.  US customary + SI."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src")); sys.path.insert(0, os.path.join(ROOT, "propulsion"))
from p1000_deck import P1000, duct_revE
G = 9.80665; LBF = 4.4482216; IN = 0.0254
out = {}

# ---------- 1. loads and thrust-stand sizing ----------
F_static = 1100.0; F_max_gross = 1651.0   # N: datasheet static; B7 plenum prediction (propulsion/deck/rig_predictions.json)
m_eng = 11.0; m_cradle = 6.0; m_tot = m_eng + m_cradle   # kg (cradle, clamps, plumbing: estimate)
cell_cap_lbf = 500.0; cell_k_lbf_in = 500/0.01           # S-beam deflection ~0.01 in at full scale (typical catalogue: ASSUMED)
k_cell = cell_k_lbf_in*LBF/IN                            # N/m each
k_par = 2*k_cell                                         # two cells in parallel (each logged separately; ratio is a health check)
f_n = math.sqrt(k_par/m_tot)/(2*math.pi)
out["stand"] = dict(F_static_N=F_static, F_max_gross_N=F_max_gross, cell_cap_lbf=cell_cap_lbf, cell_cap_N=cell_cap_lbf*LBF,
    util_static=F_static/(cell_cap_lbf*LBF), util_B7=F_max_gross/(cell_cap_lbf*LBF), m_moving_kg=m_tot, f_n_Hz=f_n,
    friction_N=0.004*m_tot*G, friction_frac=0.004*m_tot*G/F_static)
# thrust-line offset moment on linear guides
h_off = 0.15; span = 0.30; M_off = F_max_gross*h_off; blk = M_off/span/2
out["guides"] = dict(h_off_m=h_off, M_Nm=M_off, block_load_N=blk, C_dyn_N=17700.0, util=blk/17700.0)  # HIWIN HGH20CA C=17.7 kN: catalogue value, CONFIRM
# error budget (1-sigma-ish, RSS) static
b = dict(cell=0.0002*cell_cap_lbf*LBF, friction=0.7, cal=0.001*F_static, tare_umbilicals=1.0, thermal_zero=0.0005*cell_cap_lbf*LBF*0.5, daq=0.2)
out["thrust_uncert_N"] = dict(terms=b, rss=math.sqrt(sum(v*v for v in b.values())), rss_frac=math.sqrt(sum(v*v for v in b.values()))/F_static)

# ---------- 2. exhaust hazard ----------
mdot = 1.8; V_j = F_static/mdot
d_e = 0.075                                            # choked nozzle dia (computed below), m
def jet_x(Vlim): return 6.2*d_e*V_j/Vlim              # centreline decay Vc/V0 = 6.2 d/x (round free jet, far field; textbook, UNVERIFIED primary)
out["hazard"] = dict(V_jet_ms=V_j, x_15ms_m=jet_x(15.0), x_30ms_m=jet_x(30.0), x_50ms_m=jet_x(50.0), recommended_blast_zone_m=30.0, side_zone_m=15.0)

# ---------- 3. nozzle / jet shroud ----------
g = 1.333; R = 287.0
e = P1000(duct=duct_revE)
st0 = e._state(e.T4_static, 0, 0, 1.0)
mn0 = st0["md"]*(1+st0["f"])
mfp = math.sqrt(g/R)*(2/(g+1))**((g+1)/(2*(g-1)))
A_star = mn0*math.sqrt(st0["Tt5"])/(mfp*st0["pt5"])
out["nozzle"] = dict(A_star_m2=A_star, d_star_m=math.sqrt(4*A_star/math.pi), Tt5_K=st0["Tt5"], pt5_kPa=st0["pt5"]/1e3, NPR_static=st0["pt5"]/st0["p0"], mdot_kg_s=mn0,
    repo_r_jet_m=0.05616, note="choked throat area from deck state; real nozzle exit must be measured at receiving inspection (rig step A0)")
def AR(M): return (1/M)*((2/(g+1))*(1+(g-1)/2*M*M))**((g+1)/(2*(g-1)))
def M_from_pr(npr):   # supersonic isentropic Mach from total/static pressure ratio
    return math.sqrt(2/(g-1)*(npr**((g-1)/g)-1))
def plume(M, h):
    ee = P1000(duct=duct_revE); p = ee.point(M, h); st = ee._state(ee._solve_T4(M, h, p["n"]), M, h, p["n"])
    npr = st["pt5"]/st["p0"]; Me = M_from_pr(npr); Ar = AR(Me)
    As = (st["md"]*(1+st["f"]))*math.sqrt(st["Tt5"])/(mfp*st["pt5"])
    return dict(M=M, h_m=h, NPR=npr, M_exit_ideal=Me, A_ratio=Ar, d_throat_mm=2e3*math.sqrt(As/math.pi), d_plume_mm=2e3*math.sqrt(As*Ar/math.pi))
out["plume"] = [plume(M, h) for M, h in ((0.0, 0), (0.6, 0), (0.9, 3000), (1.1, 3000), (1.1, 4000), (1.1, 5000), (1.2, 4000))]
d_pl = max(r["d_plume_mm"] for r in out["plume"])
out["shroud"] = dict(d_plume_max_mm=d_pl, ID_mm=125.0, ID_over_plume=125.0/d_pl, wall_mm=0.3, length_m=0.5, area_m2=math.pi*0.125*0.5,
    mass_IN625_kg=math.pi*0.125*0.5*0.0003*8440, mass_Ti_kg=math.pi*0.125*0.5*0.0004*4430, radial_budget_mm=81.0-62.8)
F_ref = 899.0
out["tailpipe_thrust_N_per_pct"] = F_ref*0.01

# ---------- 4. engine mount ----------
n_ax, n_lat = 20.0, 8.0   # g limits [S2]
SF = 1.5
F_ax = SF*m_eng*G*n_ax; F_lat = SF*m_eng*G*n_lat; F_thr = SF*F_static
mu = 0.2; r = 0.117; w = 0.020
N_req = max(F_ax, F_thr)/mu                         # total normal force across two clamp rings
T_band = N_req/2/(2*math.pi)                        # per ring, band tension (N)
p_clamp = (N_req/2)/(2*math.pi*r*w)
bolt_per_split = 2; F_pre_req = T_band/bolt_per_split
# M5 A286 (Ti would be lighter but galls): proof ~ 0.9*Fty 690 MPa * 14.2 mm2 =  ; use 0.5*proof preload
A_s = 14.2e-6; F_pre_avail = 0.5*0.9*690e6*A_s
out["mount"] = dict(F_ax_design_N=F_ax, F_lat_design_N=F_lat, F_thrust_design_N=F_thr, mu=mu, N_req_N=N_req, T_band_N=T_band, p_clamp_kPa=p_clamp/1e3,
    bolt_preload_req_N=F_pre_req, bolt_preload_avail_N=F_pre_avail, bolt_margin=F_pre_avail/F_pre_req-1,
    tab_bolt_shear_N=math.hypot(F_lat, 0.0)/8, M6_A286_shear_cap_N=0.6*1000e6*20.1e-6)   # 8 tab bolts
# ---------- 5. fuel feed ----------
rho = 800.0; mu_f = 1.6e-3; Qmax = 3200e-6/60
rows = []
for name, Dmm in (("1/4 in (6.4 mm ID)", 6.35), ("AN-6 (9.5 mm ID)", 9.53)):
    D = Dmm/1000; A = math.pi*D*D/4; v = Qmax/A; Re = rho*v*D/mu_f; fD = 0.316/Re**0.25
    dp = fD*(1.5/D)*0.5*rho*v*v + 6*0.5*rho*v*v*0.9   # 1.5 m line + 6 fittings K~0.9
    rows.append(dict(line=name, v_ms=v, Re=Re, dp_kPa=dp/1e3))
out["fuel_feed"] = dict(Q_max_mL_min=3200, rows=rows, limit_kPa=50.0)
# ---------- 6. thresholds ('what forces a design change') ----------
perf = json.load(open(os.path.join(ROOT, "analysis/revE_perf.json")))
D = {(r["h"], r["M"]): r["D_cfd"] for r in perf["rows"]}
thr = []
for h in (3000, 4000, 5000, 6000):
    ee = P1000(duct=duct_revE); p = ee.point(1.1, h)
    Dd = D[(float(h), 1.1)]; Fnet = float(p["F"]); Td = Fnet*0.935/Dd
    # EGT cap (probe) at which T/D hits 1.0 and 1.05
    def td_cap(c): return P1000(egt_cap_C=c, duct=duct_revE).point(1.1, h)["F"]*0.935/Dd
    caps = np.arange(750, 560, -5); tds = [td_cap(c) for c in caps]
    def cross(t):
        for c, v in zip(caps, tds):
            if v < t: return float(c)
        return None
    thr.append(dict(h_m=h, M=1.1, D_cfd_N=Dd, F_net_uninst_N=Fnet, TD=Td, shortfall_to_TD1=1-Dd/0.935/Fnet, shortfall_to_TD105=1-1.05*Dd/0.935/Fnet,
        egt_cap_for_TD1_C=cross(1.0), egt_cap_for_TD105_C=cross(1.05)))
out["thresholds"] = thr
# egt sensitivity at 4 km
c750 = P1000(egt_cap_C=750, duct=duct_revE).point(1.1, 4000)["F"]; c700 = P1000(egt_cap_C=700, duct=duct_revE).point(1.1, 4000)["F"]
out["egt_sens_N_per_K_4km"] = (c750-c700)/50
json.dump(out, open(os.path.join(HERE, "out/rig.json"), "w"), indent=1, default=float)
print(json.dumps({k: out[k] for k in ("stand","guides","thrust_uncert_N","hazard","nozzle","mount","fuel_feed","egt_sens_N_per_K_4km")}, indent=1, default=float)[:3800])
for t in thr: print({k: (round(v,3) if isinstance(v,float) else v) for k,v in t.items()})
print(out['plume']); print(out['shroud'])
