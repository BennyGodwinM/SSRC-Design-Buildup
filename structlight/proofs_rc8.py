"""rc8 structure proofs: lug couple, strut/leg 830 N case, joint-stiffness budget, petal thermal bound, servo LC5 thresholds, MR1 skim, mass consequences.
Run from repo root: PYTHONPATH=. python3 structlight/proofs_rc8.py  -> structlight/out/proofs_rc8.json. All inputs are from the rc8 docs (cited in the report); ASSUMED marked."""
import json, math, numpy as np, runpy
R = {}
# ---- A. Leg loads (d3 geometry, same as leg_loads_rc8.py) and the strut reaction
P = np.array([1.740, 0.0893, -0.0390]); A = np.array([1.670, 0.235, -0.3467]); C = A+[0, 0, -0.025]
u = (A-P)/np.linalg.norm(A-P); L = np.linalg.norm(A-P); a_node = 0.6*L
cases = {"V": (0, 0, 578), "V+D": (289, 0, 578), "V+S out": (0, 257, 578), "V+D+S out": (289, 257, 578)}
axis = np.array([0.43, -0.54, -0.72]); axis /= np.linalg.norm(axis)     # skew retract axis, d3 (ASSUMED same for d3h6)
Z = math.pi/64*(16**4-13**4)/8.0                                          # tube section modulus mm3
A_ = {}
for k, F in cases.items():
    F = np.array(F, float); Mv = np.cross(C-P, F); Fp = F-F.dot(u)*u; M_about = Mv.dot(axis); Mperp = np.linalg.norm(Mv-M_about*axis)
    Rstrut = abs(M_about)/a_node          # transverse reaction if the strut carries all the moment about the pin
    A_[k] = dict(Fperp=float(np.linalg.norm(Fp)), M_pin=float(M_about), M_perp_pin=float(Mperp), strut_R_roll_plane=float(np.linalg.norm(Fp)*L/a_node))
R["loads"] = A_
# tube with strut credit: roll plane propped (peak at node = Fperp_roll*0.4L), pitch plane cantilever; use gear-review SRSS values (leg_loads_rc8 sec 7.1): node moments
node_M = {"V+D": 68.0, "V+side out": 74.0, "bound": 79.0}
R["tube_16x1.5_7075"] = {k: dict(M=v, sigma_MPa=v*1e3/Z, MS_Ftu520=520/(v*1e3/Z)-1, MS_ff115=520/(1.15*v*1e3/Z)-1) for k, v in node_M.items()}
# strut: 8x1 7075 tube, pinned length 161 mm (from Pcr 3.76 kN, gear review), transverse reaction 830 N at 45 deg -> axial
Astr = math.pi/4*(8**2-6**2); Rax = 830/math.sin(math.radians(45)); R["strut"] = dict(axial_N=Rax, sigma_MPa=Rax/Astr, Pcr_N=3760, MS_buckle=3760/Rax-1, MS_yield_Fty470=470/(Rax/Astr)-1)
# ---- lug couple: moment perpendicular to the pin is reacted by a force couple on the two ears; w = ear spacing (pin axis), Ti-6Al-4V Ftu 950, Kt 2.5, 3 mm ears, pin 4 mm
lug = {}
for M in (79.0, 127.0):
    for Rb in (3.0, 4.0, 5.0):
        lig = Rb-2.0                                   # ligament beside the 4 mm hole, mm
        for w in (20, 30, 40, 50):
            F = M/(w/1000); net = F/(2*lig*3.0)*2.5; brg = F/(4*3.0)
            lug[f"M{int(M)}_R{int(Rb)}_w{w}"] = dict(F_N=F, net_MPa=net, MS_net=950/net-1, bearing_MPa=brg)
R["lug_couple"] = lug
# ---- B. joint stiffness (leg_stiff_rc8 model)
ns = runpy.run_path("structlight/leg_stiff_rc8.py")
f = ns["tube"](16, 13, 10); k = ns["k_axle"]
R["stiff"] = {"rigid_strut": k(f), "node_3kN": k(f, node_k=3000.), "node_1.5kN": k(f, node_k=1500.), "node_0.5kN": k(f, node_k=500.), "cantilever": k(f, prop=False)}
for kn in np.arange(100, 5000, 10):
    if k(f, node_k=float(kn)) >= 32: R["stiff"]["node_k_for_32_N_per_mm"] = float(kn); break
for kn in np.arange(100, 8000, 10):
    if k(f, node_k=float(kn)) >= 40: R["stiff"]["node_k_for_40_N_per_mm"] = float(kn); break
Es = 71.7e3; Aax = Astr; ls = 161.0; kax = Es*Aax/ls
R["stiff"]["strut_axial_N_mm"] = kax; R["stiff"]["strut_node_N_mm_45deg"] = kax*math.sin(math.radians(45))**2
# pin play: radial clearance c at each strut pin (2 pins), node play = 2c/sin45-ish; axle play = node play*L/a
for c in (0.02, 0.05, 0.10):
    R["stiff"][f"axle_play_mm_pin_clear_{c}"] = 2*c*L/a_node
# ---- C. petal thermal bound: lumped wall, gas-side h, radiation to skin (eps .8/.8 -> .67, skin 400 K), film fraction w, start 1050 K
rho, cp = 8440.0, 650.0; sig = 5.67e-8
def peak(t_mm, w, hmul, rad=True, tb=20.0, Tt7=2000.0, Tt5=1131.0, T0=1050.0, Tskin=400.0, h0=326.0):
    d = t_mm/1e3; Taw = Tt5+w*(0.95*Tt7-Tt5); T = T0; dt = 0.01; pk = T
    for _ in range(int(tb/dt)):
        q = h0*hmul*(Taw-T)-(0.67*sig*(T**4-Tskin**4) if rad else 0); T += q/(rho*cp*d)*dt; pk = max(pk, T)
    return T, Taw
pet = {}
for t in (0.5, 1.0):
    for w in (0.4, 0.55, 0.7, 0.85, 1.0):
        for hm, lab in ((1.0, "nom"), (1.25, "hot"), (2.2, "x2.2")):
            pet[f"t{t}_w{w}_{lab}"] = dict(T20_K=peak(t, w, hm)[0], T20_noRad_K=peak(t, w, hm, rad=False)[0], Taw=peak(t, w, hm)[1])
R["petal"] = pet
# IN625 sheet yield (hightempmetals.com): 1600F 241, 1800F 75, 2000F 42 MPa -> yield at T (K) by log interpolation
Tk = np.array([1144, 1255, 1366]); ys = np.array([241, 75, 42.])
yi = lambda T: float(np.exp(np.interp(T, Tk, np.log(ys))))
# petal panel pressure: 0.088 m throat, 8 petals, flat strip width 34 mm between overlaps, simply supported over 120 mm, dp 0.1 MPa (pt7 ~1.4 bar vs 0.36 bar ambient at 8 km)
for dp in (0.05e6, 0.10e6):
    for t in (0.5, 1.0):
        b = 0.034; Lp = 0.12; M_ = dp*b*Lp**2/8; s = 6*M_/(b*(t/1e3)**2)/1e6; R.setdefault("petal_stress", {})[f"dp{dp/1e6}_t{t}"] = dict(bending_MPa_simply_supported_strip=s, membrane_ring_MPa=dp*0.044/(t/1e3)/1e6)
R["petal_yield_MPa"] = {f"{T}K": yi(T) for T in (1250, 1300, 1350, 1400)}
# ---- D. servo LC5 thresholds (structure WELL_FE_REPORT: LC5 ring FI 0.85 for 12 plies at 5.0 N m basis, MS +0.18 by their statement; 18 ply FI 0.68*1.06)
FI12 = 0.78*1.06*1.0; FI18 = 0.68*1.06; FI12_rep = 0.85
srv = {}
for nm, FI in (("12ply_FI0.85", 0.85), ("18ply_FI0.72", 0.72)):
    srv[nm] = dict(T_for_FI1=5.0/FI)
srv["X10_3to1_3.39"] = dict(FI12=0.85*3.39/5.0, FI18=0.72*3.39/5.0)
srv["X10_2.8to1_3.16"] = dict(FI12=0.85*3.16/5.0)
srv["DA26_5.0"] = dict(FI12=0.85, FI18=0.72)
R["servo"] = srv
# ---- E. MR1 skim
head = 0.164; rho_f = 800.0; p = 1.5*5*9.81*rho_f*head
R["mr1"] = dict(head_pressure_kPa_ult=p/1e3, bladder_gauge_kPa_assumed=20.0)
# normal approx of P(<=25 kg): P50 24.19/23.59, P(<=25)=76/93 %  -> sigma
from statistics import NormalDist as N
out = {}
for P50, Pc in ((24.19, 0.76), (23.59, 0.93)):
    s = (25-P50)/N().inv_cdf(Pc); out[str(P50)] = dict(sigma=s, P_after_plus0113=N(P50+0.113, s).cdf(25), P_after_plus0039=N(P50+0.039, s).cdf(25), P_after_0_2=N(P50+0.2, s).cdf(25))
R["mass_prob"] = out
json.dump(R, open("structlight/out/proofs_rc8.json", "w"), indent=1, default=float)
def show(k, v, pre=""):
    print(pre+k, json.dumps(v, default=lambda x: round(float(x), 3)) if not isinstance(v, dict) else "")
for k in ("loads", "tube_16x1.5_7075", "strut", "stiff", "petal_stress", "petal_yield_MPa", "servo", "mr1", "mass_prob"): print(k, json.dumps(R[k], default=lambda x: round(float(x), 3)))
for k, v in R["lug_couple"].items(): print(k, {a: round(b, 2) for a, b in v.items()})
for k, v in pet.items(): print(k, {a: round(b) for a, b in v.items()})
