"""Round 2: (1) held-flame options by design, (2) radial-mixing second method for the unfueled outer layer + thrust cost, (3) blanket vs aerogel and structural shell, (4) flange interface, (5) nozzle stuck-open thrust.  -> out/round2.json, figs/figD5, figE1-E2"""
import json, math, os, io, contextlib
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from burner import *
from abm_sweep import mass_mc, _gas
import thermal as TH
FIG = os.path.join(HERE, "figs"); BL, AM, TE, CO, VI, INK, MU = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.grid": True, "grid.color": "#E3E5E9", "axes.edgecolor": MU})
out = {}; TT = 1216.0
def kcrit(d, u_lip, phi, Tt=TT):
    lo, hi = 0.03, 30.0
    for _ in range(40):
        mid = (lo*hi)**0.5
        if phi_lbo_psr(d, u_lip, Tt, mid)[0] <= phi: hi = mid
        else: lo = mid
    return hi
def pst(kc): return float(np.clip((math.log(3.64)-math.log(max(kc, 0.2)))/(math.log(3.64)-math.log(0.2)), 0, 1))
g0 = mass_mc(0.127, 0.40, 0.5, 0.018, False, False, n=20000)[0]
# ---------- (1) options
fl = flow(0.127, 0.30, TT); fl150 = flow(0.150, 0.30, TT)
opts = {}
def add(name, d, u, phi, dm, note):
    kc = kcrit(d, u, phi); opts[name] = dict(d_mm=d*1e3, u_lip=u, phi_req=phi, k_crit=kc, P_hold=pst(kc), dmass=dm, note=note)
add("O0 baseline: 1 gutter 18 mm, B 0.30, D 127", 0.018, fl["u_lip"], 0.79, 0.0, "as ABM-1")
add("O1 wide gutter 26 mm (ring dia 46, B 0.30)", 0.026, fl["u_lip"], 0.79, +0.02, "fills the centre; less flame-spread path to the wall")
add("O2 blockage 0.40, 18 mm", 0.018, flow(0.127, 0.40, TT)["u_lip"], 0.79, +0.03, "lip velocity up; pt loss up")
add("O3 diffuse ahead: 150 mm bulge over 100 mm at the gutter", 0.018, fl150["u_lip"], 0.79, +0.15, "lip %.0f m/s; extra liner 0.15 kg" % fl150["u_lip"])
add("O4 staged fuel: 60 % of fuel to the gutter zone (local phi x1.4)", 0.018, fl["u_lip"], 0.79*1.4, +0.10, "second manifold + valve; outer zone leaner (efficiency -)")
add("O5 can pilot: 14 mm cup, 25 % duct velocity inside, pilot phi 0.94, 1 g/s", 0.014, 0.25*fl["u1"], 0.944, +0.12, "pilot flame only; main flame still needs spread; sheltered velocity ASSUMED")
add("O6 O1 + O4 (26 mm gutter, staged fuel)", 0.026, fl["u_lip"], 0.79*1.4, +0.12, "combination")
add("O7 O3 + O1 + O4 (bulge, 26 mm, staged)", 0.026, fl150["u_lip"], 0.79*1.4, +0.27, "most robust, +0.27 kg")
add("O8 O6 + can pilot (flame kept lit)", 0.026, fl["u_lip"], 0.79*1.4, +0.24, "pilot adds ignition source; autoignition 0.49 ms at 1216 K adds another")
out["options"] = opts
# ---------- (2) radial mixing, second method for outer layer
def radial(eps, rf=0.057, R=0.0635, L=0.40, eta_b=0.85, nr=40, nx=800):
    r = (np.arange(nr)+0.5)*R/nr; dr = R/nr; T = np.full(nr, TT); Tf = np.where(r <= rf, 1.0, 0.0); dx = L/nx; u = 130.0
    fuel_mass_frac = float(((r <= rf)*r).sum()/r.sum()); Teq_local = TT+(2000-TT)/fuel_mass_frac*eta_b            # same total enthalpy rise concentrated in the fueled mass
    Tw = []; prof = None
    for i in range(nx):
        x = (i+0.5)*dx; burn = 1-math.exp(-x/0.10); src = Tf*(Teq_local-TT)*(math.exp(-(x-dx)/0.10)-math.exp(-x/0.10)) if x > dx else Tf*(Teq_local-TT)*(1-math.exp(-dx/0.10))
        # explicit radial diffusion of enthalpy (cylindrical), stable step
        flux = np.zeros(nr+1); rf_ = np.arange(nr+1)*dr; flux[1:-1] = -eps*(T[1:]-T[:-1])/dr*rf_[1:-1]; Tn = T-(flux[1:]-flux[:-1])/(r*dr)*(dx/u)+src
        T = Tn; Tw.append(T[-1])
    xs = (np.arange(nx)+0.5)*dx; return xs, np.array(Tw), r, T
res2 = {}
for eps in (0.01, 0.025, 0.075):
    xs, Tw, r, T = radial(eps); mean = T.mean(); w_eff = (Tw-TT)/((2000-TT)*0.85*(1-np.exp(-xs/0.10)))
    # thrust effect: Jensen loss of sqrt(Tt) at nozzle entry (mass weighted ~ area weighted here)
    jens = (np.sqrt(T)*r).sum()/r.sum()/math.sqrt((T*r).sum()/r.sum()); res2[eps] = dict(w_eff_at_exit=float(w_eff[-1]), w_eff_mean=float(w_eff[len(xs)//2:].mean()), Tw_exit=float(Tw[-1]), T_center=float(T[0]), jensen_gross_thrust_factor=float(jens), mean_T=float(mean))
out["radial"] = res2
# wall peak with these profiles (second method): replace gas_T by radial wall-gas profile
rows = {}
for eps in (0.01, 0.025, 0.075):
    xs, Tw, r, T = radial(eps); fn = lambda x, eta, xs=xs, Tw=Tw: np.interp(x, xs, Tw)
    TH.D = 0.127; TH.A = math.pi/4*TH.D**2; TH.GMASS = MD/TH.A; TH.L = 0.40; TH.gas_T = fn
    try: pk = {k: float(TH.run(dict(t=0.5), 1, t_burn=15.0, **kw)[1].max()) for k, kw in (("nom", {}), ("hot", dict(hmul=1.25, eps_g=0.18)))}
    finally: TH.gas_T = _gas
    rows[eps] = pk
out["radial_wall_K"] = rows
# ---------- fuel confined to r<=57: fueled mass fraction, local phi, efficiency penalty from equilibrium table
CA = json.load(open(os.path.join(HERE, "out", "chemA.json"))); fm = (57/63.5)**2; f_loc = 0.0377/fm
eqs = CA["equilibrium"]["0.0471"]; out["confined"] = dict(fueled_area_fraction=fm, f_local=f_loc, phi_local=(0.0235+f_loc)/0.0676, Teq_local_eta09=eqs["0.9"]["Tt7"], Teq_uniform_eta09=CA["equilibrium"]["0.0377"]["0.9"]["Tt7"],
    note="mixing-limited: higher local phi raises equilibrium T by about %d K but efficiency at phi 1.0-1.05 is lower; net via Jensen factor below" % (eqs["0.9"]["Tt7"]-CA["equilibrium"]["0.0377"]["0.9"]["Tt7"]))
# ---------- (3) blanket vs aerogel
from scipy.optimize import brentq
def shield(layers, Tliner=1100.0, Tskin=350.0, eps=0.3):
    # series conduction layers (k, t_m); outer surface radiates to skin; returns outer T and interface temps
    R = sum(t/k for k, t in layers); f = lambda To: (Tliner-To)/R-eps*5.67e-8*(To**4-Tskin**4); To = brentq(f, 300, Tliner); q = (Tliner-To)/R
    T = Tliner; temps = []
    for k, t in layers: T -= q*t/k; temps.append(T)
    return To, q, temps
cfg = {"6 mm ceramic fibre (booked)": [(0.12, 0.006)], "12 mm ceramic fibre": [(0.12, 0.012)], "2 mm aerogel blanket alone (k 0.03 at 600 K, rated ~920 K)": [(0.03, 0.002)], "4 mm fibre inside + 2 mm aerogel outside": [(0.12, 0.004), (0.03, 0.002)], "6 mm fibre inside + 3 mm aerogel outside": [(0.12, 0.006), (0.03, 0.003)]}
area = math.pi*0.14*0.63; rho = {"fibre": 128.0, "aero": 190.0}
out["insulation"] = {}
for n, L in cfg.items():
    To, q, temps = shield(L); m = sum(t*(rho["fibre"] if k > 0.05 else rho["aero"]) for k, t in L)*area
    out["insulation"][n] = dict(outer_K=To, q_kW_m2=q/1e3, interface_K=temps, mass_kg=m, hot_face_aerogel_K=(shield(L)[2][-2] if len(L) > 1 else 1100.0) if len(L) > 1 else 1100.0)
# structural shell: Ti tube 0.14 m, t 0.2 / 0.4 mm; bending capacity with Donnell-type buckling knockdown 0.3, E 90 GPa at 700 K
def Mcap(t, R=0.07, E=90e9, kd=0.3): scr = 0.6*E*t/R*kd; return scr*math.pi*R*R*t
out["structure"] = {f"Ti {t*1e3:.1f} mm": dict(mass_kg=math.pi*0.14*0.63*t*4430, M_cap_Nm=Mcap(t), sigma_cr_MPa=0.6*90e9*t/0.07*0.3/1e6) for t in (0.2e-3, 0.4e-3, 0.6e-3)}
# ---------- (5) nozzle stuck open: thrust of the wide throat at constant flow and temperature
with contextlib.redirect_stdout(io.StringIO()):
    from p1000_deck import P1000, duct_revE
    e = P1000(duct=duct_revE)
g_, R_ = 1.33, 287.0; AR = G9["area_ratio"]; rows5 = []
def ue(Tt, pt, pa): 
    if pt/pa > ((g_+1)/2)**(g_/(g_-1)): return None
    return math.sqrt(2*g_*R_/(g_-1)*Tt*(1-(pa/pt)**((g_-1)/g_)))
from ssrc.atmos import isa
for M, h in ((0.15, 0.0), (0.25, 1000.0), (0.5, 3000.0), (0.8, 9000.0), (1.05, 9000.0)):
    p = e.point(M, h); st = e._state(e._solve_T4(M, h, p["n"]), M, h, p["n"]); Tt5, pt5, p0, V0 = st["Tt5"], st["pt5"], st["p0"], st["V0"]; mg = st["md"]*(1+st["f"])
    def F(pt):
        if pt/p0 > ((g_+1)/2)**(g_/(g_-1)):
            Vj = math.sqrt(2*g_*R_/(g_+1)*Tt5); pe = pt/((g_+1)/2)**(g_/(g_-1)); Te = Tt5*2/(g_+1); Ae = mg/(pe/(R_*Te)*Vj); return mg*Vj+(pe-p0)*Ae-st["md"]*V0
        pr = max(pt/p0, 1.0001); Vj = math.sqrt(2*1148*Tt5*(1-pr**-((g_-1)/g_))); return mg*Vj-st["md"]*V0
    F0 = F(pt5); F1 = F(pt5/AR); rows5.append(dict(M=M, h=h, F_closed_N_per_P1000=F0, F_open_N=F1, ratio=F1/F0 if F0 else None, NPR_closed=pt5/p0, NPR_open=pt5/AR/p0))
out["stuck_open"] = rows5
json.dump(out, open(os.path.join(HERE, "out", "round2.json"), "w"), indent=1, default=float)
for k, v in opts.items(): print(f"{k:62s} k_crit {v['k_crit']:.2f} P {v['P_hold']:.2f} dm {v['dmass']:+.2f}")
print(json.dumps(out["radial"], indent=0)[:900]); print(out["radial_wall_K"]); print(out["confined"]); print({k: (round(v["outer_K"]), round(v["mass_kg"], 2)) for k, v in out["insulation"].items()}); print(out["structure"]); print([(r["M"], r["h"], round(r["ratio"], 2), round(r["NPR_closed"], 2)) for r in rows5])
