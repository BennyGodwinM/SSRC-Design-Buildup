"""Fuselage workstream core: geometry, materials, mass items, load cases (shear/moment/axial envelopes).
All SI internally; reports convert. Source of geometry/mass: params/ssrc1_revE.json via reve.RevE.
python3 -m ssrc.fus_core -> fuselage/data/loads.json"""
import os, json, numpy as np
from .design import ROOT
from .reve import load_E, RevE, canard_surface
from .atmos import G0, isa

OUT = os.path.join(ROOT, "fuselage", "data"); os.makedirs(OUT, exist_ok=True)
LIM, ULT = 6.0, 1.5          # limit load factor (project value, Rev E FEA), ultimate factor
QMAX = 1.2e5                  # Pa, project dynamic-pressure bound used for tail/canard loads

# ---- materials: E,G [Pa], rho, allowables [Pa] (design values = ~B-basis knock-down of datasheet means, ASSUMED), CTE, k, Tmax_use [C]
MAT = {
 # Hexcel HexPly 8552 datasheet: AS4 5H/PW fabric 0deg tension ~127 ksi (875 MPa), E~9.7 Msi (67 GPa); Tg dry 392F(200C) wet 309F(154C), RDS.
 # Quasi-iso layup, design allowable = 0.4 x datasheet 0deg strength (ASSUMED knock-down for QI, notches, B-basis); E_QI = 0.75 x E0
 "CFRP_QI":  dict(E=50e9, G=19e9, nu=0.3, rho=1550, Ft=350e6, Fc=300e6, Fs=90e6, cte=2.5e-6, k=0.7, Tg_wet=154.0, Tmax=154.0-28.0, src="Hexcel HexPly 8552 DS (Tg wet 309F); CMH-17 Tg-28C rule; QI knock-down ASSUMED"),
 "AL7075":   dict(E=71.7e9, G=26.9e9, nu=0.33, rho=2810, Ft=462e6, Fc=462e6, Fs=270e6, cte=23.4e-6, k=130.0, Tmax=120.0, src="MMPDS-class typical 7075-T6 (Fty 462 MPa) ASSUMED"),
 "TI64":     dict(E=110e9, G=42e9, nu=0.31, rho=4430, Ft=825e6, Fc=825e6, Fs=480e6, cte=8.9e-6, k=6.7, Tmax=315.0, src="Ti-6Al-4V annealed sheet typical (MMPDS-class), max continuous ~315 C ASSUMED"),
 "IN625":    dict(E=205e9, G=79e9, nu=0.31, rho=8440, Ft=415e6, Fc=415e6, Fs=240e6, cte=12.8e-6, k=9.8, Tmax=650.0, src="Inconel 625 annealed sheet typical (Special Metals) ASSUMED; strength falls with T"),
 "SS321":    dict(E=193e9, G=74e9, nu=0.30, rho=7900, Ft=205e6, Fc=205e6, Fs=120e6, cte=17.0e-6, k=16.0, Tmax=700.0, src="321 stainless annealed typical ASSUMED"),
 "PA12CF":   dict(E=6.5e9, G=2.4e9, nu=0.35, rho=1100, Ft=45e6, Fc=60e6, Fs=25e6, cte=30e-6, k=0.25, Tmax=100.0, src="3-D printed CF-nylon (XY), vendor-typical ASSUMED; Z strength ~half"),
 "ULTEM":    dict(E=2.4e9, G=0.9e9, nu=0.36, rho=1270, Ft=45e6, Fc=50e6, Fs=25e6, cte=56e-6, k=0.22, Tmax=160.0, src="ULTEM 9085 FDM typical (Tg 186 C) ASSUMED"),
 "FOAM51":   dict(E=70e6, G=19e6, nu=0.35, rho=52, Ft=1.9e6, Fc=0.8e6, Fs=0.8e6, cte=40e-6, k=0.032, Tmax=180.0, src="Rohacell 51 IG-F typical, ASSUMED"),
 "AEROGEL":  dict(E=1e6, G=0.5e6, nu=0.2, rho=150, Ft=0.1e6, Fc=0.1e6, Fs=0.1e6, cte=5e-6, k=0.021, Tmax=650.0, src="Aspen Pyrogel-class blanket k~0.021 W/mK @ ambient, ASSUMED (rises with T)"),
}

class FusGeom:
    """Rev E fuselage + items, from the single parameter file."""
    def __init__(self, fuel_frac=1.0):
        self.P = load_E(); self.R = RevE(self.P, 0.0); self.R.set_fuel(0.0, 1.0) if hasattr(self.R, 'set_fuel') else None
        d = self.R.d; self.d = d; self.L = d.L; self.x = d.x; self.r = d.r; self.rd = d.duct_radius(); e = d.engine
        self.W = self.R.ms["mass"]*G0; self.m = self.R.ms["mass"]; self.xcg = self.R.ms["x_cg"]; self.Iyy = self.R.ms["Iyy"]
        self.items = [(n, float(m), float(x), float(z)) for (n, m, x, z) in self.R.ms["rows"]]
        self.eng = dict(x0=d.x_eng_face, length=e.length, mass=e.mass, thrust=e.thrust_sl, r_casing=d.r_eng_casing, x_cg=d.x_eng_face+0.5*e.length)
        self.wing = d.wing; self.can = canard_surface(self.P); self.fin = d.vtail
    def rad(self, xq): return np.interp(xq, self.x, self.r)
    def rduct(self, xq): return np.interp(xq, self.x, self.rd)

def smear_masses(G, xs, exclude=()):
    """Distribute item masses over stations: lumped items as triangular spreads of width given by item length. Returns kg per station interval."""
    m = np.zeros(len(xs)); dx = np.gradient(xs)
    spread = {"Engine (dry+ECU)": (G.eng["x0"], G.eng["x0"]+G.eng["length"]), "Fuel": (0.6, 1.75), "Inlet duct": (0.0, G.eng["x0"]-0.15),
              "Fuselage shell + frames": (0.0, G.L), "Wing (CFRP": (G.wing["x_le"], G.L), "Fuel system": (0.6, 1.75), "Avionics": (0.30, 0.65), "Fasteners": (0.0, G.L), "Contingency": (0.0, G.L)}
    for (n, mm, xc, z) in G.items:
        lo, hi = xc-0.05, xc+0.05
        for key, (a, b) in spread.items():
            if n.startswith(key): lo, hi = a, b; break
        w = ((xs >= lo) & (xs <= hi)).astype(float)
        if w.sum() == 0: w[np.argmin(abs(xs-xc))] = 1.0
        w *= dx; w /= w.sum(); m += mm*w
    return m

def beam_envelope(G, case, n=600):
    """Return stations x and shear V, moment M (N, N*m, about y) and axial N for a case. Free-body balance by d'Alembert."""
    xs = np.linspace(0, G.L, n); w = smear_masses(G, xs); m = w.sum(); xcg = (w*xs).sum()/m
    Iyy = (w*(xs-xcg)**2).sum()
    c = G.can; wg = G.wing; W = m*G0
    F = np.zeros(n)   # applied external vertical forces per node (N, up positive)
    desc = ""
    def put(x, f): 
        i = np.argmin(abs(xs-x)); F[i] += f
    if case == "pullup6":
        Lw_x = wg["x_le"] + np.tan(wg["sweep_le"])*wg["semi"]/3.0*0.9 + 0.5*wg["mac"]   # AC of delta panel approx
        Lc_x = c["x_le"] + np.tan(c["sweep_le"])*c["semi"]/3 + 0.5*c["mac"]
        Ltot = LIM*W; Lc = 0.15*Ltot; Lw = Ltot-Lc
        put(Lw_x, Lw); put(Lc_x, Lc)
        net_M = Lw*(Lw_x-xcg) + Lc*(Lc_x-xcg)          # about CG; pitch accel relieves the rest
        desc = f"6 g symmetric pull-up, canard carries 15 % (project assumption), Lw at x={Lw_x:.2f}, Lc at x={Lc_x:.2f}"
    elif case == "canard_max":
        Lc_x = c["x_le"] + np.tan(c["sweep_le"])*c["semi"]/3 + 0.5*c["mac"]
        Lc = QMAX*c["area"]*2.5*np.radians(5.0)*1.0
        put(Lc_x, Lc); Ltot = Lc; Lw=0
        desc = f"max canard deflection 5 deg at q={QMAX/1e3:.0f} kPa: {Lc:.0f} N, pitch accel by inertia"
    elif case == "landing":
        xs_k = 1.736; Ltot = 3.0*W
        put(xs_k, Ltot); desc = f"3 g landing reaction at belly skid x={xs_k} m (ASSUMED sink case), pitch accel by inertia"
    else: raise ValueError(case)
    # balance: translational accel a_z = (sum F - W)/m ; pitch accel alpha = sum(F*(x-xcg))/Iyy
    sumF = F.sum(); az = (sumF - W)/m
    Mc = (F*(xs-xcg)).sum(); alpha = Mc/Iyy
    q = F - w*G0 - w*az - w*alpha*(xs-xcg)*(-1.0)   # net = applied - weight - inertial (inertial up if az>0 -> mass accelerates up)
    # inertial force on element: -m*(az + alpha*(x-xcg)) (alpha positive = nose-up for forces ahead? sign handled by moment closure below)
    q = F - w*G0 - w*(az + alpha*(xs-xcg)*(-1.0))
    # sign convention: choose pitch sign so that sum(q*(x-xcg)) = 0
    for sgn in (1.0, -1.0):
        qq = F - w*G0 - w*(az + sgn*alpha*(xs-xcg))
        if abs((qq*(xs-xcg)).sum()) < 1e-6*max(1, abs(Mc)): q = qq; break
    V = np.cumsum(q); M = np.cumsum(V)*(xs[1]-xs[0])      # shear V(x) from nose, moment
    V -= V[-1]*0; 
    return xs, V, M, dict(desc=desc, az_g=float(az/G0), alpha=float(alpha), xcg=float(xcg), m=float(m))

def run():
    G = FusGeom(); res = {"xcg": G.xcg, "mass": G.m, "items": G.items, "eng": G.eng}
    for case in ("pullup6", "canard_max", "landing"):
        xs, V, M, info = beam_envelope(G, case)
        res[case] = dict(info, Vmax=float(abs(V).max()), Mmax=float(abs(M).max()), x_Mmax=float(xs[np.argmax(abs(M))]), xs=xs[::10].tolist(), V=V[::10].tolist(), M=M[::10].tolist())
        print(case, info["desc"], "Vmax %.0f N Mmax %.0f N m at x=%.2f az=%.2f g" % (abs(V).max(), abs(M).max(), xs[np.argmax(abs(M))], info["az_g"]))
    json.dump(res, open(os.path.join(OUT, "loads.json"), "w"), indent=1, default=float); return res
if __name__ == "__main__": run()
